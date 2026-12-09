from django.core.management.base import BaseCommand

from plans.foods import load_seed


class Command(BaseCommand):
    help = 'Load or refresh the built-in food database'

    def handle(self, *args, **opts):
        load_seed()
        self.stdout.write('Foods loaded.')
