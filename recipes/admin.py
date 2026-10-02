# recipes/admin.py
from django.contrib import admin
from .models import Tag, Recipe, Comment, Favorite, Report
from django.db.models import Count, Avg
from django.utils.html import format_html
from django.contrib.auth.models import User

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'recipe_count']
    search_fields = ['name']
    list_per_page = 20
    
    def recipe_count(self, obj):
        return obj.recipe_set.count()
    recipe_count.short_description = 'تعداد دستورها'


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'author_display', 'created_date', 
        'comments_count', 'favorites_count', 'tags_display'
    ]
    list_filter = ['tags', 'created_date', 'author']
    search_fields = ['title', 'ingredients', 'instructions']
    readonly_fields = ['created_date', 'updated_date', 'image_preview']
    filter_horizontal = ['tags']
    date_hierarchy = 'created_date'
    list_per_page = 15
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('title', 'author', 'image', 'image_preview')
        }),
        ('مواد و طرز تهیه', {
            'fields': ('ingredients', 'instructions'),
            'classes': ('wide',)
        }),
        ('دسته‌بندی', {
            'fields': ('tags',),
            'classes': ('wide',)
        }),
        ('تاریخ‌ها', {
            'fields': ('created_date', 'updated_date'),
            'classes': ('collapse',)
        }),
    )
    
    def author_display(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>@{}</small>',
            obj.author.get_full_name() or obj.author.username,
            obj.author.username
        )
    author_display.short_description = 'نویسنده'
    
    def comments_count(self, obj):
        return format_html(
            '<span class="badge bg-success">{}</span>',
            obj.comments.count()
        )
    comments_count.short_description = 'نظرات'
    
    def favorites_count(self, obj):
        return format_html(
            '<span class="badge bg-danger">{}</span>',
            obj.favorited_by.count()
        )
    favorites_count.short_description = 'علاقه‌مندی'
    
    def tags_display(self, obj):
        tags = obj.tags.all()[:3]
        return format_html(
            ' '.join([f'<span class="badge bg-info">{tag.name}</span>' for tag in tags])
        )
    tags_display.short_description = 'تگ‌ها'
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 200px; border-radius: 10px;" />',
                obj.image.url
            )
        return 'بدون تصویر'
    image_preview.short_description = 'پیش‌نمایش'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['recipe_link', 'author', 'short_text', 'created_date', 'has_reply']
    list_filter = ['created_date', 'author']
    search_fields = ['text', 'author__username']
    date_hierarchy = 'created_date'
    list_per_page = 20
    
    def recipe_link(self, obj):
        return format_html('<a href="/admin/recipes/recipe/{}/change/">{}</a>',
                           obj.recipe.id, obj.recipe.title)
    recipe_link.short_description = 'دستور'
    
    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'متن'
    
    def has_reply(self, obj):
        return obj.replies.count() > 0
    has_reply.boolean = True
    has_reply.short_description = 'پاسخ دارد'


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipe_link', 'created_date']
    list_filter = ['created_date']
    search_fields = ['user__username', 'recipe__title']
    list_per_page = 20
    
    def recipe_link(self, obj):
        return format_html('<a href="/admin/recipes/recipe/{}/change/">{}</a>',
                           obj.recipe.id, obj.recipe.title)
    recipe_link.short_description = 'دستور'


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['recipe_link', 'user', 'report_type', 'created_date', 'is_resolved']
    list_filter = ['report_type', 'is_resolved', 'created_date']
    search_fields = ['description', 'user__username']
    actions = ['mark_as_resolved']
    
    def recipe_link(self, obj):
        return format_html('<a href="/admin/recipes/recipe/{}/change/">{}</a>',
                           obj.recipe.id, obj.recipe.title)
    recipe_link.short_description = 'دستور'
    
    def mark_as_resolved(self, request, queryset):
        queryset.update(is_resolved=True)
        self.message_user(request, f'{queryset.count()} گزارش بررسی شد.')
    mark_as_resolved.short_description = 'علامت‌گذاری به عنوان بررسی شده'