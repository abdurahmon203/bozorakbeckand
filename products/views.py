from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers as drf_serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.generics import ListAPIView, RetrieveAPIView
from drf_spectacular.utils import (
    extend_schema,
    OpenApiExample,
    OpenApiResponse,
    inline_serializer,
)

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
from products.serializers import (
    CategorySerializer,
    CategoryCreateSerializer,
    CategoryUpdateSerializer,
    SubCategorySerializer,
    SubCategoryCreateSerializer,
    SubCategoryUpdateSerializer,
    BrandSerializer,
    BrandCreateSerializer,
    BrandUpdateSerializer,
    ProductListSerializer,
    ProductSerializer,
    ProductCreateSerializer,
    ProductUpdateSerializer,
    ProductImageSerializer,
    ProductImageCreateSerializer,
    ProductAttributeSerializer,
    ProductAttributeCreateSerializer,
    ProductAttributeUpdateSerializer,
    ProductReviewSerializer,
    ProductReviewCreateSerializer,
    ProductReviewUpdateSerializer,
    ProductReviewLikeSerializer,
)
from products.permissions import IsAdminOrReadOnly, IsSellerOrReadOnly, IsOwnerOrReadOnly, IsBuyerOrReadOnly


# Reusable inline response schemas for Swagger
MessageResponseSerializer = inline_serializer(
    name='MessageResponse',
    fields={'message': drf_serializers.CharField()}
)


# ---------------------------------------------------------------------------
# Category Views
# ---------------------------------------------------------------------------

class CategoryListView(ListAPIView):
    """List all categories."""
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()


class CategoryDetailView(RetrieveAPIView):
    """Retrieve details of a specific category."""
    permission_classes = [AllowAny]
    serializer_class = CategorySerializer
    queryset = Category.objects.all()
    lookup_field = 'id'


