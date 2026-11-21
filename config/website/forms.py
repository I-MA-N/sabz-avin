from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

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


class ContactForm(forms.Form):
    """Contact form rendered on the contact page."""

    name = forms.CharField(
        label='نام و نام خانوادگی',
        max_length=120,
        widget=MduiTextInput(attrs={
            'label': 'نام و نام خانوادگی',
            'icon': 'person',
            'placeholder': 'نام خود را وارد کنید',
            'autocomplete': 'name',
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
    phone = forms.CharField(
        label='شماره تماس (اختیاری)',
        max_length=20,
        required=False,
        widget=MduiTextInput(attrs={
            'label': 'شماره تماس (اختیاری)',
            'icon': 'call',
            'placeholder': '۰۹۱۲۱۲۳۴۵۶۷',
            'autocomplete': 'tel',
            'inputmode': 'tel',
        }),
    )
    subject = forms.CharField(
        label='موضوع',
        max_length=160,
        widget=MduiTextInput(attrs={
            'label': 'موضوع',
            'icon': 'sell',
            'placeholder': 'موضوع پیام شما',
        }),
    )
    message = forms.CharField(
        label='متن پیام',
        widget=MduiTextarea(attrs={
            'label': 'متن پیام',
            'icon': 'chat',
            'placeholder': 'پیام خود را بنویسید...',
            'rows': '5',
            'autosize': 'true',
            'max-rows': '10',
        }),
    )

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not phone.replace('+', '').replace('-', '').replace(' ', '').isdigit():
            raise forms.ValidationError('شماره تماس معتبر نیست.')
        return phone
