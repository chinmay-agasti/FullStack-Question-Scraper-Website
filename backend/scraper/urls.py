from django.urls import path
from scraper import views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('import/', views.import_questions_view, name='import_questions'),
    
    # Custom CRUD for questions/categories
    path('questions/add/', views.add_question_view, name='add_question'),
    path('questions/<int:pk>/edit/', views.edit_question_view, name='edit_question'),
    path('questions/<int:pk>/delete/', views.delete_question_view, name='delete_question'),
    path('categories/add/', views.add_category_view, name='add_category'),
    
    # Scraping API endpoints
    path('api/scrape/trigger/', views.api_scrape_trigger, name='api_scrape_trigger'),
    path('api/scrape/status/<int:job_id>/', views.api_scrape_status, name='api_scrape_status'),
]
