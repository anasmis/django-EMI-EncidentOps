"""Train the AI classification engine: python manage.py train_ai"""

from django.core.management.base import BaseCommand

from ai_classifier.training import train_all


class Command(BaseCommand):
    help = "Train the AI incident classification & routing models."

    def handle(self, *args, **options):
        self.stdout.write("Training AI models...")
        meta = train_all()
        for key, value in meta.items():
            self.stdout.write(f"  {key}: {value}")
        self.stdout.write(self.style.SUCCESS("AI models trained successfully."))
