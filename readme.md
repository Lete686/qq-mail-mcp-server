# QQ Mail MCP Server 📧

[English](#english) | [中文](#中文)

---

<a id="中文"></a>

## 中文

一个基于 [MCP（Model Context Protocol）](https://modelcontextprotocol.io/) 的 QQ 邮箱服务器，让 AI 助手帮你发送 QQ 邮箱邮件。

### ✨ 功能

- 📨 **发送纯文本邮件** — 快速发送简单邮件
- 🎨 **发送 HTML 邮件** — 支持富文本排版
- 📎 **发送带附件的邮件** — 支持 PDF、Word、Excel、图片等所有常见格式，支持多附件
- 🔍 **检查邮箱配置** — 一键测试 SMTP 连接是否正常

### 📋 前置要求

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) 包管理器（推荐）
- QQ 邮箱账号及 SMTP 授权码

### 🔑 获取 QQ 邮箱授权码

1. 登录 [QQ 邮箱网页版](https://mail.qq.com)
2. 点击右上角头像 → **设置** → **账号与安全** → **安全设置**
3. 找到 **POP3/IMAP/SMTP 服务**，点击 **开启**
4. 完成身份验证后，点击 **生成授权码**
5. 保存好 16 位授权码

> ⚠️ 授权码 ≠ QQ 密码。更改 QQ 密码会导致授权码过期，需重新生成。

### 🚀 快速开始

#### 1. 克隆项目

```bash
git clone https://github.com/Lete686/qq-mail-mcp-server.git
cd qq-mail-mcp-server
```

#### 2. 在 Cherry Studio 中配置

打开 Cherry Studio → **设置** → **MCP 服务器** → **添加服务器**，填入：

```json
{
  "mcpServers": {
    "qq-mail": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "mcp[cli]",
        "你的路径/qq-mail-mcp-server/server.py"
      ],
      "env": {
        "QQ_EMAIL": "你的QQ邮箱@qq.com",
        "QQ_AUTH_CODE": "你的16位授权码"
      }
    }
  }
}
```

> 💡 如果提示找不到 `uv`，请使用完整路径：在终端运行 `where uv`（Windows）或 `which uv`（macOS/Linux）查看。

#### 3. 开始使用

在聊天界面启用 `qq-mail` MCP 服务器，然后直接对 AI 说：

- "帮我检查一下邮箱配置"
- "发一封邮件给 zhangsan@qq.com，主题是会议通知，内容是明天下午3点开会"
- "把 D:\文档\报告.pdf 发给 lisi@qq.com，主题是月度报告"
- "把 D:\方案.docx 和 D:\预算.xlsx 一起发给 wangwu@qq.com"

### 🛠 提供的工具

| 工具名 | 说明 |
|--------|------|
| `send_email` | 发送纯文本邮件 |
| `send_html_email` | 发送 HTML 富文本邮件 |
| `send_email_with_attachments` | 发送带附件的邮件（支持多附件） |
| `check_email_config` | 检查 SMTP 配置是否正常 |

### 🤝 兼容的客户端

- [Cherry Studio](https://cherry-ai.com/)
- [Claude Desktop](https://claude.ai/download)
- 所有支持 MCP STDIO 协议的客户端

### ❓ 常见问题

**Q: 认证失败怎么办？**
A: 确认填的是「授权码」而非 QQ 登录密码；确认 SMTP 服务已开启。

**Q: 新注册的邮箱能用吗？**
A: 新激活的 QQ 邮箱需等待 14 天后才能使用 SMTP。

**Q: 附件大小有限制吗？**
A: QQ 邮箱普通附件上限约 50MB，代码中已内置检查。

---

<a id="english"></a>

## English

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) server that enables AI assistants to send emails via QQ Mail's SMTP service.

### ✨ Features

- 📨 **Send plain text emails**
- 🎨 **Send HTML emails** with rich formatting
- 📎 **Send emails with attachments** — supports PDF, Word, Excel, images, and more
- 🔍 **Check email configuration** — verify SMTP connectivity

### 📋 Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) package manager (recommended)
- QQ Mail account with SMTP authorization code

### 🚀 Quick Start

1. Clone this repo
2. Get your QQ Mail SMTP authorization code from [mail.qq.com](https://mail.qq.com) → Settings → Account Security → Enable SMTP → Generate Authorization Code
3. Configure in your MCP client (e.g., Cherry Studio):

```json
{
  "mcpServers": {
    "qq-mail": {
      "command": "uv",
      "args": [
        "run",
        "--with",
        "mcp[cli]",
        "path/to/qq-mail-mcp-server/server.py"
      ],
      "env": {
        "QQ_EMAIL": "your_email@qq.com",
        "QQ_AUTH_CODE": "your_16_digit_auth_code"
      }
    }
  }
}
```

### 📄 License

[MIT](LICENSE)
