"""
Admin interface for payments app
"""
from django.contrib import admin
from .models import PaymentLog


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ['event_type', 'user', 'order_id', 'transaction_id', 'amount', 'created_at']
    list_filter = ['event_type', 'currency', 'created_at']
    search_fields = ['user__username', 'order_id', 'transaction_id']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

    def has_add_permission(self, request):
        return False  # Logs are created automatically

    def has_delete_permission(self, request, obj=None):
        return False  # Don't allow deletion of logs
