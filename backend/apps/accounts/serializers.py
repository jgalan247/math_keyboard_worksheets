"""
Serializers for accounts app
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Subscription, Achievement, UserAchievement

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile with arcade stats"""
    subscription_tier_display = serializers.CharField(source='get_subscription_tier_display', read_only=True)
    can_use_questions = serializers.BooleanField(read_only=True)
    can_use_ai = serializers.BooleanField(read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'subscription_tier', 'subscription_tier_display', 'subscription_status',
            'total_points', 'level', 'coins', 'streak_days',
            'monthly_questions_used', 'ai_interactions_this_month',
            'can_use_questions', 'can_use_ai',
            'last_activity_date'
        ]
        read_only_fields = [
            'subscription_tier', 'subscription_status',
            'total_points', 'level', 'coins', 'streak_days',
            'monthly_questions_used', 'ai_interactions_this_month'
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for subscription records"""
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Subscription
        fields = [
            'id', 'user', 'user_username', 'tier', 'status',
            'amount', 'currency',
            'citypay_transaction_id', 'citypay_subscription_id',
            'created_at', 'updated_at', 'started_at', 'expires_at'
        ]
        read_only_fields = ['user', 'created_at', 'updated_at']


class AchievementSerializer(serializers.ModelSerializer):
    """Serializer for achievements"""

    class Meta:
        model = Achievement
        fields = [
            'id', 'name', 'description', 'icon',
            'unlock_condition', 'unlock_value',
            'points_reward', 'coins_reward'
        ]


class UserAchievementSerializer(serializers.ModelSerializer):
    """Serializer for user achievements"""
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ['id', 'achievement', 'unlocked_at']
