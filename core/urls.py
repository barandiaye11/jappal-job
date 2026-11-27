
from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('inscription/', views.inscription, name='inscription'),
    path('connexion/', views.connexion, name='connexion'),
    path('tableau-de-bord/', views.tableau_de_bord, name='tableau_de_bord'),
    path('offres/', views.offres_stage, name='offres_stage'),
    path('postuler/<int:offre_id>/', views.postuler, name='postuler'),
    path('mes-candidatures/',views.mes_candidatures,name='mes_candidatures'),
    path('entreprise/candidatures/',views.entreprise_candidatures, name='entreprise_candidatures'),
    path('entreprise/publier-offre/', views.publier_offre, name='publier_offre'),
    path('contact/', views.contact, name='contact'),
    path('offre/<int:offre_id>/', views.detail_offre, name='detail_offre'),
    path('entreprise/etudiant/<int:etudiant_id>/',views.profil_etudiant,name='profil_etudiant'),
    path('ajouter-cv/', views.ajouter_cv, name='ajouter_cv'),
    path( 'mes-notifications/', views.mes_notifications, name='mes_notifications'),
    path('notification/lue/<int:notification_id>/',views.marquer_notification_lue,name='marquer_notification_lue'),
    path('inscription-entreprise/',views.inscription_entreprise,name='inscription_entreprise'),
    path('entreprise/modifier-offre/<int:offre_id>/',views.modifier_offre,name='modifier_offre'),
    path('entreprise/supprimer-offre/<int:offre_id>/',views.supprimer_offre,name='supprimer_offre'),
    path(
    'entreprise/supprimer-offre/<int:offre_id>/',
    views.supprimer_offre,
    name='supprimer_offre'
),
    
]
