from datetime import date

from django.core.management.base import BaseCommand

from core.models import AnneeScolaire, Filiere, Niveau
from pedagogie.models import Matiere, MatiereNiveauCoefficient
from rh.models import Poste


class Command(BaseCommand):
    help = "Charge les données de référence initiales (année scolaire, niveaux, filières, postes, matières & coefficients)"

    def handle(self, *args, **options):
        annee, created = AnneeScolaire.objects.get_or_create(
            libelle="2025-2026",
            defaults={
                "date_debut": date(2025, 9, 1),
                "date_fin": date(2026, 7, 15),
                "est_courante": True,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Année scolaire: {annee} ({'créée' if created else 'existante'})"))

        niveaux_data = [
            ("CP", Niveau.Cycle.PRIMAIRE, 1), ("CE1", Niveau.Cycle.PRIMAIRE, 2),
            ("CE2", Niveau.Cycle.PRIMAIRE, 3), ("CM1", Niveau.Cycle.PRIMAIRE, 4),
            ("CM2", Niveau.Cycle.PRIMAIRE, 5),
            ("6ème", Niveau.Cycle.COLLEGE, 6), ("5ème", Niveau.Cycle.COLLEGE, 7),
            ("4ème", Niveau.Cycle.COLLEGE, 8), ("3ème", Niveau.Cycle.COLLEGE, 9),
            ("2nde", Niveau.Cycle.LYCEE, 10), ("1ère", Niveau.Cycle.LYCEE, 11),
            ("Terminale", Niveau.Cycle.LYCEE, 12),
        ]
        niveaux = {}
        for libelle, cycle, ordre in niveaux_data:
            niveaux[libelle], _ = Niveau.objects.get_or_create(libelle=libelle, defaults={"cycle": cycle, "ordre": ordre})
        self.stdout.write(self.style.SUCCESS(f"{len(niveaux_data)} niveaux vérifiés/créés"))

        postes_data = [
            ("Enseignant", Poste.TypePoste.ENSEIGNANT, 0),
            ("Directeur", Poste.TypePoste.DIRECTION, 0),
            ("Surveillant général", Poste.TypePoste.ADMINISTRATIF, 0),
            ("Secrétaire", Poste.TypePoste.ADMINISTRATIF, 0),
            ("Comptable", Poste.TypePoste.ADMINISTRATIF, 0),
            ("Agent d'entretien", Poste.TypePoste.ENTRETIEN, 0),
            ("Agent de sécurité", Poste.TypePoste.SECURITE, 0),
            ("Chauffeur", Poste.TypePoste.AUTRE, 0),
            (
                "Fondateur",
                Poste.TypePoste.DIRECTION,
                0,
            ),  # Poste de type "direction" → hérite déjà des droits complets (voir core/permissions.py::is_direction)
        ]
        for intitule, type_poste, salaire in postes_data:
            Poste.objects.get_or_create(intitule=intitule, defaults={"type": type_poste, "salaire_base": salaire})
        self.stdout.write(self.style.SUCCESS(f"{len(postes_data)} postes vérifiés/créés"))

        # --- Filières du lycée ---
        filieres_data = [("SM", "Sciences Mathématiques", 1), ("SE", "Sciences Expérimentales", 2), ("SS", "Sciences Sociales", 3)]
        filieres = {}
        for code, libelle, ordre in filieres_data:
            filieres[code], _ = Filiere.objects.get_or_create(code=code, defaults={"libelle": libelle, "ordre": ordre})
        self.stdout.write(self.style.SUCCESS(f"{len(filieres_data)} filières vérifiées/créées"))

        # --- Matières (globales, indépendantes du niveau) ---
        matieres_data = [
            ("Français", "FR"), ("Mathématiques", "MATH"), ("Anglais", "ANG"),
            ("Histoire-Géographie", "HG"), ("Sciences d'Observation", "SCI"),
            ("Sciences de la Vie et de la Terre", "SVT"), ("Physique-Chimie", "PC"),
            ("Éducation Civique et Morale", "ECM"), ("Éducation Physique et Sportive", "EPS"),
            ("Philosophie", "PHILO"), ("Arts Plastiques", "ART"), ("Informatique", "INFO"),
        ]
        matieres = {}
        for libelle, code in matieres_data:
            matieres[code], _ = Matiere.objects.get_or_create(code=code, defaults={"libelle": libelle})
        self.stdout.write(self.style.SUCCESS(f"{len(matieres_data)} matières vérifiées/créées"))

        # Disciplines rattachées au Français (ex: dictée, rédaction)
        disciplines_data = [("Dictée", "FR-DICT"), ("Rédaction", "FR-RED"), ("Grammaire", "FR-GRAM")]
        for libelle, code in disciplines_data:
            Matiere.objects.get_or_create(code=code, defaults={"libelle": libelle, "discipline_parente": matieres["FR"]})
        self.stdout.write(self.style.SUCCESS(f"{len(disciplines_data)} disciplines de Français vérifiées/créées"))

        # --- Coefficients par niveau (et par filière au lycée) ---
        # ⚠️ Valeurs illustratives pour démarrer le système — à ajuster selon le
        # barème officiel du Ministère de l'Éducation nationale de Guinée.
        primaire_coeffs = {"FR": 4, "MATH": 4, "ANG": 1, "SCI": 2, "HG": 2, "ECM": 1, "EPS": 1, "ART": 1}
        college_coeffs = {"FR": 4, "MATH": 4, "ANG": 2, "HG": 2, "SVT": 2, "PC": 2, "ECM": 1, "EPS": 1, "INFO": 1}
        seconde_coeffs = {"FR": 3, "MATH": 4, "ANG": 2, "HG": 2, "SVT": 2, "PC": 3, "EPS": 1}
        filiere_coeffs = {
            "SM": {"MATH": 6, "PC": 5, "SVT": 2, "FR": 2, "ANG": 2, "PHILO": 2, "HG": 1},
            "SE": {"SVT": 6, "PC": 5, "MATH": 4, "FR": 2, "ANG": 2, "PHILO": 2, "HG": 1},
            "SS": {"PHILO": 4, "HG": 5, "FR": 4, "MATH": 2, "ANG": 2, "SVT": 1, "PC": 1},
        }

        nb_coeffs = 0
        for niveau_libelle in ["CP", "CE1", "CE2", "CM1", "CM2"]:
            for code, coeff in primaire_coeffs.items():
                _, was_created = MatiereNiveauCoefficient.objects.get_or_create(
                    matiere=matieres[code], niveau=niveaux[niveau_libelle], filiere=None, defaults={"coefficient": coeff}
                )
                nb_coeffs += was_created
        for niveau_libelle in ["6ème", "5ème", "4ème", "3ème"]:
            for code, coeff in college_coeffs.items():
                _, was_created = MatiereNiveauCoefficient.objects.get_or_create(
                    matiere=matieres[code], niveau=niveaux[niveau_libelle], filiere=None, defaults={"coefficient": coeff}
                )
                nb_coeffs += was_created
        for code, coeff in seconde_coeffs.items():
            _, was_created = MatiereNiveauCoefficient.objects.get_or_create(
                matiere=matieres[code], niveau=niveaux["2nde"], filiere=None, defaults={"coefficient": coeff}
            )
            nb_coeffs += was_created
        for niveau_libelle in ["1ère", "Terminale"]:
            for filiere_code, coeffs in filiere_coeffs.items():
                for code, coeff in coeffs.items():
                    _, was_created = MatiereNiveauCoefficient.objects.get_or_create(
                        matiere=matieres[code], niveau=niveaux[niveau_libelle], filiere=filieres[filiere_code],
                        defaults={"coefficient": coeff},
                    )
                    nb_coeffs += was_created

        self.stdout.write(self.style.SUCCESS(f"{nb_coeffs} coefficients matière/niveau créés (valeurs illustratives à ajuster)"))
        self.stdout.write(self.style.SUCCESS("Données de référence chargées avec succès."))
