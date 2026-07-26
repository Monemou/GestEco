from django.core.exceptions import ValidationError
from django.db import models

from core.models import AnneeScolaire, Salle


class EmploiTemps(models.Model):
    id_edt = models.AutoField(primary_key=True)
    classe = models.ForeignKey("eleves.Classe", on_delete=models.CASCADE, db_column="id_classe", related_name="emplois_temps")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, db_column="id_annee", related_name="emplois_temps")
    version = models.PositiveIntegerField(default=1)
    est_actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_validation = models.DateField(blank=True, null=True)

    class Meta:
        db_table = "emploi_temps"
        verbose_name = "Emploi du temps"
        verbose_name_plural = "Emplois du temps"
        constraints = [
            models.UniqueConstraint(fields=["classe", "annee", "version"], name="uk_edt_classe_annee_version")
        ]
        indexes = [
            models.Index(fields=["classe"], name="idx_edt_classe"),
            models.Index(fields=["annee"], name="idx_edt_annee"),
        ]

    def __str__(self):
        return f"EDT {self.classe} v{self.version} ({self.annee})"


class Creneau(models.Model):
    class Jour(models.TextChoices):
        LUNDI = "Lundi", "Lundi"
        MARDI = "Mardi", "Mardi"
        MERCREDI = "Mercredi", "Mercredi"
        JEUDI = "Jeudi", "Jeudi"
        VENDREDI = "Vendredi", "Vendredi"
        SAMEDI = "Samedi", "Samedi"

    class TypeCreneau(models.TextChoices):
        COURS = "cours", "Cours"
        TP = "TP", "TP"
        TD = "TD", "TD"
        EXAMEN = "examen", "Examen"
        AUTRE = "autre", "Autre"

    id_creneau = models.AutoField(primary_key=True)
    edt = models.ForeignKey(EmploiTemps, on_delete=models.CASCADE, db_column="id_edt", related_name="creneaux")
    matiere = models.ForeignKey("pedagogie.Matiere", on_delete=models.CASCADE, db_column="id_matiere", related_name="creneaux")
    enseignant = models.ForeignKey(
        "rh.Personnel", on_delete=models.CASCADE, db_column="id_enseignant", related_name="creneaux"
    )
    salle = models.ForeignKey(Salle, on_delete=models.CASCADE, db_column="id_salle", related_name="creneaux")
    jour = models.CharField(max_length=10, choices=Jour.choices)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    type_creneau = models.CharField(max_length=10, choices=TypeCreneau.choices, default=TypeCreneau.COURS)

    class Meta:
        db_table = "creneau"
        verbose_name = "Créneau"
        verbose_name_plural = "Créneaux"
        constraints = [
            models.CheckConstraint(condition=models.Q(heure_fin__gt=models.F("heure_debut")), name="chk_creneau_heures")
        ]
        indexes = [
            models.Index(fields=["edt"], name="idx_creneau_edt"),
            models.Index(fields=["enseignant"], name="idx_creneau_enseignant"),
            models.Index(fields=["salle"], name="idx_creneau_salle"),
            models.Index(fields=["jour"], name="idx_creneau_jour"),
        ]

    def clean(self):
        if self.heure_fin and self.heure_debut and self.heure_fin <= self.heure_debut:
            raise ValidationError("L'heure de fin doit être postérieure à l'heure de début.")
        # Vérifie les conflits de salle et d'enseignant sur le même jour/créneau horaire
        conflits = Creneau.objects.filter(jour=self.jour).exclude(pk=self.pk).filter(
            models.Q(heure_debut__lt=self.heure_fin) & models.Q(heure_fin__gt=self.heure_debut)
        )
        if conflits.filter(salle=self.salle).exists():
            raise ValidationError("Cette salle est déjà occupée sur ce créneau horaire.")
        if conflits.filter(enseignant=self.enseignant).exists():
            raise ValidationError("Cet enseignant a déjà un cours sur ce créneau horaire.")

    def __str__(self):
        return f"{self.jour} {self.heure_debut}-{self.heure_fin} — {self.matiere}"


class Remplacement(models.Model):
    id_remplacement = models.AutoField(primary_key=True)
    creneau = models.ForeignKey(Creneau, on_delete=models.CASCADE, db_column="id_creneau", related_name="remplacements")
    remplacant = models.ForeignKey(
        "rh.Personnel", on_delete=models.CASCADE, db_column="id_remplacant", related_name="remplacements_effectues"
    )
    date_remplacement = models.DateField()
    motif = models.TextField()
    est_confirme = models.BooleanField(default=False)

    class Meta:
        db_table = "remplacement"
        verbose_name = "Remplacement"
        verbose_name_plural = "Remplacements"
        indexes = [
            models.Index(fields=["creneau"], name="idx_remp_creneau"),
            models.Index(fields=["remplacant"], name="idx_remp_remplacant"),
            models.Index(fields=["date_remplacement"], name="idx_remp_date"),
        ]

    def __str__(self):
        return f"{self.remplacant} remplace sur {self.creneau} le {self.date_remplacement}"


class VacationSalle(models.Model):
    id_vacation = models.AutoField(primary_key=True)
    salle = models.ForeignKey(Salle, on_delete=models.CASCADE, db_column="id_salle", related_name="vacations")
    evenement = models.ForeignKey(
        "evenements.Evenement", on_delete=models.SET_NULL, db_column="id_evenement", related_name="vacations_salle",
        blank=True, null=True,
    )
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()
    motif = models.CharField(max_length=150)

    class Meta:
        db_table = "vacation_salle"
        verbose_name = "Vacation de salle"
        verbose_name_plural = "Vacations de salle"
        constraints = [
            models.CheckConstraint(condition=models.Q(date_fin__gt=models.F("date_debut")), name="chk_vacation_dates")
        ]
        indexes = [
            models.Index(fields=["salle"], name="idx_vacation_salle"),
            models.Index(fields=["date_debut", "date_fin"], name="idx_vacation_dates"),
        ]

    def __str__(self):
        return f"{self.salle} — {self.motif}"
