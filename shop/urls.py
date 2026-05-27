from django.urls import path

from . import views


urlpatterns = [
    path("inventory/", views.inventory_list, name="inventory"),
    path("supplier/", views.supplier_inventory, name="supplier"),
]
