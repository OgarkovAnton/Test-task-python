from decimal import Decimal

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Product, Cart, CartItem, Order, OrderItem
from .serializers import (
    ProductSerializer,
    CartSerializer,
    CartItemSerializer,
    CartItemWriteSerializer,
    OrderSerializer,
)


class ProductListView(generics.ListAPIView):
    """Список товаров (с ценой для пользователя +20%)."""
    queryset = Product.objects.filter(quantity__gt=0)
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]


class CartView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return cart


class CartAddItemView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartItemWriteSerializer

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.validated_data.get("product")
        quantity = serializer.validated_data.get("quantity")
        if not product or quantity is None:
            return Response(
                {"detail": "Укажите product и quantity."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if quantity > product.quantity:
            return Response(
                {"detail": f"На складе только {product.quantity} шт."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity},
        )
        if not created:
            item.quantity += quantity
            if item.quantity > product.quantity:
                return Response(
                    {"detail": f"На складе только {product.quantity} шт."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            item.save()
        return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartItemSerializer

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user).select_related("product")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return CartItemWriteSerializer
        return CartItemSerializer

    def perform_update(self, serializer):
        item = serializer.instance
        new_qty = serializer.validated_data.get("quantity", item.quantity)
        if new_qty > item.product.quantity:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(f"На складе только {item.product.quantity} шт.")
        serializer.save()


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderCreateView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = list(cart.items.select_related("product").all())
        if not items:
            return Response(
                {"detail": "Корзина пуста."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        total = Decimal("0")
        order_items_data = []
        for item in items:
            price = item.product.user_price
            total += price * item.quantity
            order_items_data.append({
                "product": item.product,
                "quantity": item.quantity,
                "price_paid": price,
            })
            if item.quantity > item.product.quantity:
                return Response(
                    {"detail": f"Недостаточно товара «{item.product.name}» на складе."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        if request.user.balance < total:
            return Response(
                {"detail": f"Недостаточно средств. Нужно: {total}, на балансе: {request.user.balance}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order = Order.objects.create(user=request.user, total=total, status="paid")
        for data in order_items_data:
            OrderItem.objects.create(order=order, **data)
            data["product"].quantity -= data["quantity"]
            data["product"].save(update_fields=["quantity"])
        request.user.balance -= total
        request.user.save(update_fields=["balance"])
        cart.items.all().delete()
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED,
        )
