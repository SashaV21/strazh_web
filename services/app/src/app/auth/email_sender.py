import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _smtp_login_user(user: str) -> str:
    """Yandex: login is the local part before @ for @yandex.ru addresses."""
    if "@" in user:
        local, domain = user.rsplit("@", 1)
        if domain.lower() in ("yandex.ru", "ya.ru", "yandex.com"):
            return local
    return user


def _connect_smtp(settings):
    login_user = _smtp_login_user(settings.user)
    if settings.use_ssl or settings.port == 465:
        ctx = ssl.create_default_context()
        server = smtplib.SMTP_SSL(
            settings.host, settings.port, context=ctx, timeout=30
        )
        server.login(login_user, settings.password)
        return server
    server = smtplib.SMTP(settings.host, settings.port, timeout=30)
    if settings.use_tls:
        server.starttls()
    if settings.user and settings.password:
        server.login(login_user, settings.password)
    return server


def send_verification_email(to_email: str, code: str, verify_link: str) -> bool:
    settings = get_settings().smtp
    if not settings.enabled or not settings.host:
        logger.warning(
            "SMTP disabled — verification code for %s: %s (link: %s)",
            to_email,
            code,
            verify_link,
        )
        return False

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Код подтверждения — Страж"
    msg["From"] = settings.from_email
    msg["To"] = to_email

    text = (
        f"Ваш код подтверждения: {code}\n\n"
        f"Или перейдите по ссылке:\n{verify_link}\n\n"
        "Код действует 48 часов."
    )
    html = (
        f"<p>Код подтверждения: <strong>{code}</strong></p>"
        f'<p><a href="{verify_link}">Подтвердить email</a></p>'
    )
    msg.attach(MIMEText(text, "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    try:
        with _connect_smtp(settings) as server:
            server.sendmail(settings.from_email, [to_email], msg.as_string())
        logger.info("Verification email sent to %s", to_email)
        return True
    except Exception as exc:
        logger.exception("Failed to send email to %s: %s", to_email, exc)
        logger.warning("Fallback code for %s: %s", to_email, code)
        return False
