"""
URL configuration for Math Arcade Platform
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # Fractions Demo (Phase 1 - No Auth Required)
    path('demo/', include('apps.fractions_demo.urls')),

    # API Routes
    path('api/auth/', include('apps.accounts.urls')),
    path('api/questions/', include('apps.questions.urls')),
    path('api/payments/', include('apps.payments.urls')),
    path('api/ai/', include('apps.ai_services.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Customize admin site
admin.site.site_header = 'Math Arcade Administration'
admin.site.site_title = 'Math Arcade Admin'
admin.site.index_title = 'Welcome to Math Arcade Administration'
