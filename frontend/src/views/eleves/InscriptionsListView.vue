<script setup>
import { ref, onMounted } from "vue";
import { inscriptions, eleves, classes, anneesScolaires } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const elevesList = ref([]);
const classesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  eleve: null,
  annee_scolaire: null,
  classe: null,
  date_inscription: "",
  statut: "en attente",
  type_inscription: "nouveau",
  observation: "",
});
const form = ref(emptyForm());

const columns = [
  { key: "eleve_nom", label: "Élève" },
  { key: "classe_libelle", label: "Classe" },
  { key: "type_inscription", label: "Type" },
  { key: "date_inscription", label: "Date" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "validée": "positif", "en attente": "attente", "annulée": "negatif" };

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [i, e, c, a] = await Promise.all([
      inscriptions.list({ page_size: 50, ordering: "-date_inscription" }),
      eleves.list({ page_size: 200 }),
      classes.list({ page_size: 100 }),
      anneesScolaires.list({ page_size: 20 }),
    ]);
    rows.value = i.results;
    elevesList.value = e.results;
    classesList.value = c.results;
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
  editingId.value = row.id_inscription;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await inscriptions.update(editingId.value, form.value);
    else await inscriptions.create(form.value);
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
  if (!confirm("Annuler cette inscription ?")) return;
  await inscriptions.remove(row.id_inscription);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Élèves & Inscriptions</span>
        <h1>Inscriptions</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle inscription</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-statut="{ row }">
        <StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier l\'inscription' : 'Nouvelle inscription'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Élève</label>
          <select v-model="form.eleve" required>
            <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }} — {{ e.matricule }}</option>
          </select>
        </div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.annee_scolaire"
            label="Année scolaire"
            :options="anneesList.map((a) => ({ value: a.id_annee, label: a.libelle }))"
            create-title="Nouvelle année scolaire"
            create-button-label="Créer l'année"
            :fields="anneeScolaireFields"
            :on-submit="createAnnee"
            :map-to-option="(a) => ({ value: a.id_annee, label: a.libelle })"
            @created="onAnneeCreated"
          />
          <div class="field">
            <label>Classe</label>
            <select v-model="form.classe" required>
              <option v-for="c in classesList" :key="c.id_classe" :value="c.id_classe">{{ c.libelle }}</option>
            </select>
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date d'inscription</label>
            <input v-model="form.date_inscription" type="date" required />
          </div>
          <div class="field">
            <label>Type</label>
            <select v-model="form.type_inscription">
              <option value="nouveau">Nouveau</option>
              <option value="redoublant">Redoublant</option>
              <option value="transféré">Transféré</option>
            </select>
          </div>
        </div>

        <div class="field">
          <label>Statut</label>
          <select v-model="form.statut">
            <option value="en attente">En attente</option>
            <option value="validée">Validée</option>
            <option value="annulée">Annulée</option>
          </select>
        </div>

        <div class="field">
          <label>Observation</label>
          <input v-model="form.observation" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
