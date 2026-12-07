from django.db import migrations
from django.utils.text import slugify


DEFAULT_CATEGORIES = [
    ("Fashion & Apparel", False),
    ("Lifestyle & Home", False),
    ("Media & Entertainment", False),
    ("Jewellery & Accessories", False),
    ("Automotive & Accessories", False),
    ("Electronics & Gadgets", False),
    ("Hospitality & Equipment", False),
    ("Travel & Luggage", False),
    ("Beauty & Personal Care", False),
    ("Healthcare & Wellness", False),
    ("Entertainment & Gaming", False),
    ("Events & Celebrations", False),
    ("Marketing & Advertising", True),
    ("Finance & Accounting", True),
    ("Operations & Supply Chain", True),
    ("Human Resources & Recruitment", True),
    ("Legal & Compliance", True),
    ("Sales & Business Development", True),
    ("Technology & IT Services", True),
    ("Agriculture & Farming", True),
    ("Construction & Real Estate", True),
    ("Transport & Logistics", True),
    ("Household & Craftsman Services", True),
]


def seed_default_categories(apps, schema_editor):
    Category = apps.get_model("api", "Category")
    for name, is_service in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(
            name=name,
            defaults={
                "is_service": is_service,
                "slug": slugify(name),
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0040_usercategoryaffinityhistory"),
    ]

    operations = [
        migrations.RunPython(seed_default_categories, migrations.RunPython.noop),
    ]
