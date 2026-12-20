import re

from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.html import format_html

from .models import (
    Cart,
    CartItem,
    ContactMessage,
    Order,
    OrderItem,
    Product,
    ProductComment,
    ProductLike,
    Profile,
    SiteSetting,
)


def render_image(image, size=56):
    """Return a small HTML preview for an image field."""
    if not image:
        return '—'
    return format_html(
        '<img src="{}" alt="" style="width:{}px;height:{}px;object-fit:cover;border-radius:8px;">',
        image.url,
        size,
        size,
    )


class SiteSettingAdminForm(forms.ModelForm):
    """Validate CSS values before they reach the storefront theme."""

    class Meta:
        model = SiteSetting
        fields = '__all__'

    def clean_primary_color(self):
        return self._clean_hex_color('primary_color')

    def clean_secondary_color(self):
        return self._clean_hex_color('secondary_color')

    def _clean_hex_color(self, field_name):
        value = self.cleaned_data[field_name].strip()
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}', value):
            raise ValidationError('رنگ باید به صورت کد هگز شش‌رقمی مانند #6750A4 وارد شود.')
        return value

    def clean_font_family(self):
        value = self.cleaned_data['font_family'].strip()
        if not re.fullmatch(r'[\w\s.\-]+', value, re.UNICODE):
            raise ValidationError('نام قلم فقط می‌تواند شامل حروف، ارقام، فاصله، نقطه و خط تیره باشد.')
        return value


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    form = SiteSettingAdminForm
    list_display = ('site_name', 'primary_color', 'secondary_color', 'font_family')
    fields = (
        'site_name',
        'site_slogan',
        'logo',
        'favicon',
        'primary_color',
        'secondary_color',
        'font_family',
    )

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'email', 'phone', 'created_at', 'is_read')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('image_thumbnail', 'name', 'category', 'price', 'unit', 'is_active', 'created_at')
    list_display_links = ('image_thumbnail', 'name')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'short_description', 'description')
    list_editable = ('is_active',)
    fields = (
        'name',
        'category',
        'image',
        'image_preview',
        'short_description',
        'description',
        'price',
        'unit',
        'is_active',
        'created_at',
        'updated_at',
    )
    readonly_fields = ('image_preview', 'created_at', 'updated_at')
    save_on_top = True

    @admin.display(description='تصویر')
    def image_thumbnail(self, obj):
        return render_image(obj.image)

    @admin.display(description='پیش‌نمایش تصویر')
    def image_preview(self, obj):
        return render_image(obj.image, size=240)

@admin.register(ProductLike)
class ProductLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(ProductComment)
class ProductCommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    list_filter = ('created_at', 'product')
    search_fields = ('user__username', 'product__name', 'body')
    readonly_fields = ('created_at',)


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('added_at',)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')
    inlines = (CartItemInline,)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_name', 'unit_price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total', 'delivery_time', 'status', 'created_at')
    list_filter = ('status', 'delivery_time', 'created_at')
    search_fields = ('user__username', 'discount_code')
    readonly_fields = ('created_at',)
    inlines = (OrderItemInline,)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0
    max_num = 1
    fields = ('phone', 'image', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone', 'updated_at')
    list_display_links = ('user', 'phone')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone')
    readonly_fields = ('avatar_preview', 'created_at', 'updated_at')
    fields = (
        'user',
        'phone',
        'image',
        'avatar_preview',
        'created_at',
        'updated_at',
    )

    @admin.display(description='تصویر')
    def avatar(self, obj):
        return render_image(obj.image)

    @admin.display(description='پیش‌نمایش تصویر')
    def avatar_preview(self, obj):
        return render_image(obj.image, size=240)

    @admin.display(description='نام کامل')
    def full_name(self, obj):
        return obj.user.get_full_name() or '—'


class CustomUserAdmin(UserAdmin):
    """User admin with the one-to-one profile shown inline."""

    inlines = (ProfileInline,)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        Profile.objects.get_or_create(user=obj)

    def change_view(self, request, object_id, form_url='', extra_context=None):
        if object_id:
            try:
                user_exists = User.objects.filter(pk=object_id).exists()
            except (TypeError, ValueError):
                user_exists = False
            if user_exists:
                Profile.objects.get_or_create(user_id=object_id)
        return super().change_view(request, object_id, form_url, extra_context)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)
