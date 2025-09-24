from rest_framework import serializers
from .models import Product, ProductImage, Favorite, Order, BuyerHistory, Notification

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ('id', 'image', 'alt_text')

class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = (
            'id', 'name', 'description', 'price', 'category', 'heading_category',
            'popular', 'recommended', 'heart', 'height', 'width', 'size', 'images',
            'created_at', 'updated_at'
        )

class ProductCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('name', 'description', 'price', 'category', 'heading_category',
                  'popular', 'recommended', 'heart', 'height', 'width', 'size')

class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ('id', 'user', 'product', 'created_at')
        read_only_fields = ('user', 'created_at')

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('id', 'buyer', 'product', 'quantity', 'unit_price', 'payment_status', 'created_at')
        read_only_fields = ('buyer', 'unit_price', 'created_at')

class CreateOrderSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all()
    )

    class Meta:
        model = Order
        fields = ('product', 'quantity', 'payment_status')


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'title', 'message', 'created_at', 'read', 'related_order', 'related_product')
