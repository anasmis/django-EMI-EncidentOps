"""Curated French seed corpus for the text classifier.

The provided dataset (it_incident_dataset.csv) is *structured* — it has no free
text. To classify the title + description that users actually type, we train a
text model on this small, hand-labelled corpus and on real tickets as they
accumulate in the database. Category names here MUST match the seeded
``Category`` rows (see accounts/management seeding).
"""

# (text, category, priority)
SEED_EXAMPLES = [
    # -- Réseau (network) -------------------------------------------------
    ("Je n'arrive pas à me connecter au réseau Wi-Fi de l'école", "Réseau", "medium"),
    ("Connexion internet très lente dans la salle B12", "Réseau", "medium"),
    ("Le réseau filaire ne fonctionne plus dans le bureau", "Réseau", "high"),
    ("Pas d'accès internet sur tout l'étage", "Réseau", "high"),
    ("Le point d'accès wifi du bâtiment A est tombé", "Réseau", "high"),
    ("Coupure réseau générale, plus personne n'a internet", "Réseau", "critical"),
    ("Adresse IP en conflit, impossible d'accéder au réseau", "Réseau", "medium"),
    ("Le VPN ne se connecte pas depuis chez moi", "Réseau", "medium"),
    # -- Serveur (server) -------------------------------------------------
    ("Le serveur de l'application pédagogique est inaccessible pour tous les étudiants", "Serveur", "critical"),
    ("Le serveur de fichiers ne répond plus", "Serveur", "critical"),
    ("Erreur 500 sur le serveur web de la plateforme", "Serveur", "high"),
    ("Le serveur de messagerie est très lent ce matin", "Serveur", "high"),
    ("Redémarrage inattendu du serveur de production", "Serveur", "critical"),
    ("Espace disque saturé sur le serveur principal", "Serveur", "high"),
    ("Le service backend a planté et ne redémarre pas", "Serveur", "critical"),
    # -- Sécurité (security) ----------------------------------------------
    ("J'ai reçu un email de phishing demandant mon mot de passe", "Sécurité", "high"),
    ("Activité suspecte détectée sur mon compte", "Sécurité", "high"),
    ("Tentative d'accès non autorisé à la plateforme", "Sécurité", "critical"),
    ("Mon ordinateur affiche un message de rançongiciel", "Sécurité", "critical"),
    ("Un virus a été détecté par l'antivirus", "Sécurité", "high"),
    ("Fuite possible de données personnelles des étudiants", "Sécurité", "critical"),
    ("Compte piraté, quelqu'un envoie des mails en mon nom", "Sécurité", "critical"),
    # -- Logiciel (software / application bug) ----------------------------
    ("L'application de gestion des notes plante au démarrage", "Logiciel", "medium"),
    ("Bug d'affichage dans le module d'inscription", "Logiciel", "low"),
    ("Le logiciel de comptabilité affiche une erreur à l'enregistrement", "Logiciel", "medium"),
    ("Demande d'installation du logiciel Python sur mon poste", "Logiciel", "low"),
    ("La mise à jour de l'application a échoué", "Logiciel", "medium"),
    ("Microsoft Word ne s'ouvre plus après la mise à jour", "Logiciel", "medium"),
    ("Erreur de licence sur le logiciel de simulation", "Logiciel", "low"),
    # -- Base de données (database) ---------------------------------------
    ("La base de données des étudiants est inaccessible", "Base de données", "critical"),
    ("Erreur de connexion à la base de données MySQL", "Base de données", "high"),
    ("Les requêtes sur la base sont extrêmement lentes", "Base de données", "high"),
    ("Perte de données après la dernière sauvegarde", "Base de données", "critical"),
    ("Impossible d'enregistrer dans la base, table verrouillée", "Base de données", "high"),
    # -- Matériel (hardware) ----------------------------------------------
    ("Mon ordinateur ne s'allume plus du tout", "Matériel", "high"),
    ("L'écran de mon poste reste noir au démarrage", "Matériel", "medium"),
    ("Le clavier ne répond plus, certaines touches sont mortes", "Matériel", "low"),
    ("Le vidéoprojecteur de l'amphi ne s'allume pas", "Matériel", "high"),
    ("L'imprimante du secrétariat est en panne", "Matériel", "medium"),
    ("La souris ne fonctionne pas correctement", "Matériel", "low"),
    ("Le disque dur de mon PC fait un bruit anormal", "Matériel", "high"),
    # -- Compte utilisateur (account) -------------------------------------
    ("J'ai oublié mon mot de passe et je ne peux pas me connecter", "Compte utilisateur", "medium"),
    ("Mon compte est bloqué après plusieurs tentatives", "Compte utilisateur", "medium"),
    ("Je n'ai pas accès à la plateforme pédagogique avec mes identifiants", "Compte utilisateur", "medium"),
    ("Demande de création d'un compte pour un nouvel enseignant", "Compte utilisateur", "low"),
    ("Mes droits d'accès ont disparu, je ne vois plus mes cours", "Compte utilisateur", "medium"),
    ("Impossible de réinitialiser mon mot de passe", "Compte utilisateur", "low"),
]
