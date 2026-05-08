from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Category, Order, Product, Review, UserProfile


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    user_type = forms.ChoiceField(choices=UserProfile.USER_TYPE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'user_type']
        labels = {
            'password1': 'Password',
            'password2': 'Confirm Password',
        }


class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['store_name', 'store_description', 'store_address']
        labels = {
            'store_name': 'Store name',
            'store_description': 'Store information',
            'store_address': 'Store address',
        }


class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['address', 'contact_number']
        labels = {
            'contact_number': 'Contact information',
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        labels = {'name': 'Category name'}


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'price', 'stock', 'description', 'image']
        labels = {'name': 'Product name'}

    def __init__(self, *args, **kwargs):
        admin_user = kwargs.pop('admin_user', None)
        super().__init__(*args, **kwargs)
        if admin_user:
            self.fields['category'].queryset = Category.objects.filter(admin=admin_user)


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['product', 'quantity', 'payment_method', 'transaction_details', 'payment_status']

    def __init__(self, *args, **kwargs):
        selected_product = kwargs.pop('selected_product', None)
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.filter(stock__gt=0)
        if selected_product:
            self.fields['product'].initial = selected_product

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        if quantity < 1:
            raise forms.ValidationError('Quantity must be at least 1.')
        return quantity

    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        quantity = cleaned_data.get('quantity')
        if product and quantity and quantity > product.stock:
            raise forms.ValidationError(f'Only {product.stock} item(s) available in stock.')
        return cleaned_data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['product', 'rating', 'comments']
        labels = {'comments': 'Comments'}

    def __init__(self, *args, **kwargs):
        customer = kwargs.pop('customer', None)
        super().__init__(*args, **kwargs)
        if customer:
            ordered_products = Product.objects.filter(orders__customer=customer).distinct()
            self.fields['product'].queryset = ordered_products
        self.fields['rating'].widget = forms.NumberInput(attrs={'min': 1, 'max': 5})
