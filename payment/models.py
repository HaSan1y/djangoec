from django.db import models
from django.contrib.auth.models import User
from item.models import Item

# Create your models here.


class Order(models.Model):
    item = models.ForeignKey(Item, related_name="orders", on_delete=models.CASCADE)
    buyer = models.ForeignKey(User, related_name="orders", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"Order {self.id} - {self.item.name}"


class Payment(models.Model):
    order = models.OneToOneField(
        Order, related_name="payment", on_delete=models.CASCADE
    )
    stripe_charge_id = models.CharField(max_length=255)
    amount = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.id} for Order {self.order.id}"
