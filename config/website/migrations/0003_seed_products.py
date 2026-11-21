from django.db import migrations

PRODUCTS = [
    {
        'name': 'گل اسپاتی‌فیلوم',
        'category': 'indoor',
        'icon': 'local_florist',
        'short_description': 'گیاه آپارتمانی مقاوم با گل‌های سفید، مناسب محیط‌های کم‌نور.',
        'description': (
            'اسپاتی‌فیلوم یکی از مقاوم‌ترین گیاهان آپارتمانی برای نور کم است. '
            'برگ‌های براق و گل‌های سفید آن فضای خانه را زنده می‌کند. آبیاری هفته‌ای یک بار '
            'و دوری از تابش مستقیم آفتاب برای آن کافی است.'
        ),
        'price': 280000,
        'unit': 'گلدان',
    },
    {
        'name': 'پتوس طلایی',
        'category': 'indoor',
        'icon': 'spa',
        'short_description': 'گیاه رونده با برگ‌های قلبی‌شکل؛ مناسب قفسه و طاقچه.',
        'description': (
            'پتوس طلایی رشد سریعی دارد و به راحتی در آب یا خاک ریشه می‌دهد. '
            'برای پر کردن فضای خالی قفسه‌ها و آویزها مناسب است و نگهداری آن برای '
            'افراد تازه‌کار ساده است.'
        ),
        'price': 140000,
        'unit': 'گلدان',
    },
    {
        'name': 'بابونه خشک درجه یک',
        'category': 'medicinal',
        'icon': 'eco',
        'short_description': 'گل بابونه خشک‌شده در سایه، با عطر تازه و رنگ زرد روشن.',
        'description': (
            'بابونه‌ی این محصول در اواخر اردیبهشت از مزارع اطراف کاشان برداشت و در سایه '
            'خشک شده است. برای دمنوش، بخور و ترکیب با سایر گیاهان دارویی مناسب است.'
        ),
        'price': 320000,
        'unit': 'کیلوگرم',
    },
    {
        'name': 'دمنوش آرامش گل‌گاوزبان',
        'category': 'tea',
        'icon': 'emoji_food_beverage',
        'short_description': 'ترکیب گل‌گاوزبان، سنبل‌الطیب و بهارنارنج برای عصرهای آرام.',
        'description': (
            'این ترکیب از گل‌گاوزبان، سنبل‌الطیب و بهارنارنج تهیه شده و طعمی ملایم دارد. '
            'یک قاشق غذاخوری در آب جوش، ده دقیقه دم بکشد. بسته‌بندی در کیسه‌های '
            'دوجداره برای حفظ عطر انجام می‌شود.'
        ),
        'price': 180000,
        'unit': 'بسته ۲۵۰ گرمی',
    },
    {
        'name': 'عرق نعنا دو آتشه',
        'category': 'hydrosol',
        'icon': 'water_drop',
        'short_description': 'عرق نعنا سنتی با تقطیر دو مرحله‌ای و عطر تند.',
        'description': (
            'عرق نعنا در دیگ‌های مسی و به روش سنتی تقطیر می‌شود. برای رفع نفخ، '
            'طعم‌دهی به دوغ و نوشیدنی‌های تابستانی کاربرد دارد. بدون اسانس و رنگ افزودنی.'
        ),
        'price': 95000,
        'unit': 'بطری یک لیتری',
    },
    {
        'name': 'زردچوبه آسیاب‌شده',
        'category': 'medicinal',
        'icon': 'grain',
        'short_description': 'زردچوبه‌ی خالص با رنگ زرد پررنگ و عطر تند؛ آسیاب تازه.',
        'description': (
            'زردچوبه از منطقه‌ی تربت‌حیدریه تهیه می‌شود و پس از آزمون رنگ و رطوبت '
            'آسیاب می‌شود. برای مصارف آشپزی و ترکیب با فلفل سیاه مناسب است.'
        ),
        'price': 420000,
        'unit': 'کیلوگرم',
    },
    {
        'name': 'خاک گلدان ترکیبی',
        'category': 'supplies',
        'icon': 'compost',
        'short_description': 'ترکیب خاک برگ، کوکوپیت و پرلیت برای گیاهان آپارتمانی.',
        'description': (
            'این ترکیب زهکشی مناسبی ایجاد می‌کند و برای اکثر گیاهان آپارتمانی و '
            'گیاهان دارویی گلدانی مناسب است. پیش از استفاده، سطح خاک را کمی مرطوب کنید.'
        ),
        'price': 120000,
        'unit': 'کیسه ۱۰ لیتری',
    },
    {
        'name': 'بسته هدیه گیاهان دارویی',
        'category': 'gift',
        'icon': 'card_giftcard',
        'short_description': 'جعبه‌ی هدیه شامل چهار دمنوش گیاهی و راهنمای دم‌کردن.',
        'description': (
            'این بسته شامل چهار دمنوش گیاهی پرطرفدار، یک قاشق چوبی و کارت راهنمای '
            'دم‌کردن است. برای هدیه‌ی تولد، یلدا و مناسبت‌های کاری مناسب است.'
        ),
        'price': 450000,
        'unit': 'جعبه',
    },
]


def seed_products(apps, schema_editor):
    Product = apps.get_model('website', 'Product')
    for item in PRODUCTS:
        Product.objects.get_or_create(name=item['name'], defaults=item)


def unseed_products(apps, schema_editor):
    Product = apps.get_model('website', 'Product')
    Product.objects.filter(name__in=[item['name'] for item in PRODUCTS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('website', '0002_product'),
    ]

    operations = [
        migrations.RunPython(seed_products, unseed_products),
    ]
