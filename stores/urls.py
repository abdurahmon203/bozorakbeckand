from django.urls import path
from stores.views import (
    PlanListView,
    PlanDetailView,
    CreatePlanView,
    UpdatePlanView,
    DeletePlanView,
    GetMyPlanView,
    StoreListView,
    StoreDetailView,
    MyStoresView,
    CreateStoreView,
    UpdateStoreView,
    DeleteStoreView,
    FollowStoreView,
    UnfollowStoreView,
    StoreFollowersListView,
    MyFollowedStoresView,
    StoreReviewsListView,
    CreateStoreReviewView,
    MyStoreReviewsView,
    DeleteStoreReviewView,
    LikeStoreReviewView,
    UnlikeStoreReviewView,
)

urlpatterns = [
    # Plans
    path('plans/', PlanListView.as_view(), name='plan_list'),
    path('plans/<int:pk>/', PlanDetailView.as_view(), name='plan_detail'),
    path('plans/create/', CreatePlanView.as_view(), name='create_plan'),
    path('plans/<int:pk>/update/', UpdatePlanView.as_view(), name='update_plan'),
    path('plans/<int:pk>/delete/', DeletePlanView.as_view(), name='delete_plan'),
    
    # My Plan (Seller)
    path('my-plan/', GetMyPlanView.as_view(), name='my_plan'),
    
    # Stores (Public)
    path('stores/', StoreListView.as_view(), name='store_list'),
    path('stores/<slug:slug>/', StoreDetailView.as_view(), name='store_detail'),
    
    # My Stores (Seller)
    path('my-stores/', MyStoresView.as_view(), name='my_stores'),
    path('my-stores/create/', CreateStoreView.as_view(), name='create_store'),
    path('my-stores/<slug:slug>/update/', UpdateStoreView.as_view(), name='update_store'),
    path('my-stores/<slug:slug>/delete/', DeleteStoreView.as_view(), name='delete_store'),
    
    # Store Followers
    path('stores/<slug:slug>/follow/', FollowStoreView.as_view(), name='follow_store'),
    path('stores/<slug:slug>/unfollow/', UnfollowStoreView.as_view(), name='unfollow_store'),
    path('stores/<slug:slug>/followers/', StoreFollowersListView.as_view(), name='store_followers'),
    path('my-followed-stores/', MyFollowedStoresView.as_view(), name='my_followed_stores'),
    
    # Store Reviews
    path('stores/<slug:slug>/reviews/', StoreReviewsListView.as_view(), name='store_reviews'),
    path('store-reviews/create/', CreateStoreReviewView.as_view(), name='create_store_review'),
    path('my-store-reviews/', MyStoreReviewsView.as_view(), name='my_store_reviews'),
    path('store-reviews/<int:pk>/delete/', DeleteStoreReviewView.as_view(), name='delete_store_review'),
    path('store-reviews/<int:pk>/like/', LikeStoreReviewView.as_view(), name='like_store_review'),
    path('store-reviews/<int:pk>/unlike/', UnlikeStoreReviewView.as_view(), name='unlike_store_review'),
]
