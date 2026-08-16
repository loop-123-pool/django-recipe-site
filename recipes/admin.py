from django.contrib import admin
from .models import Tag, Recipe, Comment, Favorite
from django.contrib.admin import AdminSite
from django.db.models import Count, Avg
from django.contrib.auth.models import User

# ===== اولین ثبت: فقط با @admin.register =====
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

# ===== کلاس RecipeAdmin (فقط یک بار) =====
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'comments_count', 'favorites_count', 'created_date']
    list_filter = ['tags', 'created_date', 'author']
    search_fields = ['title', 'content']
    readonly_fields = ['created_date', 'updated_date']
    filter_horizontal = ['tags']
    date_hierarchy = 'created_date'
    
    def comments_count(self, obj):
        return obj.comments.count()
    comments_count.short_description = 'تعداد نظرات'
    
    def favorites_count(self, obj):
        return obj.favorited_by.count()
    favorites_count.short_description = 'تعداد علاقه‌مندی‌ها'
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('title', 'author', 'content', 'image')
        }),
        ('آمار و امتیازات', {
            'fields': ('rating', 'total_ratings'),
            'classes': ('collapse',)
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

# ===== کلاس CommentAdmin =====
class CommentAdmin(admin.ModelAdmin):
    list_display = ['recipe', 'author', 'short_text', 'created_date', 'has_replies']
    list_filter = ['created_date', 'author']
    search_fields = ['text', 'author__username', 'recipe__title']
    actions = ['delete_selected_comments']
    
    def short_text(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    short_text.short_description = 'متن نظر'
    
    def has_replies(self, obj):
        return hasattr(obj, 'replies') and obj.replies.count() > 0
    has_replies.short_description = 'پاسخ دارد'
    has_replies.boolean = True
    
    def delete_selected_comments(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} نظر با موفقیت حذف شدند.')
    delete_selected_comments.short_description = 'حذف نظرات انتخاب شده'


# ===== کلاس FavoriteAdmin =====   
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipe', 'created_date']
    list_filter = ['created_date']
    search_fields = ['user__username', 'recipe__title']

# ===== ثبت مدل‌ها (فقط یک بار) =====
admin.site.register(Recipe, RecipeAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(Favorite, FavoriteAdmin)

# ===== پنل مدیریت اختصاصی (اختیاری) =====
class MyAdminSite(AdminSite):
    site_header = 'پنل مدیریت سایت دستورپخت'
    site_title = 'دستورپخت'
    index_title = 'داشبورد مدیریت'
    
    def get_app_list(self, request):
        app_list = super().get_app_list(request)
        
        # آمار کلی
        stats = {
            'total_recipes': Recipe.objects.count(),
            'total_users': User.objects.count(),
            'total_comments': Comment.objects.count(),
            'total_favorites': Favorite.objects.count(),
            'avg_rating': Recipe.objects.filter(total_ratings__gt=0).aggregate(Avg('rating'))['rating__avg'] or 0,
        }
        
        # اضافه کردن به context
        for app in app_list:
            if app['app_label'] == 'recipes':
                app['stats'] = stats
                
        return app_list