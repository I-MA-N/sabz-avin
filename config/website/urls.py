from django.urls import path

from . import views

app_name = 'website'

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/like/', views.like_product, name='like_product'),
    path('products/<int:pk>/unlike/', views.unlike_product, name='unlike_product'),
    path('products/<int:pk>/comments/', views.add_comment, name='add_comment'),
    path('cart/', views.cart_detail, name='cart'),
    path('cart/add/<int:pk>/', views.cart_add, name='cart_add'),
    path('cart/items/<int:pk>/update/', views.cart_update, name='cart_update'),
    path('cart/items/<int:pk>/remove/', views.cart_remove, name='cart_remove'),
    path('cart/discount/', views.apply_discount, name='apply_discount'),
    path('cart/discount/remove/', views.remove_discount, name='remove_discount'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/<int:pk>/payment/', views.payment_success, name='payment_success'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_edit, name='profile'),
]
