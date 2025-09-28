from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home.index'),
    path("dashboard/", views.dashboard_redirect, name="dashboard_redirect"),
]