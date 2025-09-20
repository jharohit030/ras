# api/urls.py

from django.urls import path
from .views import LoginView, OrderListCreateView, OrderUpdateView, LogoutView, PaymentListCreateView, UpdatePaymentView
urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('orders/', OrderListCreateView.as_view(), name='create_order'),
    path('order-update/<int:parent_order_id>/<int:order_id>/', OrderUpdateView.as_view(), name='update-order-stage'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('payment/<int:order_id>/', PaymentListCreateView.as_view(), name='create_payment'),
    path('payment/<int:payment_id>/', UpdatePaymentView.as_view(), name='update_payment'),
]
