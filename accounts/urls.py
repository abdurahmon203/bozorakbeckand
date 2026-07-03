from django.urls import path
from accounts.views import (
    RegisterRequestOtpView,
    RegisterVerifyView,
    LoginView,
    ForgotPasswordRequestOtpView,
    ForgotPasswordVerifyView,
    ChangePasswordView,
    LogoutView,
    ProfileView,
    DeleteAccountView,
    CreateSuperUserView,
)

urlpatterns = [
    # Registration Flow (Step 1: request OTP  →  Step 2: verify & create account)
    path('auth/register/request-otp/', RegisterRequestOtpView.as_view(), name='register_request_otp'),
    path('auth/register/verify/', RegisterVerifyView.as_view(), name='register_verify'),

    # Login (email + password → JWT tokens)
    path('auth/login/', LoginView.as_view(), name='login'),

    # Forgot Password Flow
    path('auth/forgot-password/request-otp/', ForgotPasswordRequestOtpView.as_view(), name='forgot_password_request_otp'),
    path('auth/forgot-password/verify/', ForgotPasswordVerifyView.as_view(), name='forgot_password_verify'),

    # Authenticated Actions
    path('auth/change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/delete-account/', DeleteAccountView.as_view(), name='delete_account'),

    # Admin Actions
    path('auth/admin/create-superuser/', CreateSuperUserView.as_view(), name='create_superuser'),

    # Profile
    path('profile/', ProfileView.as_view(), name='profile'),
]
