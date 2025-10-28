"""
User and Subscription Models for Math Arcade Platform
Includes 3-tier subscription system and arcade features
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import date


class User(AbstractUser):
    """
    Custom User model with subscription and arcade features
    """
    TIER_CHOICES = [
        ('free', 'Free'),
        ('learning', 'Learning'),
        ('premium', 'Premium'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
        ('suspended', 'Suspended'),
    ]

    # Subscription fields
    subscription_tier = models.CharField(
        max_length=20,
        choices=TIER_CHOICES,
        default='free'
    )
    subscription_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    subscription_start_date = models.DateTimeField(null=True, blank=True)
    subscription_end_date = models.DateTimeField(null=True, blank=True)

    # CityPay fields
    citypay_customer_id = models.CharField(max_length=255, blank=True)
    citypay_subscription_id = models.CharField(max_length=255, blank=True)

    # Usage tracking
    monthly_questions_used = models.IntegerField(default=0)
    ai_interactions_this_month = models.IntegerField(default=0)
    last_reset_date = models.DateField(auto_now_add=True)

    # Arcade features
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    coins = models.IntegerField(default=0)
    streak_days = models.IntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_subscription_tier_display()})"

    def add_points(self, points):
        """
        Add points to user and check for level up
        Returns True if user leveled up
        """
        self.total_points += points
        new_level = (self.total_points // 100) + 1
        leveled_up = new_level > self.level

        if leveled_up:
            self.level = new_level
            # Award coins for level up
            self.coins += 10 * new_level

        self.save()
        return leveled_up

    def add_coins(self, amount):
        """Add coins to user"""
        self.coins += amount
        self.save()

    def check_streak(self):
        """
        Check and update daily streak
        Returns True if streak was maintained/increased
        """
        today = date.today()

        if self.last_activity_date:
            days_diff = (today - self.last_activity_date).days

            if days_diff == 0:
                # Same day, no change
                return True
            elif days_diff == 1:
                # Next day, increment streak
                self.streak_days += 1
                streak_maintained = True
            else:
                # Streak broken
                self.streak_days = 1
                streak_maintained = False
        else:
            # First activity
            self.streak_days = 1
            streak_maintained = True

        self.last_activity_date = today
        self.save()
        return streak_maintained

    def can_use_questions(self):
        """Check if user can access more questions"""
        from django.conf import settings

        if self.subscription_tier == 'free':
            limit = settings.SUBSCRIPTION_PLANS['free']['monthly_questions']
            return self.monthly_questions_used < limit
        else:
            # Learning and Premium have unlimited questions
            return True

    def can_use_ai(self):
        """Check if user can use AI features"""
        from django.conf import settings

        if self.subscription_tier == 'free':
            return False
        elif self.subscription_tier == 'learning':
            limit = settings.SUBSCRIPTION_PLANS['learning']['ai_interactions']
            return self.ai_interactions_this_month < limit
        else:
            # Premium has unlimited AI
            return True

    def increment_question_usage(self):
        """Track question usage"""
        self.monthly_questions_used += 1
        self.save()

    def increment_ai_usage(self):
        """Track AI usage"""
        self.ai_interactions_this_month += 1
        self.save()

    def reset_monthly_counters(self):
        """Reset monthly usage counters (called by middleware)"""
        self.monthly_questions_used = 0
        self.ai_interactions_this_month = 0
        self.last_reset_date = date.today()
        self.save()


class Subscription(models.Model):
    """
    Subscription transaction records
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    tier = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Payment details
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='GBP')

    # CityPay transaction details
    citypay_transaction_id = models.CharField(max_length=255, blank=True)
    citypay_subscription_id = models.CharField(max_length=255, blank=True)
    citypay_auth_code = models.CharField(max_length=50, blank=True)

    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'subscriptions'
        ordering = ['-created_at']
        verbose_name = 'Subscription'
        verbose_name_plural = 'Subscriptions'

    def __str__(self):
        return f"{self.user.username} - {self.tier} ({self.status})"


class Achievement(models.Model):
    """
    Arcade-style achievements
    """
    UNLOCK_CONDITIONS = [
        ('questions_solved', 'Questions Solved'),
        ('points_earned', 'Points Earned'),
        ('streak_days', 'Streak Days'),
        ('level_reached', 'Level Reached'),
        ('perfect_score', 'Perfect Score'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text='Emoji or icon class')
    unlock_condition = models.CharField(max_length=50, choices=UNLOCK_CONDITIONS)
    unlock_value = models.IntegerField(help_text='Value needed to unlock')
    points_reward = models.IntegerField(default=50)
    coins_reward = models.IntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'achievements'
        ordering = ['unlock_value']

    def __str__(self):
        return f"{self.icon} {self.name}"


class UserAchievement(models.Model):
    """
    Tracks which achievements users have unlocked
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_achievements'
        unique_together = ['user', 'achievement']
        ordering = ['-unlocked_at']

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"
