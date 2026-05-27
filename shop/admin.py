from django.contrib import admin

from .models import FlowerInventoryItem


@admin.register(FlowerInventoryItem)
class FlowerInventoryItemAdmin(admin.ModelAdmin):
    list_display = (
        "type_of_flower",
        "quantity",
        "cost",
        "purchase_total",
        "supplier_inventory_id",
        "purchased_at",
    )
    list_filter = ("type_of_flower", "purchased_at")
    search_fields = ("type_of_flower",)
    readonly_fields = ("purchased_at",)
