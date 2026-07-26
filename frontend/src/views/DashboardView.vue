<script setup>
import { ref, onMounted } from "vue";
import { eleves, classes, paiements, personnel } from "../api/resources";

const stats = ref({ eleves: null, classes: null, personnel: null, paiementsMois: null });
const loading = ref(true);
const error = ref(null);

onMounted(async () => {
  try {
    const [e, c, p, pay] = await Promise.all([
      eleves.list({ statut: "actif", page_size: 1 }).catch(() => null),
      classes.list({ page_size: 1 }).catch(() => null),
      personnel.list({ page_size: 1 }).catch(() => null),
      paiements.list({ ordering: "-date_paiement", page_size: 5 }).catch(() => null),
    ]);
    stats.value = {
      eleves: e?.count ?? "—",
      classes: c?.count ?? "—",
      personnel: p?.count ?? "—",
      paiementsRecents: pay?.results ?? [],
    };
  } catch (e) {
    error.value = "Impossible de charger les statistiques pour le moment.";
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Année scolaire 2025-2026</span>
        <h1>Tableau de bord</h1>
      </div>
    </div>

    <div class="form-error" v-if="error">{{ error }}</div>

    <div class="stats-grid">
      <div class="stat-card">
        <p class="stat-card__label">Élèves actifs</p>
        <p class="stat-card__value">{{ loading ? "…" : stats.eleves }}</p>
      </div>
      <div class="stat-card">
        <p class="stat-card__label">Classes</p>
        <p class="stat-card__value">{{ loading ? "…" : stats.classes }}</p>
      </div>
      <div class="stat-card">
        <p class="stat-card__label">Membres du personnel</p>
        <p class="stat-card__value">{{ loading ? "…" : stats.personnel }}</p>
      </div>
    </div>

    <div class="card" style="margin-top: 24px">
      <h3 style="margin-bottom: 14px; font-size: 15px">Derniers paiements enregistrés</h3>
      <p v-if="loading" style="color: var(--color-slate)">Chargement…</p>
      <p v-else-if="!stats.paiementsRecents?.length" style="color: var(--color-slate)">
        Aucun paiement enregistré, ou accès non autorisé à ce module.
      </p>
      <ul v-else class="recent-payments">
        <li v-for="p in stats.paiementsRecents" :key="p.id_paiement">
          <span class="recent-payments__eleve">{{ p.eleve_nom }}</span>
          <span class="recent-payments__montant">{{ p.montant_paye }} GNF</span>
          <span class="recent-payments__date">{{ new Date(p.date_paiement).toLocaleDateString("fr-FR") }}</span>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.stat-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
  padding: 18px 20px;
}

.stat-card__label {
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--color-slate);
  margin: 0 0 8px;
}

.stat-card__value {
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 600;
  margin: 0;
  color: var(--color-indigo);
}

.recent-payments {
  list-style: none;
  margin: 0;
  padding: 0;
}

.recent-payments li {
  display: flex;
  justify-content: space-between;
  padding: 9px 0;
  border-bottom: 1px solid var(--color-border);
  font-size: 13.5px;
}

.recent-payments li:last-child {
  border-bottom: none;
}

.recent-payments__montant {
  font-family: var(--font-mono);
  color: var(--color-sage);
  font-weight: 600;
}

.recent-payments__date {
  font-family: var(--font-mono);
  color: var(--color-slate);
  font-size: 12px;
}
</style>
