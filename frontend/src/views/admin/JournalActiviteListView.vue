<script setup>
import { ref, onMounted, watch } from "vue";
import { journalActivite } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import StatusBadge from "../../components/StatusBadge.vue";

const rows = ref([]);
const loading = ref(true);
const search = ref("");
const actionFiltre = ref("");

const columns = [
  { key: "horodatage", label: "Date & heure", mono: true },
  { key: "utilisateur_username", label: "Utilisateur" },
  { key: "action", label: "Action" },
  { key: "modele", label: "Modèle", mono: true },
  { key: "objet_repr", label: "Objet concerné" },
];

const actionTone = { "création": "positif", "modification": "attente", "suppression": "negatif" };

function formatDate(iso) {
  return new Date(iso).toLocaleString("fr-FR");
}

async function load() {
  loading.value = true;
  try {
    const res = await journalActivite.list({
      search: search.value || undefined,
      action: actionFiltre.value || undefined,
      page_size: 100,
    });
    rows.value = res.results;
  } finally {
    loading.value = false;
  }
}

onMounted(load);

let t;
watch([search, actionFiltre], () => {
  clearTimeout(t);
  t = setTimeout(load, 300);
});
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Administration — réservé à la direction</span>
        <h1>Journal d'activité</h1>
      </div>
    </div>

    <p class="hint-text">
      Historique complet des créations, modifications et suppressions effectuées dans l'application,
      alimenté automatiquement — qui a fait quoi, et quand.
    </p>

    <div class="toolbar">
      <input class="search-input" v-model="search" type="search" placeholder="Rechercher un objet…" />
      <select v-model="actionFiltre" class="search-input" style="min-width: 160px">
        <option value="">Toutes les actions</option>
        <option value="création">Création</option>
        <option value="modification">Modification</option>
        <option value="suppression">Suppression</option>
      </select>
    </div>

    <DataTable
      :columns="columns"
      :rows="rows"
      :loading="loading"
      :show-edit="false"
      :show-delete="false"
      empty-label="Aucune entrée pour ces filtres."
    >
      <template #cell-horodatage="{ row }">{{ formatDate(row.horodatage) }}</template>
      <template #cell-utilisateur_username="{ row }">{{ row.utilisateur_username || "— (système) —" }}</template>
      <template #cell-action="{ row }"><StatusBadge :label="row.action" :tone="actionTone[row.action] || 'neutre'" /></template>
    </DataTable>
  </div>
</template>

<style scoped>
.hint-text {
  font-size: 12.5px;
  color: var(--color-slate);
  margin: 0 0 16px;
}
</style>
