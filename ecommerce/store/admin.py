from django.contrib import admin

from .models import Category, Order, Product, Review, UserProfile


admin.site.register(UserProfile)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(Review)

# Register your models here.
