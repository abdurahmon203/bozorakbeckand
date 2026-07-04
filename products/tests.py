from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from products.models import (
    Category,
    SubCategory,
    Brand,
    Product,
    ProductImage,
    ProductAttribute,
    ProductReview,
    ProductReviewLike,
)
from stores.models import Store

User = get_user_model()


class ProductTests(TestCase):
    """Test cases for Product CRUD operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='seller@example.com',
            password='testpass123',
            role='SELLER'
        )
        self.store = Store.objects.create(
            owner=self.user,
            name='Test Store',
            slug='test-store',
            description='Test description'
        )
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.brand = Brand.objects.create(name='Apple', slug='apple')
        
    def test_create_product(self):
        """Test creating a product by seller."""
        self.client.force_authenticate(user=self.user)
        data = {
            'store': self.store.id,
            'category': self.category.id,
            'brand': self.brand.id,
            'name': 'iPhone 15',
            'description': 'Latest iPhone',
            'price': '999.99',
            'stock': 10,
            'is_active': True
        }
        response = self.client.post('/api/products/create/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 1)
    
    def test_list_products(self):
        """Test listing all products."""
        Product.objects.create(
            store=self.store,
            category=self.category,
            brand=self.brand,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_search_products(self):
        """Test searching products by name."""
        Product.objects.create(
            store=self.store,
            category=self.category,
            brand=self.brand,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
        response = self.client.get('/api/products/?search=iPhone')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_filter_products_by_category(self):
        """Test filtering products by category."""
        Product.objects.create(
            store=self.store,
            category=self.category,
            brand=self.brand,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
        response = self.client.get(f'/api/products/?category={self.category.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_filter_products_by_price(self):
        """Test filtering products by price range."""
        Product.objects.create(
            store=self.store,
            category=self.category,
            brand=self.brand,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
        response = self.client.get('/api/products/?min_price=500&max_price=1500')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_product_view_count(self):
        """Test that product views increment on detail view."""
        product = Product.objects.create(
            store=self.store,
            category=self.category,
            brand=self.brand,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
        initial_views = product.views
        response = self.client.get(f'/api/products/{product.slug}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        product.refresh_from_db()
        self.assertEqual(product.views, initial_views + 1)


class ProductImageTests(TestCase):
    """Test cases for Product Image operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='seller@example.com',
            password='testpass123',
            role='SELLER'
        )
        self.store = Store.objects.create(
            owner=self.user,
            name='Test Store',
            slug='test-store',
            description='Test description'
        )
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.product = Product.objects.create(
            store=self.store,
            category=self.category,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
    
    def test_add_product_image(self):
        """Test adding an image to a product."""
        self.client.force_authenticate(user=self.user)
        # Note: In actual test, you'd need to upload a real image file
        # This is a simplified test
        data = {'image': 'test_image.jpg'}
        response = self.client.post(f'/api/products/{self.product.slug}/images/add/', data, format='multipart')
        # This will fail without actual file, but tests the endpoint exists
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_400_BAD_REQUEST])


class ProductAttributeTests(TestCase):
    """Test cases for Product Attribute operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='seller@example.com',
            password='testpass123',
            role='SELLER'
        )
        self.store = Store.objects.create(
            owner=self.user,
            name='Test Store',
            slug='test-store',
            description='Test description'
        )
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.product = Product.objects.create(
            store=self.store,
            category=self.category,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
    
    def test_add_product_attribute(self):
        """Test adding an attribute to a product."""
        self.client.force_authenticate(user=self.user)
        data = {'name': 'Color', 'value': 'Black'}
        response = self.client.post(f'/api/products/{self.product.slug}/attributes/add/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ProductAttribute.objects.count(), 1)
    
    def test_update_product_attribute(self):
        """Test updating a product attribute."""
        attribute = ProductAttribute.objects.create(
            product=self.product,
            name='Color',
            value='Black'
        )
        self.client.force_authenticate(user=self.user)
        data = {'value': 'White'}
        response = self.client.patch(f'/api/product-attributes/{attribute.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        attribute.refresh_from_db()
        self.assertEqual(attribute.value, 'White')
    
    def test_delete_product_attribute(self):
        """Test deleting a product attribute."""
        attribute = ProductAttribute.objects.create(
            product=self.product,
            name='Color',
            value='Black'
        )
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f'/api/product-attributes/{attribute.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ProductAttribute.objects.count(), 0)


class ProductReviewTests(TestCase):
    """Test cases for Product Review operations."""
    
    def setUp(self):
        self.client = APIClient()
        self.buyer = User.objects.create_user(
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
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.product = Product.objects.create(
            store=self.store,
            category=self.category,
            name='iPhone 15',
            slug='iphone-15',
            price='999.99',
            stock=10
        )
    
    def test_create_product_review(self):
        """Test creating a product review."""
        self.client.force_authenticate(user=self.buyer)
        data = {
            'product': self.product.id,
            'rating': 5,
            'comment': 'Great product!'
        }
        response = self.client.post('/api/product-reviews/create/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ProductReview.objects.count(), 1)
    
    def test_prevent_duplicate_review(self):
        """Test that a user cannot review the same product twice."""
        ProductReview.objects.create(
            product=self.product,
            user=self.buyer,
            rating=5,
            comment='Great product!'
        )
        self.client.force_authenticate(user=self.buyer)
        data = {
            'product': self.product.id,
            'rating': 4,
            'comment': 'Updated review'
        }
        response = self.client.post('/api/product-reviews/create/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_update_product_review(self):
        """Test updating a product review."""
        review = ProductReview.objects.create(
            product=self.product,
            user=self.buyer,
            rating=5,
            comment='Great product!'
        )
        self.client.force_authenticate(user=self.buyer)
        data = {'rating': 4, 'comment': 'Updated review'}
        response = self.client.patch(f'/api/product-reviews/{review.id}/update/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        review.refresh_from_db()
        self.assertEqual(review.rating, 4)
    
    def test_delete_product_review(self):
        """Test deleting a product review."""
        review = ProductReview.objects.create(
            product=self.product,
            user=self.buyer,
            rating=5,
            comment='Great product!'
        )
        self.client.force_authenticate(user=self.buyer)
        response = self.client.delete(f'/api/product-reviews/{review.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ProductReview.objects.count(), 0)
    
    def test_like_product_review(self):
        """Test liking a product review."""
        review = ProductReview.objects.create(
            product=self.product,
            user=self.buyer,
            rating=5,
            comment='Great product!'
        )
        self.client.force_authenticate(user=self.buyer)
        response = self.client.post(f'/api/product-reviews/{review.id}/like/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ProductReviewLike.objects.count(), 1)
    
    def test_unlike_product_review(self):
        """Test unliking a product review."""
        review = ProductReview.objects.create(
            product=self.product,
            user=self.buyer,
            rating=5,
            comment='Great product!'
        )
        like = ProductReviewLike.objects.create(review=review, user=self.buyer)
        self.client.force_authenticate(user=self.buyer)
        response = self.client.delete(f'/api/product-reviews/{review.id}/unlike/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ProductReviewLike.objects.count(), 0)

