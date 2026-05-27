import json
from urllib import error, request

from django.conf import settings


class SupplierAPIError(Exception):
    """Raised when the supplier API cannot complete a request."""


class SupplierAPIClient:
    def __init__(self, base_url, inventory_path, purchase_path, timeout=10):
        self.base_url = base_url.rstrip("/")
        self.inventory_path = inventory_path
        self.purchase_path = purchase_path
        self.timeout = timeout

    @classmethod
    def from_settings(cls):
        return cls(
            base_url=settings.SUPPLIER_API_BASE_URL,
            inventory_path=settings.SUPPLIER_INVENTORY_PATH,
            purchase_path=settings.SUPPLIER_PURCHASE_PATH,
            timeout=settings.SUPPLIER_API_TIMEOUT,
        )

    def list_inventory(self):
        payload = self._request("GET", self.inventory_path)
        if isinstance(payload, dict):
            inventory = payload.get("inventory")
        else:
            inventory = payload

        if not isinstance(inventory, list):
            raise SupplierAPIError("Supplier inventory response was not a list.")
        return inventory

    def purchase(self, item_id, quantity):
        payload = self._request(
            "POST",
            self.purchase_path,
            body={"id": item_id, "quantity": quantity},
        )
        purchased = payload.get("purchased") if isinstance(payload, dict) else None
        if not isinstance(purchased, dict):
            raise SupplierAPIError("Supplier purchase response was missing purchased item data.")
        return purchased

    def _request(self, method, path, body=None):
        url = self._url(path)
        data = None
        headers = {"Accept": "application/json"}
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        api_request = request.Request(url, data=data, headers=headers, method=method)
        try:
            with request.urlopen(api_request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            message = self._error_message(exc)
            raise SupplierAPIError(message) from exc
        except error.URLError as exc:
            raise SupplierAPIError(f"Could not reach supplier API: {exc.reason} for url{url}") from exc
        except TimeoutError as exc:
            raise SupplierAPIError("Supplier API request timed out.") from exc
        except json.JSONDecodeError as exc:
            raise SupplierAPIError("Supplier API returned invalid JSON.") from exc

    def _url(self, path):
        return f"{self.base_url}/{path.lstrip('/')}"

    def _error_message(self, exc):
        try:
            payload = json.loads(exc.read().decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return f"Supplier API returned HTTP {exc.code}."

        if isinstance(payload, dict) and payload.get("error"):
            return payload["error"]
        return f"Supplier API returned HTTP {exc.code}."
