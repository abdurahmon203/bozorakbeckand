import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone

class UserRole(models.TextChoices):
    BUYER = 'BUYER', 'Buyer'
    SELLER = 'SELLER', 'Seller'
    ADMIN = 'ADMIN', 'Admin'

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', UserRole.ADMIN)
        extra_fields.setdefault('is_email_verified', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None  # Remove username field
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(unique=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.BUYER)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return f"{self.first_name} {self.last_name} <{self.email}> ({self.role})"

class OtpPurpose(models.TextChoices):
    REGISTER = 'REGISTER', 'Register'
    LOGIN = 'LOGIN', 'Login'
    FORGOT_PASSWORD = 'FORGOT_PASSWORD', 'Forgot Password'

class OTP(models.Model):
    email = models.EmailField()
    code = models.CharField(max_length=255)  # Stored as hashed representation (Django PBKDF2/Argon2)
    purpose = models.CharField(max_length=20, choices=OtpPurpose.choices)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    metadata = models.JSONField(null=True, blank=True)  # Context variables (e.g. role from register request-otp)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'OTP'
        verbose_name_plural = 'OTPs'
        ordering = ['-created_at']

    def __str__(self):
        return f"OTP for {self.email} ({self.purpose})"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

class BuyerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='buyer_profile')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Buyer Profile for {self.user.email}"

class SellerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='seller_profile')
    plan = models.ForeignKey('stores.Plan', on_delete=models.PROTECT, null=True, blank=True, related_name='sellers')
    bio = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Seller Profile for {self.user.email}"
