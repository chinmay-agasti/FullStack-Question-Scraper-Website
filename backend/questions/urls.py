from django.urls import path
from questions import views

urlpatterns = [
    path('category/<slug:slug>/', views.category_detail_view, name='category_detail'),
    path('question/<int:pk>/', views.question_detail_view, name='question_detail'),
    
    # API endpoints
    path('api/questions/', views.api_questions, name='api_questions'),
    path('api/category/', views.api_category, name='api_category'),
    path('api/search/', views.api_search, name='api_search'),
    path('api/bookmarks/', views.api_bookmarks, name='api_bookmarks'),
]
