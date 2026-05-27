from decimal import Decimal
from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import FlowerInventoryItem


class InventoryAccessTests(TestCase):
    def test_inventory_requires_staff_user(self):
        user = get_user_model().objects.create_user(
            username="cashier",
            password="test-pass",
            is_staff=False,
        )
        self.client.force_login(user)

        response = self.client.get(reverse("inventory"))

        self.assertEqual(response.status_code, 403)


class SupplierPurchaseTests(TestCase):
    def setUp(self):
        self.employee = get_user_model().objects.create_user(
            username="manager",
            password="test-pass",
            is_staff=True,
        )
        self.client.force_login(self.employee)

    @patch("shop.views.SupplierAPIClient.from_settings")
    def test_purchase_creates_new_local_inventory_row(self, from_settings):
        supplier = Mock()
        supplier.purchase.return_value = {
            "id": 44,
            "type_of_flower": "Tulip",
            "quantity": 200,
            "cost": "1.25",
            "purchased_quantity": 24,
            "purchase_total": "30.00",
        }
        from_settings.return_value = supplier

        response = self.client.post(
            reverse("supplier"),
            {"id": "44", "quantity": "24"},
        )

        self.assertRedirects(response, reverse("inventory"))
        item = FlowerInventoryItem.objects.get()
        self.assertEqual(item.supplier_inventory_id, 44)
        self.assertEqual(item.type_of_flower, "Tulip")
        self.assertEqual(item.quantity, 24)
        self.assertEqual(item.cost, Decimal("1.25"))
        self.assertEqual(item.purchase_total, Decimal("30.00"))
        supplier.purchase.assert_called_once_with(item_id=44, quantity=24)

    @patch("shop.views.SupplierAPIClient.from_settings")
    def test_each_purchase_inserts_another_row(self, from_settings):
        supplier = Mock()
        supplier.purchase.return_value = {
            "id": 44,
            "type_of_flower": "Tulip",
            "quantity": 200,
            "cost": "1.25",
            "purchased_quantity": 10,
            "purchase_total": "12.50",
        }
        from_settings.return_value = supplier

        for _ in range(2):
            self.client.post(reverse("supplier"), {"id": "44", "quantity": "10"})

        self.assertEqual(FlowerInventoryItem.objects.count(), 2)
