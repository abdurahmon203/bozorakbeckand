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
            SellerProfile.objects.get_or_create(user=instance)
