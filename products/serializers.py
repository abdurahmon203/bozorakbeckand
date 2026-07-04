from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from django.contrib.auth import get_user_model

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

User = get_user_model()


# Category Serializers
class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model."""
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'image', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']


class CategoryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Category (admin only)."""
    
    class Meta:
        model = Category
        fields = ['name', 'image']


class CategoryUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating Category (admin only)."""
    
    class Meta:
        model = Category
        fields = ['name', 'image']


# SubCategory Serializers
class SubCategorySerializer(serializers.ModelSerializer):
    """Serializer for SubCategory model."""
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = SubCategory
        fields = ['id', 'category', 'category_name', 'name', 'slug', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']


class SubCategoryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating SubCategory (admin only)."""
    
    class Meta:
        model = SubCategory
        fields = ['category', 'name']


class SubCategoryUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating SubCategory (admin only)."""
    
    class Meta:
        model = SubCategory
        fields = ['category', 'name']


# Brand Serializers
class BrandSerializer(serializers.ModelSerializer):
    """Serializer for Brand model."""
    
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'logo', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']


class BrandCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Brand (admin only)."""
    
    class Meta:
        model = Brand
        fields = ['name', 'logo']


class BrandUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating Brand (admin only)."""
    
    class Meta:
        model = Brand
        fields = ['name', 'logo']


# Product Attribute Serializers
class ProductAttributeSerializer(serializers.ModelSerializer):
    """Serializer for ProductAttribute model."""
    
    class Meta:
        model = ProductAttribute
        fields = ['id', 'product', 'name', 'value']
        read_only_fields = ['id']


class ProductAttributeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating ProductAttribute (seller only)."""
    
    class Meta:
        model = ProductAttribute
        fields = ['name', 'value']


class ProductAttributeUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating ProductAttribute (seller only)."""
    
    class Meta:
        model = ProductAttribute
        fields = ['name', 'value']


# Product Image Serializers
class ProductImageSerializer(serializers.ModelSerializer):
    """Serializer for ProductImage model."""
    
    class Meta:
        model = ProductImage
        fields = ['id', 'product', 'image', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductImageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating ProductImage (seller only)."""
    
    class Meta:
        model = ProductImage
        fields = ['image']


# Product Serializers
class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product listings."""
    store_name = serializers.CharField(source='store.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'store_name', 'category_name', 'brand_name', 'name', 'slug',
            'price', 'stock', 'views', 'is_active', 'created_at'
        ]


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product model."""
    store_name = serializers.CharField(source='store.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    subcategory_name = serializers.CharField(source='subcategory.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    attributes = ProductAttributeSerializer(many=True, read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'store', 'store_name', 'category', 'category_name', 'subcategory',
            'subcategory_name', 'brand', 'brand_name', 'name', 'slug', 'description',
            'price', 'stock', 'views', 'is_active', 'created_at', 'updated_at',
            'images', 'attributes'
        ]
        read_only_fields = ['id', 'slug', 'views', 'created_at', 'updated_at']


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Product (seller only)."""
    
    class Meta:
        model = Product
        fields = [
            'store', 'category', 'subcategory', 'brand', 'name', 'description',
            'price', 'stock', 'is_active'
        ]
    
    def validate(self, attrs):
        request = self.context.get('request')
        store = attrs.get('store')
        
        # Check if user is the store owner
        if store.owner != request.user:
            raise serializers.ValidationError(
                {"store": "You can only create products for your own stores."}
            )
        
        return attrs


class ProductUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating Product (seller only)."""
    
    class Meta:
        model = Product
        fields = [
            'category', 'subcategory', 'brand', 'name', 'description',
            'price', 'stock', 'is_active'
        ]
    
    def validate(self, attrs):
        request = self.context.get('request')
        product = self.instance
        
        # Check if user is the store owner
        if product.store.owner != request.user:
            raise serializers.ValidationError(
                {"store": "You can only update your own products."}
            )
        
        return attrs


# Product Review Serializers
class ProductReviewSerializer(serializers.ModelSerializer):
    """Serializer for ProductReview model."""
    product_name = serializers.CharField(source='product.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = ProductReview
        fields = ['id', 'product', 'product_name', 'user', 'user_email', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class ProductReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating ProductReview (buyer only)."""
    
    class Meta:
        model = ProductReview
        fields = ['product', 'rating', 'comment']
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user
        product = attrs['product']
        
        # Check if user already reviewed this product
        if ProductReview.objects.filter(product=product, user=user).exists():
            raise serializers.ValidationError(
                {"product": "You have already reviewed this product."}
            )
        
        return attrs
    
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['user'] = request.user
        return super().create(validated_data)


class ProductReviewUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating ProductReview (buyer only)."""
    
    class Meta:
        model = ProductReview
        fields = ['rating', 'comment']


class ProductReviewLikeSerializer(serializers.ModelSerializer):
    """Serializer for ProductReviewLike model."""
    review_id = serializers.IntegerField(source='review.id', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = ProductReviewLike
        fields = ['id', 'review', 'review_id', 'user', 'user_email', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
