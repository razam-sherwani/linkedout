from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='recruiter_dashboard'),
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:pk>/edit/', views.job_edit, name='job_edit'),
    path('jobs/', views.my_jobs, name='my_jobs'),
    path('candidates/', views.candidate_search, name='candidate_search'),
]