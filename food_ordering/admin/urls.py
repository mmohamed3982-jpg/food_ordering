from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='admin_dashboard'),
    path('categories/', views.categories, name='admin_categories'),
    path('categories/add/', views.category_add, name='admin_category_add'),
    path('categories/<int:pk>/edit/', views.category_edit, name='admin_category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='admin_category_delete'),
    path('products/', views.products, name='admin_products'),
    path('products/add/', views.product_add, name='admin_product_add'),
    path('products/<int:pk>/edit/', views.product_edit, name='admin_product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='admin_product_delete'),
    path('orders/', views.orders, name='admin_orders'),
    path('orders/<int:pk>/status/', views.order_update_status, name='admin_order_status'),
]
