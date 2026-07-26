<script setup>
import { ref, onMounted } from "vue";
import { absencesEleves, eleves } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";

const rows = ref([]);
const elevesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  eleve: null, date_absence: "", heure_debut: "08:00", heure_fin: "17:00",
  type: "injustifiée", motif: "", est_retard: false,
});
const form = ref(emptyForm());

const columns = [
  { key: "eleve_nom", label: "Élève" },
  { key: "date_absence", label: "Date" },
  { key: "type", label: "Type" },
  { key: "est_retard", label: "Retard" },
];

const typeTone = { "justifiée": "positif", "injustifiée": "negatif" };

async function loadAll() {
  loading.value = true;
  try {
    const [a, e] = await Promise.all([
      absencesEleves.list({ ordering: "-date_absence", page_size: 50 }),
      eleves.list({ page_size: 200 }),
    ]);
    rows.value = a.results;
    elevesList.value = e.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    await absencesEleves.create(form.value);
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm("Supprimer cette absence ?")) return;
  await absencesEleves.remove(row.id_absence);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Absences élèves</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Signaler une absence</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @delete="handleDelete">
      <template #cell-type="{ row }"><StatusBadge :label="row.type" :tone="typeTone[row.type] || 'neutre'" /></template>
      <template #cell-est_retard="{ row }">{{ row.est_retard ? "Oui" : "Non" }}</template>
    </DataTable>

    <BaseModal v-if="showModal" title="Signaler une absence" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Élève</label>
          <select v-model="form.eleve" required>
            <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }}</option>
          </select>
        </div>

        <div class="field">
          <label>Date</label>
          <input v-model="form.date_absence" type="date" required />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Heure de début</label>
            <input v-model="form.heure_debut" type="time" required />
          </div>
          <div class="field">
            <label>Heure de fin</label>
            <input v-model="form.heure_fin" type="time" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Type</label>
            <select v-model="form.type">
              <option value="justifiée">Justifiée</option>
              <option value="injustifiée">Injustifiée</option>
            </select>
          </div>
          <div class="field">
            <label>Retard ?</label>
            <select v-model="form.est_retard">
              <option :value="false">Non</option>
              <option :value="true">Oui</option>
            </select>
          </div>
        </div>

        <div class="field">
          <label>Motif</label>
          <input v-model="form.motif" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
