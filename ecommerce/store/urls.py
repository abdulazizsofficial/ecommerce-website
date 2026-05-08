from django.urls import path

from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('categories/', views.categories, name='categories'),
    path('products/manage/', views.manage_products, name='manage_products'),
    path('products/', views.browse_products, name='browse_products'),
    path('orders/new/', views.create_order, name='create_order'),
    path('reviews/new/', views.create_review, name='create_review'),
]
