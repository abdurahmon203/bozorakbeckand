from django.contrib import admin

from stores.models import Plan, Store, StoreFollower, StoreReview, StoreReviewLike


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    """Admin interface for Plan model."""
    list_display = ['name', 'store_limit', 'is_featured_allowed', 'created_at']
    list_filter = ['is_featured_allowed', 'created_at']
    search_fields = ['name']
    ordering = ['name']
    readonly_fields = ['created_at']


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    """Admin interface for Store model."""
    list_display = ['name', 'owner', 'followers_count', 'is_featured', 'is_active', 'created_at']
    list_filter = ['is_featured', 'is_active', 'created_at']
    search_fields = ['name', 'owner__email', 'owner__first_name', 'owner__last_name']
    ordering = ['-created_at']
    readonly_fields = ['followers_count', 'is_featured', 'created_at', 'updated_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(StoreFollower)
class StoreFollowerAdmin(admin.ModelAdmin):
    """Admin interface for StoreFollower model."""
    list_display = ['store', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['store__name', 'user__email']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(StoreReview)
class StoreReviewAdmin(admin.ModelAdmin):
    """Admin interface for StoreReview model."""
    list_display = ['store', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['store__name', 'user__email', 'comment']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(StoreReviewLike)
class StoreReviewLikeAdmin(admin.ModelAdmin):
    """Admin interface for StoreReviewLike model."""
    list_display = ['review', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['review__store__name', 'user__email']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
