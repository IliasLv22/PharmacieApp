# 💊 PharmaCie — Application de gestion de pharmacie

## 🚀 Installation en 4 commandes

```bash
# 1. Installer Django
pip install -r requirements.txt

# 2. Setup automatique (migrations + admin + données de démo)
python setup.py

# 3. Lancer le serveur
python manage.py runserver
```

## 🔐 Accès

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/ | Application principale |
| http://127.0.0.1:8000/admin/ | Interface admin Django |

**Identifiants** : `admin` / `admin123`

---

## 📁 Structure du projet

```
pharmacie/
├── manage.py
├── setup.py               ← Script de setup automatique
├── requirements.txt
├── pharmacie/             ← Config Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── core/                  ← Application principale
    ├── models.py          ← Medicament, Fournisseur, Vente, LigneVente
    ├── views.py           ← Toutes les vues
    ├── forms.py           ← Formulaires
    ├── admin.py           ← Config admin
    ├── urls.py            ← Routes
    └── templates/core/
        ├── base.html
        ├── login.html
        ├── dashboard.html
        ├── medicament_liste.html
        ├── medicament_form.html
        ├── fournisseur_liste.html
        ├── fournisseur_form.html
        ├── panier.html
        ├── vente_liste.html
        ├── vente_detail.html
        └── confirmer_suppression.html
```

## ✨ Fonctionnalités

- **Dashboard** : stats CA jour/mois, alertes stock faible, dernières ventes
- **Médicaments** : CRUD complet + filtre par nom/catégorie + badge stock faible
- **Fournisseurs** : CRUD complet + compteur médicaments associés
- **Panier session** : ajout, modification quantité, suppression, total auto
- **Vente** : validation avec déduction stock automatique, historique, détail
- **Auth** : login/logout, toutes les routes protégées
- **Admin Django** : gestion complète via /admin/
