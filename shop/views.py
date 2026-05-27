from decimal import Decimal, InvalidOperation
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import PurchaseForm
from .models import FlowerInventoryItem
from .supplier_api import SupplierAPIClient, SupplierAPIError


def employee_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)

    return wrapper


@employee_required
def inventory_list(request):
    inventory = FlowerInventoryItem.objects.all()
    total_stems = sum(item.quantity for item in inventory)
    total_spend = sum((item.total_value for item in inventory), Decimal("0.00"))
    return render(
        request,
        "shop/inventory_list.html",
        {
            "inventory": inventory,
            "total_stems": total_stems,
            "total_spend": total_spend,
        },
    )


@employee_required
@require_http_methods(["GET", "POST"])
def supplier_inventory(request):
    client = SupplierAPIClient.from_settings()

    if request.method == "POST":
        form = PurchaseForm(request.POST)
        if form.is_valid():
            try:
                purchased = client.purchase(
                    item_id=form.cleaned_data["id"],
                    quantity=form.cleaned_data["quantity"],
                )
                _create_inventory_item(purchased, form.cleaned_data["quantity"])
            except (SupplierAPIError, KeyError, TypeError, ValueError, InvalidOperation) as exc:
                messages.error(request, str(exc))
            else:
                messages.success(request, "Purchase added to local inventory.")
                return redirect("inventory")
        else:
            messages.error(request, "Enter a valid purchase quantity.")

    inventory = []
    load_error = None
    try:
        inventory = client.list_inventory()
    except SupplierAPIError as exc:
        load_error = str(exc)

    return render(
        request,
        "shop/supplier_inventory.html",
        {
            "inventory": inventory,
            "load_error": load_error,
        },
    )


def _create_inventory_item(purchased, requested_quantity):
    purchased_quantity = int(purchased.get("purchased_quantity", requested_quantity))
    cost = Decimal(str(purchased["cost"]))
    purchase_total = purchased.get("purchase_total")
    if purchase_total is None:
        purchase_total = cost * purchased_quantity
    else:
        purchase_total = Decimal(str(purchase_total))

    return FlowerInventoryItem.objects.create(
        supplier_inventory_id=purchased.get("id"),
        type_of_flower=purchased["type_of_flower"],
        quantity=purchased_quantity,
        cost=cost,
        purchase_total=purchase_total,
    )
