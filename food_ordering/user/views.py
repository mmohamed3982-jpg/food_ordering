from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from food_ordering import cart as cart_utils
from food_ordering.models import Category, Order, OrderItem, Product
from food_ordering.user.forms import CheckoutForm, LoginForm, RegisterForm
from food_ordering.utils import ensure_sample_menu_data, get_lang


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

    return render(request, 'food_ordering/user/menu.html', {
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
    return render(request, 'food_ordering/user/cart.html', {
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

    return render(request, 'food_ordering/user/checkout.html', {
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
    return render(request, 'food_ordering/user/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('food_ordering:admin_dashboard')
        return redirect('food_ordering:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _('Welcome back!'))
            next_url = request.GET.get('next')
            if not next_url:
                next_url = (
                    reverse('food_ordering:admin_dashboard')
                    if user.is_staff
                    else reverse('food_ordering:home')
                )
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'food_ordering/user/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, _('You have been logged out.'))
    return redirect('food_ordering:home')


@login_required
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'food_ordering/user/my_orders.html', {'orders': orders})


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'food_ordering/user/order_detail.html', {'order': order})
