from django.urls import path

from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.property_list, name='list'),
    path('create/', views.property_create, name='create'),
    path('<uuid:public_id>/', views.property_detail, name='detail'),
    path('<uuid:public_id>/edit/', views.property_edit, name='edit'),
]
