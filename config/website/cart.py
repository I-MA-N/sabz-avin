"""Helpers for the database cart and the guest session cart."""

from django.conf import settings

from .models import Cart, CartItem, Product

SESSION_CART_KEY = 'cart'
SESSION_DISCOUNT_KEY = 'discount_code'
MAX_QUANTITY = 20


def normalize_quantity(value):
    """Turn user input into a safe quantity between 1 and MAX_QUANTITY."""
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        return 0
    return max(0, min(quantity, MAX_QUANTITY))


def get_guest_cart(request):
    """Read the guest cart from the session as {product_id: quantity}."""
    raw_cart = request.session.get(SESSION_CART_KEY, {})
    if not isinstance(raw_cart, dict):
        return {}

    cart = {}
    for product_id, quantity in raw_cart.items():
        try:
            product_id = int(product_id)
        except (TypeError, ValueError):
            continue
        quantity = normalize_quantity(quantity)
        if quantity:
            cart[str(product_id)] = quantity
    return cart


def save_guest_cart(request, cart):
    """Store the guest cart in the session and mark the session as changed."""
    request.session[SESSION_CART_KEY] = cart
    request.session.modified = True


def add_product_to_cart(request, product, quantity=1):
    """Add a product to the cart of a user or a guest."""
    quantity = normalize_quantity(quantity) or 1

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity},
        )
        if not created:
            item.quantity = min(item.quantity + quantity, MAX_QUANTITY)
            item.save(update_fields=['quantity'])
        return

    cart = get_guest_cart(request)
    product_id = str(product.pk)
    cart[product_id] = min(cart.get(product_id, 0) + quantity, MAX_QUANTITY)
    save_guest_cart(request, cart)


def update_cart_quantity(request, product, quantity):
    """Set a new quantity for a product; zero removes it from the cart."""
    quantity = normalize_quantity(quantity)

    if request.user.is_authenticated:
        item = CartItem.objects.filter(
            cart__user=request.user,
            product=product,
        ).first()
        if item is None:
            return
        if quantity:
            item.quantity = quantity
            item.save(update_fields=['quantity'])
        else:
            item.delete()
        return

    cart = get_guest_cart(request)
    product_id = str(product.pk)
    if quantity:
        cart[product_id] = quantity
    else:
        cart.pop(product_id, None)
    save_guest_cart(request, cart)


def remove_product_from_cart(request, product):
    """Remove a product from the cart."""
    update_cart_quantity(request, product, 0)


def get_cart_items(request):
    """Return cart items as dictionaries for guests and logged-in users."""
    if request.user.is_authenticated:
        items = CartItem.objects.filter(cart__user=request.user).select_related('product')
        return [
            {
                'product': item.product,
                'quantity': item.quantity,
                'line_total': item.line_total,
            }
            for item in items
        ]

    guest_cart = get_guest_cart(request)
    if not guest_cart:
        return []

    products = Product.objects.in_bulk([int(product_id) for product_id in guest_cart])
    items = []
    for product_id, quantity in guest_cart.items():
        product = products.get(int(product_id))
        if product is None:
            continue
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': product.price * quantity,
        })
    return items


def get_cart_count(request):
    """Return the total number of products in the cart."""
    return sum(item['quantity'] for item in get_cart_items(request))


def clear_cart(request):
    """Remove all cart items for the current user or guest."""
    if request.user.is_authenticated:
        CartItem.objects.filter(cart__user=request.user).delete()
    request.session.pop(SESSION_CART_KEY, None)
    request.session.modified = True


def merge_guest_cart(request):
    """Move the guest session cart into the user cart after login."""
    if not request.user.is_authenticated:
        return

    guest_cart = get_guest_cart(request)
    if guest_cart:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        products = Product.objects.in_bulk([int(product_id) for product_id in guest_cart])
        for product_id, quantity in guest_cart.items():
            product = products.get(int(product_id))
            if product is None:
                continue
            item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity},
            )
            if not created:
                item.quantity = min(item.quantity + quantity, MAX_QUANTITY)
                item.save(update_fields=['quantity'])

    request.session.pop(SESSION_CART_KEY, None)
    request.session.modified = True


def get_discount(request):
    """Return the active discount code and its percentage from the session."""
    code = request.session.get(SESSION_DISCOUNT_KEY, '')
    percent = settings.DISCOUNT_CODES.get(code, 0)
    if not percent:
        return '', 0
    return code, percent


def clear_discount(request):
    """Remove the discount code from the session."""
    request.session.pop(SESSION_DISCOUNT_KEY, None)
    request.session.modified = True
