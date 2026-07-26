// Définitions réutilisables de mini-formulaires pour QuickCreateSelect.
// Chaque fonction/constante retourne un tableau `fields` compatible avec
// QuickCreateSelect. Quand un champ dépend d'une liste chargée par la vue
// appelante (ex: niveau, poste), on passe les options en paramètre.

export const salleFields = [
  { key: "nom", label: "Nom", type: "text", required: true },
  {
    key: "type",
    label: "Type",
    type: "select",
    required: true,
    default: "cours",
    options: [
      { value: "cours", label: "Cours" },
      { value: "laboratoire", label: "Laboratoire" },
      { value: "sport", label: "Sport" },
      { value: "informatique", label: "Informatique" },
      { value: "bibliothèque", label: "Bibliothèque" },
      { value: "polyvalente", label: "Polyvalente" },
    ],
  },
  { key: "capacite", label: "Capacité", type: "number", required: true, default: 30 },
  { key: "batiment", label: "Bâtiment", type: "text", required: true },
  { key: "etage", label: "Étage", type: "number", required: false, default: 0 },
];

export const anneeScolaireFields = [
  { key: "libelle", label: "Libellé", type: "text", required: true, default: "" },
  { key: "date_debut", label: "Date de début", type: "date", required: true },
  { key: "date_fin", label: "Date de fin", type: "date", required: true },
];

export const niveauFields = [
  { key: "libelle", label: "Libellé", type: "text", required: true },
  {
    key: "cycle",
    label: "Cycle",
    type: "select",
    required: true,
    default: "primaire",
    options: [
      { value: "primaire", label: "Primaire" },
      { value: "collège", label: "Collège" },
      { value: "lycée", label: "Lycée" },
      { value: "supérieur", label: "Supérieur" },
    ],
  },
  { key: "ordre", label: "Ordre", type: "number", required: true, default: 1 },
];

export const posteFields = [
  { key: "intitule", label: "Intitulé", type: "text", required: true },
  {
    key: "type",
    label: "Type",
    type: "select",
    required: true,
    default: "administratif",
    options: [
      { value: "enseignant", label: "Enseignant" },
      { value: "administratif", label: "Administratif" },
      { value: "entretien", label: "Entretien" },
      { value: "sécurité", label: "Sécurité" },
      { value: "direction", label: "Direction" },
      { value: "autre", label: "Autre" },
    ],
  },
  { key: "salaire_base", label: "Salaire de base (GNF)", type: "number", required: false, default: 0 },
];

/** Personnel générique — le champ Poste est inclus (sélection libre). */
export function personnelFields(postesOptions) {
  return [
    { key: "nom", label: "Nom", type: "text", required: true },
    { key: "prenom", label: "Prénom", type: "text", required: true },
    { key: "matricule_rh", label: "Matricule RH", type: "text", required: true },
    { key: "date_naissance", label: "Date de naissance", type: "date", required: true },
    {
      key: "sexe",
      label: "Sexe",
      type: "select",
      required: true,
      default: "F",
      options: [
        { value: "F", label: "Féminin" },
        { value: "M", label: "Masculin" },
      ],
    },
    { key: "telephone", label: "Téléphone", type: "text", required: true },
    { key: "email", label: "Email", type: "email", required: true },
    { key: "adresse", label: "Adresse", type: "text", required: true },
    { key: "date_embauche", label: "Date d'embauche", type: "date", required: true },
    { key: "poste", label: "Poste", type: "select", required: true, options: postesOptions },
  ];
}

/**
 * Matière — depuis le refactor Phase A, une matière est indépendante du niveau
 * (ses coefficients par niveau/filière se configurent séparément, module Matières).
 * La création rapide ne couvre donc que l'essentiel ; pour attribuer des
 * coefficients, diriger l'utilisateur vers le module Matières.
 */
export const matiereFields = [
  { key: "libelle", label: "Libellé", type: "text", required: true },
  { key: "code", label: "Code", type: "text", required: true },
];

/** Période d'évaluation — dépend d'une année scolaire. */
export function periodeEvalFields(anneesOptions) {
  return [
    { key: "libelle", label: "Libellé", type: "text", required: true },
    {
      key: "type",
      label: "Type",
      type: "select",
      required: true,
      default: "1er trimestre",
      options: [
        { value: "1er trimestre", label: "1er trimestre" },
        { value: "2e trimestre", label: "2e trimestre" },
        { value: "3e trimestre", label: "3e trimestre" },
        { value: "1er semestre", label: "1er semestre" },
        { value: "2e semestre", label: "2e semestre" },
        { value: "annuel", label: "Annuel" },
      ],
    },
    { key: "annee", label: "Année scolaire", type: "select", required: true, options: anneesOptions },
    { key: "date_debut", label: "Date de début", type: "date", required: true },
    { key: "date_fin", label: "Date de fin", type: "date", required: true },
  ];
}

/** Élève — dépend d'un niveau. Champs alignés sur ElevesListView. */
export function eleveFields(niveauxOptions) {
  return [
    { key: "nom", label: "Nom", type: "text", required: true },
    { key: "prenom", label: "Prénom", type: "text", required: true },
    { key: "date_naissance", label: "Date de naissance", type: "date", required: true },
    { key: "lieu_naissance", label: "Lieu de naissance", type: "text", required: true },
    {
      key: "sexe",
      label: "Sexe",
      type: "select",
      required: true,
      default: "F",
      options: [
        { value: "F", label: "Féminin" },
        { value: "M", label: "Masculin" },
      ],
    },
    { key: "matricule", label: "Matricule", type: "text", required: true },
    { key: "adresse", label: "Adresse", type: "text", required: true },
    { key: "niveau", label: "Niveau", type: "select", required: true, options: niveauxOptions },
  ];
}
