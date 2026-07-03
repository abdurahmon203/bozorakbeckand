from abc import ABC, abstractmethod
from django.core.mail import send_mail
from django.conf import settings

class BaseEmailService(ABC):
    """
    Interface for sending email. Enables easy substitution of mail backends.
    """
    @abstractmethod
    def send_otp_email(self, email: str, code: str, purpose: str) -> None:
        pass

class DjangoEmailService(BaseEmailService):
    """
    Standard Django-based SMTP email service.
    """
    def send_otp_email(self, email: str, code: str, purpose: str) -> None:
        subject = f"Bozorak - OTP for {purpose.replace('_', ' ').title()}"
        message = (
            f"Hello,\n\n"
            f"Your OTP verification code is: {code}\n\n"
            f"This code was generated for: {purpose.replace('_', ' ').lower()}.\n"
            f"It is valid for 5 minutes and can only be used once.\n\n"
            f"If you did not request this code, please ignore this email.\n\n"
            f"Best regards,\n"
            f"Bozorak Support Team"
        )
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
