
from django.db import models
from django.contrib.auth.models import User


# 1. Informations des étudiants

class Etudiant(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20)
    formation = models.CharField(max_length=150)
    niveau = models.CharField(max_length=100)
    adresse = models.CharField(max_length=200)

    cv = models.FileField(
        upload_to='cv_etudiants/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.utilisateur.username

# 2. Informations des entreprises
class Entreprise(models.Model):
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE)
    nom = models.CharField(max_length=150)
    telephone = models.CharField(max_length=20)
    adresse = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.nom


# 3. Offres de stage
class OffreStage(models.Model):
    entreprise = models.ForeignKey(
        Entreprise,
        on_delete=models.CASCADE,
        related_name="offres"
    )
    titre = models.CharField(max_length=200)
    description = models.TextField()
    domaine = models.CharField(max_length=150)
    duree = models.CharField(max_length=100)
    date_publication = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateField()
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return self.titre


# 4. Candidatures des étudiants
class Candidature(models.Model):
    STATUTS = [
        ('En attente', 'En attente'),
        ('Acceptée', 'Acceptée'),
        ('Refusée', 'Refusée'),
    ]

    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE
    )
    offre = models.ForeignKey(
        OffreStage,
        on_delete=models.CASCADE
    )
    date_candidature = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='En attente'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['etudiant', 'offre'],
                name='candidature_unique_etudiant_offre'
            )
        ]

    def __str__(self):
        return f"{self.etudiant} - {self.offre}"



# 5. Messages envoyés depuis la page Contact
class MessageContact(models.Model):
    nom = models.CharField(max_length=150)
    email = models.EmailField()
    sujet = models.CharField(max_length=200)
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.sujet


class Notification(models.Model):

    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    candidature = models.ForeignKey(
        Candidature,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    date_creation = models.DateTimeField(auto_now_add=True)

    lu = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification pour {self.etudiant}"

