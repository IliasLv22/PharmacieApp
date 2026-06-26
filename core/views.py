from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import Medicament, Fournisseur, Vente, LigneVente
from .forms import MedicamentForm, FournisseurForm, AjoutPanierForm, UserRegistrationForm


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    aujourd_hui = timezone.now().date()
    debut_mois = aujourd_hui.replace(day=1)

    total_medicaments = Medicament.objects.count()
    stock_faible = Medicament.objects.filter(stock__lte=Q(stock_minimum=True)).count()
    # Recalcul correct
    stock_faible = sum(1 for m in Medicament.objects.all() if m.stock_faible)

    ventes_jour = Vente.objects.filter(date_vente__date=aujourd_hui)
    ca_jour = ventes_jour.aggregate(total=Sum('total'))['total'] or 0

    ventes_mois = Vente.objects.filter(date_vente__date__gte=debut_mois)
    ca_mois = ventes_mois.aggregate(total=Sum('total'))['total'] or 0

    dernieres_ventes = Vente.objects.select_related('vendeur').order_by('-date_vente')[:5]
    medicaments_faibles = Medicament.objects.all().order_by('stock')[:10]
    medicaments_faibles = [m for m in medicaments_faibles if m.stock_faible]

    context = {
        'total_medicaments': total_medicaments,
        'stock_faible': stock_faible,
        'ca_jour': ca_jour,
        'ca_mois': ca_mois,
        'nb_ventes_jour': ventes_jour.count(),
        'nb_ventes_mois': ventes_mois.count(),
        'dernieres_ventes': dernieres_ventes,
        'medicaments_faibles': medicaments_faibles,
        'total_fournisseurs': Fournisseur.objects.count(),
    }
    return render(request, 'core/dashboard.html', context)


# ─── MÉDICAMENTS ──────────────────────────────────────────────────────────────

@login_required
def medicament_liste(request):
    q = request.GET.get('q', '')
    categorie = request.GET.get('categorie', '')
    medicaments = Medicament.objects.select_related('fournisseur').all()
    if q:
        medicaments = medicaments.filter(nom__icontains=q)
    if categorie:
        medicaments = medicaments.filter(categorie=categorie)
    context = {
        'medicaments': medicaments,
        'q': q,
        'categorie': categorie,
        'categories': Medicament.CATEGORIE_CHOICES,
        'panier_count': len(request.session.get('panier', {})),
    }
    return render(request, 'core/medicament_liste.html', context)


@login_required
def medicament_ajouter(request):
    form = MedicamentForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Médicament ajouté avec succès.")
        return redirect('medicament_liste')
    return render(request, 'core/medicament_form.html', {'form': form, 'titre': 'Ajouter un médicament'})


@login_required
def medicament_modifier(request, pk):
    med = get_object_or_404(Medicament, pk=pk)
    form = MedicamentForm(request.POST or None, instance=med)
    if form.is_valid():
        form.save()
        messages.success(request, "Médicament modifié avec succès.")
        return redirect('medicament_liste')
    return render(request, 'core/medicament_form.html', {'form': form, 'titre': f'Modifier — {med.nom}'})


@login_required
def medicament_supprimer(request, pk):
    med = get_object_or_404(Medicament, pk=pk)
    if request.method == 'POST':
        med.delete()
        messages.success(request, "Médicament supprimé.")
        return redirect('medicament_liste')
    return render(request, 'core/confirmer_suppression.html', {'objet': med, 'type': 'médicament'})


# ─── FOURNISSEURS ─────────────────────────────────────────────────────────────

@login_required
def fournisseur_liste(request):
    fournisseurs = Fournisseur.objects.annotate(nb_medicaments=Count('medicament'))
    return render(request, 'core/fournisseur_liste.html', {'fournisseurs': fournisseurs})


@login_required
def fournisseur_ajouter(request):
    form = FournisseurForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Fournisseur ajouté avec succès.")
        return redirect('fournisseur_liste')
    return render(request, 'core/fournisseur_form.html', {'form': form, 'titre': 'Ajouter un fournisseur'})


@login_required
def fournisseur_modifier(request, pk):
    f = get_object_or_404(Fournisseur, pk=pk)
    form = FournisseurForm(request.POST or None, instance=f)
    if form.is_valid():
        form.save()
        messages.success(request, "Fournisseur modifié.")
        return redirect('fournisseur_liste')
    return render(request, 'core/fournisseur_form.html', {'form': form, 'titre': f'Modifier — {f.nom}'})


@login_required
def fournisseur_supprimer(request, pk):
    f = get_object_or_404(Fournisseur, pk=pk)
    if request.method == 'POST':
        f.delete()
        messages.success(request, "Fournisseur supprimé.")
        return redirect('fournisseur_liste')
    return render(request, 'core/confirmer_suppression.html', {'objet': f, 'type': 'fournisseur'})


