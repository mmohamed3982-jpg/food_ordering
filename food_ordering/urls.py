from django.urls import path
from django.views.i18n import set_language

from . import views

app_name = 'food_ordering'

urlpatterns = [
    path('', views.home, name='home'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/update/<int:product_id>/', views.update_cart_view, name='update_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('orders/', views.my_orders_view, name='my_orders'),
    path('orders/<int:pk>/', views.order_detail_view, name='order_detail'),
    path('set-language/', set_language, name='set_language'),
    # Admin dashboard
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/categories/', views.admin_categories, name='admin_categories'),
    path('dashboard/categories/add/', views.admin_category_add, name='admin_category_add'),
    path('dashboard/categories/<int:pk>/edit/', views.admin_category_edit, name='admin_category_edit'),
    path('dashboard/categories/<int:pk>/delete/', views.admin_category_delete, name='admin_category_delete'),
    path('dashboard/products/', views.admin_products, name='admin_products'),
    path('dashboard/products/add/', views.admin_product_add, name='admin_product_add'),
    path('dashboard/products/<int:pk>/edit/', views.admin_product_edit, name='admin_product_edit'),
    path('dashboard/products/<int:pk>/delete/', views.admin_product_delete, name='admin_product_delete'),
    path('dashboard/orders/', views.admin_orders, name='admin_orders'),
    path('dashboard/orders/<int:pk>/status/', views.admin_order_update_status, name='admin_order_status'),
]
