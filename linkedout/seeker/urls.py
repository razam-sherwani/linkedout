from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='seeker_dashboard'),
    path('profile/create/', views.profile_create, name='seeker_profile_create'),
    path('profile/edit/', views.profile_edit, name='seeker_profile_edit'),
    path('profile/', views.profile_view, name='seeker_profile_view'),
    path('profile/privacy/', views.privacy_settings, name='seeker_privacy_settings'),
    path('profile/<str:username>/', views.public_profile_view, name='seeker_public_profile'),
    path('search/', views.job_search, name='job_search'),
    path('jobs/<int:job_id>/', views.job_detail, name='seeker_job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),
    path('my-applications/', views.seeker_applications, name='seeker_applications'),
    path('jobs/map/', views.jobs_map, name='seeker_jobs_map'),
    path('jobs/json/', views.jobs_json, name='seeker_jobs_json'),
    path('profile/json/', views.profile_json, name='seeker_profile_json'),
    path('profile/update-radius/', views.update_commute_radius, name='seeker_update_radius'),
    path('recommendations/', views.job_recommendations, name='job_recommendations'),
]
