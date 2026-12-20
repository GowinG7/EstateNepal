from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path


urlpatterns = [
    path('', include(('apps.dashboards.site_urls', 'dashboards'), namespace='dashboards')),
    path('accounts/', include(('apps.accounts.urls', 'accounts'), namespace='accounts')),
    path('properties/', include(('apps.properties.urls', 'properties'), namespace='properties')),
    path('reservations/', include(('apps.reservations.urls', 'reservations'), namespace='reservations')),
    path('inquiries/', include(('apps.inquiries.urls', 'inquiries'), namespace='inquiries')),
    path('payments/', include(('apps.payments.urls', 'payments'), namespace='payments')),
    path('recommendations/', include(('apps.recommendations.urls', 'recommendations'), namespace='recommendations')),
    path('price-estimate/', include(('apps.price_prediction.urls', 'price_prediction'), namespace='price_prediction')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
