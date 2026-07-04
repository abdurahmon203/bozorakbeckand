from django.urls import path
from products.views import (
    # Category Views
    CategoryListView,
    CategoryDetailView,
    CreateCategoryView,
    UpdateCategoryView,
    DeleteCategoryView,
    # SubCategory Views
    SubCategoryListView,
    SubCategoryDetailView,
    CreateSubCategoryView,
    UpdateSubCategoryView,
    DeleteSubCategoryView,
    # Brand Views
    BrandListView,
    BrandDetailView,
    CreateBrandView,
    UpdateBrandView,
    DeleteBrandView,
    # Product Views
    ProductListView,
    ProductDetailView,
    CreateProductView,
    UpdateProductView,
    DeleteProductView,
    # Product Image Views
    AddProductImageView,
    DeleteProductImageView,
    # Product Attribute Views
    AddProductAttributeView,
    UpdateProductAttributeView,
    DeleteProductAttributeView,
    # Product Review Views
    ProductReviewsListView,
    CreateProductReviewView,
    UpdateProductReviewView,
    DeleteProductReviewView,
    LikeProductReviewView,
    UnlikeProductReviewView,
)

urlpatterns = [
    # Categories
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('categories/<int:pk>/', CategoryDetailView.as_view(), name='category_detail'),
    path('categories/create/', CreateCategoryView.as_view(), name='create_category'),
    path('categories/<int:pk>/update/', UpdateCategoryView.as_view(), name='update_category'),
    path('categories/<int:pk>/delete/', DeleteCategoryView.as_view(), name='delete_category'),
    
    # SubCategories
    path('subcategories/', SubCategoryListView.as_view(), name='subcategory_list'),
    path('subcategories/<int:pk>/', SubCategoryDetailView.as_view(), name='subcategory_detail'),
    path('subcategories/create/', CreateSubCategoryView.as_view(), name='create_subcategory'),
    path('subcategories/<int:pk>/update/', UpdateSubCategoryView.as_view(), name='update_subcategory'),
    path('subcategories/<int:pk>/delete/', DeleteSubCategoryView.as_view(), name='delete_subcategory'),
    
    # Brands
    path('brands/', BrandListView.as_view(), name='brand_list'),
    path('brands/<int:pk>/', BrandDetailView.as_view(), name='brand_detail'),
    path('brands/create/', CreateBrandView.as_view(), name='create_brand'),
    path('brands/<int:pk>/update/', UpdateBrandView.as_view(), name='update_brand'),
    path('brands/<int:pk>/delete/', DeleteBrandView.as_view(), name='delete_brand'),
    
    # Products
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/create/', CreateProductView.as_view(), name='create_product'),
    path('products/<slug:slug>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/<slug:slug>/update/', UpdateProductView.as_view(), name='update_product'),
    path('products/<slug:slug>/delete/', DeleteProductView.as_view(), name='delete_product'),
    
    # Product Images
    path('products/<slug:slug>/images/add/', AddProductImageView.as_view(), name='add_product_image'),
    path('product-images/<int:pk>/delete/', DeleteProductImageView.as_view(), name='delete_product_image'),
    
    # Product Attributes
    path('products/<slug:slug>/attributes/add/', AddProductAttributeView.as_view(), name='add_product_attribute'),
    path('product-attributes/<int:pk>/update/', UpdateProductAttributeView.as_view(), name='update_product_attribute'),
    path('product-attributes/<int:pk>/delete/', DeleteProductAttributeView.as_view(), name='delete_product_attribute'),
    
    # Product Reviews
    path('products/<slug:slug>/reviews/', ProductReviewsListView.as_view(), name='product_reviews'),
    path('product-reviews/create/', CreateProductReviewView.as_view(), name='create_product_review'),
    path('product-reviews/<int:pk>/update/', UpdateProductReviewView.as_view(), name='update_product_review'),
    path('product-reviews/<int:pk>/delete/', DeleteProductReviewView.as_view(), name='delete_product_review'),
    path('product-reviews/<int:pk>/like/', LikeProductReviewView.as_view(), name='like_product_review'),
    path('product-reviews/<int:pk>/unlike/', UnlikeProductReviewView.as_view(), name='unlike_product_review'),
]
