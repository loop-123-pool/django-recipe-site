from django.urls import path
from . import views

urlpatterns = [
    path('', views.recipe_list, name='recipe_list'),
    path('recipe/<int:pk>/', views.recipe_detail, name='recipe_detail'),
    path('recipe/new/', views.recipe_create, name='recipe_create'),
    path('recipe/<int:pk>/edit/', views.recipe_edit, name='recipe_edit'),
    path('recipe/<int:pk>/delete/', views.recipe_delete, name='recipe_delete'),
    path('profile/<str:username>/', views.profile, name='profile'),
    path('logout/', views.custom_logout, name='logout'),
    path('logout/confirm/', views.logout_confirm, name='logout_confirm'),
    path('favorites/', views.favorites_list, name='favorites_list'),
    path('recipe/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('add-tag/', views.add_tag, name='add_tag'),
    path('about/', views.about, name='about'),
    path('recipe/<int:pk>/report/', views.report_recipe, name='report_recipe'),
    path('privacy/', views.privacy, name='privacy'),
]