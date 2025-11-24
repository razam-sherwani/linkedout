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
    path('candidates/<int:candidate_id>/contact/', views.contact_candidate, name='contact_candidate'),
    path('candidates/clusters', views.candidate_clusters, name='candidate_clusters'),
    path('candidates/clusters/json', views.candidate_clusters_json, name='candidate_clusters_json'),
    path('jobs/<int:job_id>/recommendations/', views.candidate_recommendations, name='candidate_recommendations'),
    path('saved-searches/', views.saved_searches_list, name='saved_searches_list'),
    path('saved-searches/create/', views.saved_search_create, name='saved_search_create'),
    path('saved-searches/<int:pk>/delete/', views.saved_search_delete, name='saved_search_delete'),
    path('saved-searches/<int:pk>/results/', views.saved_search_results, name='saved_search_results'),
    path('saved-searches/<int:pk>/mark-reviewed/', views.mark_candidates_reviewed, name='mark_candidates_reviewed'),
]