"""Shared constants for the AI engine.

The seeded application categories are richer than the 5 incident types found in
the provided dataset. This mapping bridges the two so that models trained on the
dataset (department routing, resolution-time estimate) can be queried using the
category predicted from free text.
"""

# Application category  ->  dataset Incident_Type
CATEGORY_TO_INCIDENT_TYPE = {
    "Réseau": "Network Outage",
    "Serveur": "Server Crash",
    "Sécurité": "Security Breach",
    "Logiciel": "Application Bug",
    "Base de données": "Database Failure",
    # Categories absent from the dataset fall back to the closest type.
    "Matériel": "Server Crash",
    "Compte utilisateur": "Application Bug",
    "Autre": "Application Bug",
}

# dataset Priority  ->  application priority code
DATASET_PRIORITY_MAP = {
    "Low": "low",
    "Medium": "medium",
    "High": "high",
    "Critical": "critical",
}

PRIORITY_LABELS = {
    "low": "Faible",
    "medium": "Moyenne",
    "high": "Élevée",
    "critical": "Critique",
}

# Default category seed definitions used by the seeding command. Keywords feed
# the keyword baseline; default_department feeds auto-assignment.
DEFAULT_CATEGORIES = [
    {
        "name": "Réseau",
        "icon": "wifi",
        "color": "#0ea5e9",
        "default_department": "Network Team",
        "keywords": "wifi, wi-fi, réseau, internet, connexion, ethernet, vpn, ip, routeur, switch, débit",
    },
    {
        "name": "Serveur",
        "icon": "server",
        "color": "#6366f1",
        "default_department": "DevOps",
        "keywords": "serveur, server, hébergement, service, backend, crash, redémarrage, 500, indisponible, production",
    },
    {
        "name": "Sécurité",
        "icon": "shield",
        "color": "#ef4444",
        "default_department": "Security Team",
        "keywords": "sécurité, phishing, virus, malware, piratage, rançongiciel, ransomware, attaque, intrusion, suspect, fuite",
    },
    {
        "name": "Logiciel",
        "icon": "code",
        "color": "#10b981",
        "default_department": "IT Support",
        "keywords": "logiciel, application, bug, erreur, plante, installation, mise à jour, licence, word, excel",
    },
    {
        "name": "Base de données",
        "icon": "database",
        "color": "#f59e0b",
        "default_department": "Database Admin",
        "keywords": "base de données, database, sql, mysql, postgres, requête, table, sauvegarde, données",
    },
    {
        "name": "Matériel",
        "icon": "cpu",
        "color": "#8b5cf6",
        "default_department": "IT Support",
        "keywords": "matériel, ordinateur, écran, clavier, souris, imprimante, vidéoprojecteur, disque, panne, allume",
    },
    {
        "name": "Compte utilisateur",
        "icon": "user",
        "color": "#ec4899",
        "default_department": "IT Support",
        "keywords": "compte, mot de passe, identifiant, connexion, bloqué, accès, droits, authentification, login",
    },
    {
        "name": "Autre",
        "icon": "folder",
        "color": "#64748b",
        "default_department": "IT Support",
        "keywords": "autre, divers, question, demande",
    },
]
