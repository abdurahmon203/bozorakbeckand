from django.urls import path
from cart.views import (
    CartView,
    AddToCartView,
    UpdateCartItemView,
    RemoveFromCartView,
    ClearCartView,
    WishlistView,
    AddToWishlistView,
    RemoveFromWishlistView,
)

urlpatterns = [
    # Cart
    path('cart/', CartView.as_view(), name='cart'),
    path('cart/add/', AddToCartView.as_view(), name='add_to_cart'),
    path('cart/items/<int:pk>/update/', UpdateCartItemView.as_view(), name='update_cart_item'),
    path('cart/items/<int:pk>/remove/', RemoveFromCartView.as_view(), name='remove_from_cart'),
    path('cart/clear/', ClearCartView.as_view(), name='clear_cart'),
    
    # Wishlist
    path('wishlist/', WishlistView.as_view(), name='wishlist'),
    path('wishlist/add/', AddToWishlistView.as_view(), name='add_to_wishlist'),
    path('wishlist/items/<int:pk>/remove/', RemoveFromWishlistView.as_view(), name='remove_from_wishlist'),
]
