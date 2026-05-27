# Flower Shop Employee Inventory

Django site for employees to view purchased bulk flower inventory and buy more stock from an external supplier API.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Only staff users can access the inventory and supplier pages. Superusers are staff by default. For a normal employee account, check **Staff status** in Django admin.

Users
username: root
password: !summer!

username: employee
password: !summer!

## Pages

- `http://127.0.0.1:8000/inventory/` lists locally purchased inventory.
- `http://127.0.0.1:8000/supplier/` lists supplier inventory and posts purchases.

## Supplier API Configuration

The app uses these environment variables:

```bash
export SUPPLIER_API_BASE_URL=https://fuzzy-engine-9ppj6gjj9937wxj-8000.app.github.dev/
export SUPPLIER_INVENTORY_PATH=/inventory/
export SUPPLIER_PURCHASE_PATH=/inventory/
```

Supplier inventory is read with `GET {SUPPLIER_API_BASE_URL}{SUPPLIER_INVENTORY_PATH}` and should return:

```json
{
  "inventory": [
    {
      "id": 1,
      "type_of_flower": "Rose",
      "quantity": 100,
      "cost": "1.50"
    }
  ]
}
```

Purchases are sent with `POST {SUPPLIER_API_BASE_URL}{SUPPLIER_PURCHASE_PATH}`:

```json
{
  "id": 1,
  "quantity": 12
}
```

The response should return the purchased item:

```json
{
  "purchased": {
    "id": 1,
    "type_of_flower": "Rose",
    "quantity": 100,
    "cost": "1.50",
    "purchased_quantity": 12,
    "purchase_total": "18.00"
  }
}
```

Every successful purchase inserts a new local inventory row.
