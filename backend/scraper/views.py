from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count
import json

from questions.models import Category, Question
from scraper.models import ScrapeJob
from scraper.forms import QuestionForm, CategoryForm
from scraper.runner import trigger_scraping_job
from scraper.importer import import_questions_from_file

# Check if user is superuser
def superuser_required(view_func):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.is_superuser,
        login_url='login',
        redirect_field_name=None
    )
    return actual_decorator(view_func)

@superuser_required
def admin_dashboard_view(request):
    # Retrieve all categories
    categories = Category.objects.annotate(q_count=Count('questions')).order_by('name')
    
    # Retrieve all questions (paginated)
    questions_list = Question.objects.select_related('domain').all().order_by('-created_at')
    paginator = Paginator(questions_list, 15) # 15 questions per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Retrieve recent scrape jobs
    recent_jobs = ScrapeJob.objects.all().order_by('-created_at')[:10]
    
    # Compute stats
    total_questions = Question.objects.count()
    total_categories = Category.objects.count()
    total_jobs = ScrapeJob.objects.count()
    
    # Questions breakdown by difficulty
    difficulty_counts = Question.objects.values('difficulty').annotate(count=Count('id'))
    difficulty_stats = {'Easy': 0, 'Medium': 0, 'Hard': 0}
    for item in difficulty_counts:
        difficulty_stats[item['difficulty']] = item['count']
        
    # Questions breakdown by category (for pie chart data)
    category_stats = []
    for cat in categories:
        category_stats.append({
            'name': cat.name,
            'count': cat.q_count
        })

    context = {
        'categories': categories,
        'page_obj': page_obj,
        'recent_jobs': recent_jobs,
        'total_questions': total_questions,
        'total_categories': total_categories,
        'total_jobs': total_jobs,
        'difficulty_stats': difficulty_stats,
        'category_stats': category_stats,
    }
    return render(request, 'scraper/admin_dashboard.html', context)

@superuser_required
def import_questions_view(request):
    if request.method == 'POST' and request.FILES.get('import_file'):
        file_obj = request.FILES['import_file']
        filename = file_obj.name
        
        # Call importer
        stats = import_questions_from_file(file_obj, filename)
        
        if stats['success']:
            messages.success(request, f"Import complete! Added {stats['added']} new questions. (Duplicates skipped: {stats['duplicates']})")
        else:
            messages.error(request, f"Import failed: {', '.join(stats['errors'])}")
            
        return render(request, 'scraper/import_results.html', {'stats': stats})
        
    return render(request, 'scraper/import.html')

@superuser_required
def add_question_view(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Question added successfully!")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Error adding question. Please check details.")
    else:
        form = QuestionForm()
    return render(request, 'scraper/question_form.html', {'form': form, 'title': 'Add Question'})

@superuser_required
def edit_question_view(request, pk):
    question = get_object_or_404(Question, pk=pk)
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, "Question updated successfully!")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Error updating question. Please check details.")
    else:
        form = QuestionForm(instance=question)
    return render(request, 'scraper/question_form.html', {'form': form, 'title': 'Edit Question', 'question': question})

@superuser_required
def delete_question_view(request, pk):
    question = get_object_or_404(Question, pk=pk)
    if request.method == 'POST':
        question.delete()
        messages.success(request, "Question deleted successfully!")
        return redirect('admin_dashboard')
    return render(request, 'scraper/question_confirm_delete.html', {'question': question})

@superuser_required
def add_category_view(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Category added successfully!")
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Error adding category. Please check details.")
    else:
        form = CategoryForm()
    return render(request, 'scraper/category_form.html', {'form': form})

# --- AJAX Scraping Controls ---

@csrf_exempt
@user_passes_test(lambda u: u.is_active and u.is_superuser, login_url='login', redirect_field_name=None)
def api_scrape_trigger(request):
    """
    POST /scraper/api/scrape/trigger/
    Body: {"category_slug": "python"}
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=405)
        
    try:
        body = json.loads(request.body) if request.body else {}
        category_slug = body.get('category_slug')
    except:
        category_slug = request.POST.get('category_slug')
        
    if not category_slug:
        return JsonResponse({'error': 'category_slug is required'}, status=400)
        
    category = get_object_or_404(Category, slug=category_slug)
    
    # Trigger background scrape
    job = trigger_scraping_job(category_slug, category.name)
    
    return JsonResponse({
        'success': True,
        'job_id': job.id,
        'domain_name': category.name,
        'website_name': job.website_name,
        'status': job.status
    })

@user_passes_test(lambda u: u.is_active and u.is_superuser, login_url='login', redirect_field_name=None)
def api_scrape_status(request, job_id):
    """
    GET /scraper/api/scrape/status/<job_id>/
    Returns current status and log updates.
    """
    job = get_object_or_404(ScrapeJob, id=job_id)
    return JsonResponse({
        'job_id': job.id,
        'domain_name': job.domain_name,
        'website_name': job.website_name,
        'status': job.status,
        'total_questions_scraped': job.total_questions_scraped,
        'log_messages': job.log_messages
    })
