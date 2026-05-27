# Generated for the flower shop inventory app.
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="FlowerInventoryItem",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "supplier_inventory_id",
                    models.PositiveIntegerField(
                        blank=True,
                        db_index=True,
                        help_text="ID of the supplier inventory item that was purchased.",
                        null=True,
                    ),
                ),
                ("type_of_flower", models.CharField(max_length=120)),
                ("quantity", models.PositiveIntegerField()),
                ("cost", models.DecimalField(decimal_places=2, max_digits=8)),
                (
                    "purchase_total",
                    models.DecimalField(
                        blank=True,
                        decimal_places=2,
                        max_digits=10,
                        null=True,
                    ),
                ),
                ("purchased_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-purchased_at", "-id"],
            },
        ),
    ]
