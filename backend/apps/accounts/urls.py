"""
URL patterns for accounts app
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # User Profile
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('progress/', views.UserProgressView.as_view(), name='progress'),

    # Subscriptions
    path('subscription-plans/', views.SubscriptionPlansView.as_view(), name='subscription-plans'),
    path('subscriptions/', views.UserSubscriptionsView.as_view(), name='subscriptions'),

    # Achievements
    path('achievements/', views.AchievementsListView.as_view(), name='achievements'),
    path('my-achievements/', views.UserAchievementsView.as_view(), name='my-achievements'),
    path('check-achievements/', views.check_achievements, name='check-achievements'),
]
