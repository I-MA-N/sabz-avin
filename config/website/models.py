from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class SiteSetting(models.Model):
    """Singleton site-wide branding and theme settings."""

    class FontFamily(models.TextChoices):
        VAZIRMATN = 'Vazirmatn', 'وزیرمتن'
        LALEZAR = 'Lalezar', 'لاله‌زار'
        MARKAZI_TEXT = 'Markazi Text', 'مرکزی'
        NOTO_SANS_ARABIC = 'Noto Sans Arabic', 'نوتو سنس عربی'
        NOTO_NASKH_ARABIC = 'Noto Naskh Arabic', 'نوتو نسخ عربی'

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    site_name = models.CharField(max_length=150)
    site_slogan = models.CharField(max_length=250, blank=True)
    logo = models.ImageField(upload_to='site/', blank=True)
    favicon = models.ImageField(upload_to='site/', blank=True)
    primary_color = models.CharField(max_length=7, default='#6750A4')
    secondary_color = models.CharField(max_length=7, default='#625B71')
    font_family = models.CharField(
        max_length=100,
        choices=FontFamily.choices,
        default=FontFamily.VAZIRMATN,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pk=1),
                name='single_site_setting',
            )
        ]

    def __str__(self):
        return self.site_name


class Profile(models.Model):
    """Extra account information and an avatar for each user."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='کاربر',
    )
    phone = models.CharField('شماره تماس', max_length=20, blank=True)
    image = models.ImageField('تصویر پروفایل', upload_to='profiles/', blank=True)
    created_at = models.DateTimeField('تاریخ ایجاد', auto_now_add=True)
    updated_at = models.DateTimeField('تاریخ به‌روزرسانی', auto_now=True)

    class Meta:
        verbose_name = 'پروفایل'
        verbose_name_plural = 'پروفایل‌ها'

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class ContactMessage(models.Model):
    """Messages submitted through the contact form."""

    name = models.CharField('نام و نام خانوادگی', max_length=120)
    email = models.EmailField('ایمیل')
    phone = models.CharField('شماره تماس', max_length=20, blank=True)
    subject = models.CharField('موضوع', max_length=160)
    message = models.TextField('متن پیام')
    created_at = models.DateTimeField('تاریخ ثبت', auto_now_add=True)
    is_read = models.BooleanField('خوانده شده', default=False)

    class Meta:
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.subject}'


class Product(models.Model):
    """Products shown in the storefront and managed from the admin panel."""

    class Category(models.TextChoices):
        INDOOR = 'indoor', 'گل و گیاه آپارتمانی'
        MEDICINAL = 'medicinal', 'گیاهان دارویی'
        TEA = 'tea', 'دمنوش و ترکیبات'
        HYDROSOL = 'hydrosol', 'عرقیات سنتی'
        SUPPLIES = 'supplies', 'خاک، کود و ملزومات'
        GIFT = 'gift', 'بسته‌های هدیه'

    name = models.CharField('نام محصول', max_length=160)
    category = models.CharField(
        'دسته‌بندی',
        max_length=20,
        choices=Category.choices,
        default=Category.INDOOR,
    )
    image = models.ImageField('تصویر', upload_to='products/', help_text='تصویر اصلی محصول که در فروشگاه نمایش داده می‌شود.')
    short_description = models.CharField('توضیح کوتاه', max_length=220)
    description = models.TextField('توضیحات کامل')
    price = models.PositiveIntegerField('قیمت (تومان)')
    unit = models.CharField('واحد', max_length=40, default='عدد')
    is_active = models.BooleanField('فعال', default=True)
    created_at = models.DateTimeField('تاریخ ایجاد', auto_now_add=True)
    updated_at = models.DateTimeField('تاریخ به‌روزرسانی', auto_now=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('website:product_detail', args=[self.pk])


class ProductLike(models.Model):
    """A single like from a user for a product."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='محصول',
    )
    created_at = models.DateTimeField('تاریخ لایک', auto_now_add=True)

    class Meta:
        verbose_name = 'لایک محصول'
        verbose_name_plural = 'لایک‌های محصولات'
        unique_together = ('user', 'product')

    def __str__(self):
        return f'{self.user} - {self.product}'


class ProductComment(models.Model):
    """A comment written by a logged-in user about a product."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='محصول',
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    body = models.TextField('متن نظر')
    created_at = models.DateTimeField('تاریخ ثبت', auto_now_add=True)

    class Meta:
        verbose_name = 'نظر محصول'
        verbose_name_plural = 'نظرات محصولات'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user} - {self.product}'


class Cart(models.Model):
    """The shopping cart of a logged-in user."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='cart',
        verbose_name='کاربر',
    )
    created_at = models.DateTimeField('تاریخ ایجاد', auto_now_add=True)
    updated_at = models.DateTimeField('تاریخ به‌روزرسانی', auto_now=True)

    class Meta:
        verbose_name = 'سبد خرید'
        verbose_name_plural = 'سبدهای خرید'

    def __str__(self):
        return f'سبد خرید {self.user}'


class CartItem(models.Model):
    """A product and its quantity inside a cart."""

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سبد خرید',
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='محصول')
    quantity = models.PositiveIntegerField('تعداد', default=1)
    added_at = models.DateTimeField('تاریخ افزودن', auto_now_add=True)

    class Meta:
        verbose_name = 'آیتم سبد خرید'
        verbose_name_plural = 'آیتم‌های سبد خرید'
        unique_together = ('cart', 'product')

    def __str__(self):
        return f'{self.product} × {self.quantity}'

    @property
    def line_total(self):
        return self.product.price * self.quantity


class Order(models.Model):
    """A placed order; payment is simulated in this project."""

    class DeliveryTime(models.TextChoices):
        MORNING = 'morning', 'امروز صبح (۹ تا ۱۲)'
        EVENING = 'evening', 'امروز عصر (۱۶ تا ۲۰)'
        TOMORROW_MORNING = 'tomorrow_morning', 'فردا صبح (۹ تا ۱۲)'
        TOMORROW_EVENING = 'tomorrow_evening', 'فردا عصر (۱۶ تا ۲۰)'

    class Status(models.TextChoices):
        PAID = 'paid', 'پرداخت شده'
        CANCELED = 'canceled', 'لغو شده'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='کاربر',
    )
    subtotal = models.PositiveIntegerField('جمع کل', default=0)
    discount_code = models.CharField('کد تخفیف', max_length=30, blank=True)
    discount_amount = models.PositiveIntegerField('مبلغ تخفیف', default=0)
    total = models.PositiveIntegerField('مبلغ قابل پرداخت', default=0)
    delivery_time = models.CharField(
        'زمان ارسال',
        max_length=20,
        choices=DeliveryTime.choices,
        default=DeliveryTime.MORNING,
    )
    notes = models.TextField('توضیحات', blank=True)
    status = models.CharField(
        'وضعیت',
        max_length=20,
        choices=Status.choices,
        default=Status.PAID,
    )
    created_at = models.DateTimeField('تاریخ ثبت', auto_now_add=True)

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f'سفارش #{self.pk}'


class OrderItem(models.Model):
    """A snapshot of a product at the time an order was placed."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سفارش',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='محصول',
    )
    product_name = models.CharField('نام محصول', max_length=160)
    unit_price = models.PositiveIntegerField('قیمت واحد')
    quantity = models.PositiveIntegerField('تعداد', default=1)

    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'

    def __str__(self):
        return f'{self.product_name} × {self.quantity}'

    @property
    def line_total(self):
        return self.unit_price * self.quantity
