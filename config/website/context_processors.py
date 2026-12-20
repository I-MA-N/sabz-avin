"""Template context shared by all pages."""

from .cart import get_cart_count
from .models import SiteSetting


def cart_summary(request):
    """Expose the number of cart items to every template."""
    return {'cart_count': get_cart_count(request)}


def site_settings(request):
    """Expose the singleton site settings to every template."""
    return {'site_settings': SiteSetting.objects.first()}
