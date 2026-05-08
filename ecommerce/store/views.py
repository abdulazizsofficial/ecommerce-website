from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import (
    AdminProfileForm,
    CategoryForm,
    CustomerProfileForm,
    OrderForm,
    ProductForm,
    RegistrationForm,
    ReviewForm,
)
from .models import Category, Order, Product, Review, UserProfile


def is_admin_user(user):
    return hasattr(user, 'profile') and user.profile.user_type == UserProfile.ADMIN


def is_customer_user(user):
    return hasattr(user, 'profile') and user.profile.user_type == UserProfile.CUSTOMER


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()
            UserProfile.objects.create(user=user, user_type=form.cleaned_data['user_type'])
            login(request, user)
            messages.success(request, 'Registration successful. Please complete your profile.')
            return redirect('profile')
    else:
        form = RegistrationForm()
    return render(request, 'store/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'store/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def profile(request):
    profile_obj = request.user.profile
    form_class = AdminProfileForm if is_admin_user(request.user) else CustomerProfileForm
    if request.method == 'POST':
        form = form_class(request.POST, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile saved successfully.')
            return redirect('dashboard')
    else:
        form = form_class(instance=profile_obj)
    return render(request, 'store/profile.html', {'form': form, 'profile_obj': profile_obj})


@login_required
def dashboard(request):
    if is_admin_user(request.user):
        products = Product.objects.filter(admin=request.user)
        orders = Order.objects.filter(product__admin=request.user)
        categories_count = Category.objects.filter(admin=request.user).count()
        return render(request, 'store/admin_dashboard.html', {
            'products': products,
            'orders': orders,
            'categories_count': categories_count,
        })

    orders = Order.objects.filter(customer=request.user)
    reviews = Review.objects.filter(customer=request.user)
    return render(request, 'store/customer_dashboard.html', {'orders': orders, 'reviews': reviews})


@login_required
def categories(request):
    if not is_admin_user(request.user):
        messages.error(request, 'Only admin users can manage categories.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.admin = request.user
            category.save()
            messages.success(request, 'Category added successfully.')
            return redirect('categories')
    else:
        form = CategoryForm()
    category_list = Category.objects.filter(admin=request.user)
    return render(request, 'store/categories.html', {'form': form, 'categories': category_list})


@login_required
def manage_products(request):
    if not is_admin_user(request.user):
        messages.error(request, 'Only admin users can manage products.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, admin_user=request.user)
        if form.is_valid():
            product = form.save(commit=False)
            product.admin = request.user
            product.save()
            messages.success(request, 'Product added successfully.')
            return redirect('manage_products')
    else:
        form = ProductForm(admin_user=request.user)
    products = Product.objects.filter(admin=request.user)
    return render(request, 'store/manage_products.html', {'form': form, 'products': products})


@login_required
def browse_products(request):
    products = Product.objects.select_related('category').filter(stock__gt=0)
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)
    categories_list = Category.objects.all()
    return render(request, 'store/browse_products.html', {
        'products': products,
        'categories': categories_list,
        'query': query,
        'selected_category': category_id,
    })


@login_required
def create_order(request):
    if not is_customer_user(request.user):
        messages.error(request, 'Only customers can place orders.')
        return redirect('dashboard')
    selected_product = Product.objects.filter(id=request.GET.get('product')).first()
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user
            order.product.stock -= order.quantity
            order.product.save()
            order.save()
            messages.success(request, 'Order placed successfully.')
            return redirect('dashboard')
    else:
        form = OrderForm(selected_product=selected_product)
    return render(request, 'store/order.html', {'form': form})


@login_required
def create_review(request):
    if not is_customer_user(request.user):
        messages.error(request, 'Only customers can create reviews.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = ReviewForm(request.POST, customer=request.user)
        if form.is_valid():
            review = form.save(commit=False)
            review.customer = request.user
            review.save()
            messages.success(request, 'Review submitted successfully.')
            return redirect('dashboard')
    else:
        form = ReviewForm(customer=request.user)
    return render(request, 'store/review.html', {'form': form})

# Create your views here.
