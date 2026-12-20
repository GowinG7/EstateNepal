from django.urls import path

from . import views

app_name = 'reservations'

urlpatterns = [
    path('', views.reservation_list, name='list'),
    path('property/<uuid:public_id>/create/', views.create_reservation, name='create'),
    path('<int:pk>/', views.reservation_detail, name='detail'),
]
