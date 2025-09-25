from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='seeker_dashboard'),
    path('profile/create/', views.profile_create, name='seeker_profile_create'),
    path('profile/edit/', views.profile_edit, name='seeker_profile_edit'),
    path('profile/', views.profile_view, name='seeker_profile_view'),

    path('jobs/map/', views.jobs_map, name='seeker_jobs_map'),
]