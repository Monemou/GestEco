<script setup>
import { ref, computed, onMounted } from "vue";
import { periodesEval, anneesScolaires } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ libelle: "", type: "1er trimestre", annee: null, date_debut: "", date_fin: "", est_close: false });
const form = ref(emptyForm());

const columns = [
  { key: "libelle", label: "Période" },
  { key: "type", label: "Type" },
  { key: "date_debut", label: "Début" },
  { key: "date_fin", label: "Fin" },
  { key: "est_close", label: "Statut" },
];

const anneesOptions = computed(() => anneesList.value.map((a) => ({ value: a.id_annee, label: a.libelle })));

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [p, a] = await Promise.all([periodesEval.list({ page_size: 50 }), anneesScolaires.list({ page_size: 20 })]);
    rows.value = p.results;
    anneesList.value = a.results;
  } finally {
    loading.value = false;
  }
}

onMounted(loadAll);

function openCreate() {
  editingId.value = null;
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_periode;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await periodesEval.update(editingId.value, form.value);
    else await periodesEval.create(form.value);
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
  if (!confirm(`Supprimer la période "${row.libelle}" ?`)) return;
  await periodesEval.remove(row.id_periode);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Périodes d'évaluation</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle période</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-est_close="{ row }">
        <StatusBadge :label="row.est_close ? 'close' : 'ouverte'" :tone="row.est_close ? 'neutre' : 'positif'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la période' : 'Nouvelle période'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Libellé</label>
          <input v-model="form.libelle" required />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Type</label>
            <select v-model="form.type">
              <option value="1er trimestre">1er trimestre</option>
              <option value="2e trimestre">2e trimestre</option>
              <option value="3e trimestre">3e trimestre</option>
              <option value="1er semestre">1er semestre</option>
              <option value="2e semestre">2e semestre</option>
              <option value="annuel">Annuel</option>
            </select>
          </div>
          <QuickCreateSelect
            v-model="form.annee"
            label="Année scolaire"
            :options="anneesOptions"
            create-title="Nouvelle année scolaire"
            create-button-label="Créer l'année"
            :fields="anneeScolaireFields"
            :on-submit="createAnnee"
            :map-to-option="(a) => ({ value: a.id_annee, label: a.libelle })"
            @created="onAnneeCreated"
          />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date de début</label>
            <input v-model="form.date_debut" type="date" required />
          </div>
          <div class="field">
            <label>Date de fin</label>
            <input v-model="form.date_fin" type="date" required />
          </div>
        </div>

        <div class="field">
          <label>Statut</label>
          <select v-model="form.est_close">
            <option :value="false">Ouverte (saisie de notes possible)</option>
            <option :value="true">Close</option>
          </select>
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
