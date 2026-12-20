from django.conf import settings


def portal_urls(request):
    return {
        'ADMIN_SITE_URL': settings.ADMIN_SITE_URL,
        'PUBLIC_SITE_URL': settings.PUBLIC_SITE_URL,
    }
