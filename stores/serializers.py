from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from django.contrib.auth import get_user_model

from stores.models import Plan, Store, StoreFollower, StoreReview, StoreReviewLike
from accounts.models import SellerProfile

User = get_user_model()


class PlanSerializer(serializers.ModelSerializer):
    """Serializer for Plan model."""
    
    class Meta:
        model = Plan
        fields = ['id', 'name', 'store_limit', 'is_featured_allowed', 'created_at']
        read_only_fields = ['id', 'created_at']


class PlanCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a Plan (admin only)."""
    
    class Meta:
        model = Plan
        fields = ['name', 'store_limit', 'is_featured_allowed']


class PlanUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a Plan (admin only)."""
    
    class Meta:
        model = Plan
        fields = ['name', 'store_limit', 'is_featured_allowed']


class SellerProfileSerializer(serializers.ModelSerializer):
    """Serializer for SellerProfile to show plan info."""
    plan = PlanSerializer(read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = SellerProfile
        fields = ['id', 'user', 'user_email', 'plan', 'bio', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class StoreSerializer(serializers.ModelSerializer):
    """Serializer for Store model."""
    owner_email = serializers.EmailField(source='owner.email', read_only=True)
    plan_name = serializers.CharField(source='owner.seller_profile.plan.name', read_only=True)
    is_following = serializers.SerializerMethodField()
    
    class Meta:
        model = Store
        fields = [
            'id', 'owner', 'owner_email', 'plan_name', 'name', 'slug',
            'description', 'logo', 'banner', 'followers_count', 'is_featured',
            'is_active', 'created_at', 'updated_at', 'is_following'
        ]
        read_only_fields = [
            'id', 'owner', 'slug', 'followers_count', 'created_at', 'updated_at'
        ]
    
    @extend_schema_field(serializers.BooleanField())
    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return StoreFollower.objects.filter(store=obj, user=request.user).exists()
        return False


class StoreCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a Store."""
    
    class Meta:
        model = Store
        fields = ['name', 'description', 'logo', 'banner']
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user
        
        # Check if user is a seller
        if user.role != 'SELLER':
            raise serializers.ValidationError(
                {"owner": "Only sellers can create stores."}
            )
        
        # Check if seller has a plan
        try:
            seller_profile = user.seller_profile
            plan = seller_profile.plan
            
            if not plan:
                raise serializers.ValidationError(
                    {"owner": "You must have a plan assigned to create stores."}
                )
        except AttributeError:
            raise serializers.ValidationError(
                {"owner": "Seller profile not found. Please contact support."}
            )
        
        # Validate store limit
        existing_stores = Store.objects.filter(owner=user).count()
        if plan.store_limit > 0 and existing_stores >= plan.store_limit:
            raise serializers.ValidationError(
                {"owner": f"You have reached your store limit of {plan.store_limit} for the {plan.name} plan."}
            )
        
        return attrs
    
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['owner'] = request.user
        
        # Auto-set is_featured based on plan
        try:
            seller_profile = request.user.seller_profile
            plan = seller_profile.plan
            validated_data['is_featured'] = plan.is_featured_allowed
        except AttributeError:
            validated_data['is_featured'] = False
        
        return super().create(validated_data)


class StoreUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a Store."""
    
    class Meta:
        model = Store
        fields = ['name', 'description', 'logo', 'banner', 'is_active']
    
    def validate(self, attrs):
        request = self.context.get('request')
        store = self.instance
        
        # Check if user is the owner
        if store.owner != request.user:
            raise serializers.ValidationError(
                {"owner": "You can only update your own stores."}
            )
        
        return attrs


class StoreListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for store listings."""
    owner_email = serializers.EmailField(source='owner.email', read_only=True)
    plan_name = serializers.CharField(source='owner.seller_profile.plan.name', read_only=True)
    is_following = serializers.SerializerMethodField()
    
    class Meta:
        model = Store
        fields = [
            'id', 'owner_email', 'plan_name', 'name', 'slug', 'logo',
            'followers_count', 'is_featured', 'is_active', 'is_following'
        ]
    
    @extend_schema_field(serializers.BooleanField())
    def get_is_following(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return StoreFollower.objects.filter(store=obj, user=request.user).exists()
        return False


class StoreFollowerSerializer(serializers.ModelSerializer):
    """Serializer for StoreFollower model."""
    store_name = serializers.CharField(source='store.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = StoreFollower
        fields = ['id', 'store', 'store_name', 'user', 'user_email', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class StoreReviewSerializer(serializers.ModelSerializer):
    """Serializer for StoreReview model."""
    store_name = serializers.CharField(source='store.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = StoreReview
        fields = ['id', 'store', 'store_name', 'user', 'user_email', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class StoreReviewCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a store review."""
    
    class Meta:
        model = StoreReview
        fields = ['store', 'rating', 'comment']
    
    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user
        store = attrs['store']
        
        # Check if user already reviewed this store
        if StoreReview.objects.filter(store=store, user=user).exists():
            raise serializers.ValidationError(
                {"store": "You have already reviewed this store."}
            )
        
        return attrs
    
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['user'] = request.user
        return super().create(validated_data)


class StoreReviewLikeSerializer(serializers.ModelSerializer):
    """Serializer for StoreReviewLike model."""
    review_id = serializers.IntegerField(source='review.id', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = StoreReviewLike
        fields = ['id', 'review', 'review_id', 'user', 'user_email', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
