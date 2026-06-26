from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Fournisseur(models.Model):
    nom = models.CharField(max_length=200)
    contact = models.CharField(max_length=100, blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    class Meta:
        verbose_name = "Fournisseur"
        ordering = ['nom'] 


class Medicament(models.Model):
    CATEGORIE_CHOICES = [
        ('antibiotique', 'Antibiotique'),
        ('analgesique', 'Analgésique'),
        ('antiviral', 'Antiviral'),
        ('cardiovasculaire', 'Cardiovasculaire'),
        ('dermatologie', 'Dermatologie'),
        ('gastro', 'Gastro-entérologie'),
        ('neurologie', 'Neurologie'),
        ('autre', 'Autre'),
    ]

    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    categorie = models.CharField(max_length=50, choices=CATEGORIE_CHOICES, default='autre')
    prix_achat = models.DecimalField(max_digits=10, decimal_places=2)
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    stock_minimum = models.PositiveIntegerField(default=5)
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.SET_NULL, null=True, blank=True)
    date_expiration = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nom

    @property 
    def stock_faible(self):
        return self.stock <= self.stock_minimum

    @property
    def marge(self):
        return self.prix_vente - self.prix_achat

    class Meta:
        verbose_name = "Médicament"
        ordering = ['nom']


class Vente(models.Model):
    vendeur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    date_vente = models.DateTimeField(default=timezone.now)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Vente #{self.pk} — {self.date_vente.strftime('%d/%m/%Y %H:%M')}"

    def calculer_total(self):
        self.total = sum(ligne.sous_total for ligne in self.lignes.all())
        self.save() 

    class Meta:
        verbose_name = "Vente"
        ordering = ['-date_vente']


class LigneVente(models.Model):
    vente = models.ForeignKey(Vente, on_delete=models.CASCADE, related_name='lignes')
    medicament = models.ForeignKey(Medicament, on_delete=models.PROTECT)
    quantite = models.PositiveIntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def sous_total(self):
        return self.quantite * self.prix_unitaire 

    def __str__(self):
        return f"{self.medicament.nom} x{self.quantite}"

    class Meta:
        verbose_name = "Ligne de vente"
