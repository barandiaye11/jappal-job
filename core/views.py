from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from .models import Etudiant, Entreprise, OffreStage, Candidature, MessageContact
from .models import Etudiant, Candidature, OffreStage
from .models import Notification


def accueil(request):
    return render(request, 'core/index.html')





def inscription(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        telephone = request.POST.get("telephone")
        formation = request.POST.get("formation")
        niveau = request.POST.get("niveau")
        adresse = request.POST.get("adresse")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return redirect("inscription")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return redirect("inscription")

        if User.objects.filter(email=email).exists():
           messages.error(request, "Cette adresse email existe déjà.")
           return redirect("inscription")

        if not all([username, email, telephone, formation,
                    niveau, adresse, password]):
            messages.error(request, "Veuillez remplir tous les champs.")
            return redirect("inscription")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Etudiant.objects.create(
            utilisateur=user,
            telephone=telephone,
            formation=formation,
            niveau=niveau,
            adresse=adresse
        )

        messages.success(request, "Inscription réussie avec succès !")
        return redirect("connexion")

    return render(request, "core/inscription.html")

def connexion(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            # Vérifier si c'est une entreprise
            if Entreprise.objects.filter(utilisateur=user).exists():
                messages.success(request, "Bienvenue dans votre espace entreprise !")
                return redirect("entreprise_candidatures")

            # Vérifier si c'est un étudiant
            elif Etudiant.objects.filter(utilisateur=user).exists():
                messages.success(request, "Bienvenue dans votre espace étudiant !")
                return redirect("tableau_de_bord")

            else:
                messages.error(request, "Aucun profil étudiant ou entreprise associé.")
                logout(request)
                return redirect("connexion")

        messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
        

    return render(request, "core/connexion.html")


@login_required(login_url='connexion')
def tableau_de_bord(request):

    etudiant = Etudiant.objects.filter(
        utilisateur=request.user
    ).first()

    candidatures = (
        Candidature.objects.filter(etudiant=etudiant)
        if etudiant else Candidature.objects.none()
    )

    total_candidatures = candidatures.count()
    candidatures_acceptees = candidatures.filter(
        statut='Acceptée'
    ).count()
    candidatures_refusees = candidatures.filter(
        statut='Refusée'
    ).count()
    candidatures_en_attente = candidatures.filter(
        statut='En attente'
    ).count()

    offres = OffreStage.objects.filter(
        disponible=True
    ).order_by('-date_publication')[:5]

    nombre_notifications = 0

    if etudiant:
        nombre_notifications = Notification.objects.filter(
            etudiant=etudiant,
            lu=False
        ).count()

    context = {
        'etudiant': etudiant,
        'total_candidatures': total_candidatures,
        'candidatures_acceptees': candidatures_acceptees,
        'candidatures_refusees': candidatures_refusees,
        'candidatures_en_attente': candidatures_en_attente,
        'offres': offres,
        'nombre_notifications': nombre_notifications,
    }

    return render(request, 'core/tableau_de_bord.html', context)

def offres_stage(request):
    offres = OffreStage.objects.filter(
        disponible=True
    ).select_related('entreprise')

    recherche = request.GET.get('recherche', '').strip()
    domaine = request.GET.get('domaine', '').strip()

    # Recherche par titre, description ou entreprise
    if recherche:
        offres = offres.filter(
            Q(titre__icontains=recherche) |
            Q(description__icontains=recherche) |
            Q(entreprise__nom__icontains=recherche)
        )

    # Filtrage par domaine
    if domaine:
        offres = offres.filter(domaine__iexact=domaine)

    domaines = OffreStage.objects.filter(
        disponible=True
    ).values_list('domaine', flat=True).distinct().order_by('domaine')

    context = {
        'offres': offres,
        'domaines': domaines,
        'recherche': recherche,
        'domaine_selectionne': domaine,
    }

    return render(request, 'core/offres_stage.html', context)

@login_required(login_url='connexion')
def postuler(request, offre_id):

    if request.method != "POST":
        return redirect('offres_stage')

    offre = get_object_or_404(
        OffreStage,
        id=offre_id,
        disponible=True
    )

    etudiant = Etudiant.objects.filter(
        utilisateur=request.user
    ).first()

    if not etudiant:
        messages.error(
            request,
            "Vous devez avoir un profil étudiant pour postuler."
        )
        return redirect('offres_stage')

    if not etudiant.cv:
       messages.warning(
        request,
        "Veuillez déposer votre CV avant de postuler."
    )
    return redirect('ajouter_cv')

    candidature, cree = Candidature.objects.get_or_create(
        etudiant=etudiant,
        offre=offre
    )

    if cree:
        messages.success(
            request,
            "Votre candidature a été envoyée avec succès !"
        )
        return redirect('mes_candidatures')

    messages.warning(
        request,
        "Vous avez déjà postulé à cette offre."
    )

    return redirect('mes_candidatures')


@login_required
def mes_candidatures(request):
    candidatures = Candidature.objects.filter(
        etudiant__utilisateur=request.user
    ).select_related(
        'offre',
        'offre__entreprise'
    ).order_by('-date_candidature')

    return render(
        request,
        'core/mes_candidatures.html',
        {'candidatures': candidatures}
    )


@login_required
def mes_candidatures(request):
    candidatures = Candidature.objects.filter(
        etudiant__utilisateur=request.user
    ).select_related('offre', 'offre__entreprise')

    return render(
        request,
        'core/mes_candidatures.html',
        {'candidatures': candidatures}
    )


@login_required(login_url='connexion')
def entreprise_candidatures(request):

    entreprise = get_object_or_404(
        Entreprise,
        utilisateur=request.user
    )

    candidatures = Candidature.objects.filter(
        offre__entreprise=entreprise
    ).select_related(
        'etudiant',
        'etudiant__utilisateur',
        'offre'
    )

    if request.method == "POST":
        candidature_id = request.POST.get("candidature_id")
        nouveau_statut = request.POST.get("statut")

        candidature = get_object_or_404(
            Candidature,
            id=candidature_id,
            offre__entreprise=entreprise
        )

        statuts_valides = dict(Candidature.STATUTS)

        if nouveau_statut in statuts_valides:

            ancien_statut = candidature.statut

            candidature.statut = nouveau_statut
            candidature.save()

            if ancien_statut != nouveau_statut:
                Notification.objects.create(
                    etudiant=candidature.etudiant,
                    candidature=candidature,
                    message=(
                        f"Votre candidature pour "
                        f"{candidature.offre.titre} "
                        f"a été mise à jour : {nouveau_statut}."
                    )
                )

            messages.success(
                request,
                "Le statut de la candidature a été modifié."
            )

        else:
            messages.error(
                request,
                "Le statut sélectionné est invalide."
            )

        return redirect('entreprise_candidatures')

    nombre_offres = OffreStage.objects.filter(
        entreprise=entreprise
    ).count()

    nombre_candidatures = candidatures.count()

    nombre_acceptees = candidatures.filter(
        statut="Acceptée"
    ).count()

    nombre_en_attente = candidatures.filter(
        statut="En attente"
    ).count()

    nombre_refusees = candidatures.filter(
        statut="Refusée"
    ).count()
    offres = OffreStage.objects.filter(entreprise=entreprise).order_by('-date_publication')

    return render( 
   
        request,
        'core/entreprise_candidatures.html',
        {
            'candidatures': candidatures,
            'nombre_offres': nombre_offres,
            'nombre_candidatures': nombre_candidatures,
            'nombre_acceptees': nombre_acceptees,
            'nombre_en_attente': nombre_en_attente,
            'nombre_refusees': nombre_refusees,
            'offres': offres,
        }
    )



@login_required
def publier_offre(request):

    entreprise = get_object_or_404(
        Entreprise,
        utilisateur=request.user
    )

    if request.method == "POST":
        titre = request.POST.get("titre")
        description = request.POST.get("description")
        domaine = request.POST.get("domaine")
        duree = request.POST.get("duree")
        date_limite = request.POST.get("date_limite")

        from datetime import date

        try:
            date_limite = date.fromisoformat(date_limite)

            OffreStage.objects.create(
                entreprise=entreprise,
                titre=titre,
                description=description,
                domaine=domaine,
                duree=duree,
                date_limite=date_limite
            )

            messages.success(
                request,
                "Votre offre de stage a été publiée avec succès !"
            )

            return redirect('entreprise_candidatures')

        except (ValueError, TypeError):
            messages.error(
                request,
                "Veuillez saisir une date limite valide."
            )

    return render(
        request,
        'core/publier_offre.html'
    )



@login_required(login_url='connexion')
def modifier_offre(request, offre_id):

    entreprise = get_object_or_404(
        Entreprise,
        utilisateur=request.user
    )

    # Récupérer uniquement une offre appartenant à cette entreprise
    offre = get_object_or_404(
        OffreStage,
        id=offre_id,
        entreprise=entreprise
    )

    if request.method == "POST":

        titre = request.POST.get("titre")
        description = request.POST.get("description")
        domaine = request.POST.get("domaine")
        duree = request.POST.get("duree")
        date_limite = request.POST.get("date_limite")

        from datetime import date

        try:
            date_limite = date.fromisoformat(date_limite)

            if not all([titre, description, domaine, duree]):
                messages.error(
                    request,
                    "Veuillez remplir tous les champs."
                )
            elif date_limite < date.today():
                messages.error(
                    request,
                    "La date limite ne peut pas être dans le passé."
                )
            else:
                offre.titre = titre
                offre.description = description
                offre.domaine = domaine
                offre.duree = duree
                offre.date_limite = date_limite

                offre.save()

                messages.success(
                    request,
                    "Votre offre a été modifiée avec succès !"
                )

                return redirect('entreprise_candidatures')

        except (ValueError, TypeError):
            messages.error(
                request,
                "Veuillez saisir une date limite valide."
            )

    return render(
        request,
        'core/modifier_offre.html',
        {'offre': offre}
    )

def contact(request):
    if request.method == "POST":
        nom = request.POST.get("name")
        email = request.POST.get("email")
        sujet = request.POST.get("subject")
        message = request.POST.get("message")

        if not all([nom, email, sujet, message]):
            messages.error(
                request,
                "Veuillez remplir tous les champs."
            )
        else:
            MessageContact.objects.create(
                nom=nom,
                email=email,
                sujet=sujet,
                message=message
            )

            messages.success(
                request,
                "Votre message a été envoyé avec succès !"
            )

        return redirect('/#contact')

    return redirect('accueil')


from django.shortcuts import get_object_or_404

@login_required(login_url='connexion')
def detail_offre(request, offre_id):
    offre = get_object_or_404(
        OffreStage,
        id=offre_id,
        disponible=True
    )

    return render(
        request,
        'core/detail_offre.html',
        {'offre': offre}
    )



@login_required(login_url='connexion')
def profil_etudiant(request, etudiant_id):

    entreprise = get_object_or_404(
        Entreprise,
        utilisateur=request.user
    )

    etudiant = get_object_or_404(
        Etudiant.objects.select_related('utilisateur').filter(
            id=etudiant_id,
            candidature__offre__entreprise=entreprise
        ).distinct()
    )

    candidatures = Candidature.objects.filter(
        etudiant=etudiant,
        offre__entreprise=entreprise
    ).select_related(
        'offre'
    ).order_by('-date_candidature')

    return render(
        request,
        'core/profil_etudiant.html',
        {
            'etudiant': etudiant,
            'candidatures': candidatures,
        }
    )


@login_required(login_url='connexion')
def ajouter_cv(request):

    etudiant = get_object_or_404(
        Etudiant,
        utilisateur=request.user
    )

    if request.method == 'POST':

        fichier = request.FILES.get('cv')

        if not fichier:
            messages.error(
                request,
                "Veuillez sélectionner un CV."
            )
            return redirect('ajouter_cv')

        # Vérifier l'extension PDF
        if not fichier.name.lower().endswith('.pdf'):
            messages.error(
                request,
                "Veuillez sélectionner un fichier PDF."
            )
            return redirect('ajouter_cv')

        # Vérifier la taille : maximum 5 Mo
        if fichier.size > 5 * 1024 * 1024:
            messages.error(
                request,
                "Votre CV ne doit pas dépasser 5 Mo."
            )
            return redirect('ajouter_cv')

        # Vérifier le type MIME
        if fichier.content_type != 'application/pdf':
            messages.error(
                request,
                "Le fichier sélectionné n'est pas reconnu comme PDF."
            )
            return redirect('ajouter_cv')

        # Enregistrer le CV
        etudiant.cv = fichier
        etudiant.save(update_fields=['cv'])

        messages.success(
            request,
            "Votre CV a été enregistré avec succès !"
        )

        return redirect('tableau_de_bord')

    return render(
        request,
        'core/ajouter_cv.html',
        {'etudiant': etudiant}
    )
    

@login_required(login_url='connexion')
def mes_notifications(request):

    etudiant = get_object_or_404(
        Etudiant,
        utilisateur=request.user
    )

    notifications = Notification.objects.filter(
        etudiant=etudiant
    ).order_by('-date_creation')

    nombre_non_lues = notifications.filter(lu=False).count()

    return render(
        request,
        'core/mes_notifications.html',
        {
            'notifications': notifications,
            'nombre_non_lues': nombre_non_lues,
        }
    )


@login_required(login_url='connexion')
def marquer_notification_lue(request, notification_id):

    if request.method == 'POST':
        etudiant = get_object_or_404(
            Etudiant,
            utilisateur=request.user
        )

        notification = get_object_or_404(
            Notification,
            id=notification_id,
            etudiant=etudiant
        )

        notification.lu = True
        notification.save()

        messages.success(
            request,
            "Notification marquée comme lue."
        )

    return redirect('mes_notifications')


from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Entreprise

def inscription_entreprise(request):


    if request.method == 'POST':
        nom_utilisateur = request.POST.get('username')
        email = request.POST.get('email')
        nom = request.POST.get('nom')
        telephone = request.POST.get('telephone')
        adresse = request.POST.get('adresse')
        description = request.POST.get('description')
        password = request.POST.get('password')
        confirmation = request.POST.get('confirmation')

        if not all([
            nom_utilisateur, email, nom, telephone,
            adresse, description, password, confirmation
        ]):
            messages.error(request, "Veuillez remplir tous les champs.")
            return redirect('inscription_entreprise')

        if password != confirmation:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return redirect('inscription_entreprise')

        if User.objects.filter(username=nom_utilisateur).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
            return redirect('inscription_entreprise')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Cette adresse email est déjà utilisée.")
            return redirect('inscription_entreprise')

        utilisateur = User.objects.create_user(
            username=nom_utilisateur,
            email=email,
            password=password
        )

        Entreprise.objects.create(
            utilisateur=utilisateur,
            nom=nom,
            telephone=telephone,
            adresse=adresse,
            description=description
        )

        messages.success(request, "Votre compte entreprise a été créé avec succès !")
        return redirect('connexion')

    return render(request, 'core/inscription_entreprise.html')


@login_required(login_url='connexion')
def supprimer_offre(request, offre_id):
    entreprise = get_object_or_404(
        Entreprise,
        utilisateur=request.user
    )

    offre = get_object_or_404(
        OffreStage,
        id=offre_id,
        entreprise=entreprise
    )

    if request.method == "POST":

        # Vérifier si l'offre possède des candidatures
        if Candidature.objects.filter(offre=offre).exists():
            messages.error(
                request,
                "Impossible de supprimer cette offre : "
                "des étudiants ont déjà postulé."
            )
        else:
            offre.delete()
            messages.success(
                request,
                "Votre offre a été supprimée avec succès !"
            )

    return redirect('entreprise_candidatures')





 