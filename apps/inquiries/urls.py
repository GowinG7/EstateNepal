from django.urls import path

from . import views

app_name = 'inquiries'

urlpatterns = [
    path('', views.inquiry_list, name='list'),
    path('property/<uuid:public_id>/create/', views.inquiry_create, name='create'),
    path('<int:inquiry_id>/respond/', views.inquiry_response, name='respond'),
    path('viewings/', views.viewing_list, name='viewings'),
    path('property/<uuid:public_id>/viewing/', views.viewing_create, name='viewing_create'),
]
