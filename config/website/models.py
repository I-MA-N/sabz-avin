from django.db import models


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
