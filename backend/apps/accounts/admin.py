"""
Admin interface for accounts app
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Subscription, Achievement, UserAchievement


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'subscription_tier', 'level', 'total_points', 'streak_days', 'is_staff']
    list_filter = ['subscription_tier', 'subscription_status', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Subscription', {
            'fields': ('subscription_tier', 'subscription_status', 'subscription_start_date',
                      'subscription_end_date', 'citypay_customer_id', 'citypay_subscription_id')
        }),
        ('Usage Tracking', {
            'fields': ('monthly_questions_used', 'ai_interactions_this_month', 'last_reset_date')
        }),
        ('Arcade Features', {
            'fields': ('total_points', 'level', 'coins', 'streak_days', 'last_activity_date')
        }),
    )


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'tier', 'status', 'amount', 'created_at', 'expires_at']
    list_filter = ['tier', 'status', 'created_at']
    search_fields = ['user__username', 'user__email', 'citypay_transaction_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['icon', 'name', 'unlock_condition', 'unlock_value', 'points_reward', 'is_active']
    list_filter = ['unlock_condition', 'is_active']
    search_fields = ['name', 'description']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'unlocked_at']
    list_filter = ['unlocked_at']
    search_fields = ['user__username', 'achievement__name']
    date_hierarchy = 'unlocked_at'
