from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User, OTP, BuyerProfile, SellerProfile, UserRole
from accounts.services.otp import OtpService
from accounts.validators import validate_user_email, validate_otp_code


# ---------------------------------------------------------------------------
# Profile serializers
# ---------------------------------------------------------------------------

class BuyerProfileSerializer(serializers.ModelSerializer):
    """Serializer for Buyer profile data."""
    class Meta:
        model = BuyerProfile
        fields = ['avatar', 'address']


class SellerProfileSerializer(serializers.ModelSerializer):
    """Serializer for Seller profile data."""
    class Meta:
        model = SellerProfile
        fields = ['bio']


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Main serializer for combining User and their corresponding role profile.
    """
    profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'age',
            'role', 'is_email_verified', 'created_at', 'updated_at', 'profile'
        ]
        read_only_fields = [
            'id', 'email', 'first_name', 'last_name', 'age',
            'role', 'is_email_verified', 'created_at', 'updated_at'
        ]

    @extend_schema_field(
        serializers.DictField(
            child=serializers.CharField(allow_null=True),
            help_text='Role-specific profile: BuyerProfile (avatar, address) or SellerProfile (bio).'
        )
    )
    def get_profile(self, obj):
        if obj.role == UserRole.BUYER:
            profile, _ = BuyerProfile.objects.get_or_create(user=obj)
            return BuyerProfileSerializer(profile, context=self.context).data
        elif obj.role == UserRole.SELLER:
            profile, _ = SellerProfile.objects.get_or_create(user=obj)
            return SellerProfileSerializer(profile, context=self.context).data
        return None

    def update(self, instance, validated_data):
        profile_data = self.context.get('request').data.get('profile', {})
        if instance.role == UserRole.BUYER:
            profile, _ = BuyerProfile.objects.get_or_create(user=instance)
            if 'address' in profile_data:
                profile.address = profile_data['address']
            if 'avatar' in profile_data:
                profile.avatar = profile_data['avatar']
            profile.save()
        elif instance.role == UserRole.SELLER:
            profile, _ = SellerProfile.objects.get_or_create(user=instance)
            if 'bio' in profile_data:
                profile.bio = profile_data['bio']
            profile.save()
        return super().update(instance, validated_data)


# ---------------------------------------------------------------------------
# Registration Flow
# ---------------------------------------------------------------------------

class RequestOtpSerializer(serializers.Serializer):
    """
    Step 1 of Registration: Collect user details, validate, and send OTP.
    """
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    email = serializers.EmailField(validators=[validate_user_email])
    role = serializers.ChoiceField(choices=[UserRole.BUYER, UserRole.SELLER])
    age = serializers.IntegerField(min_value=1, max_value=120)
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return email

    def validate_age(self, value):
        if value < 18:
            raise serializers.ValidationError(
                "You must be at least 18 years old to register on Bozorak."
            )
        return value

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('confirm_password'):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})

        # Run Django's built-in password validators
        try:
            validate_password(attrs['password'])
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})

        return attrs


class RegisterVerifySerializer(serializers.Serializer):
    """
    Step 2 of Registration: Verify OTP and create the user account.
    After success, the user must log in separately to get tokens.
    """
    email = serializers.EmailField(validators=[validate_user_email])
    otp_code = serializers.CharField(validators=[validate_otp_code])

    def validate(self, attrs):
        email = attrs.get('email').strip().lower()
        otp_code = attrs.get('otp_code')

        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})

        otp_service = OtpService()
        otp = otp_service.verify_otp(email, 'REGISTER', otp_code)
        if not otp:
            raise serializers.ValidationError({"otp_code": "Invalid or expired OTP."})

        attrs['otp'] = otp
        return attrs


# ---------------------------------------------------------------------------
# Login Flow (email + password — no OTP)
# ---------------------------------------------------------------------------

class LoginSerializer(serializers.Serializer):
    """
    Login using email and password. Returns JWT access + refresh tokens.
    """
    email = serializers.EmailField(validators=[validate_user_email])
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email').strip().lower()
        password = attrs.get('password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "No account found with this email."})

        if not user.check_password(password):
            raise serializers.ValidationError({"password": "Incorrect password."})

        if not user.is_email_verified:
            raise serializers.ValidationError({
                "email": "Email is not verified. Please complete the registration OTP verification first."
            })

        if not user.is_active:
            raise serializers.ValidationError({"email": "This account has been deactivated."})

        attrs['user'] = user
        return attrs


# ---------------------------------------------------------------------------
# Forgot Password Flow
# ---------------------------------------------------------------------------

class ForgotPasswordRequestOtpSerializer(serializers.Serializer):
    """Serializer to request a forgot password OTP."""
    email = serializers.EmailField(validators=[validate_user_email])

    def validate_email(self, value):
        email = value.strip().lower()
        if not User.objects.filter(email=email).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return email


class ForgotPasswordVerifySerializer(serializers.Serializer):
    """Serializer to verify OTP and reset password."""
    email = serializers.EmailField(validators=[validate_user_email])
    otp_code = serializers.CharField(validators=[validate_otp_code])
    new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email').strip().lower()
        otp_code = attrs.get('otp_code')
        new_password = attrs.get('new_password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "User with this email does not exist."})

        try:
            validate_password(new_password, user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"new_password": list(e.messages)})

        otp_service = OtpService()
        otp = otp_service.verify_otp(email, 'FORGOT_PASSWORD', otp_code)
        if not otp:
            raise serializers.ValidationError({"otp_code": "Invalid or expired OTP."})

        attrs['user'] = user
        return attrs


# ---------------------------------------------------------------------------
# Authenticated endpoints
# ---------------------------------------------------------------------------

class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for updating an authenticated user's password."""
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context['request'].user
        current_password = attrs.get('current_password')
        new_password = attrs.get('new_password')

        if not user.check_password(current_password):
            raise serializers.ValidationError({"current_password": "Current password is incorrect."})

        try:
            validate_password(new_password, user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"new_password": list(e.messages)})

        return attrs


class LogoutSerializer(serializers.Serializer):
    """Serializer to blacklist simplejwt refresh tokens on logout."""
    refresh = serializers.CharField()

    def validate(self, attrs):
        self.refresh_token = attrs.get('refresh')
        return attrs

    def save(self, **kwargs):
        try:
            token = RefreshToken(self.refresh_token)
            token.blacklist()
        except Exception:
            raise serializers.ValidationError({"refresh": "Token is invalid or expired."})


class DeleteAccountSerializer(serializers.Serializer):
    """Serializer for deleting user account with password confirmation."""
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = self.context['request'].user
        password = attrs.get('password')

        if not user.check_password(password):
            raise serializers.ValidationError({"password": "Current password is incorrect."})

        return attrs


class CreateSuperUserSerializer(serializers.ModelSerializer):
    """Serializer for creating superuser accounts (admin only)."""
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'age', 'password', 'confirm_password']

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return email

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('confirm_password'):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})

        try:
            validate_password(attrs['password'])
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})

        return attrs
