from django.shortcuts import render, get_object_or_404
from .models import Product


def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


def about(request):
    return render(request, 'about.html')


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'product.html', {'product': product})


# ---------- Сагс ----------
from django.contrib import messages
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from .cart import Cart


def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart.html', {'items': cart.items(), 'total': cart.total()})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        qty = max(1, int(request.POST.get('qty', 1)))
    except ValueError:
        qty = 1
    Cart(request).add(product.pk, qty)
    messages.success(request, f'"{product.name}" сагсанд нэмэгдлээ.')
    return redirect(request.POST.get('next') or 'cart')


@require_POST
def cart_update(request, pk):
    get_object_or_404(Product, pk=pk)
    try:
        qty = int(request.POST.get('qty', 1))
    except ValueError:
        qty = 1
    Cart(request).set(pk, qty)
    return redirect('cart')


@require_POST
def cart_remove(request, pk):
    Cart(request).remove(pk)
    return redirect('cart')


@require_POST
def cart_clear(request):
    Cart(request).clear()
    return redirect('cart')


# ---------- Бүртгэл ----------
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Амжилттай бүртгэгдлээ. Тавтай морил!')
        return redirect('home')
    return render(request, 'register.html', {'form': form})


@login_required
def profile(request):
    return render(request, 'profile.html')


# ---------- Бүртгэл / Нэвтрэх ----------
from django.contrib.auth import login
from .forms import RegisterForm


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)  # signal нь зочны сагсыг нэгтгэнэ
        messages.success(request, f'Тавтай морил, {user.username}! Бүртгэл амжилттай үүслээ.')
        return redirect('home')
    return render(request, 'register.html', {'form': form})
