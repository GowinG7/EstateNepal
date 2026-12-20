from django.conf import settings
from django.shortcuts import redirect
from django.urls import path

from . import views


app_name = 'dashboards'


def admin_portal_redirect(request):
    return redirect(settings.ADMIN_SITE_URL)


urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/customer/', views.customer, name='customer'),
    path('dashboard/owner/', views.owner, name='owner'),
    path('dashboard/admin/', admin_portal_redirect, name='admin'),
]
