import json
from pathlib import Path

from .models import Food

SEED = Path(__file__).parent / 'data' / 'foods.json'


def load_seed(model=Food):
    """Idempotently load the built-in food database."""
    for row in json.loads(SEED.read_text()):
        row = dict(row, allergens=','.join(row['allergens']))
        model.objects.update_or_create(name=row.pop('name'), owner=None, defaults=row)
