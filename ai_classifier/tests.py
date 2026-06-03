from django.test import TestCase

from categories.models import Category

from .engine import Suggestion, classify
from .seed_corpus import SEED_EXAMPLES


class KeywordBaselineTests(TestCase):
    """Without trained models the engine must still classify via keywords."""

    def setUp(self):
        Category.objects.create(
            name="Réseau", keywords="wifi, réseau, internet, connexion",
            default_department="Network Team",
        )
        Category.objects.create(
            name="Sécurité", keywords="phishing, virus, piratage",
            default_department="Security Team",
        )

    def test_returns_suggestion_instance(self):
        s = classify("Problème wifi", "je n'ai plus de connexion internet")
        self.assertIsInstance(s, Suggestion)

    def test_keyword_category_match(self):
        s = classify("wifi", "pas de connexion internet au réseau")
        # Either ML (if a model exists) or keyword should land on Réseau.
        self.assertEqual(s.category, "Réseau")

    def test_priority_escalation_on_critical_keywords(self):
        s = classify("Fuite", "perte de données et tous les comptes piratés")
        self.assertIn(s.priority, ("high", "critical"))

    def test_empty_input(self):
        s = classify("", "")
        self.assertIsNone(s.category)


class TrainingTests(TestCase):
    def test_train_text_models(self):
        from . import engine, training

        meta = training.train_all()
        self.assertGreaterEqual(meta["text_samples"], len(SEED_EXAMPLES))
        self.assertTrue(engine.CATEGORY_MODEL.exists())
        # After training the engine reports as trained.
        self.assertTrue(engine.IncidentClassifier.instance().is_trained)
