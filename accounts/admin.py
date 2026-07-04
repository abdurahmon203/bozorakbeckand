from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User as DefaultUser
from django.utils.translation import gettext_lazy as _

from accounts.models import User, OTP, BuyerProfile, SellerProfile, UserRole

# Unregister the default User model if it's registered
try:
    admin.site.unregister(DefaultUser)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin interface for the custom User model."""
    list_display = ['email', 'first_name', 'last_name', 'role', 'age', 'is_email_verified', 'is_staff', 'is_active', 'created_at']
    list_filter = ['role', 'is_email_verified', 'is_staff', 'is_superuser', 'is_active', 'created_at']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-created_at']
    filter_horizontal = []
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal Info'), {'fields': ('first_name', 'last_name', 'age')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',),
        }),
        (_('Important Dates'), {'fields': ('last_login', 'date_joined')}),
        (_('Custom Fields'), {'fields': ('role', 'is_email_verified')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'age', 'role'),
        }),
    )
    readonly_fields = ['created_at', 'updated_at', 'last_login', 'date_joined']


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    """Admin interface for OTP model."""
    list_display = ['email', 'purpose', 'is_used', 'is_expired', 'expires_at', 'created_at']
    list_filter = ['purpose', 'is_used', 'created_at', 'expires_at']
    search_fields = ['email']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'expires_at']
    
    def is_expired(self, obj):
        return obj.is_expired
    is_expired.boolean = True
    is_expired.short_description = 'Expired'


@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    """Admin interface for BuyerProfile model."""
    list_display = ['user', 'address', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'address']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    """Admin interface for SellerProfile model."""
    list_display = ['user', 'plan', 'bio', 'created_at', 'updated_at']
    list_filter = ['plan', 'created_at', 'updated_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'bio']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