# ─── PANIER (SESSION) ─────────────────────────────────────────────────────────

def get_panier(request):
    return request.session.get('panier', {})


def save_panier(request, panier):
    request.session['panier'] = panier
    request.session.modified = True


@login_required
def panier_ajouter(request, pk):
    med = get_object_or_404(Medicament, pk=pk)
    quantite = int(request.POST.get('quantite', 1))

    panier = get_panier(request)
    key = str(pk)

    qte_actuelle = panier.get(key, {}).get('quantite', 0)
    nouvelle_qte = qte_actuelle + quantite

    if nouvelle_qte > med.stock:
        messages.error(request, f"Stock insuffisant. Disponible : {med.stock}")
        return redirect('medicament_liste')

    panier[key] = {
        'nom': med.nom,
        'quantite': nouvelle_qte,
        'prix_unitaire': str(med.prix_vente),
        'sous_total': str(Decimal(str(med.prix_vente)) * nouvelle_qte),
    }
    save_panier(request, panier)
    messages.success(request, f"{med.nom} ajouté au panier.")
    return redirect('medicament_liste')


@login_required
def panier_retirer(request, pk):
    panier = get_panier(request)
    panier.pop(str(pk), None)
    save_panier(request, panier)
    return redirect('panier')


@login_required
def panier_modifier(request, pk):
    if request.method == 'POST':
        quantite = int(request.POST.get('quantite', 1))
        med = get_object_or_404(Medicament, pk=pk)
        panier = get_panier(request)
        key = str(pk)

        if quantite <= 0:
            panier.pop(key, None)
        elif quantite > med.stock:
            messages.error(request, f"Stock insuffisant. Disponible : {med.stock}")
        else:
            panier[key] = {
                'nom': med.nom,
                'quantite': quantite,
                'prix_unitaire': str(med.prix_vente),
                'sous_total': str(Decimal(str(med.prix_vente)) * quantite),
            }
        save_panier(request, panier)
    return redirect('panier')


@login_required
def panier_vider(request):
    request.session['panier'] = {}
    request.session.modified = True
    return redirect('panier')


@login_required
def panier_voir(request):
    panier = get_panier(request)
    items = []
    total = Decimal('0')

    for med_id, item in panier.items():
        sous_total = Decimal(item['sous_total'])
        total += sous_total
        items.append({
            'id': int(med_id),
            'nom': item['nom'],
            'quantite': item['quantite'],
            'prix_unitaire': Decimal(item['prix_unitaire']),
            'sous_total': sous_total,
        })

    return render(request, 'core/panier.html', {'items': items, 'total': total})


@login_required
def valider_vente(request):
    if request.method != 'POST':
        return redirect('panier')

    panier = get_panier(request)
    if not panier:
        messages.error(request, "Votre panier est vide.")
        return redirect('panier')

    # Vérification des stocks
    erreurs = []
    for med_id, item in panier.items():
        try:
            med = Medicament.objects.get(pk=int(med_id))
            if item['quantite'] > med.stock:
                erreurs.append(f"{med.nom} : stock insuffisant ({med.stock} disponibles)")
        except Medicament.DoesNotExist:
            erreurs.append(f"Médicament introuvable (ID {med_id})")

    if erreurs:
        for e in erreurs:
            messages.error(request, e)
        return redirect('panier')

    # Création de la vente
    vente = Vente.objects.create(vendeur=request.user, total=0)
    total = Decimal('0')

    for med_id, item in panier.items():
        med = Medicament.objects.get(pk=int(med_id))
        quantite = item['quantite']
        prix = Decimal(item['prix_unitaire'])
        sous_total = prix * quantite

        LigneVente.objects.create(
            vente=vente,
            medicament=med,
            quantite=quantite,
            prix_unitaire=prix,
        )

        # Déduction du stock
        med.stock -= quantite
        med.save()

        total += sous_total

    vente.total = total
    vente.save()

    # Vider le panier
    request.session['panier'] = {}
    request.session.modified = True

    messages.success(request, f"Vente #{vente.pk} validée avec succès ! Total : {total} MAD")
    return redirect('vente_detail', pk=vente.pk)


# ─── VENTES ───────────────────────────────────────────────────────────────────

@login_required
def vente_liste(request):
    ventes = Vente.objects.select_related('vendeur').prefetch_related('lignes__medicament').order_by('-date_vente')
    return render(request, 'core/vente_liste.html', {'ventes': ventes})


@login_required
def vente_detail(request, pk):
    vente = get_object_or_404(Vente.objects.prefetch_related('lignes__medicament'), pk=pk)
    return render(request, 'core/vente_detail.html', {'vente': vente})


# ─── AUTHENTIFICATION ─────────────────────────────────────────────────────────

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_staff = False
            user.is_superuser = False
            user.save()
            messages.success(request, 'Votre compte a été créé avec succès. Vous pouvez maintenant vous connecter.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})
