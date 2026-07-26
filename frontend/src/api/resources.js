import client from "./client";

/**
 * Crée un jeu de fonctions CRUD standard pour un endpoint donné.
 * Exemple : const eleves = createResource("/api/eleves/eleves/")
 *           await eleves.list({ search: "Diallo" })
 *           await eleves.create({ ... })
 */
export function createResource(basePath) {
  return {
    list(params = {}) {
      return client.get(basePath, { params }).then((r) => r.data);
    },
    get(id) {
      return client.get(`${basePath}${id}/`).then((r) => r.data);
    },
    create(payload) {
      return client.post(basePath, payload).then((r) => r.data);
    },
    update(id, payload) {
      return client.patch(`${basePath}${id}/`, payload).then((r) => r.data);
    },
    remove(id) {
      return client.delete(`${basePath}${id}/`).then((r) => r.data);
    },
  };
}

// --- core ---
export const anneesScolaires = createResource("/api/core/annees-scolaires/");
export const niveaux = createResource("/api/core/niveaux/");
export const filieres = createResource("/api/core/filieres/");
export const salles = createResource("/api/core/salles/");
export const journalActivite = createResource("/api/core/journal-activite/");
export const utilisateurs = createResource("/api/core/utilisateurs/");

// --- eleves ---
export const classes = createResource("/api/eleves/classes/");
export const eleves = createResource("/api/eleves/eleves/");
export const parentsTuteurs = createResource("/api/eleves/parents-tuteurs/");
export const inscriptions = createResource("/api/eleves/inscriptions/");

// --- rh ---
export const postes = createResource("/api/rh/postes/");
export const personnel = createResource("/api/rh/personnel/");
export const contrats = createResource("/api/rh/contrats/");
export const congesAbsences = createResource("/api/rh/conges-absences/");
export const enseignantMatiere = createResource("/api/rh/enseignant-matiere/");

// --- finances ---
export const fraisScolarite = createResource("/api/finances/frais-scolarite/");
export const paiements = createResource("/api/finances/paiements/");
export const remisesBourses = createResource("/api/finances/remises-bourses/");
export const depenses = createResource("/api/finances/depenses/");
export const budgets = createResource("/api/finances/budgets/");

// --- pedagogie ---
export const matieres = createResource("/api/pedagogie/matieres/");
export const matiereCoefficients = createResource("/api/pedagogie/matiere-coefficients/");
export const periodesEval = createResource("/api/pedagogie/periodes-eval/");
export const notes = createResource("/api/pedagogie/notes/");
export const bulletins = createResource("/api/pedagogie/bulletins/");
export const absencesEleves = createResource("/api/pedagogie/absences-eleves/");

// --- emploi du temps ---
export const emploisTemps = createResource("/api/emploi-temps/emplois-temps/");
export const creneaux = createResource("/api/emploi-temps/creneaux/");

// --- infrastructure ---
export const cantineMenus = createResource("/api/infrastructure/cantine-menus/");
export const transport = createResource("/api/infrastructure/transport/");
export const maintenance = createResource("/api/infrastructure/maintenance/");

// --- evenements ---
export const evenements = createResource("/api/evenements/evenements/");
export const communications = createResource("/api/evenements/communications/");
