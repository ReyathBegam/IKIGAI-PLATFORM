from django.urls import path
from . import views

urlpatterns = [
    path('assessment/', views.assessment_view, name='assessment'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/<int:attempt_id>/', views.dashboard_detail_view, name='dashboard_detail'),
    path('history/', views.history_view, name='history'),
    path('attempts/<int:attempt_id>/pdf/', views.download_pdf_view, name='download_pdf'),
    path('api/questions/', views.api_questions, name='api_questions'),
    path('api/submit-assessment/', views.api_submit_assessment, name='api_submit_assessment'),
]