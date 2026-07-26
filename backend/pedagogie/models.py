from django.core.exceptions import ValidationError
from django.db import models

from core.models import AnneeScolaire, Filiere, Niveau


class Matiere(models.Model):
    """
    Une matière est enregistrée UNE SEULE FOIS (ex: "Mathématiques"), indépendamment
    des niveaux. Ses coefficients par niveau (et par filière au lycée) sont portés par
    MatiereNiveauCoefficient — voir ce modèle plus bas.

    Le champ `discipline_parente` permet de représenter les disciplines rattachées à
    une matière (ex: "Dictée" et "Rédaction" sont des disciplines de "Français") :
    une discipline EST une Matiere dont `discipline_parente` pointe vers la matière
    mère. Elle peut avoir ses propres coefficients via MatiereNiveauCoefficient.
    """

    id_matiere = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=80, unique=True)
    code = models.CharField(max_length=10, unique=True)
    discipline_parente = models.ForeignKey(
        "self", on_delete=models.CASCADE, db_column="id_discipline_parente", related_name="disciplines",
        blank=True, null=True, help_text="Renseigné si cette ligne est une discipline d'une matière plus large",
    )
    est_active = models.BooleanField(default=True)

    class Meta:
        db_table = "matiere"
        verbose_name = "Matière"
        verbose_name_plural = "Matières"

    def clean(self):
        if self.discipline_parente_id and self.discipline_parente_id == self.pk:
            raise ValidationError("Une matière ne peut pas être sa propre discipline parente.")

    def __str__(self):
        if self.discipline_parente_id:
            return f"{self.libelle} ({self.discipline_parente.libelle})"
        return self.libelle


class MatiereNiveauCoefficient(models.Model):
    """
    Coefficient d'une matière (ou discipline) pour un niveau donné, et optionnellement
    une filière du lycée (SM/SE/SS...). `filiere` reste NULL pour le primaire/collège
    et pour tout niveau sans filière.
    """

    id_coefficient = models.AutoField(primary_key=True)
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, db_column="id_matiere", related_name="coefficients")
    niveau = models.ForeignKey(Niveau, on_delete=models.CASCADE, db_column="id_niveau", related_name="coefficients_matieres")
    filiere = models.ForeignKey(
        Filiere, on_delete=models.CASCADE, db_column="id_filiere", related_name="coefficients_matieres",
        blank=True, null=True,
    )
    coefficient = models.DecimalField(max_digits=4, decimal_places=2, default=1.00)

    class Meta:
        db_table = "matiere_niveau_coefficient"
        verbose_name = "Coefficient matière/niveau"
        verbose_name_plural = "Coefficients matière/niveau"
        constraints = [
            # Un seul coefficient par (matière, niveau, filière) quand la filière est renseignée...
            models.UniqueConstraint(
                fields=["matiere", "niveau", "filiere"], name="uk_coeff_matiere_niveau_filiere",
                condition=models.Q(filiere__isnull=False),
            ),
            models.CheckConstraint(condition=models.Q(coefficient__gt=0), name="chk_coeff_positif"),
        ]
        indexes = [
            models.Index(fields=["matiere"], name="idx_coeff_matiere"),
            models.Index(fields=["niveau"], name="idx_coeff_niveau"),
            models.Index(fields=["filiere"], name="idx_coeff_filiere"),
        ]

    def clean(self):
        # ... et un seul coefficient par (matière, niveau) quand il n'y a pas de filière
        # (la contrainte DB ci-dessus ne couvre pas ce cas : NULL n'est jamais "égal" à NULL).
        if self.filiere_id is None:
            doublon = MatiereNiveauCoefficient.objects.filter(
                matiere_id=self.matiere_id, niveau_id=self.niveau_id, filiere__isnull=True
            ).exclude(pk=self.pk)
            if doublon.exists():
                raise ValidationError("Un coefficient existe déjà pour cette matière et ce niveau (sans filière).")

    def __str__(self):
        suffixe = f" — {self.filiere.code}" if self.filiere_id else ""
        return f"{self.matiere.libelle} / {self.niveau.libelle}{suffixe} : coeff {self.coefficient}"


class PeriodeEval(models.Model):
    class TypePeriode(models.TextChoices):
        T1 = "1er trimestre", "1er trimestre"
        T2 = "2e trimestre", "2e trimestre"
        T3 = "3e trimestre", "3e trimestre"
        S1 = "1er semestre", "1er semestre"
        S2 = "2e semestre", "2e semestre"
        ANNUEL = "annuel", "Annuel"

    id_periode = models.AutoField(primary_key=True)
    libelle = models.CharField(max_length=50)
    type = models.CharField(max_length=15, choices=TypePeriode.choices)
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="periodes")
    date_debut = models.DateField()
    date_fin = models.DateField()
    est_close = models.BooleanField(default=False)

    class Meta:
        db_table = "periode_eval"
        verbose_name = "Période d'évaluation"
        verbose_name_plural = "Périodes d'évaluation"
        indexes = [models.Index(fields=["annee"], name="idx_periode_annee")]

    def clean(self):
        if self.date_fin <= self.date_debut:
            raise ValidationError("La date de fin doit être postérieure à la date de début.")

    def __str__(self):
        return f"{self.libelle} ({self.annee})"


