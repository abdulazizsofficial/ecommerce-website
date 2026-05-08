from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product, Review, UserProfile


class StoreFlowTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(username='admin1', password='pass12345')
        UserProfile.objects.create(user=self.admin_user, user_type=UserProfile.ADMIN, store_name='Admin Store')
        self.customer = User.objects.create_user(username='customer1', password='pass12345')
        UserProfile.objects.create(user=self.customer, user_type=UserProfile.CUSTOMER, address='Dhaka')
        self.category = Category.objects.create(admin=self.admin_user, name='Electronics', description='Devices')
        self.product = Product.objects.create(
            admin=self.admin_user,
            category=self.category,
            name='Headphone',
            price=1200,
            stock=5,
            description='Simple headphone',
        )

    def test_registration_creates_profile(self):
        response = self.client.post(reverse('register'), {
            'username': 'newcustomer',
            'email': 'new@example.com',
            'password1': 'strong-pass-123',
            'password2': 'strong-pass-123',
            'user_type': UserProfile.CUSTOMER,
        })
        self.assertRedirects(response, reverse('profile'))
        self.assertTrue(UserProfile.objects.filter(user__username='newcustomer', user_type=UserProfile.CUSTOMER).exists())

    def test_admin_can_create_category_and_product(self):
        self.client.login(username='admin1', password='pass12345')
        response = self.client.post(reverse('categories'), {'name': 'Books', 'description': 'Reading items'})
        self.assertRedirects(response, reverse('categories'))
        category = Category.objects.get(name='Books')

        response = self.client.post(reverse('manage_products'), {
            'name': 'Django Book',
            'category': category.id,
            'price': '500.00',
            'stock': 3,
            'description': 'Learn Django',
        })
        self.assertRedirects(response, reverse('manage_products'))
        self.assertTrue(Product.objects.filter(name='Django Book', admin=self.admin_user).exists())

    def test_customer_can_browse_order_and_review(self):
        self.client.login(username='customer1', password='pass12345')
        response = self.client.get(reverse('browse_products'), {'q': 'Head', 'category': self.category.id})
        self.assertContains(response, 'Headphone')

        response = self.client.post(reverse('create_order'), {
            'product': self.product.id,
            'quantity': 2,
            'payment_method': 'Cash on Delivery',
            'transaction_details': 'COD',
            'payment_status': 'Pending',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(Order.objects.count(), 1)

        response = self.client.post(reverse('create_review'), {
            'product': self.product.id,
            'rating': 5,
            'comments': 'Good product',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertEqual(Review.objects.count(), 1)

# Create your tests here.
