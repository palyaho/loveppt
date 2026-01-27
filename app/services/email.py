"""邮件服务"""
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import get_settings

settings = get_settings()


async def send_email(to: str, subject: str, html_content: str):
    """发送邮件"""
    if not settings.smtp_host or not settings.smtp_user:
        print(f"[Email] SMTP未配置，跳过发送: {subject}")
        return False

    message = MIMEMultipart("alternative")
    message["From"] = settings.smtp_from or settings.smtp_user
    message["To"] = to
    message["Subject"] = subject

    html_part = MIMEText(html_content, "html", "utf-8")
    message.attach(html_part)

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_password,
            use_tls=settings.smtp_use_tls,
            start_tls=settings.smtp_start_tls,
        )
        print(f"[Email] 发送成功: {subject} -> {to}")
        return True
    except Exception as e:
        print(f"[Email] 发送失败: {e}")
        return False


