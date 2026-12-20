from django.urls import path

from . import admin_views


app_name = 'dashboards'

urlpatterns = [
    path('', admin_views.admin_dashboard, name='admin'),
    path('', admin_views.admin_dashboard, name='index'),
    path('property/<uuid:public_id>/review/', admin_views.review_property, name='review_property'),
    path('payment/<int:payment_id>/verify/', admin_views.verify_payment, name='verify_payment'),
]
