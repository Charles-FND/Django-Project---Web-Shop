from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect
from . import models
from django.contrib import messages
from . import form
from django.contrib.auth.decorators import login_required

# Create your views here.
def home(request):
    products = models.Product.objects.filter(trending=1)
    return render(request, 'shop/index.html', {'products': products})

def register(request):
    if request.method == 'POST':
        form_instance = form.CustomUserForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            messages.success(request, "User created successfully")
            return redirect('home')
    else:
        form_instance = form.CustomUserForm()
    return render(request, 'shop/register.html', {'form': form_instance})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    form = AuthenticationForm()
    return render(request, 'shop/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('home')

def collection(request):
    category = models.Category.objects.filter(status=0)
    return render(request, 'shop/collection.html', {'category': category})
def collections(request, name):
    if models.Category.objects.filter(name=name, status=0).exists():
        products = models.Product.objects.filter(category__name=name)
        return render(request, 'shop/products/index.html', {'products': products, 'category_name': name})
    else:
        messages.warning(request, "No such category found")
        return redirect('collection')
def product_detail(request, cname, pname):
    try:
        product = models.Product.objects.get(name=pname, category__name=cname, category__status=0)
        return render(request, 'shop/products/product_detail.html', {'product': product})
    except models.Product.DoesNotExist:
        messages.error(request, "Product not found.")
        return redirect('collection')

@login_required(login_url='login_view')
def add_to_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        product = models.Product.objects.get(id=product_id)
        quantity = int(request.POST.get('quantity', 1))

        if product.quantity < quantity:
            messages.error(request, f'Sorry, only {product.quantity} of {product.name} available.')
            return redirect('product_detail', cname=product.category.name, pname=product.name)

        cart_item, created = models.Cart.objects.get_or_create(
            product=product, 
            user=request.user,
            defaults={'product_qty': quantity}
        )

        if not created:
            cart_item.product_qty += quantity
        
        cart_item.save()

        messages.success(request, f'{quantity} of {product.name} added to your cart.')
        return redirect('cart_detail')
    
    return redirect('home')

@login_required(login_url='login_view')
def cart_detail(request):
    cart_items = models.Cart.objects.filter(user=request.user)
    total_price = 0
    for item in cart_items:
        total_price += item.total_cost
    
    context = {
        'cart_items': cart_items,
        'total_price': total_price
    }
    return render(request, 'shop/cart_detail.html', context)

@login_required(login_url='login_view')
def remove_from_cart(request, cart_item_id):
    try:
        cart_item = models.Cart.objects.get(id=cart_item_id, user=request.user)
        cart_item.delete()
        messages.success(request, 'Item removed from your cart.')
    except models.Cart.DoesNotExist:
        messages.error(request, 'Item not found in your cart.')
    return redirect('cart_detail')