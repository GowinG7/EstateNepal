from config.settings import *

SECRET_KEY = env('PUBLIC_DJANGO_SECRET_KEY', default=SECRET_KEY)
ROOT_URLCONF = 'public_site.urls'
WSGI_APPLICATION = 'public_site.wsgi.application'
ASGI_APPLICATION = 'public_site.asgi.application'
TEMPLATES = [{
    **TEMPLATES[0],
    'DIRS': [BASE_DIR / 'public_site' / 'templates' / 'site'],
}]
STATICFILES_DIRS = [BASE_DIR / 'public_site' / 'static']
STATIC_ROOT = BASE_DIR / 'var' / 'site-static'
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'dashboards:index'
SESSION_COOKIE_NAME = 'estate_nepal_site_sessionid'
CSRF_COOKIE_NAME = 'estate_nepal_site_csrftoken'
