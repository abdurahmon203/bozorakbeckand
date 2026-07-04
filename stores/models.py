from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.core.exceptions import ValidationError

User = get_user_model()


class Plan(models.Model):
    """Subscription plans for store owners."""
    
    name = models.CharField(max_length=50, unique=True, help_text='Plan name (e.g., Basic, Premium, Ultra)')
    store_limit = models.PositiveIntegerField(help_text='Number of stores allowed (0 for unlimited)')
    is_featured_allowed = models.BooleanField(default=False, help_text='Whether featured stores are allowed')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Plan'
        verbose_name_plural = 'Plans'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Store(models.Model):
    """Store model for sellers."""
    
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stores')
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='store_logos/', null=True, blank=True)
    banner = models.ImageField(upload_to='store_banners/', null=True, blank=True)
    followers_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Store'
        verbose_name_plural = 'Stores'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['owner']),
            models.Index(fields=['is_featured']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
            # Ensure unique slug
            counter = 1
            original_slug = self.slug
            while Store.objects.filter(slug=self.slug).exists():
                self.slug = f"{original_slug}-{counter}"
                counter += 1
        
        # Auto-set is_featured based on owner's plan (for both API and admin)
        if self.pk is None:  # Only on creation
            try:
                seller_profile = self.owner.seller_profile
                plan = seller_profile.plan
                if plan:
                    self.is_featured = plan.is_featured_allowed
            except AttributeError:
                self.is_featured = False
        
        super().save(*args, **kwargs)
    
    def clean(self):
        # Validate store limit based on seller's plan
        if self.pk is None:  # Only check on creation
            try:
                seller_profile = self.owner.seller_profile
                plan = seller_profile.plan
                
                if not plan:
                    raise ValidationError(
                        {"owner": "You must have a plan assigned to create stores."}
                    )
                
                existing_stores = Store.objects.filter(owner=self.owner).count()
                if plan.store_limit > 0 and existing_stores >= plan.store_limit:
                    raise ValidationError(
                        f'You have reached your store limit of {plan.store_limit} for the {plan.name} plan.'
                    )
            except AttributeError:
                raise ValidationError(
                    {"owner": "Seller profile not found. Please contact support."}
                )
        
        # Validate featured store permission based on seller's plan
        if self.is_featured:
            try:
                seller_profile = self.owner.seller_profile
                plan = seller_profile.plan
                
                if not plan or not plan.is_featured_allowed:
                    raise ValidationError(
                        {"is_featured": f"Featured stores are not allowed with your current plan."}
                    )
            except AttributeError:
                raise ValidationError(
                    {"is_featured": "Seller profile not found. Please contact support."}
                )


class StoreFollower(models.Model):
    """Model for users following stores."""
    
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='followers')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followed_stores')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Store Follower'
        verbose_name_plural = 'Store Followers'
        unique_together = ['store', 'user']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['store', 'user']),
        ]
    
    def __str__(self):
        return f"{self.user.email} follows {self.store.name}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update followers count
        self.store.followers_count = self.store.followers.count()
        self.store.save(update_fields=['followers_count'])
    
    def delete(self, *args, **kwargs):
        store = self.store
        super().delete(*args, **kwargs)
        # Update followers count
        store.followers_count = store.followers.count()
        store.save(update_fields=['followers_count'])


class StoreReview(models.Model):
    """Reviews for stores."""
    
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='store_reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Store Review'
        verbose_name_plural = 'Store Reviews'
        unique_together = ['store', 'user']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['store', 'user']),
            models.Index(fields=['rating']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.store.name} ({self.rating}★)"


class StoreReviewLike(models.Model):
    """Likes for store reviews."""
    
    review = models.ForeignKey(StoreReview, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='review_likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Store Review Like'
        verbose_name_plural = 'Store Review Likes'
        unique_together = ['review', 'user']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['review', 'user']),
        ]
    
    def __str__(self):
        return f"{self.user.email} likes review {self.review.id}"
