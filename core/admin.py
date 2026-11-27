from django.contrib import admin
from .models import Etudiant, Entreprise, OffreStage, Candidature

admin.site.register(Etudiant)
admin.site.register(Entreprise)
admin.site.register(OffreStage)
admin.site.register(Candidature)