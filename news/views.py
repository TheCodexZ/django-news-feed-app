import hashlib
import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone

from .forms import CommentForm, ProfileUpdateForm, SignupForm
from .models import Article, Category, Comment, Like, UserProfile


# ------- NewsAPI helpers --------

# NewsAPI topic keywords
CATEGORY_QUERY_MAP = {
    'technology':    'technology',
    'business':      'business',
    'sports':        'sports',
    'entertainment': 'entertainment',
    'politics':      'politics',
    'health':        'health',
    'science':       'science',
}


def _fetch_and_store_news(category_slugs, page_size=30):
 
    api_key = getattr(settings, 'NEWS_API_KEY', '').strip()
    if not api_key:
        return  # no key – rely on seeded/admin data only

    for slug in category_slugs:
        query = CATEGORY_QUERY_MAP.get(slug)
        if not query:
            continue
        try:
            cat_obj = Category.objects.filter(slug=slug).first()
            resp = requests.get(
                'https://newsapi.org/v2/everything',
                params={
                    'q': query,
                    'language': 'en',
                    'sortBy': 'publishedAt',
                    'pageSize': page_size,
                    'apiKey': api_key,
                },
                timeout=8,
            )
            if resp.status_code != 200:
                continue
            data = resp.json()
            for item in data.get('articles', []):
                title = (item.get('title') or '').strip()
                if not title or title == '[Removed]':
                    continue
                # stable unique id from title + source
                raw_id = f"{title}|{item.get('source', {}).get('name', '')}"
                api_id = hashlib.md5(raw_id.encode()).hexdigest()

                if Article.objects.filter(api_id=api_id).exists():
                    continue

                pub_raw = item.get('publishedAt')
                try:
                    from django.utils.dateparse import parse_datetime
                    pub_dt = parse_datetime(pub_raw) if pub_raw else timezone.now()
                except Exception:
                    pub_dt = timezone.now()

                Article.objects.create(
                    title=title[:400],
                    description=(item.get('description') or '')[:2000],
                    content=(item.get('content') or ''),
                    image_url=(item.get('urlToImage') or '')[:600],
                    source=(item.get('source', {}).get('name') or '')[:200],
                    source_url=(item.get('url') or '')[:600],
                    category=cat_obj,
                    published_at=pub_dt,
                    is_published=True,
                    api_id=api_id,
                )
        except Exception:
            pass  # network errors must not crash the site



# ----- Public views -------

def landing(request):
    if request.user.is_authenticated:
        return redirect('feed')
    return render(request, 'news/landing.html')


def category_select(request):
    # fatching all category
    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':
        selected = request.POST.getlist('categories')
        if not selected:
            messages.error(request, 'Please select at least one category.')
            return render(request, 'news/category_select.html', {'categories': categories})

        request.session['selected_categories'] = selected

        # Optionally fetch live news for the selected categories straight away
        _fetch_and_store_news(selected)

        return redirect('feed')

    return render(request, 'news/category_select.html', {'categories': categories})


def feed(request):
    selected_slugs  = request.session.get('selected_categories', [])
    search_query    = request.GET.get('q', '').strip()
    category_filter = request.GET.get('category', '').strip()

    # If a category filter is applied via URL, also try to fetch fresh news
    if category_filter:
        _fetch_and_store_news([category_filter])
    elif selected_slugs and not search_query:
        _fetch_and_store_news(selected_slugs)

    qs = Article.objects.filter(is_published=True).select_related('category', 'author')

    if search_query:
        qs = qs.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(source__icontains=search_query)
        )
    elif category_filter:
        qs = qs.filter(category__slug=category_filter)
    elif selected_slugs:
        qs = qs.filter(category__slug__in=selected_slugs)

    qs = qs.order_by('-published_at')

    paginator  = Paginator(qs, 9)
    page_obj   = paginator.get_page(request.GET.get('page'))

    liked_ids = set()
    if request.user.is_authenticated:
        liked_ids = set(
            Like.objects.filter(user=request.user).values_list('article_id', flat=True)
        )

    return render(request, 'news/feed.html', {
        'page_obj':       page_obj,
        'liked_ids':      liked_ids,
        'search_query':   search_query,
        'category_filter': category_filter,
        'selected_slugs': selected_slugs,
    })


def article_detail(request, slug):
    article      = get_object_or_404(Article, slug=slug, is_published=True)
    comments     = article.comments.select_related('user').all()
    comment_form = CommentForm()
    is_liked     = (
        request.user.is_authenticated
        and Like.objects.filter(article=article, user=request.user).exists()
    )

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to post a comment.')
            return redirect('login')
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.article = article
            c.user    = request.user
            c.save()
            messages.success(request, 'Comment posted!')
            return redirect('article_detail', slug=slug)

    related = Article.objects.filter(
        category=article.category, is_published=True
    ).exclude(pk=article.pk)[:3]

    return render(request, 'news/article_detail.html', {
        'article':      article,
        'comments':     comments,
        'comment_form': comment_form,
        'is_liked':     is_liked,
        'related':      related,
    })



# ------- AJAX endpoints -----------

#for like
@require_POST
def toggle_like(request, article_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'login_required'}, status=401)
    article = get_object_or_404(Article, id=article_id)
    like, created = Like.objects.get_or_create(article=article, user=request.user)
    if not created:
        like.delete()
    return JsonResponse({'liked': created, 'count': article.like_count})

#for comment
@require_POST
def post_comment(request, article_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'login_required'}, status=401)
    article = get_object_or_404(Article, id=article_id)
    text = request.POST.get('text', '').strip()
    if not text:
        return JsonResponse({'error': 'Empty comment'}, status=400)
    comment = Comment.objects.create(article=article, user=request.user, text=text)
    return JsonResponse({
        'id':         comment.id,
        'username':   comment.user.username,
        'text':       comment.text,
        'created_at': comment.created_at.strftime('%b %d, %Y'),
        'count':      article.comment_count,
    })



# --------- Auth ---------

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('feed')
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        UserProfile.objects.get_or_create(user=user)
        login(request, user)
        messages.success(request, f'Welcome to getUpdated, {user.username}!')
        return redirect('category_select')
    return render(request, 'news/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('feed')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get('next', 'feed'))
        messages.error(request, 'Invalid username or password.')
    return render(request, 'news/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('landing')


# ------- Settings / Profile ---------

@login_required
def settings_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name  = form.cleaned_data.get('last_name', '')
            request.user.email      = form.cleaned_data.get('email', '')
            request.user.save()
            form.save()
            selected = list(
                form.cleaned_data['preferred_categories'].values_list('slug', flat=True)
            )
            request.session['selected_categories'] = selected
            messages.success(request, 'Profile updated!')
            return redirect('settings')
    else:
        form = ProfileUpdateForm(instance=profile, user=request.user)
    return render(request, 'news/settings.html', {'form': form, 'profile': profile})
