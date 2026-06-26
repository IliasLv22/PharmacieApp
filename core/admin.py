from django.contrib import admin
from .models import Medicament, Fournisseur, Vente, LigneVente


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    list_display = ('nom', 'contact', 'telephone', 'email')
    search_fields = ('nom', 'contact', 'email') 


class LigneVenteInline(admin.TabularInline):
    model = LigneVente
    extra = 0 
    readonly_fields = ('sous_total',)


@admin.register(Medicament)
class MedicamentAdmin(admin.ModelAdmin):
    list_display = ('nom', 'categorie', 'prix_vente', 'stock', 'stock_minimum', 'fournisseur', 'stock_faible')
    list_filter = ('categorie', 'fournisseur')
    search_fields = ('nom', 'description')
    list_editable = ('stock',)
    readonly_fields = ('marge', 'created_at', 'updated_at')

    @admin.display(boolean=True, description='Stock faible') 
    def stock_faible(self, obj):
        return obj.stock_faible


@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'vendeur', 'date_vente', 'total')
    list_filter = ('date_vente', 'vendeur')
    inlines = [LigneVenteInline]
    readonly_fields = ('total',)
    


@admin.register(LigneVente)
class LigneVenteAdmin(admin.ModelAdmin):
    list_display = ('vente', 'medicament', 'quantite', 'prix_unitaire', 'sous_total')
