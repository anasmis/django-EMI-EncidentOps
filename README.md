# IncidentOps Campus 🎫

**Plateforme Django de gestion des incidents informatiques** — déclaration,
classification automatique par IA, affectation aux techniciens, suivi du cycle
de vie, tableaux de bord et reporting. Projet de fin de module *Développement
Web avec Django*.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.0-092E20)
![scikit--learn](https://img.shields.io/badge/scikit--learn-ML-F7931E)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)

---

## ✨ Fonctionnalités

| Domaine | Détails |
|---|---|
| **Comptes & rôles** | Modèle utilisateur personnalisé, 4 acteurs (Visiteur, Utilisateur, Technicien, Administrateur), inscription/connexion, réinitialisation de mot de passe, profils |
| **Tickets** | Cycle de vie complet (8 statuts), priorités, catégories, pièces jointes validées, commentaires (publics & internes), **historique/audit** de chaque action |
| **Affectation** | Manuelle **ou automatique** : routage vers le technicien spécialisé le moins chargé (capacity-aware) |
| **IA** | Classification automatique **catégorie + priorité** (TF-IDF + régression logistique), **estimation du délai de résolution** (Random Forest entraîné sur le dataset fourni), suggestions en direct dans le formulaire |
| **Tableaux de bord** | Vues dédiées Utilisateur / Technicien / Administrateur avec KPIs et graphiques (Chart.js) |
| **Notifications** | In-app + email (création, affectation, changement de statut) |
| **Base de connaissances** | Articles de solutions, recherche |
| **Rapports** | Export CSV & PDF |
| **Sécurité** | Contrôle d'accès par rôle **et au niveau ligne**, CSRF, validation serveur, uploads contrôlés, secrets en `.env`, durcissement en production |
| **DevOps** | Docker, Docker Compose (web + PostgreSQL + Nginx + Gunicorn), CI/CD GitHub Actions, tests automatisés |

---

## 🧠 Le moteur d'IA

Le moteur (`ai_classifier/`) est conçu en **trois couches** pour être utile à
chaque étape du projet :

1. **Baseline par mots-clés** — fonctionne sans aucune donnée. Utilise les
   mots-clés stockés sur chaque catégorie.
2. **Modèles texte** (TF-IDF + Logistic Regression) — entraînés sur un corpus
   français annoté (`seed_corpus.py`) **et** sur les vrais tickets au fur et à
   mesure qu'ils s'accumulent. Prédisent **catégorie** et **priorité**.
3. **Modèles dataset** (Random Forest) — entraînés sur le jeu de données fourni
   `it_incident_dataset.csv` (1 200 incidents). Estiment le **délai de
   résolution**.

> Si les modèles entraînés sont absents (premier lancement, « *en attente de la
> base de données* »), le moteur bascule automatiquement sur la baseline par
> mots-clés. Lancez `python manage.py train_ai` une fois les données prêtes.

Le **service responsable** suggéré provient du champ *service par défaut* de la
catégorie (signal fiable), tandis que les métriques des modèles dataset sont
exposées en toute transparence dans la console IA (`/ai/console/`).

**Pipeline à la création d'un ticket :**
`titre + description` → catégorie + priorité (texte) → service (catégorie) +
délai estimé (dataset) → affectation automatique au technicien.

---

## 🏗️ Architecture

```
incidentops_project/      # configuration (settings, urls, wsgi)
accounts/                 # utilisateurs, rôles, profils, permissions
categories/               # catégories d'incidents
tickets/                  # incidents, statuts, commentaires, historique, services
technicians/              # profils techniciens, spécialités, auto-affectation
dashboard/                # tableaux de bord par rôle
notifications/            # notifications in-app + email
knowledge_base/           # base de connaissances
ai_classifier/            # moteur IA (engine, training, dataset, commande)
reports/                  # exports CSV / PDF
templates/                # UI Tailwind (base, partials, pages)
static/                   # CSS
nginx/                    # reverse proxy
.github/workflows/        # CI/CD
```

---

## 🚀 Démarrage rapide (local, SQLite)

```bash
python -m venv venv
# Windows: venv\Scripts\activate   |   Linux/Mac: source venv/bin/activate
pip install -r requirements.txt

# Pour le dev local, mettez dans .env :  DEBUG=True  et  DB_HOST=  (vide → SQLite)

python manage.py migrate
python manage.py seed_demo --tickets 60   # données de démonstration
python manage.py train_ai                 # entraîne le moteur IA
python manage.py runserver
```

Ouvrez http://127.0.0.1:8000

### Comptes de démonstration (mot de passe `Passw0rd!`)

| Rôle | Identifiant |
|---|---|
| Administrateur | `admin` |
| Technicien | `tech_support`, `tech_reseau`, `tech_devops`, `tech_secu` |
| Utilisateur | `user1` … `user6` |

---

## 🐳 Déploiement avec Docker Compose (PostgreSQL + Nginx + Gunicorn)

Un seul fichier **`.env`** contient toute la configuration (secrets déjà
générés). Éditez uniquement `ALLOWED_HOSTS` / `CSRF_TRUSTED_ORIGINS` pour y
mettre l'IP publique ou le domaine de votre serveur :

```bash
# 1) ouvrez .env et remplacez CHANGE-ME-EC2-PUBLIC-IP par votre IP/domaine
# 2) lancez la stack (web + PostgreSQL + Nginx + Gunicorn)
docker compose up --build -d
docker compose logs -f web        # suit migrations, superuser, IA
```

Au premier démarrage, l'entrypoint applique les migrations, crée le compte
administrateur (`DJANGO_SUPERUSER_*`), collecte les fichiers statiques, seed les
données de démo (`SEED_ON_START=true`) et (ré)entraîne l'IA.

L'application est servie sur **http://localhost** (Nginx → Gunicorn).
Les migrations et l'entraînement IA s'exécutent automatiquement au démarrage
(`entrypoint.sh`). Créez un super-utilisateur si besoin :

```bash
docker compose exec web python manage.py createsuperuser
```

---

## 🔐 Sécurité

- Authentification obligatoire pour toute action sur les tickets.
- **Contrôle d'accès au niveau ligne** : `Ticket.objects.for_user()` filtre les
  tickets selon le rôle (un utilisateur ne voit que ses tickets, un technicien
  ses affectations, l'administrateur tout).
- Permissions vérifiées **côté serveur** (décorateurs `role_required`, mixins).
- Protection CSRF active, validation serveur des formulaires.
- Uploads contrôlés (taille max 5 Mo + extensions autorisées).
- Secrets dans `.env` (jamais committé — voir `.gitignore`).
- En production (`DEBUG=False`) : cookies sécurisés, HSTS, nosniff, SSL redirect.
- Pipeline CI : scan de vulnérabilités de l'image Docker (Trivy).

---

## 🧪 Tests & qualité

```bash
python manage.py test           # suite de tests (modèles, workflow, sécurité, IA)
python manage.py check --deploy # checklist de sécurité Django
```

La CI GitHub Actions exécute, à chaque push : lint, vérification des migrations,
migrations PostgreSQL, tests, check sécurité, build & push de l'image Docker
(GHCR) et scan Trivy.

---

## 🗃️ Modèle de données (résumé)

`User` (rôle) – `Profile` · `TechnicianProfile` (spécialités) · `Category`
(mots-clés, service) · `Ticket` (réf, statut, priorité, demandeur, technicien,
suggestions IA) · `Comment` (interne/public) · `TicketHistory` (audit) ·
`Attachment` · `Notification` · `Article` (base de connaissances).

---

## 📋 Commandes utiles

| Commande | Rôle |
|---|---|
| `python manage.py seed_demo --tickets N` | Génère catégories, comptes, techniciens et N tickets |
| `python manage.py train_ai` | (Ré)entraîne tous les modèles IA |
| `python manage.py createsuperuser` | Crée un administrateur Django |

---

## 📦 Stack technique

Django 5 · Django REST Framework · PostgreSQL / SQLite · scikit-learn · pandas ·
Tailwind CSS · Alpine.js · Chart.js · Gunicorn · WhiteNoise · Nginx · Docker ·
GitHub Actions.
