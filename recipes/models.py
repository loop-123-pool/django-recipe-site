from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name

class Recipe(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="مواد اولیه و روش پخت")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='recipes/', blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    tags = models.ManyToManyField(Tag, blank=True)
    ingredients = models.TextField(help_text="مواد اولیه - هر مورد در یک خط") 
    instructions = models.TextField(help_text="طرز تهیه - هر مرحله در یک خط")  
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('recipe_detail', kwargs={'pk': self.pk})

class Comment(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    
    def __str__(self):
        return f'Comment by {self.author} on {self.recipe}'

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favorited_by')
    created_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'recipe']
    
class Report(models.Model):
    REPORT_TYPES = [
        ('spam', 'هرزنامه'),
        ('inappropriate', 'محتوای نامناسب'),
        ('wrong_info', 'اطلاعات اشتباه'),
        ('other', 'سایر')
    ]
    
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='reports')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)


class Report(models.Model):
    REPORT_TYPES = [
        ('spam', 'هرزنامه'),
        ('inappropriate', 'محتوای نامناسب'),
        ('wrong_info', 'اطلاعات اشتباه'),
        ('duplicate', 'تکراری'),
        ('other', 'سایر'),
    ]
    
    recipe = models.ForeignKey('Recipe', on_delete=models.CASCADE, related_name='reports')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)
    
    def __str__(self):
        return f'{self.user} - {self.recipe} - {self.report_type}'