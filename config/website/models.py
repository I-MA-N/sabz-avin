from django.db import models
from django.urls import reverse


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
    icon = models.CharField(
        'آیکون',
        max_length=40,
        default='local_florist',
        help_text='نام آیکون Material Icons (نسخه filled)، مثلاً local_florist یا spa.',
    )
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
