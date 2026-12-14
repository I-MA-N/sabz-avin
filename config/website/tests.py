import tempfile
from io import BytesIO

from django.contrib import admin
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .admin import CustomUserAdmin
from .models import Product, Profile


def make_image(name='sample.png', size=(20, 20), color='green'):
    buffer = BytesIO()
    Image.new('RGB', size, color).save(buffer, format='PNG')
    buffer.seek(0)
    return SimpleUploadedFile(name, buffer.read(), content_type='image/png')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='sara',
            password='strong-pass-123',
            first_name='سارا',
            last_name='محمدی',
            email='sara@example.com',
        )

    def test_profile_is_created_with_user_names(self):
        profile = self.user.profile
        self.assertEqual(profile.first_name, 'سارا')
        self.assertEqual(profile.last_name, 'محمدی')

    def test_profile_page_requires_login(self):
        response = self.client.get(reverse('website:profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('website:login'), response.url)

    def test_profile_page_shows_current_information(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('website:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'سارا')
        self.assertContains(response, 'sara@example.com')

    def test_user_can_update_names_phone_and_avatar(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('website:profile'),
            {
                'first_name': 'سارا',
                'last_name': 'احمدی',
                'phone': '09121234567',
                'image': make_image(),
            },
        )
        self.assertRedirects(response, reverse('website:profile'))

        self.user.refresh_from_db()
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.first_name, 'سارا')
        self.assertEqual(self.user.last_name, 'احمدی')
        self.assertEqual(self.user.profile.phone, '09121234567')
        self.assertTrue(self.user.profile.image.name.startswith('profiles/'))

    def test_dashboard_links_to_profile_page(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('website:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('website:profile'))

    def test_invalid_phone_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('website:profile'),
            {
                'first_name': 'سارا',
                'last_name': 'احمدی',
                'phone': 'not-a-number',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'شماره تماس معتبر نیست.')

    def test_admin_registers_user_and_profile(self):
        self.assertIsInstance(admin.site._registry[User], CustomUserAdmin)
        self.assertIn(Profile, admin.site._registry)

    def test_admin_user_change_page_shows_profile_inline(self):
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin-pass-123',
        )
        self.client.force_login(admin_user)
        response = self.client.get(
            reverse('admin:auth_user_change', args=[self.user.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'پروفایل')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProductImageTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name='گل آزمایشی',
            category=Product.Category.INDOOR,
            image=make_image('product.png'),
            short_description='توضیح کوتاه آزمایشی',
            description='توضیحات کامل آزمایشی',
            price=100000,
            unit='گلدان',
        )

    def test_product_card_uses_product_image(self):
        response = self.client.get(reverse('website:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.image.url)

    def test_product_detail_uses_product_image(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.image.url)

    def test_product_admin_has_image_preview(self):
        from .admin import ProductAdmin

        product_admin = ProductAdmin(Product, admin.site)
        self.assertIn(self.product.image.url, str(product_admin.image_thumbnail(self.product)))

    def test_product_admin_change_page_renders_image_field(self):
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin-pass-123',
        )
        self.client.force_login(admin_user)
        response = self.client.get(
            reverse('admin:website_product_change', args=[self.product.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.image.url)
