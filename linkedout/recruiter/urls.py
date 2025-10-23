from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='recruiter_dashboard'),
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:pk>/edit/', views.job_edit, name='job_edit'),
    path('jobs/', views.my_jobs, name='my_jobs'),
    path("jobs/<int:job_id>/board/", views.job_kanban, name="job_kanban"),
    path("jobs/<int:job_id>/board/<int:app_id>/update-status/", views.update_application_status, name="update_application_status"),
    path('candidates/', views.candidate_search, name='candidate_search'),
    path("jobs/<int:pk>/location/", views.job_location_edit, name="job_location_edit"),
    path("api/jobs/<int:pk>/coords/", views.job_coords_json, name="job_coords_json"),
]