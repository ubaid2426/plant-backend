from django.contrib import admin
from .models import Product, ProductImage, Favorite, Order, BuyerHistory, Notification

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'category', 'heading_category', 'popular', 'recommended', 'heart')
    list_filter = ('category', 'heading_category', 'popular', 'recommended')
    search_fields = ('name', 'description', 'heading_category')
    inlines = [ProductImageInline]

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'image')

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'created_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'buyer', 'product', 'quantity', 'payment_status', 'created_at')
    list_filter = ('payment_status',)

@admin.register(BuyerHistory)
class BuyerHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'buyer_name', 'product_name', 'amount', 'quantity', 'payment_status', 'date')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'read', 'created_at')
    list_filter = ('read',)
