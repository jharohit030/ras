# serializers.py
from rest_framework import serializers
from .models import Order, OrderItem, Payment
from django.contrib.auth.models import User


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'item_name', 'quantity', 'price', 'customization', 'trial_date', 'order_stages']

class MeasurementSerializer(serializers.Serializer):
    upper = serializers.JSONField()
    lower = serializers.JSONField()

class OrderSerializer(serializers.ModelSerializer):
    order_items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'name', 'phone_number', 'email', 'address', 'order_items', 'measurements']

    def create(self, validated_data):
        measurements_data = validated_data.pop('measurements')
        order_items_data = validated_data.pop('order_items')

        order = Order.objects.create(**validated_data, measurements=measurements_data)

        for item_data in order_items_data:
            OrderItem.objects.create(order=order, **item_data)

        return order


class OrderListSerializer(serializers.ModelSerializer):
    parent_order_id = serializers.IntegerField(source='id', allow_null=True)
    total_quantity = serializers.SerializerMethodField()
    total_amount = serializers.SerializerMethodField()
    order_items = OrderItemSerializer(many=True)
    measurements = MeasurementSerializer()
    name = serializers.CharField(source='name')
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    phone_number = serializers.CharField(source='phone_number')
    email = serializers.EmailField(source='email')
    address = serializers.CharField(source='address')

    class Meta:
        model = Order
        fields = ['parent_order_id', 'total_quantity', 'total_amount', 'status', 'created_at', 'order_items', 'measurements', 'name', 'user', 'phone_number', 'email', 'address']

    def get_total_quantity(self, obj):
        return sum(item.quantity for item in obj.order_items.all())

    def get_total_amount(self, obj):
        return sum(item.price * item.quantity for item in obj.order_items.all())
    
class OrderItemUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = ['id', 'item_name', 'quantity', 'price', 'customization', 'trial_date', 'order_stages']

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'order', 'advance_payment', 'pending_payment', 'total_payment']

