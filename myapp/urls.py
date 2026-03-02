from django.urls import path
from . import views

urlpatterns = [
    path('api/sensor/', views.sensor_api),
    path('api/chart/', views.chart_api),
    path('', views.dashboard),
]
