import re
from django.core import mail
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import User, OTP, BuyerProfile, SellerProfile, UserRole
from accounts.services.otp import OtpService


class OtpServiceTests(APITestCase):
    """Unit tests for OTP generation and expiry logic."""

    def setUp(self):
        mail.outbox.clear()
        self.otp_service = OtpService()

    def test_otp_generation_sends_email_and_stores_hashed_code(self):
        """OTP should be hashed in DB and the plaintext code is emailed."""
        email = "otp_test@example.com"
        otp = self.otp_service.generate_otp(email, "REGISTER", {"role": "BUYER"})

        # Stored in DB
        self.assertEqual(OTP.objects.filter(email=email, purpose="REGISTER", is_used=False).count(), 1)

        # Email triggered
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Bozorak", mail.outbox[0].subject)

        # Code in email is 6 digits
        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)
        self.assertEqual(len(code), 6)

        # Verify against DB
        verified = self.otp_service.verify_otp(email, "REGISTER", code)
        self.assertIsNotNone(verified)

    def test_expired_otp_is_rejected(self):
        """An OTP that has passed its expiry time must not verify."""
        email = "expired@example.com"
        self.otp_service.generate_otp(email, "LOGIN")
        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)

        # Force expiry
        otp = OTP.objects.filter(email=email, is_used=False).latest('created_at')
        otp.expires_at = timezone.now() - timedelta(seconds=1)
        otp.save()

        result = self.otp_service.verify_otp(email, "LOGIN", code)
        self.assertIsNone(result)

    def test_used_otp_cannot_be_verified_again(self):
        """A used OTP must not pass a second verification attempt."""
        email = "reuse@example.com"
        self.otp_service.generate_otp(email, "FORGOT_PASSWORD")
        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)

        # First verify succeeds
        self.assertIsNotNone(self.otp_service.verify_otp(email, "FORGOT_PASSWORD", code))
        # Second verify fails
        self.assertIsNone(self.otp_service.verify_otp(email, "FORGOT_PASSWORD", code))


