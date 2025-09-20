from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True )

    class Meta:
        abstract = True

class Order(TimestampMixin):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    parent_order = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='sub_orders')
    name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()
    measurements = models.JSONField() 
    status = models.CharField(max_length=20, default="active")

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"

    def get_parent_order(self):
        """Return the parent order if it exists."""
        return self.parent_order

    def get_sub_orders(self):
        """Return a queryset of all sub-orders for this order."""
        return self.sub_orders.all()


class OrderItem(TimestampMixin):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    item_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    customization = models.TextField(blank=True)
    trial_date = models.DateField(null=True, blank=True)  
    order_stages = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.item_name} (x{self.quantity})"
    
class Payment(TimestampMixin):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    advance_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    pending_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    def __str__(self):
        return f"Payment for Order {self.order.id} - Advance: {self.advance_payment}, Pending: {self.pending_payment}"
    
    def save(self, *args, **kwargs):
        self.total_payment = self.advance_payment + self.pending_payment
        super().save(*args, **kwargs)

