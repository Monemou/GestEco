"""
Calcul du bulletin d'un élève pour une période donnée.

Formule retenue (conforme à la demande métier) : chaque NOTE (et non chaque
matière) est pondérée par le coefficient de sa matière au niveau/filière de
l'élève ; la moyenne générale est la somme des (note × coefficient) divisée
par la somme des coefficients — une matière notée plusieurs fois dans la
période pèse donc mécaniquement plus lourd, ce qui reflète l'intention
d'origine plutôt qu'une moyenne de moyennes.
"""
from decimal import Decimal, ROUND_HALF_UP

from eleves.models import Inscription

from .models import MatiereNiveauCoefficient, Note

APPRECIATIONS = [
    (Decimal("16"), "Excellent travail, félicitations."),
    (Decimal("14"), "Très bon travail, continuez ainsi."),
    (Decimal("12"), "Bon travail, quelques efforts supplémentaires sont possibles."),
    (Decimal("10"), "Travail satisfaisant, peut mieux faire."),
    (Decimal("8"), "Travail insuffisant, des efforts sont nécessaires."),
    (Decimal("0"), "Travail très insuffisant, un accompagnement est recommandé."),
]
MENTIONS = [
    (Decimal("16"), "Excellent"),
    (Decimal("14"), "Très bien"),
    (Decimal("12"), "Bien"),
    (Decimal("10"), "Passable"),
    (Decimal("8"), "Médiocre"),
]


def suggerer_appreciation(moyenne):
    if moyenne is None:
        return ""
    for seuil, texte in APPRECIATIONS:
        if moyenne >= seuil:
            return texte
    return APPRECIATIONS[-1][1]


def suggerer_decision(moyenne):
    if moyenne is None:
        return ""
    return "admis" if moyenne >= Decimal("10") else "ajourné"


def _coefficient_pour(coeff_cache, matiere_id, niveau, filiere):
    if matiere_id in coeff_cache:
        return coeff_cache[matiere_id]
    coeff_obj = MatiereNiveauCoefficient.objects.filter(matiere_id=matiere_id, niveau=niveau, filiere=filiere).first()
    if not coeff_obj and filiere is not None:
        # Repli : coefficient commun à toutes les filières pour ce niveau, si défini.
        coeff_obj = MatiereNiveauCoefficient.objects.filter(matiere_id=matiere_id, niveau=niveau, filiere__isnull=True).first()
    valeur = coeff_obj.coefficient if coeff_obj else Decimal("1.00")
    coeff_cache[matiere_id] = valeur
    return valeur


def _moyenne_ponderee(eleve_id, periode, niveau, filiere, coeff_cache):
    notes = Note.objects.filter(eleve_id=eleve_id, periode=periode).only("valeur", "matiere_id")
    total_pondere = Decimal("0")
    total_coeff = Decimal("0")
    detail = []
    for note in notes:
        coeff = _coefficient_pour(coeff_cache, note.matiere_id, niveau, filiere)
        total_pondere += note.valeur * coeff
        total_coeff += coeff
        detail.append({"note_id": note.id_note, "matiere_id": note.matiere_id, "valeur": note.valeur, "coefficient": coeff})
    if total_coeff == 0:
        return None, detail
    moyenne = (total_pondere / total_coeff).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return moyenne, detail


def calculer_bulletin(eleve, periode):
    """Retourne un dict avec moyenne_generale, rang, effectif_classe, appreciation,
    decision_suggeree, detail (liste des notes utilisées) — ou une clé "erreur"."""
    inscription = (
        Inscription.objects.filter(eleve=eleve, annee_scolaire=periode.annee, statut=Inscription.Statut.VALIDEE)
        .select_related("classe__niveau", "classe__filiere")
        .first()
    )
    if not inscription:
        return {"erreur": "Aucune inscription validée pour cet élève sur l'année scolaire de cette période."}

    classe = inscription.classe
    coeff_cache = {}
    moyenne, detail = _moyenne_ponderee(eleve.id_eleve, periode, classe.niveau, classe.filiere, coeff_cache)

    if moyenne is None:
        return {
            "erreur": None,
            "moyenne_generale": None,
            "rang": None,
            "effectif_classe": None,
            "appreciation": "",
            "decision_suggeree": "",
            "classe_libelle": classe.libelle,
            "detail": [],
        }

    camarades_ids = list(
        Inscription.objects.filter(classe=classe, annee_scolaire=periode.annee, statut=Inscription.Statut.VALIDEE)
        .values_list("eleve_id", flat=True)
    )
    moyennes_classe = []
    for cid in camarades_ids:
        m, _ = _moyenne_ponderee(cid, periode, classe.niveau, classe.filiere, coeff_cache)
        if m is not None:
            moyennes_classe.append((cid, m))
    moyennes_classe.sort(key=lambda x: x[1], reverse=True)

    rang = None
    rang_courant = 0
    precedente = None
    for position, (cid, m) in enumerate(moyennes_classe, start=1):
        if m != precedente:
            rang_courant = position
            precedente = m
        if cid == eleve.id_eleve:
            rang = rang_courant
            break

    return {
        "erreur": None,
        "moyenne_generale": moyenne,
        "rang": rang,
        "effectif_classe": len(moyennes_classe),
        "appreciation": suggerer_appreciation(moyenne),
        "decision_suggeree": suggerer_decision(moyenne),
        "classe_libelle": classe.libelle,
        "detail": detail,
    }