class RegistrationFlowTests(APITestCase):
    """Integration tests for the two-step registration flow."""

    def setUp(self):
        mail.outbox.clear()

    def _request_otp(self, email="new@example.com", role="BUYER", age=25):
        return self.client.post(reverse('register_request_otp'), {
            'first_name': 'Test',
            'last_name': 'User',
            'email': email,
            'role': role,
            'age': age,
            'password': 'SecurePass@123',
            'confirm_password': 'SecurePass@123',
        })

    def test_full_registration_flow_buyer(self):
        """Request OTP → Verify OTP → account created with correct fields, NO tokens."""
        # Step 1
        res = self._request_otp(email="buyer@example.com", role="BUYER")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)

        # Step 2
        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)
        res2 = self.client.post(reverse('register_verify'), {
            'email': 'buyer@example.com',
            'otp_code': code,
        })
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)

        # No tokens in response
        self.assertNotIn('tokens', res2.data)
        self.assertIn('message', res2.data)

        # User created in DB with all fields
        user = User.objects.get(email='buyer@example.com')
        self.assertEqual(user.first_name, 'Test')
        self.assertEqual(user.last_name, 'User')
        self.assertEqual(user.age, 25)
        self.assertEqual(user.role, UserRole.BUYER)
        self.assertTrue(user.is_email_verified)

        # BuyerProfile auto-created
        self.assertTrue(BuyerProfile.objects.filter(user=user).exists())
        self.assertFalse(SellerProfile.objects.filter(user=user).exists())

    def test_full_registration_flow_seller(self):
        """Seller registration creates SellerProfile, not BuyerProfile."""
        res = self._request_otp(email="seller@example.com", role="SELLER")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)
        res2 = self.client.post(reverse('register_verify'), {
            'email': 'seller@example.com',
            'otp_code': code,
        })
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(email='seller@example.com')
        self.assertEqual(user.role, UserRole.SELLER)
        self.assertTrue(SellerProfile.objects.filter(user=user).exists())

    def test_underage_registration_blocked(self):
        """Users under 18 must be rejected at Step 1."""
        res = self._request_otp(age=16)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('age', res.data)
        self.assertEqual(len(mail.outbox), 0)

    def test_password_mismatch_blocked(self):
        """Mismatching passwords must fail validation."""
        res = self.client.post(reverse('register_request_otp'), {
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'mismatch@example.com',
            'role': 'BUYER',
            'age': 22,
            'password': 'SecurePass@123',
            'confirm_password': 'WrongPass@456',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('confirm_password', res.data)

    def test_duplicate_email_blocked(self):
        """Re-registering an existing email must fail."""
        User.objects.create_user(email='taken@example.com', role='BUYER', is_email_verified=True)
        res = self._request_otp(email='taken@example.com')
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', res.data)

    def test_invalid_otp_rejected(self):
        """Using a wrong OTP code at Step 2 must fail."""
        self._request_otp(email='badotp@example.com')
        res = self.client.post(reverse('register_verify'), {
            'email': 'badotp@example.com',
            'otp_code': '000000',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('otp_code', res.data)


class LoginFlowTests(APITestCase):
    """Integration tests for email + password login."""

    def setUp(self):
        mail.outbox.clear()
        self.password = 'SecurePass@123'
        self.user = User.objects.create_user(
            email='login@example.com',
            role=UserRole.BUYER,
            is_email_verified=True,
        )
        self.user.set_password(self.password)
        self.user.save()

    def test_login_success_returns_tokens(self):
        """Correct email + password returns JWT token pair."""
        res = self.client.post(reverse('login'), {
            'email': 'login@example.com',
            'password': self.password,
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('tokens', res.data)
        self.assertIn('access', res.data['tokens'])
        self.assertIn('refresh', res.data['tokens'])

    def test_wrong_password_rejected(self):
        """Incorrect password must return 400."""
        res = self.client.post(reverse('login'), {
            'email': 'login@example.com',
            'password': 'WrongPassword!',
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', res.data)

    def test_nonexistent_email_rejected(self):
        """Email not in DB must return 400."""
        res = self.client.post(reverse('login'), {
            'email': 'ghost@example.com',
            'password': self.password,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', res.data)

    def test_unverified_email_rejected(self):
        """Unverified users must not be able to login."""
        unverified = User.objects.create_user(
            email='unverified@example.com',
            role=UserRole.BUYER,
            is_email_verified=False,
        )
        unverified.set_password(self.password)
        unverified.save()
        res = self.client.post(reverse('login'), {
            'email': 'unverified@example.com',
            'password': self.password,
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)


class ForgotPasswordFlowTests(APITestCase):
    """Integration tests for the OTP-based forgot password flow."""

    def setUp(self):
        mail.outbox.clear()
        self.user = User.objects.create_user(
            email='forgot@example.com',
            role=UserRole.BUYER,
            is_email_verified=True,
        )
        self.user.set_password('OldSecretPass123!')
        self.user.save()

    def test_forgot_password_full_flow(self):
        """Request OTP → Verify OTP + new_password → password updated."""
        # Request OTP
        res1 = self.client.post(reverse('forgot_password_request_otp'), {'email': 'forgot@example.com'})
        self.assertEqual(res1.status_code, status.HTTP_200_OK)

        code = re.search(r"\b\d{6}\b", mail.outbox[0].body).group(0)
        new_pass = 'BrandNew@Secure1'

        res2 = self.client.post(reverse('forgot_password_verify'), {
            'email': 'forgot@example.com',
            'otp_code': code,
            'new_password': new_pass,
        })
        self.assertEqual(res2.status_code, status.HTTP_200_OK)

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_pass))


class AuthenticatedEndpointTests(APITestCase):
    """Integration tests for change password, logout, and profile endpoints."""

    def setUp(self):
        mail.outbox.clear()
        self.password = 'OldSecretPass123!'
        self.user = User.objects.create_user(
            email='auth@example.com',
            first_name='Test',
            last_name='User',
            age=28,
            role=UserRole.BUYER,
            is_email_verified=True,
        )
        self.user.set_password(self.password)
        self.user.save()

    def test_change_password(self):
        """Authenticated user can change password correctly."""
        self.client.force_authenticate(user=self.user)
        new_pass = 'UpdatedSecure@Pass1'
        res = self.client.post(reverse('change_password'), {
            'current_password': self.password,
            'new_password': new_pass,
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_pass))

    def test_profile_get(self):
        """Authenticated user retrieves profile with role-specific sub-profile."""
        self.client.force_authenticate(user=self.user)
        res = self.client.get(reverse('profile'))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['email'], 'auth@example.com')
        self.assertEqual(res.data['first_name'], 'Test')
        self.assertEqual(res.data['age'], 28)
        self.assertIn('profile', res.data)

    def test_profile_patch(self):
        """PATCH /profile/ updates role-specific profile data."""
        self.client.force_authenticate(user=self.user)
        res = self.client.patch(reverse('profile'), {
            'profile': {'address': '123 Navoi St, Tashkent'}
        }, format='json')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['profile']['address'], '123 Navoi St, Tashkent')
        self.assertEqual(BuyerProfile.objects.get(user=self.user).address, '123 Navoi St, Tashkent')

    def test_logout_blacklists_token(self):
        """Logout blacklists the refresh token so it cannot be reused."""
        refresh = RefreshToken.for_user(self.user)
        refresh_str = str(refresh)
        self.client.force_authenticate(user=self.user)

        res = self.client.post(reverse('logout'), {'refresh': refresh_str})
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        # Token is now blacklisted — reusing it raises TokenError
        from rest_framework_simplejwt.exceptions import TokenError
        with self.assertRaises(TokenError):
            RefreshToken(refresh_str)

        # Confirm DB blacklist entry
        from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
        out_token = OutstandingToken.objects.get(token=refresh_str)
        self.assertTrue(BlacklistedToken.objects.filter(token=out_token).exists())
