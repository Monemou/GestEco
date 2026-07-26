import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "../stores/auth";

const routes = [
  { path: "/login", name: "login", component: () => import("../views/LoginView.vue"), meta: { public: true } },
  {
    path: "/bulletins/:id/imprimer",
    name: "bulletin-impression",
    component: () => import("../views/pedagogie/BulletinImpressionView.vue"),
  },
  {
    path: "/",
    component: () => import("../layouts/AppLayout.vue"),
    children: [
      { path: "", name: "dashboard", component: () => import("../views/DashboardView.vue") },
      { path: "eleves", name: "eleves", component: () => import("../views/eleves/ElevesListView.vue") },
      { path: "classes", name: "classes", component: () => import("../views/eleves/ClassesListView.vue") },
      { path: "inscriptions", name: "inscriptions", component: () => import("../views/eleves/InscriptionsListView.vue") },
      { path: "parents-tuteurs", name: "parents-tuteurs", component: () => import("../views/eleves/ParentsTuteursListView.vue") },
      { path: "matieres", name: "matieres", component: () => import("../views/pedagogie/MatieresListView.vue") },
      { path: "periodes-eval", name: "periodes-eval", component: () => import("../views/pedagogie/PeriodesEvalListView.vue") },
      { path: "notes", name: "notes", component: () => import("../views/pedagogie/NotesListView.vue") },
      { path: "notes/saisie-masse", name: "notes-saisie-masse", component: () => import("../views/pedagogie/SaisieNotesMasseView.vue") },
      { path: "bulletins", name: "bulletins", component: () => import("../views/pedagogie/BulletinsListView.vue") },
      { path: "absences-eleves", name: "absences-eleves", component: () => import("../views/pedagogie/AbsencesElevesListView.vue") },
      { path: "emplois-temps", name: "emplois-temps", component: () => import("../views/emploi_temps/EmploisTempsListView.vue") },
      { path: "creneaux", name: "creneaux", component: () => import("../views/emploi_temps/CreneauxListView.vue") },
      { path: "paiements", name: "paiements", component: () => import("../views/finances/PaiementsListView.vue") },
      { path: "frais-scolarite", name: "frais-scolarite", component: () => import("../views/finances/FraisScolariteListView.vue") },
      { path: "remises-bourses", name: "remises-bourses", component: () => import("../views/finances/RemisesBoursesListView.vue") },
      { path: "depenses", name: "depenses", component: () => import("../views/finances/DepensesListView.vue") },
      { path: "budgets", name: "budgets", component: () => import("../views/finances/BudgetsListView.vue") },
      { path: "personnel", name: "personnel", component: () => import("../views/rh/PersonnelListView.vue") },
      { path: "contrats", name: "contrats", component: () => import("../views/rh/ContratsListView.vue") },
      { path: "conges", name: "conges", component: () => import("../views/rh/CongesListView.vue") },
      { path: "evenements", name: "evenements", component: () => import("../views/evenements/EvenementsListView.vue") },
      { path: "communications", name: "communications", component: () => import("../views/evenements/CommunicationsListView.vue") },
      { path: "transport", name: "transport", component: () => import("../views/infrastructure/TransportListView.vue") },
      { path: "cantine", name: "cantine", component: () => import("../views/infrastructure/CantineListView.vue") },
      { path: "maintenance", name: "maintenance", component: () => import("../views/infrastructure/MaintenanceListView.vue") },
      { path: "journal-activite", name: "journal-activite", component: () => import("../views/admin/JournalActiviteListView.vue") },
      { path: "utilisateurs", name: "utilisateurs", component: () => import("../views/admin/UtilisateursListView.vue") },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (!to.meta.public && !auth.isAuthenticated) {
    return { name: "login" };
  }
  if (to.name === "login" && auth.isAuthenticated) {
    return { path: "/" };
  }
  return true;
});

export default router;
