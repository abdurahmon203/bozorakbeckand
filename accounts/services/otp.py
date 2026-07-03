import random
from datetime import timedelta
from typing import Optional
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password
from accounts.models import OTP
from accounts.services.email import DjangoEmailService

class OtpService:
    """
    Service responsible for OTP lifecycle management: generating, hashing,
    saving, emailing, and verifying OTPs.
    """
    def __init__(self, email_service=None):
        self.email_service = email_service or DjangoEmailService()

    def generate_otp(self, email: str, purpose: str, metadata: dict = None) -> OTP:
        """
        Generate a 6-digit numeric OTP, hash it, save to DB, and send it via email.
        Also invalidates any previous unused OTPs for the same email and purpose.
        """
        # Normalize email
        email = email.strip().lower()

        # Invalidate existing active OTPs for the same email and purpose
        OTP.objects.filter(email=email, purpose=purpose, is_used=False).update(is_used=True)

        # Generate a random 6-digit numeric code
        code = f"{random.randint(100000, 999999)}"

        # Hash code for secure storage in DB
        hashed_code = make_password(code)

        # Set 5 minutes expiry
        expires_at = timezone.now() + timedelta(minutes=5)

        # Create OTP object
        otp_instance = OTP.objects.create(
            email=email,
            code=hashed_code,
            purpose=purpose,
            expires_at=expires_at,
            metadata=metadata
        )

        # Trigger the email dispatch
        self.email_service.send_otp_email(email, code, purpose)

        return otp_instance

    def verify_otp(self, email: str, purpose: str, code: str) -> Optional[OTP]:
        """
        Check if the provided code matches any active, unused OTP for the email and purpose.
        If valid, marks the OTP as used and invalidates other concurrent OTPs of the same context.
        Returns the verified OTP instance, or None if invalid.
        """
        email = email.strip().lower()
        now = timezone.now()

        # Query valid, unused OTPs (not expired)
        active_otps = OTP.objects.filter(
            email=email,
            purpose=purpose,
            is_used=False,
            expires_at__gt=now
        ).order_by('-created_at')

        for otp in active_otps:
            # Verify the hashed code
            if check_password(code, otp.code):
                otp.is_used = True
                otp.save()

                # Invalidate any other active OTPs of the same category
                OTP.objects.filter(email=email, purpose=purpose, is_used=False).update(is_used=True)
                return otp

        return None
