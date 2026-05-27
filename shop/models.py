from decimal import Decimal

from django.db import models


class FlowerInventoryItem(models.Model):
    supplier_inventory_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        db_index=True,
        help_text="ID of the supplier inventory item that was purchased.",
    )
    type_of_flower = models.CharField(max_length=120)
    quantity = models.PositiveIntegerField()
    cost = models.DecimalField(max_digits=8, decimal_places=2)
    purchase_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-purchased_at", "-id"]

    def __str__(self):
        return f"{self.type_of_flower} ({self.quantity})"

    @property
    def total_value(self):
        if self.purchase_total is not None:
            return self.purchase_total
        return Decimal(self.quantity) * self.cost
