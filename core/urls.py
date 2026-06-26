from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Médicaments
    path('medicaments/', views.medicament_liste, name='medicament_liste'),
    path('medicaments/ajouter/', views.medicament_ajouter, name='medicament_ajouter'),
    path('medicaments/<int:pk>/modifier/', views.medicament_modifier, name='medicament_modifier'),
    path('medicaments/<int:pk>/supprimer/', views.medicament_supprimer, name='medicament_supprimer'),

    # Fournisseurs
    path('fournisseurs/', views.fournisseur_liste, name='fournisseur_liste'),
    path('fournisseurs/ajouter/', views.fournisseur_ajouter, name='fournisseur_ajouter'),
    path('fournisseurs/<int:pk>/modifier/', views.fournisseur_modifier, name='fournisseur_modifier'),
    path('fournisseurs/<int:pk>/supprimer/', views.fournisseur_supprimer, name='fournisseur_supprimer'),

    # Panier
    path('panier/', views.panier_voir, name='panier'),
    path('panier/ajouter/<int:pk>/', views.panier_ajouter, name='panier_ajouter'),
    path('panier/retirer/<int:pk>/', views.panier_retirer, name='panier_retirer'),
    path('panier/modifier/<int:pk>/', views.panier_modifier, name='panier_modifier'),
    path('panier/vider/', views.panier_vider, name='panier_vider'),
    path('panier/valider/', views.valider_vente, name='valider_vente'),

    # Ventes
    path('ventes/', views.vente_liste, name='vente_liste'),
    path('ventes/<int:pk>/', views.vente_detail, name='vente_detail'),
]
