from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import models
from django.db.models import Count
from django.contrib.auth import logout 
from django.http import JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import RecipeForm, CommentForm, ReplyForm, ReportForm
from .models import Recipe, Comment, Tag, Favorite, Report
from django.contrib import messages

def recipe_list(request):
    # گرفتن همه دستورها
    recipes_list = Recipe.objects.all().order_by('-created_date')
    
    # ===== جستجو =====
    search_query = request.GET.get('search')
    if search_query:
        recipes_list = recipes_list.filter(
            models.Q(title__icontains=search_query) |
            models.Q(ingredients__icontains=search_query) |
            models.Q(instructions__icontains=search_query) |
            models.Q(tags__name__icontains=search_query)
        ).distinct()
    
    # ===== فیلتر بر اساس تگ =====
    tag_filter = request.GET.get('tag')
    if tag_filter:
        recipes_list = recipes_list.filter(tags__name=tag_filter)
    
    # ===== صفحه‌بندی =====
    paginator = Paginator(recipes_list, 6)
    page = request.GET.get('page')
    
    try:
        recipes = paginator.page(page)
    except PageNotAnInteger:
        recipes = paginator.page(1)
    except EmptyPage:
        recipes = paginator.page(paginator.num_pages)
    
    # ===== تگ‌های پرطرفدار =====
    popular_tags = Tag.objects.annotate(
        count=models.Count('recipe')
    ).filter(count__gt=0).order_by('-count')[:10]
    
    # ===== تعداد کل دستورها =====
    total_recipes = Recipe.objects.count()
    
    # ===== برای دیباگ (تست) =====
    print(f"🔍 جستجو: {search_query}")
    print(f"📊 تعداد نتایج: {recipes_list.count()}")
    
    return render(request, 'recipes/recipe_list.html', {
        'recipes': recipes,
        'search_query': search_query,
        'current_tag': tag_filter,
        'total_recipes': total_recipes,
        'popular_tags': popular_tags,
    })


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    comments = recipe.comments.all().order_by('-created_date')

    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, recipe=recipe).exists()

    if request.method == 'POST':
        if 'reply_to' in request.POST:
            # پاسخ به نظر
            form = ReplyForm(request.POST)
            parent_id = request.POST.get('reply_to')
            parent_comment = get_object_or_404(Comment, pk=parent_id)
            
            if form.is_valid():
                reply = form.save(commit=False)
                reply.recipe = recipe
                reply.author = request.user
                reply.parent = parent_comment
                reply.save()
                return redirect('recipe_detail', pk=recipe.pk)
        else:
            # نظر جدید
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.recipe = recipe
                comment.author = request.user
                comment.save()
                return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = CommentForm()
        reply_form = ReplyForm()
    
    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'comments': comments,
        'form': form,
        'reply_form': reply_form,
        'is_favorite': is_favorite,
    })

@login_required
def recipe_create(request):
    tags = Tag.objects.all().order_by('name')
    selected_tags = []
    
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            form.save_m2m()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm()
    
    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'tags': tags,
        'selected_tags': selected_tags
    })

def profile(request, username):
    user = get_object_or_404(User, username=username)
    user_recipes = Recipe.objects.filter(author=user).order_by('-created_date')
    # محاسبه آمار
    total_recipes = user_recipes.count()
    total_comments = Comment.objects.filter(author=user).count()
    
    # صفحه‌بندی
    paginator = Paginator(user_recipes, 5)
    page_number = request.GET.get('page')
    recipes = paginator.get_page(page_number)
    
    return render(request, 'recipes/profile.html', {
        'profile_user': user,
        'recipes': recipes,
        'total_recipes': total_recipes,
        'total_comments': total_comments,
    })

@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    
    # فقط نویسنده می‌تونه حذف کنه
    if recipe.author != request.user:
        return redirect('recipe_list')
    
    if request.method == 'POST':
        recipe.delete()
        return redirect('recipe_list')
    
    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})

@login_required
def logout_confirm(request):
    return render(request, 'registration/logout_confirm.html')

def custom_logout(request):
    logout(request)
    return redirect('recipe_list')

@login_required
def recipe_edit(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    tags = Tag.objects.all().order_by('name')
    selected_tags = recipe.tags.all()
    
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)
    
    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'recipe': recipe,
        'tags': tags,
        'selected_tags': selected_tags
    })

@login_required
def toggle_favorite(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        recipe=recipe
    )
    
    if not created:
        favorite.delete()
        is_favorite = False
    else:
        is_favorite = True
    
    return JsonResponse({
        'success': True,
        'is_favorite': is_favorite
    })

@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('recipe')
    return render(request, 'recipes/favorites.html', {'favorites': favorites})

@login_required
def add_tag(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            tag, created = Tag.objects.get_or_create(name=name)
            if created:
                messages.success(request, '✅ تگ با موفقیت اضافه شد.')
            else:
                messages.warning(request, '⚠️ این تگ قبلاً وجود دارد.')
    
    # برگشت به صفحه قبلی
    return redirect(request.META.get('HTTP_REFERER', 'recipe_list'))

def about(request):
    total_recipes = Recipe.objects.count()
    total_users = User.objects.count()
    
    return render(request, 'recipes/about.html', {
        'total_recipes': total_recipes,
        'total_users': total_users,
    })

@login_required
def report_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    
    # چک کن قبلاً گزارش داده یا نه
    if Report.objects.filter(recipe=recipe, user=request.user, is_resolved=False).exists():
        messages.warning(request, '⚠️ شما قبلاً این دستور را گزارش کرده‌اید.')
        return redirect('recipe_detail', pk=recipe.pk)
    
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.recipe = recipe
            report.user = request.user
            report.save()
            messages.success(request, '✅ گزارش شما با موفقیت ثبت شد. از شما متشکریم!')
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = ReportForm()
    
    return render(request, 'recipes/report_form.html', {
        'form': form,
        'recipe': recipe
    })

def privacy(request):
    return render(request, 'recipes/privacy.html')