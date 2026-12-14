from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import ContactMessage, Order, ProductComment, Profile
from .widgets import (
    MduiEmailInput,
    MduiPasswordInput,
    MduiTextarea,
    MduiTextInput,
)


class RegisterForm(UserCreationForm):
    """User registration form with the extra first name, last name, and email fields."""

    first_name = forms.CharField(
        label='نام',
        max_length=150,
        widget=MduiTextInput(attrs={
            'label': 'نام',
            'icon': 'person',
            'placeholder': 'مثلاً سارا',
            'autocomplete': 'given-name',
        }),
    )
    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=150,
        widget=MduiTextInput(attrs={
            'label': 'نام خانوادگی',
            'icon': 'badge',
            'placeholder': 'مثلاً محمدی',
            'autocomplete': 'family-name',
        }),
    )
    email = forms.EmailField(
        label='ایمیل',
        widget=MduiEmailInput(attrs={
            'label': 'ایمیل',
            'icon': 'mail',
            'placeholder': 'you@example.com',
            'autocomplete': 'email',
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'نام کاربری'
        self.fields['username'].widget = MduiTextInput(attrs={
            'label': 'نام کاربری',
            'icon': 'account_circle',
            'placeholder': 'نام کاربری دلخواه',
            'autocomplete': 'username',
        })
        self.fields['username'].help_text = 'این نام برای ورود به سایت استفاده می‌شود.'

        self.fields['password1'].label = 'رمز عبور'
        self.fields['password1'].widget = MduiPasswordInput(attrs={
            'label': 'رمز عبور',
            'icon': 'lock',
            'placeholder': 'حداقل ۸ کاراکتر',
            'autocomplete': 'new-password',
            'toggle-password': 'true',
        })
        self.fields['password1'].help_text = (
            'رمز عبور باید حداقل ۸ کاراکتر باشد و فقط از اعداد نباشد.'
        )

        self.fields['password2'].label = 'تکرار رمز عبور'
        self.fields['password2'].widget = MduiPasswordInput(attrs={
            'label': 'تکرار رمز عبور',
            'icon': 'lock',
            'placeholder': 'رمز عبور را دوباره وارد کنید',
            'autocomplete': 'new-password',
            'toggle-password': 'true',
        })
        self.fields['password2'].help_text = ''

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('این ایمیل قبلاً در سایت ثبت شده است.')
        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='نام کاربری',
        widget=MduiTextInput(attrs={
            'label': 'نام کاربری',
            'icon': 'account_circle',
            'placeholder': 'نام کاربری خود را وارد کنید',
            'autocomplete': 'username',
        }),
    )
    password = forms.CharField(
        label='رمز عبور',
        widget=MduiPasswordInput(attrs={
            'label': 'رمز عبور',
            'icon': 'lock',
            'placeholder': 'رمز عبور خود را وارد کنید',
            'autocomplete': 'current-password',
            'toggle-password': 'true',
        }),
    )

    error_messages = {
        'invalid_login': 'نام کاربری یا رمز عبور اشتباه است.',
        'inactive': 'این حساب کاربری غیرفعال شده است.',
    }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'phone', 'subject', 'message')
        widgets = {
            'name': MduiTextInput(attrs={
                'label': 'نام و نام خانوادگی',
                'icon': 'person',
                'placeholder': 'نام خود را وارد کنید',
                'autocomplete': 'name',
            }),
            'email': MduiEmailInput(attrs={
                'label': 'ایمیل',
                'icon': 'mail',
                'placeholder': 'you@example.com',
                'autocomplete': 'email',
            }),
            'phone': MduiTextInput(attrs={
                'label': 'شماره تماس (اختیاری)',
                'icon': 'call',
                'placeholder': '۰۹۱۲۱۲۳۴۵۶۷',
                'autocomplete': 'tel',
                'inputmode': 'tel',
            }),
            'subject': MduiTextInput(attrs={
                'label': 'موضوع',
                'icon': 'sell',
                'placeholder': 'موضوع پیام شما',
            }),
            'message': MduiTextarea(attrs={
                'label': 'متن پیام',
                'icon': 'chat',
                'placeholder': 'پیام خود را بنویسید...',
                'rows': '5',
                'autosize': 'true',
                'max-rows': '10',
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not phone.replace('+', '').replace('-', '').replace(' ', '').isdigit():
            raise forms.ValidationError('شماره تماس معتبر نیست.')
        return phone


class CommentForm(forms.ModelForm):
    """Form used by logged-in users to write a product comment."""

    class Meta:
        model = ProductComment
        fields = ('body',)
        widgets = {
            'body': MduiTextarea(attrs={
                'label': 'نظر شما',
                'icon': 'chat',
                'placeholder': 'تجربه خود از این محصول را بنویسید...',
                'rows': '4',
                'autosize': 'true',
                'max-rows': '8',
                'maxlength': '1000',
            }),
        }

    def clean_body(self):
        body = self.cleaned_data['body'].strip()
        if len(body) < 3:
            raise forms.ValidationError('متن نظر باید حداقل ۳ کاراکتر باشد.')
        return body


class ProfileForm(forms.ModelForm):
    """Editable account details and avatar shown on the profile page."""

    first_name = forms.CharField(
        label='نام',
        max_length=150,
        required=False,
        widget=MduiTextInput(attrs={
            'label': 'نام',
            'icon': 'person',
            'placeholder': 'مثلاً سارا',
            'autocomplete': 'given-name',
        }),
    )
    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=150,
        required=False,
        widget=MduiTextInput(attrs={
            'label': 'نام خانوادگی',
            'icon': 'badge',
            'placeholder': 'مثلاً محمدی',
            'autocomplete': 'family-name',
        }),
    )

    class Meta:
        model = Profile
        fields = ('phone', 'image')
        widgets = {
            'phone': MduiTextInput(attrs={
                'label': 'شماره تماس',
                'icon': 'call',
                'placeholder': '۰۹۱۲۱۲۳۴۵۶۷',
                'autocomplete': 'tel',
                'inputmode': 'tel',
            }),
            'image': forms.FileInput(attrs={
                'accept': 'image/*',
                'class': 'profile-file-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not phone.replace('+', '').replace('-', '').replace(' ', '').isdigit():
            raise forms.ValidationError('شماره تماس معتبر نیست.')
        return phone

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 2 * 1024 * 1024:
            raise forms.ValidationError('حجم تصویر پروفایل باید کمتر از ۲ مگابایت باشد.')
        return image

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if commit:
            user = profile.user
            user.first_name = self.cleaned_data['first_name'].strip()
            user.last_name = self.cleaned_data['last_name'].strip()
            user.save(update_fields=['first_name', 'last_name'])
        return profile


class CheckoutForm(forms.Form):
    """Delivery time and optional notes for the checkout page."""

    delivery_time = forms.ChoiceField(
        label='زمان ارسال',
        choices=Order.DeliveryTime.choices,
        initial=Order.DeliveryTime.MORNING,
    )
    notes = forms.CharField(
        label='توضیحات (اختیاری)',
        required=False,
        max_length=500,
        widget=MduiTextarea(attrs={
            'label': 'توضیحات (اختیاری)',
            'icon': 'notes',
            'placeholder': 'مثلاً برای بسته‌بندی هدیه یا زمان هماهنگی...',
            'rows': '3',
            'autosize': 'true',
            'max-rows': '6',
            'maxlength': '500',
        }),
    )


class DiscountForm(forms.Form):
    """Simple form for entering a fixed discount code."""

    code = forms.CharField(
        label='کد تخفیف',
        max_length=30,
        widget=MduiTextInput(attrs={
            'label': 'کد تخفیف',
            'icon': 'sell',
            'placeholder': 'مثلاً SABZ10',
        }),
    )
