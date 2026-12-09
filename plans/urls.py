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
]
