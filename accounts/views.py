from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers as drf_serializers
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import (
    extend_schema,
    OpenApiExample,
    OpenApiResponse,
    inline_serializer,
)

from accounts.models import User
from accounts.serializers import (
    RequestOtpSerializer,
    RegisterVerifySerializer,
    LoginSerializer,
    ForgotPasswordRequestOtpSerializer,
    ForgotPasswordVerifySerializer,
    ChangePasswordSerializer,
    LogoutSerializer,
    UserProfileSerializer,
    DeleteAccountSerializer,
    CreateSuperUserSerializer,
)
from accounts.services.otp import OtpService


# ---------------------------------------------------------------------------
# Reusable inline response schemas for Swagger
# ---------------------------------------------------------------------------
MessageResponseSerializer = inline_serializer(
    name='MessageResponse',
    fields={'message': drf_serializers.CharField()}
)

TokenPairSerializer = inline_serializer(
    name='TokenPair',
    fields={
        'refresh': drf_serializers.CharField(),
        'access': drf_serializers.CharField(),
    }
)

TokensWrapperSerializer = inline_serializer(
    name='TokensWrapper',
    fields={'tokens': TokenPairSerializer}
)


# ---------------------------------------------------------------------------
# Registration Flow  (Step 1: send OTP  ➜  Step 2: verify OTP & create account)
# ---------------------------------------------------------------------------

