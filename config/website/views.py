from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST, require_http_methods

from .forms import CommentForm, ContactForm, LoginForm, RegisterForm
from .models import Product, ProductComment, ProductLike


def get_liked_product_ids(user):
    """Return the ids of the products the given user has liked."""
    if not user.is_authenticated:
        return set()
    return set(
        ProductLike.objects.filter(user=user).values_list('product_id', flat=True)
    )


def home(request):
    """Home page with the latest active products."""
    products = Product.objects.filter(is_active=True)[:6]
    return render(
        request,
        'website/home.html',
        {
            'page': 'home',
            'products': products,
            'liked_ids': get_liked_product_ids(request.user),
        },
    )


def product_list(request):
    """List all active products."""
    products = Product.objects.filter(is_active=True)
    return render(
        request,
        'website/products.html',
        {
            'page': 'products',
            'products': products,
            'liked_ids': get_liked_product_ids(request.user),
        },
    )


def product_detail(request, pk):
    """Show a single active product with its comments."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(
        request,
        'website/product_detail.html',
        {
            'page': 'products',
            'product': product,
            'comments': product.comments.select_related('user'),
            'comment_form': CommentForm(),
            'is_liked': product.pk in get_liked_product_ids(request.user),
        },
    )


@login_required
@require_POST
def add_comment(request, pk):
    """Save a comment from the current user for the given product."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.product = product
        comment.user = request.user
        comment.save()
        messages.success(request, 'نظر شما با موفقیت ثبت شد.')
    else:
        messages.error(request, 'متن نظر معتبر نیست. لطفاً دوباره تلاش کنید.')
    return redirect(f'{product.get_absolute_url()}#comments')


@login_required
@require_POST
def like_product(request, pk):
    """Add a like from the current user to a product."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    ProductLike.objects.get_or_create(user=request.user, product=product)
    return JsonResponse({'liked': True})


@login_required
@require_http_methods(['DELETE'])
def unlike_product(request, pk):
    """Remove the current user's like from a product."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    ProductLike.objects.filter(user=request.user, product=product).delete()
    return JsonResponse({'liked': False})


def about(request):
    """About page."""
    return render(request, 'website/about.html', {'page': 'about'})


def contact(request):
    """Contact page with the message submission form."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                'پیام شما با موفقیت ثبت شد. همکاران ما در اولین فرصت با شما تماس می‌گیرند.',
            )
            return redirect('website:contact')
        messages.error(request, 'لطفاً خطاهای مشخص‌شده در فرم را برطرف کنید.')
    else:
        form = ContactForm()

    return render(request, 'website/contact.html', {'page': 'contact', 'form': form})


def register(request):
    """Register new users and log them in automatically after signup."""
    if request.user.is_authenticated:
        return redirect('website:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                f'{user.first_name or user.username} عزیز، حساب شما با موفقیت ساخته شد. خوش آمدید!',
            )
            return redirect('website:home')
        messages.error(request, 'لطفاً خطاهای مشخص‌شده در فرم را برطرف کنید.')
    else:
        form = RegisterForm()

    return render(request, 'website/register.html', {'page': 'register', 'form': form})


def login_view(request):
    """Log users in."""
    if request.user.is_authenticated:
        return redirect('website:home')

    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'با موفقیت وارد حساب کاربری خود شدید.')
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect('website:home')
        messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
    else:
        form = LoginForm(request)

    return render(
        request,
        'website/login.html',
        {'page': 'login', 'form': form, 'next': next_url},
    )


def logout_view(request):
    """Log users out."""
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'از حساب کاربری خود خارج شدید.')
    return redirect('website:home')


@login_required
def dashboard(request):
    """Simple dashboard page showing the login state."""
    return render(request, 'website/dashboard.html', {'page': 'dashboard'})
