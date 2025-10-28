"""Development settings"""
from .base import *

DEBUG = True

# Allow all hosts in development
ALLOWED_HOSTS = ['*']

# CORS - allow all origins in development
CORS_ALLOW_ALL_ORIGINS = True

# Email backend - print to console
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
