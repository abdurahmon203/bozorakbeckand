from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers as drf_serializers
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import (
    extend_schema,
    OpenApiResponse,
    inline_serializer,
)

from cart.models import Cart, CartItem, Wishlist, WishlistItem
from cart.serializers import (
    CartSerializer,
    CartItemSerializer,
    CartItemCreateSerializer,
    WishlistSerializer,
    WishlistItemSerializer,
    WishlistItemCreateSerializer,
)
from products.models import Product


# Reusable inline response schemas for Swagger
MessageResponseSerializer = inline_serializer(
    name='MessageResponse',
    fields={'message': drf_serializers.CharField()}
)


# ---------------------------------------------------------------------------
# Cart Views
# ---------------------------------------------------------------------------

class CartView(APIView):
    """Get or create user's cart."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🛒 Cart'],
        summary='Get Cart',
        description='Returns the authenticated user\'s shopping cart with all items.',
        responses={
            200: CartSerializer,
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def get(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AddToCartView(APIView):
    """Add product to cart."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🛒 Cart'],
        summary='Add to Cart',
        description='Adds a product to the authenticated user\'s cart. Prevents duplicate items.',
        request=CartItemCreateSerializer,
        responses={
            201: CartItemSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def post(self, request):
        try:
            product = Product.objects.get(id=request.data.get('product'))
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not product.is_active:
            return Response(
                {'error': 'Product is not available.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': int(request.data.get('quantity', 1))}
        )
        
        if not created:
            cart_item.quantity += int(request.data.get('quantity', 1))
            cart_item.save()
        
        serializer = CartItemSerializer(cart_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UpdateCartItemView(APIView):
    """Update cart item quantity."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🛒 Cart'],
        summary='Update Cart Item',
        description='Updates the quantity of a cart item.',
        request=CartItemCreateSerializer,
        responses={
            200: CartItemSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the cart owner.'),
            404: OpenApiResponse(description='Cart item not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            cart_item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Cart item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if cart_item.cart.user != request.user:
            return Response(
                {'error': 'You can only update your own cart items.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = CartItemCreateSerializer(cart_item, data=request.data, partial=True)
        if serializer.is_valid():
            cart_item = serializer.save()
            response_serializer = CartItemSerializer(cart_item)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RemoveFromCartView(APIView):
    """Remove item from cart."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🛒 Cart'],
        summary='Remove from Cart',
        description='Removes an item from the authenticated user\'s cart.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Item removed from cart successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the cart owner.'),
            404: OpenApiResponse(description='Cart item not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            cart_item = CartItem.objects.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Cart item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if cart_item.cart.user != request.user:
            return Response(
                {'error': 'You can only remove items from your own cart.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        cart_item.delete()
        return Response(
            {'message': 'Item removed from cart successfully.'},
            status=status.HTTP_200_OK
        )


class ClearCartView(APIView):
    """Clear all items from cart."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🛒 Cart'],
        summary='Clear Cart',
        description='Removes all items from the authenticated user\'s cart.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Cart cleared successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def delete(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart.items.all().delete()
        return Response(
            {'message': 'Cart cleared successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Wishlist Views
# ---------------------------------------------------------------------------

class WishlistView(APIView):
    """Get or create user's wishlist."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['❤️ Wishlist'],
        summary='Get Wishlist',
        description='Returns the authenticated user\'s wishlist with all items.',
        responses={
            200: WishlistSerializer,
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def get(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AddToWishlistView(APIView):
    """Add product to wishlist."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['❤️ Wishlist'],
        summary='Add to Wishlist',
        description='Adds a product to the authenticated user\'s wishlist. Prevents duplicate items.',
        request=WishlistItemCreateSerializer,
        responses={
            201: WishlistItemSerializer,
            400: OpenApiResponse(description='Validation error or already in wishlist.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def post(self, request):
        try:
            product = Product.objects.get(id=request.data.get('product'))
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not product.is_active:
            return Response(
                {'error': 'Product is not available.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        
        if WishlistItem.objects.filter(wishlist=wishlist, product=product).exists():
            return Response(
                {'error': 'Product is already in your wishlist.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        wishlist_item = WishlistItem.objects.create(wishlist=wishlist, product=product)
        serializer = WishlistItemSerializer(wishlist_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RemoveFromWishlistView(APIView):
    """Remove item from wishlist."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['❤️ Wishlist'],
        summary='Remove from Wishlist',
        description='Removes an item from the authenticated user\'s wishlist.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Item removed from wishlist successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the wishlist owner.'),
            404: OpenApiResponse(description='Wishlist item not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            wishlist_item = WishlistItem.objects.get(pk=pk)
        except WishlistItem.DoesNotExist:
            return Response(
                {'error': 'Wishlist item not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if wishlist_item.wishlist.user != request.user:
            return Response(
                {'error': 'You can only remove items from your own wishlist.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        wishlist_item.delete()
        return Response(
            {'message': 'Item removed from wishlist successfully.'},
            status=status.HTTP_200_OK
        )

