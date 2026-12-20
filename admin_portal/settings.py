from config.settings import *

SECRET_KEY = env('ADMIN_DJANGO_SECRET_KEY', default=SECRET_KEY)
ROOT_URLCONF = 'admin_portal.urls'
WSGI_APPLICATION = 'admin_portal.wsgi.application'
ASGI_APPLICATION = 'admin_portal.asgi.application'
TEMPLATES = [{
    **TEMPLATES[0],
    'DIRS': [BASE_DIR / 'admin_portal' / 'templates'],
}]
STATICFILES_DIRS = [BASE_DIR / 'admin_portal' / 'static']
STATIC_ROOT = BASE_DIR / 'var' / 'admin-static'
LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'dashboards:admin'
SESSION_COOKIE_NAME = 'estate_nepal_admin_sessionid'
CSRF_COOKIE_NAME = 'estate_nepal_admin_csrftoken'
