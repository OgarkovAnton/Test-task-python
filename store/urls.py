from django.urls import path
from . import views

urlpatterns = [
    path("products/", views.ProductListView.as_view()),
    path("cart/", views.CartView.as_view()),
    path("cart/items/", views.CartAddItemView.as_view()),
    path("cart/items/<int:pk>/", views.CartItemDetailView.as_view()),
    path("orders/", views.OrderListView.as_view()),
    path("orders/create/", views.OrderCreateView.as_view()),
]
