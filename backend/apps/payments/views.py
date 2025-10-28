"""
Payment views for CityPay integration
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
import json
import logging

from .citypay_service import CityPayService
from apps.accounts.models import Subscription
from .models import PaymentLog

logger = logging.getLogger(__name__)
User = get_user_model()
citypay = CityPayService()


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_subscription(request):
    """
    Create a subscription payment
    POST /api/payments/create-subscription/

    Body:
    {
        "tier": "learning" | "premium"
    }
    """
    tier = request.data.get('tier')

    if tier not in ['learning', 'premium']:
        return Response(
            {'error': 'Invalid subscription tier. Choose "learning" or "premium"'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Get plan details
    plan = settings.SUBSCRIPTION_PLANS[tier]
    amount = plan['price']

    try:
        # Create hosted payment page
        payment_info = citypay.create_hosted_payment_page(
            user=request.user,
            tier=tier,
            amount=amount
        )

        # Log payment initiation
        PaymentLog.objects.create(
            user=request.user,
            event_type='payment_initiated',
            order_id=payment_info['order_id'],
            amount=amount,
            data={'tier': tier, 'plan': plan['name']}
        )

        return Response({
            'payment_url': payment_info['payment_url'],
            'payment_data': payment_info['payment_data'],
            'order_id': payment_info['order_id'],
            'amount': amount,
            'tier': tier
        })

    except Exception as e:
        logger.error(f"Subscription creation failed: {str(e)}")
        return Response(
            {'error': f'Failed to create payment: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def citypay_webhook(request):
    """
    Handle webhook/postback from CityPay
    POST /api/payments/citypay/webhook/

    This endpoint is called by CityPay when a payment is completed
    """
    try:
        # Parse postback data
        if request.content_type == 'application/json':
            postback_data = json.loads(request.body)
        else:
            postback_data = request.POST.dict()

        logger.info(f"Received CityPay webhook: {postback_data}")

        # Log webhook receipt
        PaymentLog.objects.create(
            event_type='webhook_received',
            order_id=postback_data.get('orderid', ''),
            transaction_id=postback_data.get('trans_no', ''),
            data=postback_data
        )

        # Verify postback authenticity
        if not citypay.verify_postback(postback_data):
            logger.error("Invalid CityPay webhook signature")
            return HttpResponse('Invalid signature', status=400)

        # Extract data
        result_code = postback_data.get('result')
        auth_code = postback_data.get('authcode')
        trans_no = postback_data.get('trans_no')
        order_id = postback_data.get('orderid')
        user_id = postback_data.get('custom1')
        tier = postback_data.get('custom2')
        amount = float(postback_data.get('amount', 0)) / 100  # Convert from pence

        # Check if payment was successful
        # Result codes: 1 = Approved, 0 = Declined
        if result_code == '1' and auth_code:
            # Payment approved
            try:
                user = User.objects.get(id=user_id)

                # Update user subscription
                user.subscription_tier = tier
                user.subscription_status = 'active'
                user.subscription_start_date = timezone.now()
                # Set end date to 1 month from now
                from dateutil.relativedelta import relativedelta
                user.subscription_end_date = timezone.now() + relativedelta(months=1)
                user.citypay_customer_id = postback_data.get('customer_id', '')
                user.save()

                # Create subscription record
                subscription = Subscription.objects.create(
                    user=user,
                    tier=tier,
                    status='active',
                    amount=amount,
                    currency='GBP',
                    citypay_transaction_id=trans_no,
                    citypay_auth_code=auth_code,
                    started_at=timezone.now(),
                    expires_at=user.subscription_end_date
                )

                # Log success
                PaymentLog.objects.create(
                    user=user,
                    event_type='payment_success',
                    order_id=order_id,
                    transaction_id=trans_no,
                    amount=amount,
                    data=postback_data
                )

                logger.info(f"Subscription activated: user={user.id}, tier={tier}, transaction={trans_no}")

                return HttpResponse('OK', status=200)

            except User.DoesNotExist:
                logger.error(f"User not found: {user_id}")
                return HttpResponse('User not found', status=404)

        else:
            # Payment failed or declined
            if user_id:
                try:
                    user = User.objects.get(id=user_id)
                    PaymentLog.objects.create(
                        user=user,
                        event_type='payment_failed',
                        order_id=order_id,
                        transaction_id=trans_no,
                        amount=amount,
                        data=postback_data
                    )
                except User.DoesNotExist:
                    pass

            logger.warning(f"Payment failed: {postback_data}")
            return HttpResponse('Payment failed', status=200)

    except Exception as e:
        logger.error(f"Webhook processing error: {str(e)}", exc_info=True)
        return HttpResponse('Error processing webhook', status=500)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_subscription(request):
    """
    Cancel user's active subscription
    POST /api/payments/cancel-subscription/
    """
    user = request.user

    try:
        # Find active subscription
        subscription = Subscription.objects.filter(
            user=user,
            status='active'
        ).order_by('-created_at').first()

        if not subscription:
            return Response(
                {'error': 'No active subscription found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Cancel in CityPay if recurring
        if subscription.citypay_subscription_id:
            try:
                citypay.cancel_subscription(subscription.citypay_subscription_id)
            except Exception as e:
                logger.error(f"CityPay cancellation failed: {str(e)}")
                # Continue with local cancellation even if CityPay fails

        # Update user
        user.subscription_tier = 'free'
        user.subscription_status = 'cancelled'
        user.save()

        # Update subscription record
        subscription.status = 'cancelled'
        subscription.save()

        # Log cancellation
        PaymentLog.objects.create(
            user=user,
            event_type='subscription_cancelled',
            order_id=subscription.citypay_transaction_id,
            data={'subscription_id': subscription.id}
        )

        logger.info(f"Subscription cancelled: user={user.id}")

        return Response({
            'message': 'Subscription cancelled successfully',
            'subscription_tier': 'free'
        })

    except Exception as e:
        logger.error(f"Cancellation error: {str(e)}")
        return Response(
            {'error': f'Failed to cancel subscription: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def subscription_status(request):
    """
    Get current subscription status
    GET /api/payments/subscription-status/
    """
    user = request.user
    active_subscription = Subscription.objects.filter(
        user=user,
        status='active'
    ).order_by('-created_at').first()

    return Response({
        'subscription_tier': user.subscription_tier,
        'subscription_status': user.subscription_status,
        'subscription_start_date': user.subscription_start_date,
        'subscription_end_date': user.subscription_end_date,
        'active_subscription': {
            'id': active_subscription.id,
            'tier': active_subscription.tier,
            'amount': str(active_subscription.amount),
            'started_at': active_subscription.started_at,
            'expires_at': active_subscription.expires_at
        } if active_subscription else None
    })
