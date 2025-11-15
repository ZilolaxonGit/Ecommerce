from rest_framework import serializers
from .models import *


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'image', 'slug')

class ProductSerializer(serializers.ModelSerializer):
    avg_rating = serializers.IntegerField(read_only=True)
    class Meta:
        model = Product
        fields = ('id', 'name', 'image', 'slug', 'price', 'avg_rating')

class CategoryDetailSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'image', 'slug', 'products')

class ProductDetailSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name', read_only=True)
    class Meta:
        model = Product
        fields = ('id', 'name', 'image', 'slug', 'price', 'description', 'created_at', 'category')

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = Review
        fields = ('id', 'text', 'rating', 'product', 'user')

class CartSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Cart
        fields = '__all__'

class WishlistSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    class Meta:
        model = Wishlist
        fields = ('id', 'user', 'product', 'created_at')

class AddressSerializer(serializers.ModelSerializer):
    user = serializers.CharField(read_only=True)
    class Meta:
        model = Address
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'created_at', 'price', 'quantity')


class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(read_only=True, many=True)
    user = serializers.CharField(source='user.username',read_only=True)
    total_price = serializers.DecimalField(decimal_places=0, max_digits=10, read_only=True)
    class Meta:
        model = Order
        fields = ('id', 'order_items', 'user', 'status', 'address', 'total_price')

class OrderUpdateStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('status',)