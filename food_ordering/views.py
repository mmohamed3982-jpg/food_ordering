from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.management import call_command
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from . import cart as cart_utils
from .forms import CategoryForm, CheckoutForm, LoginForm, ProductForm, RegisterForm
from .models import Category, Order, OrderItem, Product


def get_lang(request):
    return translation.get_language() or 'en'


def ensure_sample_menu_data():
    """Load demo menu if the database is empty (first run / fresh clone)."""
    if Category.objects.exists():
        return
    call_command('seed_data', verbosity=0)


def home(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('food_ordering:admin_dashboard')

    ensure_sample_menu_data()

    lang = get_lang(request)
    category_slug = request.GET.get('category', '').strip()
    search_q = request.GET.get('q', '').strip()

    products_qs = Product.objects.filter(is_available=True).select_related('category')
    if category_slug:
        products_qs = products_qs.filter(category__slug=category_slug)
    if search_q:
        products_qs = products_qs.filter(
            Q(name_en__icontains=search_q)
            | Q(name_ar__icontains=search_q)
            | Q(description_en__icontains=search_q)
            | Q(description_ar__icontains=search_q)
            | Q(category__name_en__icontains=search_q)
            | Q(category__name_ar__icontains=search_q)
        )

    products = list(products_qs.order_by('category_id', 'name_en'))
    all_categories = list(Category.objects.all().order_by('name_en'))

    categories_to_show = all_categories
    if category_slug:
        categories_to_show = [c for c in all_categories if c.slug == category_slug]

    menu_sections = []
    for cat in categories_to_show:
        cat_products = [p for p in products if p.category_id == cat.id]
        if cat_products:
            menu_sections.append({'category': cat, 'products': cat_products})

    return render(request, 'food_ordering/menu.html', {
        'menu_sections': menu_sections,
        'all_categories': all_categories,
        'category_slug': category_slug,
        'search_q': search_q,
        'result_count': len(products),
        'lang': lang,
    })


@require_POST
def add_to_cart_view(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_available=True)
    qty = int(request.POST.get('quantity', 1))
    cart_utils.add_to_cart(request.session, product.id, max(1, qty))
    messages.success(request, _('%(name)s added to cart.') % {'name': product.get_name(get_lang(request))})
    return redirect('food_ordering:cart')


@login_required
def cart_view(request):
    lang = get_lang(request)
    items, total = cart_utils.get_cart_items(request.session, lang)
    return render(request, 'food_ordering/cart.html', {
        'items': items,
        'total': total,
        'lang': lang,
    })


@require_POST
@login_required
def update_cart_view(request, product_id):
    qty = int(request.POST.get('quantity', 1))
    cart_utils.update_cart_item(request.session, product_id, qty)
    return redirect('food_ordering:cart')


@require_POST
@login_required
def remove_from_cart_view(request, product_id):
    cart_utils.remove_from_cart(request.session, product_id)
    messages.info(request, _('Item removed from cart.'))
    return redirect('food_ordering:cart')


@login_required
def checkout_view(request):
    lang = get_lang(request)
    items, total = cart_utils.get_cart_items(request.session, lang)
    if not items:
        messages.warning(request, _('Your cart is empty.'))
        return redirect('food_ordering:home')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user,
                payment_method=form.cleaned_data['payment_method'],
                delivery_address=form.cleaned_data['delivery_address'],
                phone=form.cleaned_data['phone'],
                notes=form.cleaned_data.get('notes', ''),
                total=total,
                payment_status=(
                    Order.PaymentStatus.PAID
                    if form.cleaned_data['payment_method'] == Order.PaymentMethod.ONLINE
                    else Order.PaymentStatus.PENDING
                ),
            )
            for item in items:
                p = item['product']
                OrderItem.objects.create(
                    order=order,
                    product=p,
                    product_name=p.get_name(lang),
                    quantity=item['quantity'],
                    unit_price=p.price,
                )
            if form.cleaned_data['payment_method'] == Order.PaymentMethod.ONLINE:
                order.status = Order.Status.CONFIRMED
                order.save(update_fields=['status'])

            cart_utils.clear_cart(request.session)
            messages.success(request, _('Order placed successfully! Order #%(id)s') % {'id': order.pk})
            return redirect('food_ordering:order_detail', pk=order.pk)
    else:
        form = CheckoutForm()

    return render(request, 'food_ordering/checkout.html', {
        'form': form,
        'items': items,
        'total': total,
        'lang': lang,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('food_ordering:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Welcome! Your account has been created.'))
            return redirect('food_ordering:home')
    else:
        form = RegisterForm()
    return render(request, 'food_ordering/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('food_ordering:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, _('Welcome back!'))
            next_url = request.GET.get('next')
            user = form.get_user()
            if not next_url:
                next_url = (
                    reverse('food_ordering:admin_dashboard')
                    if user.is_staff
                    else reverse('food_ordering:home')
                )
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'food_ordering/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, _('You have been logged out.'))
    return redirect('food_ordering:home')


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'food_ordering/my_orders.html', {'orders': orders})


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'food_ordering/order_detail.html', {'order': order})


def staff_required(user):
    return user.is_staff


@user_passes_test(staff_required)
def admin_dashboard(request):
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
def admin_products(request):
    products = Product.objects.select_related('category').all()
    return render(request, 'food_ordering/admin/products.html', {
        'products': products,
        'admin_section': 'products',
    })


@user_passes_test(staff_required)
def admin_categories(request):
    categories = Category.objects.all().order_by('name_en')
    for cat in categories:
        cat.product_count = cat.products.count()
    return render(request, 'food_ordering/admin/categories.html', {
        'categories': categories,
        'admin_section': 'categories',
    })


@user_passes_test(staff_required)
def admin_category_add(request):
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
def admin_category_edit(request, pk):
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
def admin_category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if category.products.exists():
        messages.error(request, _('Cannot delete category with products. Remove or reassign products first.'))
    else:
        category.delete()
        messages.success(request, _('Category deleted.'))
    return redirect('food_ordering:admin_categories')


@user_passes_test(staff_required)
def admin_product_add(request):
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
def admin_product_edit(request, pk):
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
def admin_product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    messages.success(request, _('Product deleted.'))
    return redirect('food_ordering:admin_products')


@user_passes_test(staff_required)
def admin_orders(request):
    status_filter = request.GET.get('status', '')
    orders = Order.objects.select_related('user').prefetch_related('items')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'food_ordering/admin/orders.html', {
        'orders': orders,
        'status_filter': status_filter,
        'status_choices': Order.Status.choices,
        'admin_section': 'orders',
    })


@user_passes_test(staff_required)
@require_POST
def admin_order_update_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get('status')
    if new_status in dict(Order.Status.choices):
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        messages.success(request, _('Order #%(id)s status updated.') % {'id': order.pk})
    return redirect('food_ordering:admin_orders')

