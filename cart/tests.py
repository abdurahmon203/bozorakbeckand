from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from cart.models import Cart, CartItem, Wishlist, WishlistItem
from products.models import Product
from stores.models import Store

User = get_user_model()


class CartTests(TestCase):
    """Test cases for Cart operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='buyer@example.com',
            password='testpass123',
            role='BUYER'
        )
        self.seller = User.objects.create_user(
            email='seller@example.com',
            password='testpass123',
            role='SELLER'
        )
        self.store = Store.objects.create(
            owner=self.seller,
            name='Test Store',
            slug='test-store',
            description='Test description'
        )
        from products.models import Category
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.product = Product.objects.create(
            store=self.store,
            category=self.category,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10,
            is_active=True
        )
    
    def test_get_cart(self):
        """Test getting user's cart."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/cart/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Cart.objects.count(), 1)
    
    def test_add_to_cart(self):
        """Test adding a product to cart."""
        self.client.force_authenticate(user=self.user)
        data = {
            'product': self.product.id,
            'quantity': 2
        }
        response = self.client.post('/api/cart/add/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CartItem.objects.count(), 1)
    
    def test_prevent_duplicate_cart_item(self):
        """Test that duplicate cart items are prevented (quantity increments)."""
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        
        self.client.force_authenticate(user=self.user)
        data = {
            'product': self.product.id,
            'quantity': 2
        }
        response = self.client.post('/api/cart/add/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CartItem.objects.count(), 1)
        cart_item = CartItem.objects.first()
        self.assertEqual(cart_item.quantity, 3)
    
    def test_add_to_cart_inactive_product(self):
        """Test that inactive products cannot be added to cart."""
        self.product.is_active = False
        self.product.save()
        
        self.client.force_authenticate(user=self.user)
        data = {
            'product': self.product.id,
            'quantity': 1
        }
        response = self.client.post('/api/cart/add/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_update_cart_item(self):
        """Test updating cart item quantity."""
        cart = Cart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        
        self.client.force_authenticate(user=self.user)
        data = {'quantity': 5}
        response = self.client.patch(f'/api/cart/items/{cart_item.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 5)
    
    def test_remove_from_cart(self):
        """Test removing an item from cart."""
        cart = Cart.objects.create(user=self.user)
        cart_item = CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/cart/items/{cart_item.id}/remove/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CartItem.objects.count(), 0)
    
    def test_clear_cart(self):
        """Test clearing all items from cart."""
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)
        
        self.client.force_authenticate(user=self.user)
        response = self.client.delete('/api/cart/clear/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CartItem.objects.count(), 0)
    
    def test_cart_total_price(self):
        """Test cart total price calculation."""
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/cart/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        expected_total = float(self.product.price) * 2
        self.assertEqual(float(response.data['total_price']), expected_total)
    
    def test_cart_total_items(self):
        """Test cart total items calculation."""
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=3)
        
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/cart/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_items'], 3)


class WishlistTests(TestCase):
    """Test cases for Wishlist operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='buyer@example.com',
            password='testpass123',
            role='BUYER'
        )
        self.seller = User.objects.create_user(
            email='seller@example.com',
            password='testpass123',
            role='SELLER'
        )
        self.store = Store.objects.create(
            owner=self.seller,
            name='Test Store',
            slug='test-store',
            description='Test description'
        )
        from products.models import Category
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.product = Product.objects.create(
            store=self.store,
            category=self.category,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10,
            is_active=True
        )
    
    def test_get_wishlist(self):
        """Test getting user's wishlist."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/wishlist/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Wishlist.objects.count(), 1)
    
    def test_add_to_wishlist(self):
        """Test adding a product to wishlist."""
        self.client.force_authenticate(user=self.user)
        data = {'product': self.product.id}
        response = self.client.post('/api/wishlist/add/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(WishlistItem.objects.count(), 1)
    
    def test_prevent_duplicate_wishlist_item(self):
        """Test that duplicate wishlist items are prevented."""
        wishlist = Wishlist.objects.create(user=self.user)
        WishlistItem.objects.create(wishlist=wishlist, product=self.product)
        
        self.client.force_authenticate(user=self.user)
        data = {'product': self.product.id}
        response = self.client.post('/api/wishlist/add/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_add_to_wishlist_inactive_product(self):
        """Test that inactive products cannot be added to wishlist."""
        self.product.is_active = False
        self.product.save()
        
        self.client.force_authenticate(user=self.user)
        data = {'product': self.product.id}
        response = self.client.post('/api/wishlist/add/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_remove_from_wishlist(self):
        """Test removing an item from wishlist."""
        wishlist = Wishlist.objects.create(user=self.user)
        wishlist_item = WishlistItem.objects.create(wishlist=wishlist, product=self.product)
        
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/wishlist/items/{wishlist_item.id}/remove/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(WishlistItem.objects.count(), 0)

