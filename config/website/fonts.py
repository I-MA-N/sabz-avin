"""Google Fonts stylesheet links for the supported site fonts."""

DEFAULT_FONT_FAMILY = 'Vazirmatn'

GOOGLE_FONT_URLS = {
    'Vazirmatn': 'https://fonts.googleapis.com/css2?family=Vazirmatn:wght@100..900&display=swap',
    'Lalezar': 'https://fonts.googleapis.com/css2?family=Lalezar&display=swap',
    'Markazi Text': 'https://fonts.googleapis.com/css2?family=Markazi+Text:wght@400..700&display=swap',
    'Noto Sans Arabic': 'https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@100..900&display=swap',
    'Noto Naskh Arabic': 'https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@400..700&display=swap',
}


def get_google_font_url(font_family):
    """Return the Google Fonts stylesheet URL for the given font family."""
    return GOOGLE_FONT_URLS.get(font_family, GOOGLE_FONT_URLS[DEFAULT_FONT_FAMILY])
