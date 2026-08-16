from django import forms
from .models import Recipe, Comment, Tag, Report

class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ['title', 'ingredients', 'instructions', 'image', 'tags']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'عنوان دستور'}),
            'ingredients': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 8, 
                'placeholder': 'آرد - ۲ پیمانه\nتخم‌مرغ - ۲ عدد\nشکر - ۱ پیمانه\n...'
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 8, 
                'placeholder': 'مرحله ۱: ...\nمرحله ۲: ...\nمرحله ۳: ...'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'tags': forms.CheckboxSelectMultiple(),
        }
        labels = {
            'title': 'عنوان',
            'ingredients': '🥘 مواد اولیه',
            'instructions': '👨‍🍳 طرز تهیه',
            'image': 'عکس غذا',
            'tags': 'تگ‌ها',
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'نظر خود را بنویسید...'
            }),
        }
        labels = {
            'text': 'نظر'
        }

class ReplyForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'پاسخ خود را بنویسید...'
            }),
        }

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['report_type', 'description']
        widgets = {
            'report_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'لطفاً مشکل را توضیح دهید...'
            }),
        }
        labels = {
            'report_type': 'نوع مشکل',
            'description': 'توضیحات',
        }