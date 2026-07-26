<script setup>
import { computed } from "vue";
import { useAuthStore } from "../stores/auth";
import { useRouter } from "vue-router";

const auth = useAuthStore();
const router = useRouter();

const nav = computed(() => {
  const sections = [
    {
      section: "Vue d'ensemble",
      items: [{ to: "/", label: "Tableau de bord", icon: "◆" }],
    },
    {
      section: "Élèves",
      items: [
        { to: "/eleves", label: "Élèves", icon: "●" },
        { to: "/classes", label: "Classes", icon: "▤" },
        { to: "/inscriptions", label: "Inscriptions", icon: "▣" },
        { to: "/parents-tuteurs", label: "Parents & tuteurs", icon: "◔" },
      ],
    },
    {
      section: "Pédagogie",
      items: [
        { to: "/matieres", label: "Matières", icon: "▧" },
        { to: "/periodes-eval", label: "Périodes d'évaluation", icon: "▥" },
        { to: "/notes", label: "Notes", icon: "✎" },
        { to: "/bulletins", label: "Bulletins", icon: "▦" },
        { to: "/absences-eleves", label: "Absences élèves", icon: "△" },
      ],
    },
    {
      section: "Emploi du temps",
      items: [
        { to: "/emplois-temps", label: "Emplois du temps", icon: "▨" },
        { to: "/creneaux", label: "Créneaux", icon: "▩" },
      ],
    },
    {
      section: "Finances",
      items: [
        { to: "/paiements", label: "Paiements", icon: "◈" },
        { to: "/frais-scolarite", label: "Frais de scolarité", icon: "◇" },
        { to: "/remises-bourses", label: "Remises & bourses", icon: "◆" },
        { to: "/depenses", label: "Dépenses", icon: "◉" },
        { to: "/budgets", label: "Budget", icon: "◎" },
      ],
    },
    {
      section: "Personnel",
      items: [
        { to: "/personnel", label: "Personnel", icon: "○" },
        { to: "/contrats", label: "Contrats", icon: "▭" },
        { to: "/conges", label: "Congés & absences", icon: "◐" },
      ],
    },
    {
      section: "Vie scolaire",
      items: [
        { to: "/evenements", label: "Événements", icon: "★" },
        { to: "/communications", label: "Communications", icon: "✉" },
        { to: "/transport", label: "Transport", icon: "▶" },
        { to: "/cantine", label: "Cantine", icon: "▦" },
        { to: "/maintenance", label: "Maintenance", icon: "⚒" },
      ],
    },
  ];

  // Réservé à la direction (poste de type "direction", ex: Fondateur, Directeur).
  if (auth.isDirection) {
    sections.push({
      section: "Administration",
      items: [
        { to: "/utilisateurs", label: "Utilisateurs", icon: "⚿" },
        { to: "/journal-activite", label: "Journal d'activité", icon: "⌗" },
      ],
    });
  }

  return sections;
});

function handleLogout() {
  auth.logout();
  router.push("/login");
}
</script>

<template>
  <div class="shell">
    <aside class="sidebar">
      <div class="sidebar__brand">
        <span class="sidebar__stamp">EP</span>
        <span class="sidebar__wordmark">École Privée</span>
      </div>

      <nav class="sidebar__nav">
        <div v-for="section in nav" :key="section.section" class="sidebar__section">
          <p class="sidebar__section-title">{{ section.section }}</p>
          <RouterLink
            v-for="item in section.items"
            :key="item.to"
            :to="item.to"
            class="sidebar__link"
            active-class="sidebar__link--active"
          >
            <span class="sidebar__icon">{{ item.icon }}</span>
            {{ item.label }}
          </RouterLink>
        </div>
      </nav>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="topbar__spacer" />
        <div class="topbar__user">
          <span class="topbar__name">{{ auth.displayName }}</span>
          <button class="btn btn-ghost" @click="handleLogout">Déconnexion</button>
        </div>
      </header>

      <main class="content">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 240px;
  flex-shrink: 0;
  background: var(--color-indigo);
  color: #f0eee6;
  display: flex;
  flex-direction: column;
  padding: 20px 0;
}

.sidebar__brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px 22px;
  margin-bottom: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.sidebar__stamp {
  width: 34px;
  height: 34px;
  border: 1.5px solid var(--color-amber);
  outline: 1px solid var(--color-amber);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 12px;
  color: var(--color-amber);
  transform: rotate(-2deg);
  flex-shrink: 0;
}

.sidebar__wordmark {
  font-family: var(--font-display);
  font-size: 17px;
  font-weight: 600;
  letter-spacing: -0.01em;
}

.sidebar__nav {
  flex: 1;
  overflow-y: auto;
  padding: 4px 12px;
}

.sidebar__section {
  margin-bottom: 18px;
}

.sidebar__section-title {
  font-family: var(--font-mono);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: rgba(240, 238, 230, 0.45);
  padding: 0 10px;
  margin: 0 0 6px;
}

.sidebar__link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  color: rgba(240, 238, 230, 0.85);
  text-decoration: none;
  font-size: 13.5px;
  margin-bottom: 2px;
  transition: background 0.12s ease;
}

.sidebar__link:hover {
  background: rgba(255, 255, 255, 0.06);
}

.sidebar__link--active {
  background: rgba(227, 160, 8, 0.16);
  color: var(--color-amber);
  font-weight: 600;
}

.sidebar__icon {
  font-size: 11px;
  width: 14px;
  text-align: center;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.topbar {
  height: 58px;
  flex-shrink: 0;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-surface);
  display: flex;
  align-items: center;
  padding: 0 24px;
}

.topbar__spacer {
  flex: 1;
}

.topbar__user {
  display: flex;
  align-items: center;
  gap: 12px;
}

.topbar__name {
  font-size: 13.5px;
  font-weight: 600;
}

.content {
  flex: 1;
  padding: 28px 32px;
  overflow-y: auto;
}
</style>
