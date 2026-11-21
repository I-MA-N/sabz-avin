from django import template

register = template.Library()

DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


@register.filter
def persian_digits(value):
    """Replace Latin digits with Persian digits."""
    return str(value).translate(DIGITS)
