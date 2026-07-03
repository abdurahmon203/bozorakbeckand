from django.core.exceptions import ValidationError
from django.core.validators import validate_email

def validate_user_email(value):
    """
    Validate that the input is a valid email format.
    """
    try:
        validate_email(value)
    except ValidationError:
        raise ValidationError("Enter a valid email address.")
    return value

def validate_otp_code(value):
    """
    Validate that the OTP code is exactly 6 numeric digits.
    """
    if not value.isdigit() or len(value) != 6:
        raise ValidationError("OTP code must be a 6-digit number.")
    return value
