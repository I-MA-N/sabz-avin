"""Template context shared by all pages."""

from .cart import get_cart_count
from .fonts import DEFAULT_FONT_FAMILY, get_google_font_url
from .models import SiteSetting


def cart_summary(request):
    """Expose the number of cart items to every template."""
    return {'cart_count': get_cart_count(request)}


def site_settings(request):
    """Expose the singleton site settings and its font stylesheet link."""
    setting = SiteSetting.objects.first()
    font_family = setting.font_family if setting else DEFAULT_FONT_FAMILY
    return {
        'site_settings': setting,
        'site_font_family': font_family,
        'site_font_url': get_google_font_url(font_family),
    }
