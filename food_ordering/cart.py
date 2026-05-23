from decimal import Decimal

from .models import Product

CART_SESSION_KEY = 'cart'


def get_cart(session):
    return session.get(CART_SESSION_KEY, {})


def save_cart(session, cart):
    session[CART_SESSION_KEY] = cart
    session.modified = True


def add_to_cart(session, product_id, quantity=1):
    cart = get_cart(session)
    pid = str(product_id)
    cart[pid] = cart.get(pid, 0) + quantity
    save_cart(session, cart)


def update_cart_item(session, product_id, quantity):
    cart = get_cart(session)
    pid = str(product_id)
    if quantity <= 0:
        cart.pop(pid, None)
    else:
        cart[pid] = quantity
    save_cart(session, cart)


def remove_from_cart(session, product_id):
    cart = get_cart(session)
    cart.pop(str(product_id), None)
    save_cart(session, cart)


def clear_cart(session):
    session.pop(CART_SESSION_KEY, None)
    session.modified = True


def get_cart_items(session, lang='en'):
    cart = get_cart(session)
    if not cart:
        return [], Decimal('0')

    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids, is_available=True)
    product_map = {p.id: p for p in products}

    items = []
    total = Decimal('0')
    for pid_str, qty in cart.items():
        pid = int(pid_str)
        product = product_map.get(pid)
        if not product:
            continue
        subtotal = product.price * qty
        items.append({
            'product': product,
            'quantity': qty,
            'subtotal': subtotal,
            'name': product.get_name(lang),
        })
        total += subtotal

    return items, total


def cart_count(session):
    return sum(get_cart(session).values())
