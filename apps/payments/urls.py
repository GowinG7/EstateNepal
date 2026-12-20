from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('reservation/<int:reservation_id>/initiate/', views.initiate_reservation_payment, name='initiate_reservation'),
    path('esewa/success/', views.esewa_success, name='esewa_success'),
    path('esewa/failure/', views.esewa_failure, name='esewa_failure'),
]
