# import resend  # Commented out for Gmail SMTP
import smtplib
import asyncio
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any
from jinja2 import Environment, FileSystemLoader
from fastapi import HTTPException
from src.config import settings
from src.email.enums import EmailType, EmailSubjects
import resend

def smtplib_logic(email_service, msg, to_email: str):
    """SMTP sending logic to run in executor"""
    with smtplib.SMTP(email_service.smtp_server, email_service.smtp_port) as server:
        if email_service.smtp_use_tls:
            server.starttls()
        server.login(email_service.smtp_username, email_service.smtp_password)
        server.send_message(msg)

class EmailService:
    """Gmail SMTP Email Service"""
    
    def __init__(self):
        # Gmail SMTP Configuration
        self.smtp_server = settings.SMTP_SERVER
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_use_tls = settings.SMTP_USE_TLS
        self.from_email = settings.EMAIL_FROM
        self.from_name = settings.EMAIL_FROM_NAME
        resend.api_key = settings.RESEND_API_KEY
        
        self.jinja_env = Environment(
            loader=FileSystemLoader(settings.EMAIL_TEMPLATE_DIR),
            autoescape=True
        )

    def send_email_via_resend(self, email: str, subject: str, html_body: str) -> bool:
        try:
            """Send email via Resend service"""
            response = resend.Emails.send({
                "from": f"{self.from_name} <{self.from_email}>",
                "to": [email],
                "subject": subject,
                "html": html_body,
            })

            print(f"Resend email sent to {email}, response: {response}")
            return True

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to send email via Resend: {str(e)}"
            )

    async def send_email(self, to_email: str, subject: str, html_body: str) -> bool:
        """Send email via Gmail SMTP"""

        try:
            loop = asyncio.get_event_loop()

            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email

            html_part = MIMEText(html_body, 'html', 'utf-8')
            msg.attach(html_part)

            # Run SMTP logic in executor
            loop.run_in_executor(None, smtplib_logic, self, msg, to_email)

            print(f"Email sent successfully to {to_email} via Gmail SMTP")
            return True

        except smtplib.SMTPAuthenticationError as e:
            raise HTTPException(status_code=500, detail="Email authentication failed. Check Gmail credentials.")

        except smtplib.SMTPException as e:
            raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")
        
    async def send_password_reset_email(self, email: str, verification_code: str, full_name: str = "User") -> bool:
        """Send password reset email"""
        context = {
            "full_name": full_name,
            "verification_code": verification_code,
            "expiry_minutes": settings.VERIFICATION_CODE_EXPIRE_MINUTES,
            "app_name": self.from_name,
        }
        
        rendered = self.render_template("password_reset", context)
        subject = self._get_subject(EmailType.PASSWORD_RESET)

        return await self.send_email_via_resend(email, subject, rendered)
    
    def render_template(self, template_name: str, context: Dict[str, Any]) -> str:
        """Render email template with context"""
        try:
            html_template = self.jinja_env.get_template(f"{template_name}.html")
            html_content = html_template.render(**context)
            return html_content
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to render template: {str(e)}")
        
    def _get_subject(self, template_type: EmailType) -> str:
        """Get email subject based on template type"""

        base_subject = EmailSubjects[template_type.name].value

        return f"{base_subject} - {self.from_name}"