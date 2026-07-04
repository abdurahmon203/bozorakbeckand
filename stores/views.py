from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers as drf_serializers
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.generics import ListAPIView, RetrieveAPIView
from drf_spectacular.utils import (
    extend_schema,
    OpenApiExample,
    OpenApiResponse,
    inline_serializer,
)

from stores.models import Plan, Store, StoreFollower, StoreReview, StoreReviewLike
from accounts.models import SellerProfile
from stores.serializers import (
    PlanSerializer,
    PlanCreateSerializer,
    PlanUpdateSerializer,
    SellerProfileSerializer,
    StoreSerializer,
    StoreCreateSerializer,
    StoreUpdateSerializer,
    StoreListSerializer,
    StoreFollowerSerializer,
    StoreReviewSerializer,
    StoreReviewCreateSerializer,
    StoreReviewLikeSerializer,
)


# ---------------------------------------------------------------------------
# Reusable inline response schemas for Swagger
# ---------------------------------------------------------------------------
MessageResponseSerializer = inline_serializer(
    name='MessageResponse',
    fields={'message': drf_serializers.CharField()}
)


# ---------------------------------------------------------------------------
# Plan Views
# ---------------------------------------------------------------------------

class PlanListView(APIView):
    """List all available subscription plans."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🏪 Plans'],
        summary='List All Plans',
        description='Returns all available subscription plans for store owners.',
        responses={
            200: PlanSerializer(many=True),
        },
    )
    def get(self, request):
        plans = Plan.objects.all()
        serializer = PlanSerializer(plans, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class PlanDetailView(APIView):
    """Retrieve details of a specific plan."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🏪 Plans'],
        summary='Get Plan Details',
        description='Returns details of a specific subscription plan.',
        responses={
            200: PlanSerializer,
            404: OpenApiResponse(description='Plan not found.'),
        },
    )
    def get(self, request, pk):
        try:
            plan = Plan.objects.get(pk=pk)
        except Plan.DoesNotExist:
            return Response(
                {'error': 'Plan not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = PlanSerializer(plan)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CreatePlanView(APIView):
    """Create a new plan (admin only)."""
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['🏪 Plans'],
        summary='Create Plan',
        description='Creates a new subscription plan. Only admins can create plans.',
        request=PlanCreateSerializer,
        responses={
            201: PlanSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
        },
        examples=[
            OpenApiExample(
                'Create Plan',
                value={
                    'name': 'TRIAL',
                    'store_limit': 1,
                    'is_featured_allowed': False,
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = PlanCreateSerializer(data=request.data)
        if serializer.is_valid():
            plan = serializer.save()
            response_serializer = PlanSerializer(plan)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdatePlanView(APIView):
    """Update an existing plan (admin only)."""
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['🏪 Plans'],
        summary='Update Plan',
        description='Updates an existing subscription plan. Only admins can update plans.',
        request=PlanUpdateSerializer,
        responses={
            200: PlanSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Plan not found.'),
        },
        examples=[
            OpenApiExample(
                'Update Plan',
                value={
                    'name': 'BASIC',
                    'store_limit': 10,
                    'is_featured_allowed': True,
                },
                request_only=True,
            ),
        ]
    )
    def patch(self, request, pk):
        try:
            plan = Plan.objects.get(pk=pk)
        except Plan.DoesNotExist:
            return Response(
                {'error': 'Plan not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = PlanUpdateSerializer(plan, data=request.data, partial=True)
        if serializer.is_valid():
            plan = serializer.save()
            response_serializer = PlanSerializer(plan)
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeletePlanView(APIView):
    """Delete a plan (admin only)."""
    permission_classes = [IsAdminUser]

    @extend_schema(
        tags=['🏪 Plans'],
        summary='Delete Plan',
        description='Deletes a subscription plan. Only admins can delete plans.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Plan deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Admin access required.'),
            404: OpenApiResponse(description='Plan not found.'),
        },
    )
    def delete(self, request, pk):
        try:
            plan = Plan.objects.get(pk=pk)
        except Plan.DoesNotExist:
            return Response(
                {'error': 'Plan not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        plan.delete()
        return Response(
            {'message': 'Plan deleted successfully.'},
            status=status.HTTP_200_OK
        )


class GetMyPlanView(APIView):
    """Get the authenticated seller's plan."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 My Plan'],
        summary='Get My Plan',
        description='Returns the authenticated seller\'s profile with their current plan information.',
        responses={
            200: SellerProfileSerializer,
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Seller profile not found.'),
        },
    )
    def get(self, request):
        if request.user.role != 'SELLER':
            return Response(
                {'error': 'Only sellers can view their plan.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            seller_profile = request.user.seller_profile
        except SellerProfile.DoesNotExist:
            return Response(
                {'error': 'Seller profile not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = SellerProfileSerializer(seller_profile)
        return Response(serializer.data, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Store Views
# ---------------------------------------------------------------------------

class StoreListView(ListAPIView):
    """List all stores with optional filtering."""
    permission_classes = [AllowAny]
    serializer_class = StoreListSerializer
    queryset = Store.objects.select_related('owner').filter(is_active=True)

    @extend_schema(
        tags=['🏪 Stores'],
        summary='List All Stores',
        description='Returns all active stores. Supports filtering by featured status and search by name.',
        parameters=[
            {
                'name': 'featured',
                'type': bool,
                'required': False,
                'description': 'Filter by featured status',
            },
            {
                'name': 'search',
                'type': str,
                'required': False,
                'description': 'Search by store name',
            },
        ],
        responses={
            200: StoreListSerializer(many=True),
        },
    )
    def get_queryset(self):
        queryset = super().get_queryset()
        featured = self.request.query_params.get('featured')
        search = self.request.query_params.get('search')

        if featured:
            queryset = queryset.filter(is_featured=True)
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset


class StoreDetailView(RetrieveAPIView):
    """Retrieve details of a specific store."""
    permission_classes = [AllowAny]
    serializer_class = StoreSerializer
    lookup_field = 'slug'
    queryset = Store.objects.select_related('owner').all()


class MyStoresView(APIView):
    """List stores owned by the authenticated user."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 My Stores'],
        summary='List My Stores',
        description='Returns all stores owned by the authenticated user.',
        responses={
            200: StoreSerializer(many=True),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def get(self, request):
        stores = Store.objects.filter(owner=request.user).select_related('owner')
        serializer = StoreSerializer(stores, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class CreateStoreView(APIView):
    """Create a new store (seller only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 My Stores'],
        summary='Create Store',
        description='Creates a new store. Only sellers can create stores. Validates plan limits and featured permissions.',
        request=StoreCreateSerializer,
        responses={
            201: StoreSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
        },
        examples=[
            OpenApiExample(
                'Create Store',
                value={
                    'plan': 1,
                    'name': 'My Awesome Store',
                    'description': 'A great store selling amazing products',
                    'is_featured': False,
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = StoreCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            store = serializer.save()
            response_serializer = StoreSerializer(store, context={'request': request})
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateStoreView(APIView):
    """Update an existing store (owner only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 My Stores'],
        summary='Update Store',
        description='Updates an existing store. Only the store owner can update their store.',
        request=StoreUpdateSerializer,
        responses={
            200: StoreSerializer,
            400: OpenApiResponse(description='Validation error.'),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the store owner.'),
        },
        examples=[
            OpenApiExample(
                'Update Store',
                value={
                    'name': 'Updated Store Name',
                    'description': 'Updated description',
                    'is_active': True,
                },
                request_only=True,
            ),
        ]
    )
    def patch(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = StoreUpdateSerializer(
            store,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            store = serializer.save()
            response_serializer = StoreSerializer(store, context={'request': request})
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteStoreView(APIView):
    """Delete a store (owner only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 My Stores'],
        summary='Delete Store',
        description='Permanently deletes a store. Only the store owner can delete their store.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Store deleted successfully.',
            ),
            401: OpenApiResponse(description='Authentication required.'),
            403: OpenApiResponse(description='Not the store owner.'),
            404: OpenApiResponse(description='Store not found.'),
        },
    )
    def delete(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if store.owner != request.user:
            return Response(
                {'error': 'You can only delete your own stores.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        store.delete()
        return Response(
            {'message': 'Store deleted successfully.'},
            status=status.HTTP_200_OK
        )


# ---------------------------------------------------------------------------
# Store Follower Views
# ---------------------------------------------------------------------------

class FollowStoreView(APIView):
    """Follow a store (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Followers'],
        summary='Follow Store',
        description='Follows a store. Users can follow stores to get updates.',
        responses={
            201: OpenApiResponse(
                response=StoreFollowerSerializer,
                description='Store followed successfully.',
            ),
            400: OpenApiResponse(description='Already following this store.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Store not found.'),
        },
    )
    def post(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if StoreFollower.objects.filter(store=store, user=request.user).exists():
            return Response(
                {'error': 'You are already following this store.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        follower = StoreFollower.objects.create(store=store, user=request.user)
        serializer = StoreFollowerSerializer(follower)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UnfollowStoreView(APIView):
    """Unfollow a store (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Followers'],
        summary='Unfollow Store',
        description='Unfollows a store.',
        responses={
            200: OpenApiResponse(
                response=MessageResponseSerializer,
                description='Store unfollowed successfully.',
            ),
            400: OpenApiResponse(description='Not following this store.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Store not found.'),
        },
    )
    def delete(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            follower = StoreFollower.objects.get(store=store, user=request.user)
            follower.delete()
            return Response(
                {'message': 'Store unfollowed successfully.'},
                status=status.HTTP_200_OK
            )
        except StoreFollower.DoesNotExist:
            return Response(
                {'error': 'You are not following this store.'},
                status=status.HTTP_400_BAD_REQUEST
            )


class StoreFollowersListView(APIView):
    """List all followers of a store."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🏪 Store Followers'],
        summary='List Store Followers',
        description='Returns all followers of a specific store.',
        responses={
            200: StoreFollowerSerializer(many=True),
            404: OpenApiResponse(description='Store not found.'),
        },
    )
    def get(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        followers = StoreFollower.objects.filter(store=store).select_related('user')
        serializer = StoreFollowerSerializer(followers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MyFollowedStoresView(APIView):
    """List stores followed by the authenticated user."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Followers'],
        summary='List My Followed Stores',
        description='Returns all stores followed by the authenticated user.',
        responses={
            200: StoreListSerializer(many=True),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def get(self, request):
        followed_stores = Store.objects.filter(
            followers__user=request.user
        ).select_related('plan').distinct()
        serializer = StoreListSerializer(followed_stores, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# Store Review Views
# ---------------------------------------------------------------------------

class StoreReviewsListView(APIView):
    """List all reviews for a store."""
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='List Store Reviews',
        description='Returns all reviews for a specific store.',
        responses={
            200: StoreReviewSerializer(many=True),
            404: OpenApiResponse(description='Store not found.'),
        },
    )
    def get(self, request, slug):
        try:
            store = Store.objects.get(slug=slug)
        except Store.DoesNotExist:
            return Response(
                {'error': 'Store not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        reviews = StoreReview.objects.filter(store=store).select_related('user')
        serializer = StoreReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CreateStoreReviewView(APIView):
    """Create a review for a store (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='Create Store Review',
        description='Creates a review for a store. Users can only review a store once.',
        request=StoreReviewCreateSerializer,
        responses={
            201: StoreReviewSerializer,
            400: OpenApiResponse(description='Validation error or already reviewed.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Store not found.'),
        },
        examples=[
            OpenApiExample(
                'Create Review',
                value={
                    'store': 1,
                    'rating': 5,
                    'comment': 'Great store with amazing products!',
                },
                request_only=True,
            ),
        ]
    )
    def post(self, request):
        serializer = StoreReviewCreateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            review = serializer.save()
            response_serializer = StoreReviewSerializer(review)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyStoreReviewsView(APIView):
    """List reviews created by the authenticated user."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='List My Store Reviews',
        description='Returns all store reviews created by the authenticated user.',
        responses={
            200: StoreReviewSerializer(many=True),
            401: OpenApiResponse(description='Authentication required.'),
        },
    )
    def get(self, request):
        reviews = StoreReview.objects.filter(user=request.user).select_related('store')
        serializer = StoreReviewSerializer(reviews, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class DeleteStoreReviewView(APIView):
    """Delete a store review (review owner only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='Delete Store Review',
        description='Deletes a store review. Only the review owner can delete their own review.',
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
            review = StoreReview.objects.get(pk=pk)
        except StoreReview.DoesNotExist:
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


class LikeStoreReviewView(APIView):
    """Like a store review (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='Like Store Review',
        description='Likes a store review. Users can like reviews to show appreciation.',
        responses={
            201: OpenApiResponse(
                response=StoreReviewLikeSerializer,
                description='Review liked successfully.',
            ),
            400: OpenApiResponse(description='Already liked this review.'),
            401: OpenApiResponse(description='Authentication required.'),
            404: OpenApiResponse(description='Review not found.'),
        },
    )
    def post(self, request, pk):
        try:
            review = StoreReview.objects.get(pk=pk)
        except StoreReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if StoreReviewLike.objects.filter(review=review, user=request.user).exists():
            return Response(
                {'error': 'You have already liked this review.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        like = StoreReviewLike.objects.create(review=review, user=request.user)
        serializer = StoreReviewLikeSerializer(like)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UnlikeStoreReviewView(APIView):
    """Unlike a store review (authenticated users only)."""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['🏪 Store Reviews'],
        summary='Unlike Store Review',
        description='Unlikes a store review.',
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
            review = StoreReview.objects.get(pk=pk)
        except StoreReview.DoesNotExist:
            return Response(
                {'error': 'Review not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            like = StoreReviewLike.objects.get(review=review, user=request.user)
            like.delete()
            return Response(
                {'message': 'Review unliked successfully.'},
                status=status.HTTP_200_OK
            )
        except StoreReviewLike.DoesNotExist:
            return Response(
                {'error': 'You have not liked this review.'},
                status=status.HTTP_400_BAD_REQUEST
            )
