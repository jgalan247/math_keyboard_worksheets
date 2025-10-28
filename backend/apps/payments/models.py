"""
Payment models are primarily in accounts.Subscription
This file can be used for additional payment tracking if needed
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class PaymentLog(models.Model):
    """
    Log all payment-related events for audit trail
    """
    EVENT_TYPES = [
        ('payment_initiated', 'Payment Initiated'),
        ('payment_success', 'Payment Success'),
        ('payment_failed', 'Payment Failed'),
        ('payment_cancelled', 'Payment Cancelled'),
        ('subscription_created', 'Subscription Created'),
        ('subscription_renewed', 'Subscription Renewed'),
        ('subscription_cancelled', 'Subscription Cancelled'),
        ('webhook_received', 'Webhook Received'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    order_id = models.CharField(max_length=255, blank=True)
    transaction_id = models.CharField(max_length=255, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='GBP')
    data = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.event_type} - {self.order_id} - {self.created_at}"
