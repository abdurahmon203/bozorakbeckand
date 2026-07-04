from django.contrib import admin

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


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin interface for Category model."""
    list_display = ['name', 'slug', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name']
    ordering = ['name']
    readonly_fields = ['created_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    """Admin interface for SubCategory model."""
    list_display = ['category', 'name', 'slug', 'created_at']
    list_filter = ['category', 'created_at']
    search_fields = ['name', 'category__name']
    ordering = ['category', 'name']
    readonly_fields = ['created_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    """Admin interface for Brand model."""
    list_display = ['name', 'slug', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name']
    ordering = ['name']
    readonly_fields = ['created_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for Product model."""
    list_display = ['name', 'store', 'category', 'brand', 'price', 'stock', 'views', 'is_active', 'created_at']
    list_filter = ['category', 'subcategory', 'brand', 'is_active', 'created_at']
    search_fields = ['name', 'store__name', 'brand__name']
    ordering = ['-created_at']
    readonly_fields = ['views', 'created_at', 'updated_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Admin interface for ProductImage model."""
    list_display = ['product', 'created_at']
    list_filter = ['created_at']
    search_fields = ['product__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(ProductAttribute)
class ProductAttributeAdmin(admin.ModelAdmin):
    """Admin interface for ProductAttribute model."""
    list_display = ['product', 'name', 'value']
    list_filter = ['name']
    search_fields = ['product__name', 'name', 'value']
    ordering = ['product', 'name']


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    """Admin interface for ProductReview model."""
    list_display = ['product', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['product__name', 'user__email', 'comment']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(ProductReviewLike)
class ProductReviewLikeAdmin(admin.ModelAdmin):
    """Admin interface for ProductReviewLike model."""
    list_display = ['review', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['review__product__name', 'user__email']
    ordering = ['-created_at']
    readonly_fields = ['created_at']
