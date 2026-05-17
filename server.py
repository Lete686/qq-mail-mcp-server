"""
QQ 邮箱 MCP Server
功能：通过 MCP 协议让 AI 发送 QQ 邮箱邮件（支持附件）
传输方式：STDIO（适配 Cherry Studio）
"""

import smtplib
import os
import logging
import sys
import mimetypes
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.header import Header
from email import encoders

from mcp.server.fastmcp import FastMCP

# 日志输出到 stderr（STDIO 模式下绝对不能写 stdout）
logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger(__name__)

# ========== 初始化 MCP Server ==========
mcp = FastMCP("qq-mail")

# ========== 从环境变量读取配置 ==========
def get_config():
    """获取邮箱配置，优先从环境变量读取"""
    email_address = os.environ.get("QQ_EMAIL", "")
    auth_code = os.environ.get("QQ_AUTH_CODE", "")

    if not email_address or not auth_code:
        raise ValueError(
            "请设置环境变量 QQ_EMAIL（你的QQ邮箱地址）和 QQ_AUTH_CODE（授权码）"
        )

    return {
        "email": email_address,
        "auth_code": auth_code,
        "smtp_host": "smtp.qq.com",
        "smtp_port": 465,
    }


# ========== 工具：发送纯文本邮件 ==========
@mcp.tool()
def send_email(to: str, subject: str, body: str) -> str:
    """
    发送一封纯文本邮件。

    参数:
        to: 收件人邮箱地址（多个收件人用英文逗号分隔）
        subject: 邮件主题
        body: 邮件正文（纯文本）

    返回:
        发送结果信息
    """
    try:
        config = get_config()

        msg = MIMEText(body, "plain", "utf-8")
        msg["From"] = config["email"]
        msg["To"] = to
        msg["Subject"] = Header(subject, "utf-8")

        with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"]) as server:
            server.login(config["email"], config["auth_code"])
            recipients = [addr.strip() for addr in to.split(",")]
            server.sendmail(config["email"], recipients, msg.as_string())

        logger.info(f"邮件发送成功 -> {to}")
        return f"✅ 邮件发送成功！\n收件人: {to}\n主题: {subject}"

    except ValueError as e:
        return f"❌ 配置错误: {str(e)}"
    except smtplib.SMTPAuthenticationError:
        return "❌ 认证失败：请检查 QQ_EMAIL 和 QQ_AUTH_CODE 是否正确"
    except smtplib.SMTPException as e:
        return f"❌ 邮件发送失败: {str(e)}"
    except Exception as e:
        return f"❌ 未知错误: {str(e)}"


