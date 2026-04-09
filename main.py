"""
飞书AI机器人 - 主程序
功能：监听飞书群聊消息，调用AI API处理并回复
"""

import hashlib
import hmac
import time
import json
import os
import yaml
import requests
from flask import Flask, request, jsonify

# 加载配置
def load_config():
    # 支持从环境变量读取配置（用于云平台部署）
    if os.environ.get("KILO_API_KEY"):
        return {
            "feishu": {
                "webhook_url": os.environ.get("FEISHU_WEBHOOK_URL", ""),
                "secret": os.environ.get("FEISHU_SECRET", "")
            },
            "ai": {
                "base_url": "https://api.kilo-code.com",
                "api_key": os.environ.get("KILO_API_KEY", ""),
                "model": "kilo-auto/free",
                "max_tokens": 1024,
                "temperature": 0.7
            },
            "message": {
                "trigger_keyword": os.environ.get("TRIGGER_KEYWORD", "AI"),
                "enable_signature": False
            }
        }
    # 读取本地配置文件
    with open("config.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

config = load_config()

# Flask应用
app = Flask(__name__)

# ========== 飞书签名验证 ==========
def verify_signature(timestamp: str, sign: str, secret: str) -> bool:
    """验证飞书签名"""
    if not config.get("message", {}).get("enable_signature", False):
        return True
    
    string_to_sign = f"{timestamp}\n{secret}"
    hash_obj = hmac.new(
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256
    )
    calculated_sign = hash_obj.hexdigest()
    return calculated_sign == sign

# ========== AI API调用 ==========
def call_ai_api(user_message: str) -> str:
    """调用AI API获取回复"""
    ai_config = config.get("ai", {})
    
    url = f"{ai_config.get('base_url')}/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {ai_config.get('api_key')}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": ai_config.get("model", "kilo-auto/free"),
        "messages": [
            {"role": "system", "content": "你是一个智能助手，请简洁友好地回答用户问题。"},
            {"role": "user", "content": user_message}
        ],
        "max_tokens": ai_config.get("max_tokens", 1024),
        "temperature": ai_config.get("temperature", 0.7)
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=60)
        result = response.json()
        
        # 兼容不同返回格式
        if "choices" in result:
            return result["choices"][0]["message"]["content"]
        elif "content" in result:
            return result["content"]
        else:
            return str(result)
    except Exception as e:
        return f"抱歉，AI服务暂时不可用: {str(e)}"

# ========== 飞书消息发送 ==========
def send_feishu_message(webhook_url: str, content: str, msg_type: str = "text") -> bool:
    """发送消息到飞书群聊"""
    payload = {
        "msg_type": msg_type,
        "content": {
            "text": content
        }
    }
    
    try:
        response = requests.post(webhook_url, json=payload, timeout=10)
        return response.json().get("code") == 0
    except Exception as e:
        print(f"发送失败: {e}")
        return False

# ========== Flask路由 ==========
@app.route("/webhook", methods=["POST"])
def handle_webhook():
    """处理飞书 webhook 请求"""
    data = request.get_json()
    
    # 验证签名
    timestamp = request.headers.get("X-Timestamp", "")
    sign = request.headers.get("X-Signature", "")
    secret = config.get("feishu", {}).get("secret", "")
    
    if not verify_signature(timestamp, sign, secret):
        return jsonify({"code": -1, "msg": "签名验证失败"}), 401
    
    # 处理消息事件
    msg_type = data.get("msg_type", "")
    if msg_type == "text":
        user_id = data.get("sender", {}).get("user_id", "")
        content = data.get("text", {}).get("content", "").strip()
        
        # 检查触发关键词
        trigger_keyword = config.get("message", {}).get("trigger_keyword", "AI")
        
        # 移除消息中的 @机器人
        content = content.replace(f"@{config.get('feishu', {}).get('bot_name', '')}", "").strip()
        
        # 如果包含触发关键词或直接@，则调用AI
        if trigger_keyword in content or user_id:
            # 调用AI获取回复
            ai_response = call_ai_api(content)
            
            # 发送回复到飞书
            webhook_url = config.get("feishu", {}).get("webhook_url", "")
            send_feishu_message(webhook_url, f"@{user_id} {ai_response}")
    
    return jsonify({"code": 0, "msg": "success"})

@app.route("/health", methods=["GET"])
def health_check():
    """健康检查"""
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    # 复制配置示例并重命名后运行
    import shutil
    if not os.path.exists("config.yaml"):
        shutil.copy("config.example.yaml", "config.yaml")
        print("请编辑 config.yaml 配置文件后重新运行！")
        exit(1)
    
    # 启动服务
    print("飞书AI机器人启动中...")
    print("访问 http://localhost:5000/health 检查运行状态")
    app.run(host="0.0.0.0", port=5000, debug=True)