from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import User, BuyerProfile, SellerProfile, UserRole

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create the corresponding BuyerProfile or SellerProfile
    whenever a User object is created.
    """
    if created:
        if instance.role == UserRole.BUYER:
            BuyerProfile.objects.get_or_create(user=instance)
        elif instance.role == UserRole.SELLER:
            from stores.models import Plan
            # Get or create the Free Trial plan
            free_trial_plan, _ = Plan.objects.get_or_create(
                name='Free Trial',
                defaults={
                    'store_limit': 1,
                    'is_featured_allowed': False
                }
            )
            # Create seller profile with Free Trial plan
            SellerProfile.objects.get_or_create(
                user=instance,
                defaults={'plan': free_trial_plan}
            )
        
        # Create cart and wishlist for all users
        from cart.models import Cart, Wishlist
        Cart.objects.get_or_create(user=instance)
        Wishlist.objects.get_or_create(user=instance)
