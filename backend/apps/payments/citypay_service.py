"""
CityPay CardEase Gateway Integration
Jersey-based payment processor for subscription management
"""
import hmac
import hashlib
import requests
from django.conf import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CityPayService:
    """
    Service class for CityPay payment processing
    Handles hosted payment pages and recurring subscriptions
    """

    def __init__(self):
        self.merchant_id = settings.CITYPAY_MERCHANT_ID
        self.license_key = settings.CITYPAY_LICENSE_KEY
        self.api_key = settings.CITYPAY_API_KEY
        self.api_url = settings.CITYPAY_API_URL
        self.postback_url = settings.CITYPAY_POSTBACK_URL

    def create_hosted_payment_page(self, user, tier, amount):
        """
        Create a CityPay Hosted Payment Page for subscription

        Args:
            user: User object
            tier: Subscription tier ('learning' or 'premium')
            amount: Payment amount in GBP

        Returns:
            dict with payment_url, order_id, and payment_data
        """
        # Generate unique order ID
        order_id = f"SUB-{user.id}-{tier.upper()}-{int(datetime.now().timestamp())}"

        # Prepare payment data
        payment_data = {
            'merchantid': self.merchant_id,
            'amount': int(amount * 100),  # Convert to pence
            'currency': 'GBP',
            'orderid': order_id,
            'type': 'sale',
            'redirect_success': f"{settings.FRONTEND_URL}/subscription/success/",
            'redirect_failure': f"{settings.FRONTEND_URL}/subscription/failed/",
            'redirect_cancelled': f"{settings.FRONTEND_URL}/subscription/cancelled/",
            'postback_url': self.postback_url,
            'bill_to_forename': user.first_name,
            'bill_to_surname': user.last_name,
            'bill_to_email': user.email,
            'custom1': str(user.id),  # Store user ID
            'custom2': tier,  # Store subscription tier
        }

        # Generate HMAC signature
        payment_data['mac'] = self._generate_hmac(payment_data)

        # Create hosted payment page URL
        hpp_url = f"{self.api_url}hpp"

        logger.info(f"Created HPP for user {user.id}, order: {order_id}")

        return {
            'payment_url': hpp_url,
            'order_id': order_id,
            'payment_data': payment_data
        }

    def create_recurring_subscription(self, user, tier, amount):
        """
        Set up recurring monthly subscription payment

        Args:
            user: User object
            tier: Subscription tier
            amount: Monthly payment amount

        Returns:
            dict with subscription details
        """
        order_id = f"REC-{user.id}-{tier.upper()}-{int(datetime.now().timestamp())}"

        payload = {
            'merchantid': self.merchant_id,
            'licenseKey': self.license_key,
            'amount': int(amount * 100),
            'currency': 'GBP',
            'orderid': order_id,
            'recurring': True,
            'recurring_frequency': 'monthly',
            'bill_to_email': user.email,
            'custom1': str(user.id),
            'custom2': tier,
        }

        # Generate MAC
        payload['mac'] = self._generate_hmac(payload)

        try:
            response = requests.post(
                f"{self.api_url}api/recurring",
                json=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {self.api_key}'
                },
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            logger.info(f"Created recurring subscription for user {user.id}: {result}")
            return result

        except requests.RequestException as e:
            logger.error(f"CityPay recurring setup failed: {str(e)}")
            raise Exception(f"Payment processor error: {str(e)}")

    def verify_postback(self, postback_data):
        """
        Verify postback/webhook from CityPay using HMAC

        Args:
            postback_data: dict of postback parameters

        Returns:
            bool - True if valid, False otherwise
        """
        received_mac = postback_data.get('mac', '')

        if not received_mac:
            logger.warning("Postback missing MAC signature")
            return False

        # Remove MAC from data for verification
        data_to_verify = {k: v for k, v in postback_data.items() if k != 'mac'}

        # Calculate expected MAC
        expected_mac = self._generate_hmac(data_to_verify)

        # Use constant-time comparison to prevent timing attacks
        is_valid = hmac.compare_digest(received_mac, expected_mac)

        if not is_valid:
            logger.warning("Invalid postback MAC signature")

        return is_valid

    def cancel_subscription(self, subscription_id):
        """
        Cancel a recurring subscription

        Args:
            subscription_id: CityPay subscription ID

        Returns:
            dict with cancellation result
        """
        payload = {
            'merchantid': self.merchant_id,
            'licenseKey': self.license_key,
            'subscription_id': subscription_id,
            'action': 'cancel'
        }

        try:
            response = requests.post(
                f"{self.api_url}api/recurring/cancel",
                json=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {self.api_key}'
                },
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            logger.info(f"Cancelled subscription {subscription_id}: {result}")
            return result

        except requests.RequestException as e:
            logger.error(f"CityPay cancellation failed: {str(e)}")
            raise Exception(f"Payment processor error: {str(e)}")

    def _generate_hmac(self, data):
        """
        Generate HMAC-SHA256 signature for CityPay requests

        Args:
            data: dict of parameters to sign

        Returns:
            str - HMAC signature in hex
        """
        # Sort parameters alphabetically (CityPay requirement)
        sorted_params = sorted(data.items())

        # Create string to sign
        string_to_sign = ''.join([f"{k}={v}" for k, v in sorted_params if k != 'mac'])

        # Generate HMAC using SHA256
        mac = hmac.new(
            self.license_key.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return mac

    def get_transaction_status(self, transaction_id):
        """
        Query transaction status from CityPay

        Args:
            transaction_id: CityPay transaction ID

        Returns:
            dict with transaction details
        """
        payload = {
            'merchantid': self.merchant_id,
            'licenseKey': self.license_key,
            'trans_no': transaction_id
        }

        try:
            response = requests.post(
                f"{self.api_url}api/transaction/status",
                json=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {self.api_key}'
                },
                timeout=30
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            logger.error(f"Transaction status query failed: {str(e)}")
            raise Exception(f"Payment processor error: {str(e)}")
