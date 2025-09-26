from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='seeker_dashboard'),
    path('profile/create/', views.profile_create, name='seeker_profile_create'),
    path('profile/edit/', views.profile_edit, name='seeker_profile_edit'),
    path('profile/', views.profile_view, name='seeker_profile_view'),
    path('search/', views.job_search, name='job_search'),
    path('jobs/<int:job_id>/', views.job_detail, name='seeker_job_detail'),
]