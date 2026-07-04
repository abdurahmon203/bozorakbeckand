from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from cart.models import Cart, Wishlist

User = get_user_model()


class Command(BaseCommand):
    help = 'Create carts and wishlists for existing users who don\'t have them'

    def handle(self, *args, **options):
        users_without_cart = User.objects.filter(cart__isnull=True)
        users_without_wishlist = User.objects.filter(wishlist__isnull=True)
        
        cart_count = 0
        wishlist_count = 0
        
        for user in users_without_cart:
            Cart.objects.get_or_create(user=user)
            cart_count += 1
            self.stdout.write(f'Created cart for user: {user.email}')
        
        for user in users_without_wishlist:
            Wishlist.objects.get_or_create(user=user)
            wishlist_count += 1
            self.stdout.write(f'Created wishlist for user: {user.email}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {cart_count} carts and {wishlist_count} wishlists'
            )
        )
