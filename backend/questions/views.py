from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db.models import Q, Count
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
import json

from questions.models import Category, Question
from accounts.models import UserBookmark

def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    question_list = Question.objects.filter(domain=category)

    # 1. Search filter
    search_query = request.GET.get('search', '').strip()
    if search_query:
        question_list = question_list.filter(
            Q(question_text__icontains=search_query) |
            Q(answer__icontains=search_query) |
            Q(tags__icontains=search_query)
        )

    # 2. Difficulty filter
    difficulty = request.GET.get('difficulty', '').strip()
    if difficulty in ['Easy', 'Medium', 'Hard']:
        question_list = question_list.filter(difficulty=difficulty)

    # 3. Tag filter
    tag_query = request.GET.get('tag', '').strip()
    if tag_query:
        question_list = question_list.filter(tags__icontains=tag_query)

    # 4. Sorting
    sort_by = request.GET.get('sort', 'newest').strip()
    if sort_by == 'oldest':
        question_list = question_list.order_by('created_at')
    elif sort_by == 'most_viewed':
        question_list = question_list.order_by('-view_count')
    elif sort_by == 'difficulty':
        # Custom ordering: Easy -> Medium -> Hard
        # SQLite doesn't have native FIELD order, so we can use case/when or ordering
        question_list = question_list.order_by('difficulty', '-created_at')
    else:  # newest
        question_list = question_list.order_by('-created_at')

    # Get distinct tags for filter sidebar
    # We can fetch tag values, split them, and count
    all_tags = []
    for tags_str in Question.objects.filter(domain=category).values_list('tags', flat=True):
        if tags_str:
            all_tags.extend([t.strip() for t in tags_str.split(',') if t.strip()])
    # Unique sorted list of tags
    unique_tags = sorted(list(set(all_tags)))[:15] # limit to top 15 tags

    # Pagination
    paginator = Paginator(question_list, 10) # 10 questions per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get user bookmarks
    user_bookmarks = set()
    if request.user.is_authenticated:
        user_bookmarks = set(UserBookmark.objects.filter(user=request.user).values_list('question_id', flat=True))

    context = {
        'category': category,
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_difficulty': difficulty,
        'selected_tag': tag_query,
        'selected_sort': sort_by,
        'unique_tags': unique_tags,
        'user_bookmarks': user_bookmarks,
        'total_count': question_list.count(),
    }
    return render(request, 'questions/category_detail.html', context)

def question_detail_view(request, pk):
    question = get_object_or_404(Question.objects.select_related('domain'), pk=pk)
    
    # Increment view count
    question.view_count += 1
    question.save()

    # Previous and Next Questions in the same domain
    domain_questions = Question.objects.filter(domain=question.domain).order_by('id')
    
    prev_question = domain_questions.filter(id__lt=question.id).last()
    next_question = domain_questions.filter(id__gt=question.id).first()

    # Similar questions based on category and overlapping tags
    # Fetch questions from same category, exclude current
    similar_questions = Question.objects.filter(domain=question.domain).exclude(id=question.id)
    
    # Overlapping tags ranking if tags exist
    tag_list = question.tag_list
    if tag_list:
        q_filter = Q()
        for tag in tag_list:
            q_filter |= Q(tags__icontains=tag)
        similar_questions = similar_questions.filter(q_filter)
        
    similar_questions = similar_questions.order_by('-view_count')[:4]

    # Check if bookmarked
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = UserBookmark.objects.filter(user=request.user, question=question).exists()

    context = {
        'question': question,
        'prev_question': prev_question,
        'next_question': next_question,
        'similar_questions': similar_questions,
        'is_bookmarked': is_bookmarked,
    }
    return render(request, 'questions/question_detail.html', context)

# --- API ENDPOINTS ---

def api_questions(request):
    """
    GET /api/questions/
    Optional params: category_id, difficulty, search
    """
    category_id = request.GET.get('category_id')
    difficulty = request.GET.get('difficulty')
    search = request.GET.get('search')
    
    qs = Question.objects.select_related('domain').all()
    if category_id:
        qs = qs.filter(domain_id=category_id)
    if difficulty:
        qs = qs.filter(difficulty=difficulty)
    if search:
        qs = qs.filter(Q(question_text__icontains=search) | Q(answer__icontains=search))
        
    data = []
    for q in qs[:50]: # limit to 50
        data.append({
            'id': q.id,
            'question_text': q.question_text,
            'answer': q.answer,
            'difficulty': q.difficulty,
            'category': q.domain.name,
            'tags': q.tags,
            'source': q.source_website,
            'view_count': q.view_count,
        })
    return JsonResponse({'questions': data})

def api_category(request):
    """
    GET /api/category/
    """
    categories = Category.objects.annotate(q_count=Count('questions'))
    data = [{
        'id': c.id,
        'name': c.name,
        'slug': c.slug,
        'description': c.description,
        'question_count': c.q_count
    } for c in categories]
    return JsonResponse({'categories': data})

def api_search(request):
    """
    GET /api/search/?q=<query>
    Fast live search for suggestions
    """
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})
        
    results = Question.objects.select_related('domain').filter(
        Q(question_text__icontains=query) |
        Q(tags__icontains=query) |
        Q(domain__name__icontains=query)
    ).order_by('-view_count')[:10]
    
    data = []
    for r in results:
        data.append({
            'id': r.id,
            'question_text': r.question_text[:100] + ('...' if len(r.question_text) > 100 else ''),
            'difficulty': r.difficulty,
            'category': r.domain.name,
            'category_slug': r.domain.slug,
            'url': f"/question/{r.id}/"
        })
    return JsonResponse({'results': data})

@csrf_exempt
def api_bookmarks(request):
    """
    GET /api/bookmarks/ (Auth required) - List bookmarks
    POST /api/bookmarks/ (Auth required) - Toggle bookmark for question_id
    """
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
        
    if request.method == 'GET':
        bookmarks = UserBookmark.objects.filter(user=request.user).select_related('question')
        data = [{
            'id': b.id,
            'question_id': b.question.id,
            'question_text': b.question.question_text,
            'difficulty': b.question.difficulty,
            'category': b.question.domain.name
        } for b in bookmarks]
        return JsonResponse({'bookmarks': data})
        
    elif request.method == 'POST':
        try:
            body = json.loads(request.body)
            question_id = body.get('question_id')
        except:
            question_id = request.POST.get('question_id')
            
        if not question_id:
            return JsonResponse({'error': 'question_id is required'}, status=400)
            
        question = get_object_or_404(Question, id=question_id)
        bookmark_record = UserBookmark.objects.filter(user=request.user, question=question)
        
        if bookmark_record.exists():
            bookmark_record.delete()
            is_bookmarked = False
            message = "Bookmark removed."
        else:
            UserBookmark.objects.create(user=request.user, question=question)
            is_bookmarked = True
            message = "Bookmark added."
            
        return JsonResponse({
            'success': True,
            'is_bookmarked': is_bookmarked,
            'message': message
        })
        
    return JsonResponse({'error': 'Method not allowed'}, status=405)