# ========== 工具：发送 HTML 邮件 ==========
@mcp.tool()
def send_html_email(to: str, subject: str, html_body: str) -> str:
    """
    发送一封 HTML 格式的邮件（支持富文本排版）。

    参数:
        to: 收件人邮箱地址（多个收件人用英文逗号分隔）
        subject: 邮件主题
        html_body: 邮件正文（HTML 格式）

    返回:
        发送结果信息
    """
    try:
        config = get_config()

        msg = MIMEMultipart("alternative")
        msg["From"] = config["email"]
        msg["To"] = to
        msg["Subject"] = Header(subject, "utf-8")

        from html import unescape
        import re
        plain_text = re.sub(r"<[^>]+>", "", unescape(html_body))
        msg.attach(MIMEText(plain_text, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"]) as server:
            server.login(config["email"], config["auth_code"])
            recipients = [addr.strip() for addr in to.split(",")]
            server.sendmail(config["email"], recipients, msg.as_string())

        logger.info(f"HTML 邮件发送成功 -> {to}")
        return f"✅ HTML 邮件发送成功！\n收件人: {to}\n主题: {subject}"

    except ValueError as e:
        return f"❌ 配置错误: {str(e)}"
    except smtplib.SMTPAuthenticationError:
        return "❌ 认证失败：请检查 QQ_EMAIL 和 QQ_AUTH_CODE 是否正确"
    except smtplib.SMTPException as e:
        return f"❌ 邮件发送失败: {str(e)}"
    except Exception as e:
        return f"❌ 未知错误: {str(e)}"


# ========== 工具：发送带附件的邮件 ==========
@mcp.tool()
def send_email_with_attachments(
    to: str,
    subject: str,
    body: str,
    file_paths: str,
) -> str:
    """
    发送带附件的邮件。支持同时发送多个附件文件。
    支持的文件类型包括 PDF、Word、Excel、图片、压缩包等所有常见格式。

    参数:
        to: 收件人邮箱地址（多个收件人用英文逗号分隔）
        subject: 邮件主题
        body: 邮件正文（纯文本）
        file_paths: 附件的完整文件路径（多个文件用英文逗号分隔），
                    例如: "D:/文档/报告.pdf" 或 "D:/文档/报告.pdf,D:/文档/数据.xlsx"
                    注意：路径中的反斜杠和正斜杠都支持

    返回:
        发送结果信息
    """
    try:
        config = get_config()

        # 解析文件路径列表
        paths = [p.strip() for p in file_paths.split(",") if p.strip()]

        if not paths:
            return "❌ 未指定附件路径，请提供至少一个文件路径"

        # 预检查：确认所有文件都存在
        missing = []
        for p in paths:
            if not Path(p).is_file():
                missing.append(p)
        if missing:
            return f"❌ 以下文件不存在，请检查路径：\n" + "\n".join(missing)

        # 构建邮件
        msg = MIMEMultipart()
        msg["From"] = config["email"]
        msg["To"] = to
        msg["Subject"] = Header(subject, "utf-8")

        # 添加正文
        msg.attach(MIMEText(body, "plain", "utf-8"))

        # 逐个添加附件
        attached_names = []
        total_size = 0

        for file_path in paths:
            fp = Path(file_path)
            file_size = fp.stat().st_size
            total_size += file_size

            # QQ邮箱普通附件上限约 50MB
            if total_size > 50 * 1024 * 1024:
                return (
                    f"❌ 附件总大小超过 50MB 限制（当前约 {total_size // 1024 // 1024}MB）。\n"
                    f"已处理的文件: {', '.join(attached_names)}\n"
                    f"超限文件: {fp.name}"
                )

            # 自动检测文件 MIME 类型
            content_type, _ = mimetypes.guess_type(str(fp))
            if content_type is None:
                content_type = "application/octet-stream"

            main_type, sub_type = content_type.split("/", 1)

            # 读取文件并创建附件
            with open(fp, "rb") as f:
                attachment = MIMEBase(main_type, sub_type)
                attachment.set_payload(f.read())

            # Base64 编码
            encoders.encode_base64(attachment)

            # 设置附件文件名（支持中文文件名）
            filename = fp.name
            attachment.add_header(
                "Content-Disposition",
                "attachment",
                filename=("utf-8", "", filename),
            )

            msg.attach(attachment)
            attached_names.append(f"{filename} ({file_size // 1024}KB)")
            logger.info(f"附件已添加: {filename}")

        # 发送邮件
        with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"]) as server:
            server.login(config["email"], config["auth_code"])
            recipients = [addr.strip() for addr in to.split(",")]
            server.sendmail(config["email"], recipients, msg.as_string())

        attachments_info = "\n".join(f"  📎 {name}" for name in attached_names)
        logger.info(f"带附件邮件发送成功 -> {to}")
        return (
            f"✅ 邮件发送成功！\n"
            f"收件人: {to}\n"
            f"主题: {subject}\n"
            f"附件:\n{attachments_info}"
        )

    except ValueError as e:
        return f"❌ 配置错误: {str(e)}"
    except smtplib.SMTPAuthenticationError:
        return "❌ 认证失败：请检查 QQ_EMAIL 和 QQ_AUTH_CODE 是否正确"
    except smtplib.SMTPException as e:
        return f"❌ 邮件发送失败: {str(e)}"
    except PermissionError as e:
        return f"❌ 没有读取文件的权限: {str(e)}"
    except Exception as e:
        return f"❌ 未知错误: {str(e)}"


# ========== 工具：检查邮箱配置是否正常 ==========
@mcp.tool()
def check_email_config() -> str:
    """
    检查 QQ 邮箱 SMTP 配置是否正确，测试能否成功连接。
    无需参数，直接调用即可。

    返回:
        配置检查结果
    """
    try:
        config = get_config()

        with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"]) as server:
            server.login(config["email"], config["auth_code"])

        return (
            f"✅ 配置正常！\n"
            f"邮箱: {config['email']}\n"
            f"SMTP: {config['smtp_host']}:{config['smtp_port']} (SSL)\n"
            f"认证: 成功"
        )

    except ValueError as e:
        return f"❌ 配置缺失: {str(e)}"
    except smtplib.SMTPAuthenticationError:
        return "❌ 认证失败：授权码可能不正确，或 SMTP 服务未开启"
    except Exception as e:
        return f"❌ 连接失败: {str(e)}"


# ========== 启动入口 ==========
if __name__ == "__main__":
    mcp.run(transport="stdio")
