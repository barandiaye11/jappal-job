from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Candidature, Entreprise, Etudiant, OffreStage


class CandidatureEtCVTests(TestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(
            username="etudiant_test",
            password="MotDePasseTest123!"
        )
        self.etudiant = Etudiant.objects.create(
            utilisateur=self.student_user,
            telephone="770000000",
            formation="Informatique",
            niveau="Licence 3",
            adresse="Dakar"
        )
        self.company_user = User.objects.create_user(
            username="entreprise_test",
            password="MotDePasseTest123!"
        )
        self.entreprise = Entreprise.objects.create(
            utilisateur=self.company_user,
            nom="Entreprise Test",
            telephone="330000000",
            adresse="Dakar",
            description="Entreprise de test"
        )
        from datetime import date, timedelta
        self.offre = OffreStage.objects.create(
            entreprise=self.entreprise,
            titre="Développeur web",
            description="Stage de test",
            domaine="Informatique",
            duree="3 mois",
            date_limite=date.today() + timedelta(days=30),
            disponible=True
        )

    def test_postuler_sans_cv_redirige_vers_ajout_cv(self):
        self.client.force_login(self.student_user)
        response = self.client.post(
            reverse("postuler", args=[self.offre.pk])
        )
        self.assertRedirects(response, reverse("ajouter_cv"))
        self.assertEqual(Candidature.objects.count(), 0)

    def test_postuler_avec_cv_cree_une_candidature(self):
        self.etudiant.cv.name = "cv_etudiants/test.pdf"
        self.etudiant.save(update_fields=["cv"])
        self.client.force_login(self.student_user)

        response = self.client.post(
            reverse("postuler", args=[self.offre.pk])
        )

        self.assertRedirects(response, reverse("mes_candidatures"))
        self.assertEqual(Candidature.objects.count(), 1)

    def test_double_candidature_ne_cree_pas_de_doublon(self):
        self.etudiant.cv.name = "cv_etudiants/test.pdf"
        self.etudiant.save(update_fields=["cv"])
        Candidature.objects.create(
            etudiant=self.etudiant,
            offre=self.offre
        )
        self.client.force_login(self.student_user)

        self.client.post(reverse("postuler", args=[self.offre.pk]))

        self.assertEqual(Candidature.objects.count(), 1)

    def test_ajouter_cv_accepte_un_pdf_valide(self):
        self.client.force_login(self.student_user)
        fichier = SimpleUploadedFile(
            "cv-test.pdf",
            b"%PDF-1.4\ncontenu de test\n%%EOF",
            content_type="application/pdf"
        )

        response = self.client.post(
            reverse("ajouter_cv"),
            {"cv": fichier}
        )

        self.assertRedirects(response, reverse("tableau_de_bord"))
        self.etudiant.refresh_from_db()
        self.assertTrue(self.etudiant.cv.name.endswith(".pdf"))

    def test_ajouter_cv_refuse_un_faux_pdf(self):
        self.client.force_login(self.student_user)
        fichier = SimpleUploadedFile(
            "faux.pdf",
            b"ceci n'est pas un PDF",
            content_type="application/pdf"
        )

        response = self.client.post(
            reverse("ajouter_cv"),
            {"cv": fichier}
        )

        self.assertRedirects(response, reverse("ajouter_cv"))
        self.etudiant.refresh_from_db()
        self.assertFalse(self.etudiant.cv)
