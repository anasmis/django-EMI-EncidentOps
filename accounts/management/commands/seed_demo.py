"""Seed the database with categories, users, technicians and demo tickets.

    python manage.py seed_demo

Idempotent: running it twice will not duplicate the core accounts/categories.
"""

import random

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Role, User
from ai_classifier.constants import DEFAULT_CATEGORIES
from ai_classifier.seed_corpus import SEED_EXAMPLES
from categories.models import Category
from technicians.models import TechnicianProfile
from tickets import services
from tickets.models import Comment, Status, Ticket


class Command(BaseCommand):
    help = "Seed demo data (categories, users, technicians, tickets)."

    def add_arguments(self, parser):
        parser.add_argument("--tickets", type=int, default=40)

    def handle(self, *args, **options):
        self.stdout.write("Seeding categories…")
        cats = {}
        for c in DEFAULT_CATEGORIES:
            obj, _ = Category.objects.update_or_create(
                name=c["name"],
                defaults={
                    "icon": c["icon"],
                    "color": c["color"],
                    "keywords": c["keywords"],
                    "default_department": c["default_department"],
                    "is_active": True,
                },
            )
            cats[c["name"]] = obj

        self.stdout.write("Creating users…")
        admin = self._user("admin", "Amine", "Benali", Role.ADMIN, is_staff=True,
                           is_superuser=True)
        techs = [
            self._tech("tech_reseau", "Sara", "Network Team", ["Réseau"], cats),
            self._tech("tech_devops", "Youssef", "DevOps",
                       ["Serveur", "Base de données"], cats),
            self._tech("tech_secu", "Khalid", "Security Team", ["Sécurité"], cats),
            self._tech("tech_support", "Imane", "IT Support",
                       ["Logiciel", "Matériel", "Compte utilisateur"], cats),
        ]
        users = [
            self._user(f"user{i}", name, "Etudiant", Role.USER)
            for i, name in enumerate(
                ["Omar", "Nada", "Hamza", "Lina", "Reda", "Salma"], start=1
            )
        ]

        self.stdout.write("Creating demo tickets…")
        n = options["tickets"]
        examples = SEED_EXAMPLES * ((n // len(SEED_EXAMPLES)) + 1)
        random.shuffle(examples)
        statuses = [
            Status.OPEN, Status.IN_PROGRESS, Status.WAITING_INFO,
            Status.RESOLVED, Status.RESOLVED, Status.CLOSED,
        ]
        created = 0
        for text, cat_name, prio in examples[:n]:
            requester = random.choice(users)
            ticket = Ticket(
                title=text[:80],
                description=text + ". Merci de traiter rapidement.",
                category=cats.get(cat_name),
                priority=prio,
                location=random.choice(
                    ["Bâtiment A", "Amphi 2", "Salle B12", "Bureau 14", "Bibliothèque"]
                ),
            )
            services.create_ticket(ticket, requester)
            # Backdate creation for a realistic trend.
            ticket.created_at = timezone.now() - timezone.timedelta(
                days=random.randint(0, 13), hours=random.randint(0, 23)
            )
            ticket.save(update_fields=["created_at"])

            new_status = random.choice(statuses)
            if new_status in Ticket.CLOSED_STATES:
                services.change_status(ticket, new_status, random.choice(techs))
            elif new_status != Status.OPEN:
                services.change_status(ticket, new_status, random.choice(techs))

            if random.random() < 0.4:
                Comment.objects.create(
                    ticket=ticket,
                    author=random.choice(techs),
                    body="Nous analysons le problème, merci de votre patience.",
                )
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. {Category.objects.count()} catégories, "
            f"{User.objects.count()} utilisateurs, {created} tickets créés."
        ))
        self.stdout.write(
            "Comptes de démo (mot de passe : Passw0rd! ) — "
            "admin / tech_support / user1 …"
        )

    # -- helpers -----------------------------------------------------------
    def _user(self, username, first, last, role, is_staff=False, is_superuser=False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": f"{username}@incidentops.local",
                "first_name": first,
                "last_name": last,
                "role": role,
                "is_staff": is_staff,
                "is_superuser": is_superuser,
            },
        )
        if created:
            user.set_password("Passw0rd!")
            user.save()
        return user

    def _tech(self, username, first, department, specialties, cats):
        user = self._user(username, first, "Technicien", Role.TECHNICIAN)
        profile, _ = TechnicianProfile.objects.get_or_create(user=user)
        profile.department = department
        profile.max_active_tickets = 25
        profile.save()
        profile.specialties.set([cats[s] for s in specialties if s in cats])
        return user
