from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/gry/', views.api_gry_list, name='api_gry_list'),
    path('api/gry/dodaj/', views.api_gry_add, name='api_gry_add'),
    path('api/cors-test/', views.cors_test, name='cors_test'),
]