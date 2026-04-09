# 飞书AI机器人

在飞书群聊中创建自定义机器人，调用Kilo AI API实现智能回复。

## 功能特性

- ✅ 飞书群聊消息监听
- ✅ 自动调用Kilo AI API回复
- ✅ 支持关键词触发
- ✅ 云平台部署支持（Render等）

## 本地运行

```bash
cd feishu_ai_bot
pip install -r requirements.txt
python main.py
```

## 云平台部署（Render）

### 步骤1：上传代码到GitHub

1. 创建GitHub仓库
2. 上传以下文件：
   - main.py
   - requirements.txt
   - Procfile
   - config.yaml

### 步骤2：在Render创建服务

1. 访问 https://dashboard.render.com
2. 点击 "New" → "Web Service"
3. 关联你的GitHub仓库
4. 配置如下：
   - **Build Command**: pip install -r requirements.txt
   - **Start Command**: python main.py
   - **Free Instance**: ✓

### 步骤3：设置环境变量

在Render的"Environment Variables"中添加：

| 变量名 | 值 |
|--------|------|
| KILO_API_KEY | eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... |
| FEISHU_WEBHOOK_URL | 你的飞书Webhook地址 |
| FEISHU_SECRET | 签名密钥（可选） |
| TRIGGER_KEYWORD | AI |

### 步骤4：配置飞书Webhook

1. 获取Render分配的公网URL（如 https://xxx.onrender.com）
2. 在飞书机器人设置中填写回调地址为：`https://xxx.onrender.com/webhook`

## 使用方式

在飞书群聊中发送：
- `@机器人 AI 你好，请介绍一下你自己`

## 文件结构

```
feishu_ai_bot/
├── config.yaml         # 本地配置文件
├── config.example.yaml # 配置示例
├── main.py             # 主程序
├── requirements.txt    # 依赖
├── Procfile           # Render启动文件
└── README.md          # 说明文档
```

## 注意事项

1. Render免费版会休眠，唤醒需要30秒左右
2. API有调用频率限制，请合理使用
3. 环境变量方式更安全，不会泄露API Key