class CreateCategoryView(APIView):
    """Create a new category (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Categories'],
        summary='Create Category',
        description='Creates a new product category. Only admins can create categories.',
        request=CategoryCreateSerializer,
        responses={
            201: CategorySerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
        },
    )
    def post(self, request):
        serializer = CategoryCreateSerializer(data=request.data)
        if serializer.is_valid():
            category = serializer.save()
            response_serializer = CategorySerializer(category)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCategoryView(APIView):
    """Update an existing category (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Categories'],
        summary='Update Category',
        description='Updates an existing category. Only admins can update categories.',
        request=CategoryUpdateSerializer,
        responses={
            200: CategorySerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Category not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response(
                {'error': 'Category not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = CategoryUpdateSerializer(category, data=request.data, partial=True)
        if serializer.is_valid():
            category = serializer.save()
            response_serializer = CategorySerializer(category)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCategoryView(APIView):
    """Delete a category (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Categories'],
        summary='Delete Category',
        description='Deletes a category. Only admins can delete categories.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Category deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Category not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            category = Category.objects.get(pk=pk)
        except Category.DoesNotExist:
            return Response(
                {'error': 'Category not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        category.delete()
        return Response(
            {'message': 'Category deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# SubCategory Views
# ---------------------------------------------------------------------------

class SubCategoryListView(ListAPIView):
    """List all subcategories."""
    permission_classes = [AllowAny]
    serializer_class = SubCategorySerializer
    queryset = SubCategory.objects.select_related('category').all()


class SubCategoryDetailView(RetrieveAPIView):
    """Retrieve details of a specific subcategory."""
    permission_classes = [AllowAny]
    serializer_class = SubCategorySerializer
    queryset = SubCategory.objects.select_related('category').all()
    lookup_field = 'id'


class CreateSubCategoryView(APIView):
    """Create a new subcategory (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 SubCategories'],
        summary='Create SubCategory',
        description='Creates a new product subcategory. Only admins can create subcategories.',
        request=SubCategoryCreateSerializer,
        responses={
            201: SubCategorySerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
        },
    )
    def post(self, request):
        serializer = SubCategoryCreateSerializer(data=request.data)
        if serializer.is_valid():
            subcategory = serializer.save()
            response_serializer = SubCategorySerializer(subcategory)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateSubCategoryView(APIView):
    """Update an existing subcategory (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 SubCategories'],
        summary='Update SubCategory',
        description='Updates an existing subcategory. Only admins can update subcategories.',
        request=SubCategoryUpdateSerializer,
        responses={
            200: SubCategorySerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='SubCategory not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            subcategory = SubCategory.objects.get(pk=pk)
        except SubCategory.DoesNotExist:
            return Response(
                {'error': 'SubCategory not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = SubCategoryUpdateSerializer(subcategory, data=request.data, partial=True)
        if serializer.is_valid():
            subcategory = serializer.save()
            response_serializer = SubCategorySerializer(subcategory)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteSubCategoryView(APIView):
    """Delete a subcategory (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 SubCategories'],
        summary='Delete SubCategory',
        description='Deletes a subcategory. Only admins can delete subcategories.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='SubCategory deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='SubCategory not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            subcategory = SubCategory.objects.get(pk=pk)
        except SubCategory.DoesNotExist:
            return Response(
                {'error': 'SubCategory not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        subcategory.delete()
        return Response(
            {'message': 'SubCategory deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Brand Views
# ---------------------------------------------------------------------------

class BrandListView(ListAPIView):
    """List all brands."""
    permission_classes = [AllowAny]
    serializer_class = BrandSerializer
    queryset = Brand.objects.all()


class BrandDetailView(RetrieveAPIView):
    """Retrieve details of a specific brand."""
    permission_classes = [AllowAny]
    serializer_class = BrandSerializer
    queryset = Brand.objects.all()
    lookup_field = 'id'


class CreateBrandView(APIView):
    """Create a new brand (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Brands'],
        summary='Create Brand',
        description='Creates a new product brand. Only admins can create brands.',
        request=BrandCreateSerializer,
        responses={
            201: BrandSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
        },
    )
    def post(self, request):
        serializer = BrandCreateSerializer(data=request.data)
        if serializer.is_valid():
            brand = serializer.save()
            response_serializer = BrandSerializer(brand)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateBrandView(APIView):
    """Update an existing brand (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Brands'],
        summary='Update Brand',
        description='Updates an existing brand. Only admins can update brands.',
        request=BrandUpdateSerializer,
        responses={
            200: BrandSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Brand not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            brand = Brand.objects.get(pk=pk)
        except Brand.DoesNotExist:
            return Response(
                {'error': 'Brand not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = BrandUpdateSerializer(brand, data=request.data, partial=True)
        if serializer.is_valid():
            brand = serializer.save()
            response_serializer = BrandSerializer(brand)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteBrandView(APIView):
    """Delete a brand (admin only)."""
    permission_classes = [IsAdminOrReadOnly]

    @extend_schema(
        tags=['📦 Brands'],
        summary='Delete Brand',
        description='Deletes a brand. Only admins can delete brands.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Brand deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Brand not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            brand = Brand.objects.get(pk=pk)
        except Brand.DoesNotExist:
            return Response(
                {'error': 'Brand not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        brand.delete()
        return Response(
            {'message': 'Brand deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Product Views
# ---------------------------------------------------------------------------

class ProductListView(ListAPIView):
    """List all products with search, filter, and ordering."""
    permission_classes = [AllowAny]
    serializer_class = ProductListSerializer
    queryset = Product.objects.select_related('store', 'category', 'brand').filter(is_active=True)

    @extend_schema(
        tags=['📦 Products'],
        summary='List All Products',
        description='Returns all active products. Supports search, filtering, and ordering.',
        parameters=[
            {
                'name': 'search',
                'type': str,
                'required': False,
                'description': 'Search by product name or brand name',
            },
            {
                'name': 'category',
                'type': int,
                'required': False,
                'description': 'Filter by category ID',
            },
            {
                'name': 'subcategory',
                'type': int,
                'required': False,
                'description': 'Filter by subcategory ID',
            },
            {
                'name': 'brand',
                'type': int,
                'required': False,
                'description': 'Filter by brand ID',
            },
            {
                'name': 'min_price',
                'type': float,
                'required': False,
                'description': 'Filter by minimum price',
            },
            {
                'name': 'max_price',
                'type': float,
                'required': False,
                'description': 'Filter by maximum price',
            },
            {
                'name': 'ordering',
                'type': str,
                'required': False,
                'description': 'Order by: newest, oldest, price, views',
            },
        ],
        responses={
            200: ProductListSerializer(many=True),
        },
    )
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Search
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search) | queryset.filter(brand__name__icontains=search)
        
        # Filters
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        subcategory = self.request.query_params.get('subcategory')
        if subcategory:
            queryset = queryset.filter(subcategory_id=subcategory)
        
        brand = self.request.query_params.get('brand')
        if brand:
            queryset = queryset.filter(brand_id=brand)
        
        min_price = self.request.query_params.get('min_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        
        max_price = self.request.query_params.get('max_price')
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Ordering
        ordering = self.request.query_params.get('ordering', 'newest')
        if ordering == 'newest':
            queryset = queryset.order_by('-created_at')
        elif ordering == 'oldest':
            queryset = queryset.order_by('created_at')
        elif ordering == 'price':
            queryset = queryset.order_by('price')
        elif ordering == 'views':
            queryset = queryset.order_by('-views')
        
        return queryset


class ProductDetailView(RetrieveAPIView):
    """Retrieve details of a specific product."""
    permission_classes = [AllowAny]
    serializer_class = ProductSerializer
    queryset = Product.objects.select_related('store', 'category', 'subcategory', 'brand').prefetch_related('images', 'attributes').all()
    lookup_field = 'slug'

    @extend_schema(
        tags=['📦 Products'],
        summary='Get Product Details',
        description='Returns detailed information about a specific product. Increments view count.',
        responses={
            200: ProductSerializer,
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views += 1
        instance.save(update_fields=['views'])
        return super().retrieve(request, *args, **kwargs)


class CreateProductView(APIView):
    """Create a new product (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Products'],
        summary='Create Product',
        description='Creates a new product. Only sellers can create products for their own stores.',
        request=ProductCreateSerializer,
        responses={
            201: ProductSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def post(self, request):
        serializer = ProductCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            product = serializer.save()
            response_serializer = ProductSerializer(product)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateProductView(APIView):
    """Update an existing product (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Products'],
        summary='Update Product',
        description='Updates an existing product. Only the store owner can update their products.',
        request=ProductUpdateSerializer,
        responses={
            200: ProductSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def patch(self, request, slug):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = ProductUpdateSerializer(
            product,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            product = serializer.save()
            response_serializer = ProductSerializer(product)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteProductView(APIView):
    """Delete a product (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Products'],
        summary='Delete Product',
        description='Deletes a product. Only the store owner can delete their products.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Product deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def delete(self, request, slug):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if product.store.owner != request.user:
            return Response(
                {'error': 'You can only delete your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        product.delete()
        return Response(
            {'message': 'Product deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Product Image Views
# ---------------------------------------------------------------------------

class AddProductImageView(APIView):
    """Add an image to a product (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Images'],
        summary='Add Product Image',
        description='Adds an image to a product. Only the store owner can add images.',
        request=ProductImageCreateSerializer,
        responses={
            201: ProductImageSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def post(self, request, slug):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if product.store.owner != request.user:
            return Response(
                {'error': 'You can only add images to your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductImageCreateSerializer(data=request.data)
        if serializer.is_valid():
            image = serializer.save(product=product)
            response_serializer = ProductImageSerializer(image)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteProductImageView(APIView):
    """Delete a product image (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Images'],
        summary='Delete Product Image',
        description='Deletes a product image. Only the store owner can delete images.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Image deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Image not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            image = ProductImage.objects.get(pk=pk)
        except ProductImage.DoesNotExist:
            return Response(
                {'error': 'Image not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if image.product.store.owner != request.user:
            return Response(
                {'error': 'You can only delete images from your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        image.delete()
        return Response(
            {'message': 'Image deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Product Attribute Views
# ---------------------------------------------------------------------------

class AddProductAttributeView(APIView):
    """Add an attribute to a product (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Attributes'],
        summary='Add Product Attribute',
        description='Adds an attribute to a product. Only the store owner can add attributes.',
        request=ProductAttributeCreateSerializer,
        responses={
            201: ProductAttributeSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def post(self, request, slug):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if product.store.owner != request.user:
            return Response(
                {'error': 'You can only add attributes to your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductAttributeCreateSerializer(data=request.data)
        if serializer.is_valid():
            attribute = serializer.save(product=product)
            response_serializer = ProductAttributeSerializer(attribute)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateProductAttributeView(APIView):
    """Update a product attribute (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Attributes'],
        summary='Update Product Attribute',
        description='Updates a product attribute. Only the store owner can update attributes.',
        request=ProductAttributeUpdateSerializer,
        responses={
            200: ProductAttributeSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Attribute not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            attribute = ProductAttribute.objects.get(pk=pk)
        except ProductAttribute.DoesNotExist:
            return Response(
                {'error': 'Attribute not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if attribute.product.store.owner != request.user:
            return Response(
                {'error': 'You can only update attributes of your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductAttributeUpdateSerializer(attribute, data=request.data, partial=True)
        if serializer.is_valid():
            attribute = serializer.save()
            response_serializer = ProductAttributeSerializer(attribute)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteProductAttributeView(APIView):
    """Delete a product attribute (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Attributes'],
        summary='Delete Product Attribute',
        description='Deletes a product attribute. Only the store owner can delete attributes.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Attribute deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the product owner.'),
            404: OpenApiResponse(description='Attribute not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            attribute = ProductAttribute.objects.get(pk=pk)
        except ProductAttribute.DoesNotExist:
            return Response(
                {'error': 'Attribute not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if attribute.product.store.owner != request.user:
            return Response(
                {'error': 'You can only delete attributes from your own products.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        attribute.delete()
        return Response(
            {'message': 'Attribute deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Product Review Views
# ---------------------------------------------------------------------------

class ProductReviewsListView(APIView):
    """List all reviews for a product."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='List Product Reviews',
        description='Returns all reviews for a specific product.',
        responses={
            200: ProductReviewSerializer(many=True),
            404: OpenApiResponse(description='Product not found.'),
        },
    )
    def get(self, request, slug):
        try:
            product = Product.objects.get(slug=slug)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        reviews = ProductReview.objects.filter(product=product).select_related('user')
        serializer = ProductReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CreateProductReviewView(APIView):
    """Create a review for a product (buyer only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='Create Product Review',
        description='Creates a review for a product. Buyers can only review a product once.',
        request=ProductReviewCreateSerializer,
        responses={
            201: ProductReviewSerializer,
            400: OpenApiResponse(description='Validation error or already reviewed.'),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def post(self, request):
        serializer = ProductReviewCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            review = serializer.save()
            response_serializer = ProductReviewSerializer(review)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateProductReviewView(APIView):
    """Update a product review (review owner only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='Update Product Review',
        description='Updates a product review. Only the review owner can update their review.',
        request=ProductReviewUpdateSerializer,
        responses={
            200: ProductReviewSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the review owner.'),
            404: OpenApiResponse(description='Review not found.'),
        },
    )
    def patch(self, request, pk):
        try:
            review = ProductReview.objects.get(pk=pk)
        except ProductReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if review.user != request.user:
            return Response(
                {'error': 'You can only update your own reviews.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = ProductReviewUpdateSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            review = serializer.save()
            response_serializer = ProductReviewSerializer(review)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteProductReviewView(APIView):
    """Delete a product review (review owner only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='Delete Product Review',
        description='Deletes a product review. Only the review owner can delete their review.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Review deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the review owner.'),
            404: OpenApiResponse(description='Review not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            review = ProductReview.objects.get(pk=pk)
        except ProductReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if review.user != request.user:
            return Response(
                {'error': 'You can only delete your own reviews.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        review.delete()
        return Response(
            {'message': 'Review deleted successfully.'},
            status=status.HTTP_200_OK
        )


class LikeProductReviewView(APIView):
    """Like a product review (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='Like Product Review',
        description='Likes a product review. Users can like reviews to show appreciation.',
        responses={
            201: OpenApiResponse(
                response=ProductReviewLikeSerializer,
                description='Review liked successfully.',
            ),
            400: OpenApiResponse(description='Already liked this review.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Review not found.'),
        },
    )
    def post(self, request, pk):
        try:
            review = ProductReview.objects.get(pk=pk)
        except ProductReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if ProductReviewLike.objects.filter(review=review, user=request.user).exists():
            return Response(
                {'error': 'You have already liked this review.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        like = ProductReviewLike.objects.create(review=review, user=request.user)
        serializer = ProductReviewLikeSerializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UnlikeProductReviewView(APIView):
    """Unlike a product review (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['📦 Product Reviews'],
        summary='Unlike Product Review',
        description='Unlikes a product review.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Review unliked successfully.',
            ),
            400: OpenApiResponse(description='Not liked this review.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Review not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            review = ProductReview.objects.get(pk=pk)
        except ProductReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            like = ProductReviewLike.objects.get(review=review, user=request.user)
            like.delete()
            return Response(
                {'message': 'Review unliked successfully.'},
                status=status.HTTP_200_OK
            )
        except ProductReviewLike.DoesNotExist:
            return Response(
                {'error': 'You have not liked this review.'},
                status=status.HTTP_400_BAD_REQUEST
            )