class Note(models.Model):
    class TypeEval(models.TextChoices):
        DS = "devoir surveillé", "Devoir surveillé"
        EXAMEN = "examen", "Examen"
        ORAL = "oral", "Oral"
        TP = "travaux pratiques", "Travaux pratiques"
        CC = "contrôle continu", "Contrôle continu"
        PROJET = "projet", "Projet"

    id_note = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="notes")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, db_column="id_matiere", related_name="notes")
    periode = models.ForeignKey(PeriodeEval, on_delete=models.CASCADE, db_column="id_periode", related_name="notes")
    valeur = models.DecimalField(max_digits=5, decimal_places=2)
    type_eval = models.CharField(max_length=20, choices=TypeEval.choices)
    date_eval = models.DateField()
    enseignant = models.ForeignKey(
        "rh.Personnel", on_delete=models.PROTECT, db_column="id_enseignant", related_name="notes_attribuees"
    )
    commentaire = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "note"
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        constraints = [
            models.CheckConstraint(condition=models.Q(valeur__gte=0) & models.Q(valeur__lte=20), name="chk_note_valeur")
        ]
        indexes = [
            models.Index(fields=["eleve"], name="idx_note_eleve"),
            models.Index(fields=["matiere"], name="idx_note_matiere"),
            models.Index(fields=["periode"], name="idx_note_periode"),
            models.Index(fields=["enseignant"], name="idx_note_enseignant"),
        ]

    def __str__(self):
        return f"{self.eleve} — {self.matiere}: {self.valeur}/20"


class Bulletin(models.Model):
    class Decision(models.TextChoices):
        ADMIS = "admis", "Admis"
        ADMIS_MENTION = "admis avec mention", "Admis avec mention"
        REDOUBLANT = "redoublant", "Redoublant"
        AJOURNE = "ajourné", "Ajourné"
        EXCLU = "exclu", "Exclu"

    id_bulletin = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="bulletins")
    periode = models.ForeignKey(PeriodeEval, on_delete=models.CASCADE, db_column="id_periode", related_name="bulletins")
    moyenne_generale = models.DecimalField(max_digits=5, decimal_places=2)
    rang = models.PositiveIntegerField(blank=True, null=True)
    appreciation = models.TextField(blank=True, null=True)
    decision = models.CharField(max_length=25, choices=Decision.choices)
    appreciation_conseil = models.TextField(blank=True, null=True)
    date_generation = models.DateTimeField(auto_now_add=True)
    est_publie = models.BooleanField(default=False)

    class Meta:
        db_table = "bulletin"
        verbose_name = "Bulletin"
        verbose_name_plural = "Bulletins"
        constraints = [
            models.UniqueConstraint(fields=["eleve", "periode"], name="uk_bulletin_eleve_periode"),
            models.CheckConstraint(
                condition=models.Q(moyenne_generale__gte=0) & models.Q(moyenne_generale__lte=20), name="chk_moy_gen"
            ),
        ]
        indexes = [models.Index(fields=["periode"], name="idx_bulletin_periode")]

    def __str__(self):
        return f"Bulletin {self.eleve} — {self.periode}"


class AbsenceEleve(models.Model):
    class TypeAbsence(models.TextChoices):
        JUSTIFIEE = "justifiée", "Justifiée"
        INJUSTIFIEE = "injustifiée", "Injustifiée"

    id_absence = models.AutoField(primary_key=True)
    eleve = models.ForeignKey("eleves.Eleve", on_delete=models.CASCADE, db_column="id_eleve", related_name="absences")
    date_absence = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    type = models.CharField(max_length=15, choices=TypeAbsence.choices, default=TypeAbsence.INJUSTIFIEE)
    motif = models.TextField(blank=True, null=True)
    matiere = models.ForeignKey(
        Matiere, on_delete=models.SET_NULL, db_column="id_matiere", related_name="absences",
        blank=True, null=True, help_text="Matière concernée si partielle",
    )
    est_retard = models.BooleanField(default=False)
    date_saisie = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "absence_eleve"
        verbose_name = "Absence élève"
        verbose_name_plural = "Absences élèves"
        indexes = [
            models.Index(fields=["eleve"], name="idx_absence_eleve"),
            models.Index(fields=["date_absence"], name="idx_absence_date"),
            models.Index(fields=["matiere"], name="idx_absence_matiere"),
        ]

    def __str__(self):
        return f"{self.eleve} — {self.date_absence} ({self.type})"
