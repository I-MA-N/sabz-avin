from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST, require_http_methods

from .cart import (
    add_product_to_cart,
    clear_cart,
    clear_discount,
    get_cart_items,
    get_discount,
    merge_guest_cart,
    remove_product_from_cart,
    update_cart_quantity,
)
from .forms import (
    CheckoutForm,
    CommentForm,
    ContactForm,
    DiscountForm,
    LoginForm,
    ProfileForm,
    RegisterForm,
)
from .models import Order, OrderItem, Product, ProductComment, ProductLike, Profile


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
            'comments': product.comments.select_related('user', 'user__profile'),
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


def cart_detail(request):
    """Show the cart of a guest or a logged-in user."""
    items = get_cart_items(request)
    subtotal = sum(item['line_total'] for item in items)
    return render(
        request,
        'website/cart.html',
        {
            'page': 'cart',
            'items': items,
            'subtotal': subtotal,
        },
    )


@require_POST
def cart_add(request, pk):
    """Add a product to the cart."""
    product = get_object_or_404(Product, pk=pk, is_active=True)
    quantity = request.POST.get('quantity', 1)
    add_product_to_cart(request, product, quantity)
    messages.success(request, f'«{product.name}» به سبد خرید اضافه شد.')
    return redirect('website:cart')


@require_POST
def cart_update(request, pk):
    """Change the quantity of a cart item."""
    product = get_object_or_404(Product, pk=pk)
    quantity = request.POST.get('quantity', 1)
    update_cart_quantity(request, product, quantity)
    return redirect('website:cart')


@require_POST
def cart_remove(request, pk):
    """Remove a product from the cart."""
    product = get_object_or_404(Product, pk=pk)
    remove_product_from_cart(request, product)
    messages.success(request, f'«{product.name}» از سبد خرید حذف شد.')
    return redirect('website:cart')


@login_required
@require_POST
def apply_discount(request):
    """Validate and store a fixed discount code for the checkout."""
    form = DiscountForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data['code'].strip().upper()
        if code in settings.DISCOUNT_CODES:
            request.session['discount_code'] = code
            messages.success(request, f'کد تخفیف «{code}» اعمال شد.')
        else:
            clear_discount(request)
            messages.error(request, 'کد تخفیف واردشده معتبر نیست.')
    else:
        messages.error(request, 'لطفاً یک کد تخفیف معتبر وارد کنید.')
    return redirect('website:checkout')


@login_required
@require_POST
def remove_discount(request):
    """Remove the discount code from the checkout."""
    clear_discount(request)
    messages.success(request, 'کد تخفیف حذف شد.')
    return redirect('website:checkout')


@login_required
def checkout(request):
    """Review the cart, apply a discount, and place the order."""
    items = get_cart_items(request)
    if not items:
        messages.info(request, 'سبد خرید شما خالی است.')
        return redirect('website:cart')

    subtotal = sum(item['line_total'] for item in items)
    discount_code, discount_percent = get_discount(request)
    discount_amount = subtotal * discount_percent // 100
    total = subtotal - discount_amount

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    subtotal=subtotal,
                    discount_code=discount_code,
                    discount_amount=discount_amount,
                    total=total,
                    delivery_time=form.cleaned_data['delivery_time'],
                    notes=form.cleaned_data['notes'],
                )
                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=item['product'],
                        product_name=item['product'].name,
                        unit_price=item['product'].price,
                        quantity=item['quantity'],
                    )
                    for item in items
                ])
                clear_cart(request)
                clear_discount(request)
            messages.success(request, 'سفارش شما ثبت شد و پرداخت با موفقیت انجام شد.')
            return redirect('website:payment_success', pk=order.pk)
        messages.error(request, 'لطفاً خطاهای مشخص‌شده در فرم را برطرف کنید.')
    else:
        form = CheckoutForm()

    return render(
        request,
        'website/checkout.html',
        {
            'page': 'cart',
            'items': items,
            'subtotal': subtotal,
            'discount_code': discount_code,
            'discount_percent': discount_percent,
            'discount_amount': discount_amount,
            'total': total,
            'form': form,
            'discount_form': DiscountForm(),
        },
    )


@login_required
def payment_success(request, pk):
    """Mock payment result page; no real gateway is connected."""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(
        request,
        'website/payment_success.html',
        {'page': 'dashboard', 'order': order},
    )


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
            merge_guest_cart(request)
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
            merge_guest_cart(request)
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
    """Dashboard page with account details and recent orders."""
    orders = request.user.orders.prefetch_related('items')[:10]
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        },
    )
    return render(
        request,
        'website/dashboard.html',
        {'page': 'dashboard', 'orders': orders, 'profile': profile},
    )


@login_required
def profile_edit(request):
    """Let the logged-in user edit their profile and upload an avatar."""
    profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        },
    )

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'اطلاعات پروفایل شما با موفقیت به‌روزرسانی شد.')
            return redirect('website:profile')
        messages.error(request, 'لطفاً خطاهای مشخص‌شده در فرم را برطرف کنید.')
    else:
        form = ProfileForm(instance=profile)

    return render(
        request,
        'website/profile.html',
        {'page': 'profile', 'form': form, 'profile': profile},
    )
