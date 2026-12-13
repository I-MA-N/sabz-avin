"""Template context shared by all pages."""

from .cart import get_cart_count


def cart_summary(request):
    """Expose the number of cart items to every template."""
    return {'cart_count': get_cart_count(request)}
