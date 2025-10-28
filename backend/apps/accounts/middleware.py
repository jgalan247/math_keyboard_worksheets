"""
Subscription middleware for Math Arcade Platform
Handles monthly resets and streak tracking
"""
from django.utils import timezone
from datetime import date


class SubscriptionMiddleware:
    """
    Middleware to check subscription status and reset monthly counters
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and hasattr(request.user, 'subscription_tier'):
            user = request.user

            # Check if monthly reset is needed
            today = date.today()
            if user.last_reset_date.month != today.month or user.last_reset_date.year != today.year:
                user.reset_monthly_counters()

            # Check and update streak
            user.check_streak()

        response = self.get_response(request)
        return response
