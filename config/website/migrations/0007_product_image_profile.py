import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


PRODUCT_IMAGES = {
    'گل اسپاتی‌فیلوم': 'products/spathiphyllum.jpg',
    'پتوس طلایی': 'products/pothos.jpg',
    'بابونه خشک درجه یک': 'products/chamomile.jpg',
    'دمنوش آرامش گل‌گاوزبان': 'products/herbal-tea.jpg',
    'عرق نعنا دو آتشه': 'products/peppermint-water.jpg',
    'زردچوبه آسیاب‌شده': 'products/turmeric.jpg',
    'خاک گلدان ترکیبی': 'products/potting-soil.jpg',
    'بسته هدیه گیاهان دارویی': 'products/gift-box.jpg',
}


def seed_images_and_profiles(apps, schema_editor):
    Product = apps.get_model('website', 'Product')
    Profile = apps.get_model('website', 'Profile')
    User = apps.get_model('auth', 'User')

    for name, image in PRODUCT_IMAGES.items():
        Product.objects.filter(name=name).update(image=image)

    for user in User.objects.all():
        Profile.objects.get_or_create(
            user_id=user.pk,
            defaults={
                'first_name': user.first_name,
                'last_name': user.last_name,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('website', '0006_cart_order_orderitem_cartitem'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='image',
            field=models.ImageField(
                default='products/placeholder.jpg',
                upload_to='products/',
                verbose_name='تصویر',
            ),
            preserve_default=False,
        ),
        migrations.CreateModel(
            name='Profile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('first_name', models.CharField(blank=True, max_length=150, verbose_name='نام')),
                ('last_name', models.CharField(blank=True, max_length=150, verbose_name='نام خانوادگی')),
                ('phone', models.CharField(blank=True, max_length=20, verbose_name='شماره تماس')),
                ('image', models.ImageField(blank=True, upload_to='profiles/', verbose_name='تصویر پروفایل')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='تاریخ به‌روزرسانی')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL, verbose_name='کاربر')),
            ],
            options={
                'verbose_name': 'پروفایل',
                'verbose_name_plural': 'پروفایل‌ها',
            },
        ),
        migrations.RunPython(seed_images_and_profiles, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='product',
            name='image',
            field=models.ImageField(
                help_text='تصویر اصلی محصول که در فروشگاه نمایش داده می‌شود.',
                upload_to='products/',
                verbose_name='تصویر',
            ),
        ),
        migrations.RemoveField(
            model_name='product',
            name='icon',
        ),
    ]
