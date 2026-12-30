from django.urls import path

from . import views

urlpatterns = [
    path('sw.js', views.service_worker, name='sw'),
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('plans/new/', views.plan_new, name='plan_new'),
    path('plans/<int:pk>/', views.plan_detail, name='plan_detail'),
    path('plans/<int:pk>/delete/', views.plan_delete, name='plan_delete'),
    path('plans/<int:pk>/log/', views.plan_log_meal, name='plan_log_meal'),
    path('track/', views.tracker, name='tracker'),
    path('track/<int:pk>/delete/', views.log_delete, name='log_delete'),
    path('foods/', views.my_foods, name='my_foods'),
    path('foods/<int:pk>/delete/', views.food_delete, name='food_delete'),
]
