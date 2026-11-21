---
name: mdui-django-ui
description: Rules and requirements for building or editing pages in this project with the mdui component library and Django. Read this skill whenever you work on templates, forms, components, or UI styling in this project.
---

# mdui UI in the Django Project

This skill defines the project's fixed requirements for building pages with **mdui v2** alongside **Django**.
These rules are mandatory whenever you work on templates, forms, styles, or UI components.

## 1. Library Files

- The mdui files already live in `config/static` and **must not** be loaded from a CDN, npm, or the internet:
  - `config/static/mdui.css`
  - `config/static/mdui.global.js`
  - `config/static/icon.css`
  - `config/static/fonts/mdui-icons.woff2`
- Always link them in templates with the `{% static %}` tag:

```html
{% load static %}
<link rel="stylesheet" href="{% static 'mdui.css' %}">
<link rel="stylesheet" href="{% static 'icon.css' %}">
<link rel="stylesheet" href="{% static 'css/site.css' %}">
...
<script src="{% static 'mdui.global.js' %}"></script>
```

- The project stylesheet is `config/static/css/site.css`. Put site-specific visual changes there and build them on mdui design tokens.
- Load order: `mdui.css`, `css/theme.css`, `icon.css`, then `css/site.css`. Put the `mdui.global.js` script at the end of `body`.
- `css/theme.css` contains the brand color scheme generated from `mdui.setColorScheme('#2e7d32')` and is loaded before first paint so mdui's default palette never flashes.

## 2. Icons — Always Filled

Only the **filled** icon font is bundled with the project. Therefore:

- Never use outlined, rounded, sharp, or two-tone variants, and never append suffixes such as `--outlined` to icon names.
- Always write icons like this:

```html
<mdui-icon name="delete"></mdui-icon>
<mdui-icon name="call"></mdui-icon>
<mdui-icon name="person_add"></mdui-icon>
```

- To place an icon inside a component, use the `slot` and an `mdui-icon` element instead of attributes such as `icon="search"`:

```html
<mdui-button>
  <mdui-icon slot="icon" name="send"></mdui-icon>
  Send
</mdui-button>

<mdui-list-item href="/contact/">
  Contact us
  <mdui-icon slot="icon" name="call"></mdui-icon>
</mdui-list-item>
```

- Icon names must come from the Material Icons set (filled version). To change size, set `font-size`; to change color, set `color` on the `mdui-icon` itself or its parent.
- Exception: the bundled `mdui-button-icon` does not support an icon slot. Use its property instead:

```html
<mdui-button-icon icon="menu" aria-label="Open menu"></mdui-button-icon>
```

## 3. Reference Documentation

- Primary, always-current reference: <https://www.mdui.org/en/docs/2/llms.txt>
- Before using a new component, customizing it with CSS Parts, or changing behavior through a property/event, read that component's page at the link above.
- Do not guess attribute, slot, event, or CSS part names; take them from the documentation.

## 4. Django Conventions

- Project root: `config/` (it contains `manage.py` and `db.sqlite3`).
- Shared templates directory: `config/templates/`; app-specific templates live in `config/website/templates/website/`.
- Main UI app: `website` with `app_name = 'website'`. Always build links with `{% url 'website:...' %}`.
- Existing route names: `home`, `about`, `contact`, `register`, `login`, `logout`, `dashboard`.
- `STATICFILES_DIRS` points to `config/static`; put new static files in that folder.
- The site language is Persian and the page direction is `rtl` (`<html lang="fa" dir="rtl">`). Use logical CSS properties such as `margin-inline-start`.
- Every POST form must include `{% csrf_token %}`.
- Form fields are rendered as `<mdui-text-field>` through the custom widgets in `website/widgets.py` and the template `website/widgets/mdui_text_field.html`. Use the same widgets for new text fields:

```python
widget=MduiTextInput(attrs={
    'label': 'Name',
    'icon': 'person',
    'placeholder': 'Enter your name',
})
```

- Use Django's `messages` framework for success/error notices; `website/includes/messages.html` renders them.
- Base page structure: `base.html` + `includes/header.html` + `includes/footer.html`. A new page must extend `base.html` and fill the `content` block. Pass the `page` variable from the view so the correct menu item becomes active.
- Code comments and docstrings must be written in English. Only user-facing site content (labels, help texts, messages, page copy) is in Persian.

## 5. Approved Component Patterns

- Top bar: `<mdui-top-app-bar class="site-bar">` with `mdui-button-icon` for the menu.
- Mobile drawer: `<mdui-navigation-drawer id="site-drawer" placement="right" modal close-on-esc close-on-overlay-click>`, opened by the script in `base.html` and the `data-open-drawer` button.
- Card: `<mdui-card variant="elevated|filled|outlined">`
- Button: `<mdui-button variant="filled|tonal|outlined|text" href="...">`
- Field: `<mdui-text-field label="..." name="..." icon="...">` (through the Django widgets)
- Chip: `<mdui-chip>Text</mdui-chip>`
- Divider: `<mdui-divider></mdui-divider>`

## 6. Visual Customization

- Prefer mdui design tokens first: `rgb(var(--mdui-color-primary))`, `var(--mdui-shape-corner-large)`, `var(--mdui-elevation-level2)`, and similar.
- For component internals, use CSS Parts as documented, for example `mdui-navigation-drawer::part(panel)`.
- The brand palette is defined by the `mdui-custom-color-scheme-brand` class in `css/theme.css` (generated from `mdui.setColorScheme('#2e7d32')`); do not add new hard-coded colors.
- Brand logo and favicon use the filled `local_florist` icon. Favicon assets live in `static/img/` (`favicon.svg`, `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png`).
- Add new shared styles to `site.css` with meaningful class names.
- Do not use broad selectors such as `.contact-list span` for circular/square icon wrappers; they override the icon's `display` and `font-size`. Scope the selector to text content instead (for example `.contact-list li > div span`) so the wrapper keeps `display: inline-flex` and its intended size.

## 7. Pre-Finish Checklist

1. No external resource (CDN/npm/online font) has been added.
2. All icons are filled and written as `<mdui-icon name="...">`.
3. The page renders correctly in RTL at mobile width (360px) and desktop width.
4. `{% csrf_token %}` is present in forms and form errors are displayed.
5. `python manage.py check` passes with no errors and all pages return status 200.
