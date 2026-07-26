from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from core.models import Niveau


class Poste(models.Model):
    class TypePoste(models.TextChoices):
        ENSEIGNANT = "enseignant", "Enseignant"
        ADMINISTRATIF = "administratif", "Administratif"
        ENTRETIEN = "entretien", "Entretien"
        SECURITE = "sécurité", "Sécurité"
        DIRECTION = "direction", "Direction"
        AUTRE = "autre", "Autre"

    id_poste = models.AutoField(primary_key=True)
    intitule = models.CharField(max_length=80, unique=True)
    type = models.CharField(max_length=20, choices=TypePoste.choices)
    salaire_base = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "poste"
        verbose_name = "Poste"
        verbose_name_plural = "Postes"

    def __str__(self):
        return self.intitule


class Personnel(models.Model):
    class Sexe(models.TextChoices):
        M = "M", "Masculin"
        F = "F", "Féminin"

    class Statut(models.TextChoices):
        ACTIF = "actif", "Actif"
        CONGE = "congé", "Congé"
        DEMISSIONNAIRE = "démissionnaire", "Démissionnaire"
        RETRAITE = "retraité", "Retraité"

    id_personnel = models.AutoField(primary_key=True)
    # Compte de connexion applicatif (JWT / Django auth) — optionnel pour import initial
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="personnel"
    )
    nom = models.CharField(max_length=80)
    prenom = models.CharField(max_length=80)
    matricule_rh = models.CharField(max_length=20, unique=True)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=1, choices=Sexe.choices)
    telephone = models.CharField(max_length=20)
    email = models.EmailField(max_length=120, unique=True)
    adresse = models.TextField()
    date_embauche = models.DateField()
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.ACTIF)
    photo = models.ImageField(upload_to="personnel/photos/", blank=True, null=True)
    poste = models.ForeignKey(Poste, on_delete=models.PROTECT, db_column="id_poste", related_name="personnels")

    class Meta:
        db_table = "personnel"
        verbose_name = "Personnel"
        verbose_name_plural = "Personnel"
        indexes = [
            models.Index(fields=["statut"], name="idx_personnel_statut"),
            models.Index(fields=["poste"], name="idx_personnel_poste"),
        ]
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom}"


class Contrat(models.Model):
    class TypeContrat(models.TextChoices):
        CDI = "CDI", "CDI"
        CDD = "CDD", "CDD"
        VACATAIRE = "vacataire", "Vacataire"
        STAGE = "stage", "Stage"

    id_contrat = models.AutoField(primary_key=True)
    personnel = models.ForeignKey(Personnel, on_delete=models.CASCADE, db_column="id_personnel", related_name="contrats")
    type_contrat = models.CharField(max_length=15, choices=TypeContrat.choices)
    date_debut = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    salaire_net = models.DecimalField(max_digits=10, decimal_places=2)
    document = models.FileField(upload_to="contrats/", blank=True, null=True)
    est_actif = models.BooleanField(default=True)

    class Meta:
        db_table = "contrat"
        verbose_name = "Contrat"
        verbose_name_plural = "Contrats"
        indexes = [
            models.Index(fields=["personnel"], name="idx_contrat_personnel"),
            models.Index(fields=["date_debut", "date_fin"], name="idx_contrat_dates"),
        ]

    def clean(self):
        if self.date_fin and self.date_fin < self.date_debut:
            raise ValidationError("La date de fin ne peut pas précéder la date de début.")

    def __str__(self):
        return f"{self.personnel} — {self.type_contrat}"


class CongeAbsence(models.Model):
    class TypeConge(models.TextChoices):
        CONGE_ANNUEL = "congé annuel", "Congé annuel"
        MALADIE = "maladie", "Maladie"
        MATERNITE = "maternité", "Maternité"
        PATERNITE = "paternité", "Paternité"
        SANS_SOLDE = "sans solde", "Sans solde"
        FORMATION = "formation", "Formation"

    class Statut(models.TextChoices):
        EN_ATTENTE = "en attente", "En attente"
        APPROUVE = "approuvé", "Approuvé"
        REFUSE = "refusé", "Refusé"

    id_conge = models.AutoField(primary_key=True)
    personnel = models.ForeignKey(Personnel, on_delete=models.CASCADE, db_column="id_personnel", related_name="conges")
    type = models.CharField(max_length=20, choices=TypeConge.choices)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    motif = models.TextField(blank=True, null=True)
    approbateur = models.ForeignKey(
        Personnel, on_delete=models.SET_NULL, db_column="id_approbateur", related_name="conges_approuves",
        blank=True, null=True,
    )
    date_decision = models.DateField(blank=True, null=True)

    class Meta:
        db_table = "conge_absence"
        verbose_name = "Congé / Absence"
        verbose_name_plural = "Congés / Absences"
        indexes = [
            models.Index(fields=["personnel"], name="idx_conge_personnel"),
            models.Index(fields=["date_debut", "date_fin"], name="idx_conge_dates"),
        ]

    def clean(self):
        if self.date_fin < self.date_debut:
            raise ValidationError("La date de fin doit être postérieure ou égale à la date de début.")

    def __str__(self):
        return f"{self.personnel} — {self.type} ({self.date_debut})"


class EnseignantMatiere(models.Model):
    # Clé primaire composite (personnel, matiere, niveau) — cf. Meta.unique_together
    personnel = models.ForeignKey(Personnel, on_delete=models.CASCADE, db_column="id_personnel", related_name="matieres_enseignees")
    matiere = models.ForeignKey("pedagogie.Matiere", on_delete=models.CASCADE, db_column="id_matiere")
    niveau = models.ForeignKey(Niveau, on_delete=models.CASCADE, db_column="id_niveau")
    est_principal = models.BooleanField(default=False)

    class Meta:
        db_table = "enseignant_matiere"
        verbose_name = "Attribution enseignant-matière"
        verbose_name_plural = "Attributions enseignant-matière"
        constraints = [
            models.UniqueConstraint(fields=["personnel", "matiere", "niveau"], name="pk_enseignant_matiere")
        ]

    def __str__(self):
        return f"{self.personnel} — {self.matiere} ({self.niveau})"


class EvaluationPersonnel(models.Model):
    id_eval_pers = models.AutoField(primary_key=True)
    personnel = models.ForeignKey(Personnel, on_delete=models.CASCADE, db_column="id_personnel", related_name="evaluations")
    annee = models.PositiveSmallIntegerField()
    note_globale = models.DecimalField(max_digits=4, decimal_places=2)
    ponctualite = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    pedagogie = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    relation_eleves = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True)
    commentaire = models.TextField(blank=True, null=True)
    evaluateur = models.ForeignKey(
        Personnel, on_delete=models.PROTECT, db_column="id_evaluateur", related_name="evaluations_realisees"
    )
    date_evaluation = models.DateField()

    class Meta:
        db_table = "evaluation_personnel"
        verbose_name = "Évaluation du personnel"
        verbose_name_plural = "Évaluations du personnel"
        constraints = [
            models.UniqueConstraint(fields=["personnel", "annee"], name="uk_eval_pers_annee"),
            models.CheckConstraint(condition=models.Q(note_globale__gte=0) & models.Q(note_globale__lte=20), name="chk_note_globale"),
        ]
        indexes = [models.Index(fields=["evaluateur"], name="idx_eval_pers_evaluateur")]

    def __str__(self):
        return f"{self.personnel} — {self.annee} ({self.note_globale}/20)"
