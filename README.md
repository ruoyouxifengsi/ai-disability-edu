# 部署指南

## 方式一：部署到 Vercel（推荐，生成可分享链接）

### 1. 安装 Vercel CLI（一次性，2 分钟）

```bash
npm i -g vercel
```

### 2. 部署

```bash
cd AI科普网页
vercel deploy
```

首次运行会提示登录，用 GitHub 账号扫码即可。

部署成功后终端会输出一个链接，类似 `https://ai-kepu-xxx.vercel.app`，**直接发这个链接给队友就能用**。

### 3. 更新（修改页面后重新部署）

```bash
vercel deploy --prod
```

## 方式二：本地开发测试

```bash
cd AI科普网页
python server.py
# 浏览器打开 http://localhost:8888
```

## 方式三：直接打开 HTML（仅本地知识库）

双击 `index.html` 即可使用本地知识库，但 AI 对话功能需要部署到 Vercel 或启动本地服务器。

## API 配置

无论哪种方式，每个用户在页面右上角 ⚙️ 配置自己的 API Key（存在各自浏览器本地，互不影响）。

兼容的 API：
| 平台 | 地址 | 模型 |
|------|------|------|
| OpenAI | `https://api.openai.com/v1/chat/completions` | `gpt-3.5-turbo` |
| DeepSeek | `https://api.deepseek.com/v1/chat/completions` | `deepseek-chat` |
| 阿里通义 | `https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` | `qwen-turbo` |
