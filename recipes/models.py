# recipes/models.py
from django.db import models
from django.contrib.auth.models import User

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='نام تگ')
    
    class Meta:
        verbose_name = 'تگ'
        verbose_name_plural = 'تگ‌ها'  # ← این خط رو اضافه کن
    
    def __str__(self):
        return self.name


class Recipe(models.Model):
    title = models.CharField(max_length=200, verbose_name='عنوان')
    ingredients = models.TextField(verbose_name='مواد اولیه')
    instructions = models.TextField(verbose_name='طرز تهیه')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='نویسنده')
    image = models.ImageField(upload_to='recipes/', blank=True, null=True, verbose_name='عکس غذا')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ ویرایش')
    tags = models.ManyToManyField(Tag, blank=True, verbose_name='تگ‌ها')
    
    class Meta:
        verbose_name = 'دستور پخت'
        verbose_name_plural = 'دستورهای پخت'  # ← این خط رو اضافه کن
    
    def __str__(self):
        return self.title


class Comment(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='comments', verbose_name='دستور')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='نویسنده')
    text = models.TextField(verbose_name='متن نظر')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='پاسخ به')
    
    class Meta:
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'  # ← این خط رو اضافه کن
    
    def __str__(self):
        return f'نظر {self.author} روی {self.recipe}'


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name='کاربر')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favorited_by', verbose_name='دستور')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')
    
    class Meta:
        verbose_name = 'علاقه‌مندی'
        verbose_name_plural = 'علاقه‌مندی‌ها'  # ← این خط رو اضافه کن
        unique_together = ['user', 'recipe']
    
    def __str__(self):
        return f'{self.user} - {self.recipe}'


class Report(models.Model):
    REPORT_TYPES = [
        ('spam', 'هرزنامه'),
        ('inappropriate', 'محتوای نامناسب'),
        ('wrong_info', 'اطلاعات اشتباه'),
        ('duplicate', 'تکراری'),
        ('other', 'سایر'),
    ]
    
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='reports', verbose_name='دستور')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='گزارش‌دهنده')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES, verbose_name='نوع گزارش')
    description = models.TextField(verbose_name='توضیحات')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')
    is_resolved = models.BooleanField(default=False, verbose_name='بررسی شده')
    
    class Meta:
        verbose_name = 'گزارش'
        verbose_name_plural = 'گزارش‌ها'  # ← این خط رو اضافه کن
    
    def __str__(self):
        return f'گزارش {self.recipe}'