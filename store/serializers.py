from rest_framework import serializers
from .models import Product, Cart, CartItem, Order, OrderItem


class ProductSerializer(serializers.ModelSerializer):
    user_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = Product
        fields = ("id", "name", "description", "user_price", "quantity")


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(quantity__gt=0),
        source="product",
        write_only=True,
    )
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ("id", "product", "product_id", "quantity", "line_total")

    def get_line_total(self, obj):
        return obj.product.user_price * obj.quantity


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ("id", "items", "total")

    def get_total(self, obj):
        return sum(
            item.product.user_price * item.quantity for item in obj.items.all()
        )


class CartItemWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ("product", "quantity")
        extra_kwargs = {"product": {"required": False}, "quantity": {"required": False}}

    def validate_quantity(self, value):
        if value is not None and value < 1:
            raise serializers.ValidationError("Количество должно быть не меньше 1.")
        return value

    def validate_product(self, product):
        if product.quantity < 1:
            raise serializers.ValidationError("Товар отсутствует на складе.")
        return product


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ("product", "quantity", "price_paid")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ("id", "user", "total", "status", "created_at", "items")
        read_only_fields = ("user", "total", "status", "created_at", "items")