class RegisterRequestOtpView(APIView):
    """
    Step 1 of Registration: Validate details and email an OTP.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🔐 Registration'],
        summary='Step 1 — Request Registration OTP',
        description=(
            'Collects user details, validates them, and sends a **6-digit OTP** to the email.\n\n'
            '**Validation rules:**\n'
            '- `age` must be **≥ 18** — underage users are blocked.\n'
            '- `password` and `confirm_password` must match.\n'
            '- `email` must not already be registered.\n'
            '- `password` must meet Django\'s strength requirements.\n\n'
            'The OTP is valid for **5 minutes** and can only be used once.\n'
            'All registration data is securely stored in the OTP metadata until verified.'
        ),
        request=RequestOtpSerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='OTP sent to the provided email.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'OTP sent successfully to your email. Please verify to complete registration.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Validation error (underage, passwords mismatch, duplicate email, weak password, etc.)'),
        },
        examples=[
            OpenApiExample(
                'Buyer Registration',
                value={
                    'first_name': 'Ali',
                    'last_name': 'Karimov',
                    'email': 'ali@example.com',
                    'role': 'BUYER',
                    'age': 25,
                    'password': 'SecurePass@123',
                    'confirm_password': 'SecurePass@123',
                },
                request_only=True,
            ),
            OpenApiExample(
                'Underage User (will be rejected)',
                value={
                    'first_name': 'Zara',
                    'last_name': 'Umarova',
                    'email': 'zara@example.com',
                    'role': 'BUYER',
                    'age': 15,
                    'password': 'SecurePass@123',
                    'confirm_password': 'SecurePass@123',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = RequestOtpSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            from django.contrib.auth.hashers import make_password
            metadata = {
                'first_name': data['first_name'],
                'last_name': data['last_name'],
                'role': data['role'],
                'age': data['age'],
                'hashed_password': make_password(data['password']),
            }
            OtpService().generate_otp(data['email'], 'REGISTER', metadata=metadata)
            return Response(
                {'message': 'OTP sent successfully to your email. Please verify to complete registration.'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterVerifyView(APIView):
    """
    Step 2 of Registration: Verify OTP → create account → ask user to login.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🔐 Registration'],
        summary='Step 2 — Verify OTP & Create Account',
        description=(
            'Verifies the registration OTP.\n\n'
            '- If valid, the **User account** is created with `is_email_verified=True`.\n'
            '- The matching **BuyerProfile** or **SellerProfile** is auto-created via Django Signals.\n'
            '- **No tokens are returned** — the user must log in via `/api/auth/login/` '
            'using their email and password to receive JWT tokens.'
        ),
        request=RegisterVerifySerializer,
        responses={
            201: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Account created successfully. Proceed to login.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'Registration complete! Your account has been created. Please login to continue.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Invalid/expired OTP or email already registered.'),
        },
        examples=[
            OpenApiExample(
                'Verify OTP',
                value={'email': 'ali@example.com', 'otp_code': '482910'},
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = RegisterVerifySerializer(data=request.data)
        if serializer.is_valid():
            otp = serializer.validated_data['otp']
            meta = otp.metadata or {}

            # Create the user with all details saved in OTP metadata
            user = User(
                email=otp.email,
                first_name=meta.get('first_name', ''),
                last_name=meta.get('last_name', ''),
                age=meta.get('age'),
                role=meta.get('role', 'BUYER'),
                is_email_verified=True,
            )
            # Restore hashed password directly (already hashed by make_password in Step 1)
            user.password = meta.get('hashed_password', '')
            user.save()

            return Response(
                {'message': 'Registration complete! Your account has been created. Please login to continue.'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Login Flow  (email + password → JWT tokens)
# ---------------------------------------------------------------------------

class LoginView(APIView):
    """
    Login with email and password to receive JWT tokens.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🔑 Login'],
        summary='Login with Email & Password',
        description=(
            'Authenticates using **email** and **password** and returns a JWT token pair.\n\n'
            '- The user must have completed registration and OTP verification first.\n'
            '- `access` token is valid for **60 minutes**.\n'
            '- `refresh` token is valid for **7 days**.\n'
            '- Use `Authorization: Bearer <access_token>` header on protected endpoints.\n'
            '- Rotating refresh tokens: each refresh call returns a new pair and '
            'blacklists the old refresh token.'
        ),
        request=LoginSerializer,
        responses={
            200: OpenApiResponse(
                response=TokensWrapperSerializer,
                description='Login successful. Returns JWT token pair.',
                examples=[OpenApiExample(
                    'Success',
                    value={
                        'tokens': {
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...',
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...',
                        }
                    },
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Invalid credentials, unverified email, or account inactive.'),
        },
        examples=[
            OpenApiExample(
                'Login',
                value={
                    'email': 'ali@example.com',
                    'password': 'SecurePass@123',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Forgot Password Flow  (OTP-based password reset)
# ---------------------------------------------------------------------------

class ForgotPasswordRequestOtpView(APIView):
    """
    Step 1 of Forgot Password: Request a password reset OTP.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🔒 Password Reset'],
        summary='Request Forgot Password OTP',
        description=(
            'Sends a **6-digit OTP** to the registered email for password reset.\n\n'
            '- The account must already exist.\n'
            '- The OTP expires in **5 minutes**.\n'
            '- Use the OTP in `/api/auth/forgot-password/verify/` with the new password.'
        ),
        request=ForgotPasswordRequestOtpSerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='OTP sent to the registered email.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'OTP sent successfully to your email.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Email not found.'),
        },
        examples=[
            OpenApiExample(
                'Forgot Password',
                value={'email': 'ali@example.com'},
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = ForgotPasswordRequestOtpSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            OtpService().generate_otp(email, 'FORGOT_PASSWORD')
            return Response(
                {'message': 'OTP sent successfully to your email.'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ForgotPasswordVerifyView(APIView):
    """
    Step 2 of Forgot Password: Verify OTP and set new password.
    """
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🔒 Password Reset'],
        summary='Verify OTP & Reset Password',
        description=(
            'Verifies the reset OTP and updates the user\'s password.\n\n'
            '- `new_password` must meet Django\'s password validation rules.\n'
            '- After success, login via `/api/auth/login/` with the new password.\n'
            '- The OTP is invalidated after a single use.'
        ),
        request=ForgotPasswordVerifySerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Password reset successfully.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'Password updated successfully. You can now login with your new password.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Invalid/expired OTP or weak password.'),
        },
        examples=[
            OpenApiExample(
                'Reset Password',
                value={
                    'email': 'ali@example.com',
                    'otp_code': '482910',
                    'new_password': 'BrandNew@Pass1',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = ForgotPasswordVerifySerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response(
                {'message': 'Password updated successfully. You can now login with your new password.'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Authenticated Endpoints
# ---------------------------------------------------------------------------

class ChangePasswordView(APIView):
    """Authenticated endpoint to change the user's password."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['👤 Account'],
        summary='Change Password',
        description=(
            'Allows an authenticated user to change their password.\n\n'
            '- Requires the correct current password for security.\n'
            '- `new_password` must meet Django\'s strength requirements.\n'
            '- **Authorization**: `Bearer <access_token>` header required.'
        ),
        request=ChangePasswordSerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Password changed successfully.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'Password updated successfully.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Wrong current password or weak new password.'),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
        },
        examples=[
            OpenApiExample(
                'Change Password',
                value={
                    'current_password': 'OldPass@123',
                    'new_password': 'NewSecure@Pass1',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            return Response(
                {'message': 'Password updated successfully.'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """Blacklist the refresh token to securely logout."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['👤 Account'],
        summary='Logout (Blacklist Refresh Token)',
        description=(
            'Securely logs out the user by blacklisting the given `refresh` token.\n\n'
            '- The refresh token is added to the **SimpleJWT blacklist** and can never be reused.\n'
            '- The client should also discard the stored `access` token.\n'
            '- **Authorization**: `Bearer <access_token>` header required.'
        ),
        request=LogoutSerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Logged out — token blacklisted.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'Logged out successfully (token blacklisted).'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Invalid or already blacklisted refresh token.'),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
        },
        examples=[
            OpenApiExample(
                'Logout',
                value={'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...'},
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'message': 'Logged out successfully (token blacklisted).'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    """Retrieve or partially update the authenticated user's profile."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['👤 Account'],
        summary='Get My Profile',
        description=(
            'Returns the full profile of the currently authenticated user.\n\n'
            '- The `profile` object is role-specific:\n'
            '  - **BUYER**: contains `avatar` and `address`\n'
            '  - **SELLER**: contains `bio`\n'
            '- **Authorization**: `Bearer <access_token>` header required.'
        ),
        responses={
            200: OpenApiResponse(
                response=UserProfileSerializer,
                description='User profile retrieved.',
                examples=[
                    OpenApiExample(
                        'Buyer Profile',
                        value={
                            'id': '550e8400-e29b-41d4-a716-446655440000',
                            'email': 'ali@example.com',
                            'first_name': 'Ali',
                            'last_name': 'Karimov',
                            'age': 25,
                            'role': 'BUYER',
                            'is_email_verified': True,
                            'created_at': '2026-07-03T10:00:00Z',
                            'updated_at': '2026-07-03T10:00:00Z',
                            'profile': {'avatar': None, 'address': '123 Amir Temur St, Tashkent'},
                        },
                        response_only=True,
                    ),
                    OpenApiExample(
                        'Seller Profile',
                        value={
                            'id': '550e8400-e29b-41d4-a716-446655440001',
                            'email': 'dilnoza@example.com',
                            'first_name': 'Dilnoza',
                            'last_name': 'Yusupova',
                            'age': 30,
                            'role': 'SELLER',
                            'is_email_verified': True,
                            'created_at': '2026-07-03T10:00:00Z',
                            'updated_at': '2026-07-03T10:00:00Z',
                            'profile': {'bio': 'Top-rated handmade crafts seller.'},
                        },
                        response_only=True,
                    ),
                ]
            ),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
        }
    )
    def get(self, request):
        serializer = UserProfileSerializer(request.user, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        tags=['👤 Account'],
        summary='Update My Profile',
        description=(
            'Partially update the authenticated user\'s profile.\n\n'
            '- **BUYER**: can update `address` and `avatar`.\n'
            '- **SELLER**: can update `bio`.\n'
            '- Send a `profile` object with the fields to update.\n'
            '- **Authorization**: `Bearer <access_token>` header required.'
        ),
        request=inline_serializer(
            name='ProfileUpdateRequest',
            fields={
                'profile': inline_serializer(
                    name='ProfileUpdateData',
                    fields={
                        'address': drf_serializers.CharField(required=False, help_text='For BUYER only.'),
                        'bio': drf_serializers.CharField(required=False, help_text='For SELLER only.'),
                    }
                )
            }
        ),
        responses={
            200: OpenApiResponse(response=UserProfileSerializer, description='Profile updated.'),
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
        },
        examples=[
            OpenApiExample(
                'Update Buyer Address',
                value={'profile': {'address': '456 Navoiy Ave, Tashkent'}},
                request_only=True,
            ),
            OpenApiExample(
                'Update Seller Bio',
                value={'profile': {'bio': 'Artisan woodcraft from Samarkand.'}},
                request_only=True,
            ),
        ]
    )
    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteAccountView(APIView):
    """
    Delete the authenticated user's account with password confirmation.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['👤 Account'],
        summary='Delete My Account',
        description=(
            'Permanently deletes the authenticated user\'s account.\n\n'
            '- Requires the correct current password for security.\n'
            '- This action is **irreversible** - all data will be lost.\n'
            '- The user will be logged out immediately.\n'
            '- **Authorization**: `Bearer <access_token>` header required.'
        ),
        methods=['POST'],
        request=DeleteAccountSerializer,
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Account deleted successfully.',
                examples=[OpenApiExample(
                    'Success',
                    value={'message': 'Your account has been permanently deleted.'},
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Wrong password.'),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
        },
        examples=[
            OpenApiExample(
                'Delete Account',
                value={'password': 'CurrentPass@123'},
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = DeleteAccountSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            # Blacklist all refresh tokens for this user
            from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
            for token in OutstandingToken.objects.filter(user=user):
                BlacklistedToken.objects.get_or_create(token=token)
            # Delete the user
            user.delete()
            return Response(
                {'message': 'Your account has been permanently deleted.'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CreateSuperUserView(APIView):
    """
    Create a superuser account (admin only).
    """
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['🔐 Admin'],
        summary='Create Superuser',
        description=(
            'Creates a new superuser account with full admin privileges.\n\n'
            '- **Only accessible by existing admins** (is_staff=True, is_superuser=True).\n'
            '- The new superuser will have `is_staff=True` and `is_superuser=True`.\n'
            '- `is_email_verified=True` by default.\n'
            '- **Authorization**: `Bearer <access_token>` header with admin privileges required.'
        ),
        request=CreateSuperUserSerializer,
        responses={
            201: OpenApiResponse(
                response=UserProfileSerializer,
                description='Superuser created successfully.',
                examples=[OpenApiExample(
                    'Success',
                    value={
                        'id': '550e8400-e29b-41d4-a716-446655440000',
                        'email': 'admin@example.com',
                        'first_name': 'Admin',
                        'last_name': 'User',
                        'age': 30,
                        'role': 'ADMIN',
                        'is_email_verified': True,
                        'created_at': '2026-07-03T10:00:00Z',
                        'updated_at': '2026-07-03T10:00:00Z',
                        'profile': None,
                    },
                    response_only=True,
                )]
            ),
            400: OpenApiResponse(description='Validation error (duplicate email, weak password, etc.).'),
            401: OpenApiResponse(description='Authentication credentials missing or invalid.'),
            403: OpenApiResponse(description='User is not an admin.'),
        },
        examples=[
            OpenApiExample(
                'Create Superuser',
                value={
                    'email': 'admin@example.com',
                    'first_name': 'Admin',
                    'last_name': 'User',
                    'age': 30,
                    'password': 'AdminSecure@123',
                    'confirm_password': 'AdminSecure@123',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = CreateSuperUserSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            # Create superuser
            user = User.objects.create_superuser(
                email=data['email'],
                password=data['password'],
                first_name=data.get('first_name', ''),
                last_name=data.get('last_name', ''),
                age=data.get('age'),
            )
            # Return the created user data
            response_serializer = UserProfileSerializer(user, context={'request': request})
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
