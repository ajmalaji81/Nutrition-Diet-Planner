from django.db import migrations

import json
from pathlib import Path


def seed(apps, schema_editor):
    Food = apps.get_model('plans', 'Food')
    path = Path(__file__).resolve().parent.parent / 'data' / 'foods.json'
    for row in json.loads(path.read_text()):
        row = dict(row, allergens=','.join(row['allergens']))
        Food.objects.update_or_create(name=row.pop('name'), defaults=row)


class Migration(migrations.Migration):
    dependencies = [('plans', '0002_food_diet_allergies')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
