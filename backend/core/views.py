from django.shortcuts import render
from django.db.models import Count
from questions.models import Category, Question
from scraper.models import ScrapeJob
from django.contrib.auth.models import User
from accounts.models import UserBookmark

def home_view(request):
    # Retrieve all categories annotated with their question count
    categories = Category.objects.annotate(question_count=Count('questions')).order_by('name')
    
    # Calculate stats
    total_questions = Question.objects.count()
    total_categories = categories.count()
    total_users = User.objects.count()
    
    # Recent questions (limit to 6)
    recent_questions = Question.objects.select_related('domain').order_by('-created_at')[:6]
    
    # User's bookmarks (for checking if bookmarked in landing UI)
    user_bookmarks = set()
    if request.user.is_authenticated:
        user_bookmarks = set(UserBookmark.objects.filter(user=request.user).values_list('question_id', flat=True))
        
    context = {
        'categories': categories,
        'total_questions': total_questions,
        'total_categories': total_categories,
        'total_users': total_users,
        'recent_questions': recent_questions,
        'user_bookmarks': user_bookmarks,
    }
    return render(request, 'core/home.html', context)

def error_404_view(request, exception=None):
    return render(request, 'errors/404.html', status=404)

def error_500_view(request):
    return render(request, 'errors/500.html', status=500)
