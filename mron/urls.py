# project/urls.py (or your main urls where you included app1 views)
from django.contrib import admin
from django.urls import path
from app1 import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('check-auth/', views.check_auth, name='check_auth'),

    # Wellness features
    path('meditation/', views.meditation, name='meditation'),
    path('breathing/', views.breathing, name='breathing'),
    path('yoga/', views.yoga, name='yoga'),
    path('progress/', views.progress, name='progress'),
    path('free-time/', views.free_time, name='free_time'),

    # New endpoints
    path('save-analysis/', views.save_analysis, name='save_analysis'),
   path('user-analyses/', views.user_analyses, name='user_analyses'),
 
    path('api/diary/', views.diary_entries, name='diary_entries'),


]
