from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from food_ordering.admin.forms import CategoryForm, ProductForm
from food_ordering.models import Category, Order, Product
from food_ordering.utils import staff_required


@user_passes_test(staff_required)
def dashboard(request):
    orders = Order.objects.select_related('user').prefetch_related('items')[:20]
    stats = {
        'total_orders': Order.objects.count(),
        'pending_orders': Order.objects.filter(status=Order.Status.PENDING).count(),
        'total_revenue': Order.objects.exclude(
            status=Order.Status.CANCELLED
        ).aggregate(s=Sum('total'))['s'] or Decimal('0'),
        'products_count': Product.objects.count(),
        'categories_count': Category.objects.count(),
    }
    return render(request, 'food_ordering/admin/dashboard.html', {
        'orders': orders,
        'stats': stats,
        'admin_section': 'overview',
    })


@user_passes_test(staff_required)
def products(request):
    products_qs = Product.objects.select_related('category').all()
    return render(request, 'food_ordering/admin/products.html', {
        'products': products_qs,
        'admin_section': 'products',
    })


@user_passes_test(staff_required)
def categories(request):
    categories_qs = Category.objects.all().order_by('name_en')
    for cat in categories_qs:
        cat.product_count = cat.products.count()
    return render(request, 'food_ordering/admin/categories.html', {
        'categories': categories_qs,
        'admin_section': 'categories',
    })


@user_passes_test(staff_required)
def category_add(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Category added successfully.'))
            return redirect('food_ordering:admin_categories')
    else:
        form = CategoryForm()
    return render(request, 'food_ordering/admin/category_form.html', {
        'form': form,
        'title': _('Add Category'),
        'admin_section': 'categories',
    })


@user_passes_test(staff_required)
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, _('Category updated successfully.'))
            return redirect('food_ordering:admin_categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'food_ordering/admin/category_form.html', {
        'form': form,
        'title': _('Edit Category'),
        'category': category,
        'admin_section': 'categories',
    })


@user_passes_test(staff_required)
@require_POST
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if category.products.exists():
        messages.error(
            request,
            _('Cannot delete category with products. Remove or reassign products first.'),
        )
    else:
        category.delete()
        messages.success(request, _('Category deleted.'))
    return redirect('food_ordering:admin_categories')


@user_passes_test(staff_required)
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Product added successfully.'))
            return redirect('food_ordering:admin_products')
    else:
        form = ProductForm()
    return render(request, 'food_ordering/admin/product_form.html', {
        'form': form,
        'title': _('Add Product'),
        'admin_section': 'products',
    })


@user_passes_test(staff_required)
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, _('Product updated successfully.'))
            return redirect('food_ordering:admin_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'food_ordering/admin/product_form.html', {
        'form': form,
        'title': _('Edit Product'),
        'product': product,
        'admin_section': 'products',
    })


@user_passes_test(staff_required)
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, _('Product deleted.'))
    return redirect('food_ordering:admin_products')


@user_passes_test(staff_required)
def orders(request):
    status_filter = request.GET.get('status', '')
    orders_qs = Order.objects.select_related('user').prefetch_related('items')
    if status_filter:
        orders_qs = orders_qs.filter(status=status_filter)
    return render(request, 'food_ordering/admin/orders.html', {
        'orders': orders_qs,
        'status_filter': status_filter,
        'status_choices': Order.Status.choices,
        'admin_section': 'orders',
    })


@user_passes_test(staff_required)
@require_POST
def order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')
    if new_status in dict(Order.Status.choices):
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        messages.success(request, _('Order #%(id)s status updated.') % {'id': order.pk})
    return redirect('food_ordering:admin_orders')
