#!/usr/bin/env python
"""
Script de setup complet : migrations + superuser + données de démo
Usage : python setup.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pharmacie.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.core.management import call_command
from django.contrib.auth.models import User
from core.models import Fournisseur, Medicament
from decimal import Decimal

print("=" * 50)
print("  SETUP PharmaCie")
print("=" * 50)

# Migrations
print("\n[1/4] Migrations...")
call_command('makemigrations', '--no-input', verbosity=0)
call_command('migrate', '--no-input', verbosity=0)
print("      ✓ Base de données prête")

# Superuser
print("\n[2/4] Création du compte admin...")
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@pharmacie.ma', 'admin123')
    print("      ✓ admin / admin123")
else:
    print("      ✓ Compte admin existant")

# Fournisseurs
print("\n[3/4] Données de démo — Fournisseurs...")
f1, _ = Fournisseur.objects.get_or_create(
    nom="Pharma Maroc Distribution",
    defaults={'contact': 'Mohammed Alaoui', 'telephone': '0522-123456', 'email': 'contact@pharmamaroc.ma'}
)
f2, _ = Fournisseur.objects.get_or_create(
    nom="MediSupply Casablanca",
    defaults={'contact': 'Fatima Bennani', 'telephone': '0661-987654', 'email': 'info@medisupply.ma'}
)
f3, _ = Fournisseur.objects.get_or_create(
    nom="Laboratoires Atlas",
    defaults={'contact': 'Youssef Tazi', 'telephone': '0537-246810', 'email': 'labo@atlas.ma'}
)
print("      ✓ 3 fournisseurs créés")

# Médicaments
print("\n[4/4] Données de démo — Médicaments...")
medicaments_data = [
    {'nom': 'Doliprane 1000mg', 'categorie': 'analgesique', 'prix_achat': Decimal('8.50'), 'prix_vente': Decimal('14.00'), 'stock': 150, 'stock_minimum': 20, 'fournisseur': f1},
    {'nom': 'Amoxicilline 500mg', 'categorie': 'antibiotique', 'prix_achat': Decimal('22.00'), 'prix_vente': Decimal('35.00'), 'stock': 80, 'stock_minimum': 15, 'fournisseur': f2},
    {'nom': 'Ibuprofène 400mg', 'categorie': 'analgesique', 'prix_achat': Decimal('10.00'), 'prix_vente': Decimal('18.00'), 'stock': 4, 'stock_minimum': 10, 'fournisseur': f1},
    {'nom': 'Metformine 850mg', 'categorie': 'autre', 'prix_achat': Decimal('15.00'), 'prix_vente': Decimal('25.00'), 'stock': 60, 'stock_minimum': 10, 'fournisseur': f3},
    {'nom': 'Amlodipine 5mg', 'categorie': 'cardiovasculaire', 'prix_achat': Decimal('30.00'), 'prix_vente': Decimal('48.00'), 'stock': 45, 'stock_minimum': 8, 'fournisseur': f3},
    {'nom': 'Oméprazole 20mg', 'categorie': 'gastro', 'prix_achat': Decimal('12.00'), 'prix_vente': Decimal('22.00'), 'stock': 3, 'stock_minimum': 10, 'fournisseur': f2},
    {'nom': 'Loratadine 10mg', 'categorie': 'autre', 'prix_achat': Decimal('9.00'), 'prix_vente': Decimal('16.00'), 'stock': 90, 'stock_minimum': 15, 'fournisseur': f1},
    {'nom': 'Ciprofloxacine 500mg', 'categorie': 'antibiotique', 'prix_achat': Decimal('28.00'), 'prix_vente': Decimal('45.00'), 'stock': 35, 'stock_minimum': 10, 'fournisseur': f2},
    {'nom': 'Hydrocortisone Crème', 'categorie': 'dermatologie', 'prix_achat': Decimal('18.00'), 'prix_vente': Decimal('30.00'), 'stock': 25, 'stock_minimum': 5, 'fournisseur': f3},
    {'nom': 'Aciclovir 200mg', 'categorie': 'antiviral', 'prix_achat': Decimal('35.00'), 'prix_vente': Decimal('55.00'), 'stock': 2, 'stock_minimum': 8, 'fournisseur': f2},
]

for data in medicaments_data:
    Medicament.objects.get_or_create(nom=data['nom'], defaults=data)

print("      ✓ 10 médicaments créés")

print("\n" + "=" * 50)
print("  SETUP TERMINÉ !")
print("=" * 50)
print("\n  Lancer le serveur :")
print("  python manage.py runserver")
print("\n  Accès :")
print("  → App    : http://127.0.0.1:8000/")
print("  → Admin  : http://127.0.0.1:8000/admin/")
print("  → Login  : admin / admin123")
print("=" * 50 + "\n")
