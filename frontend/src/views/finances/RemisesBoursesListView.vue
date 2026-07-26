<script setup>
import { ref, onMounted } from "vue";
import { remisesBourses, eleves, anneesScolaires } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const elevesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ eleve: null, annee: null, type: "bourse", pourcentage: 0, montant_fixe: "", motif: "", date_attribution: "", est_active: true });
const form = ref(emptyForm());

const columns = [
  { key: "eleve", label: "Élève" },
  { key: "type", label: "Type" },
  { key: "pourcentage", label: "% remise" },
  { key: "est_active", label: "Statut" },
];

function eleveNom(id) {
  const e = elevesList.value.find((x) => x.id_eleve === id);
  return e ? `${e.nom} ${e.prenom}` : id;
}

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [r, e, a] = await Promise.all([
      remisesBourses.list({ page_size: 100 }),
      eleves.list({ page_size: 200 }),
      anneesScolaires.list({ page_size: 20 }),
    ]);
    rows.value = r.results;
    elevesList.value = e.results;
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
  editingId.value = row.id_remise;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await remisesBourses.update(editingId.value, form.value);
    else await remisesBourses.create(form.value);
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
  if (!confirm("Supprimer cette remise/bourse ?")) return;
  await remisesBourses.remove(row.id_remise);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Finances</span>
        <h1>Remises & bourses</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle remise</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-eleve="{ row }">{{ eleveNom(row.eleve) }}</template>
      <template #cell-est_active="{ row }">
        <StatusBadge :label="row.est_active ? 'active' : 'inactive'" :tone="row.est_active ? 'positif' : 'negatif'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la remise' : 'Nouvelle remise/bourse'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field-row">
          <div class="field">
            <label>Élève</label>
            <select v-model="form.eleve" required>
              <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }}</option>
            </select>
          </div>
          <QuickCreateSelect
            v-model="form.annee"
            label="Année scolaire"
            :options="anneesList.map((a) => ({ value: a.id_annee, label: a.libelle }))"
            create-title="Nouvelle année scolaire"
            create-button-label="Créer l'année"
            :fields="anneeScolaireFields"
            :on-submit="createAnnee"
            :map-to-option="(a) => ({ value: a.id_annee, label: a.libelle })"
            @created="onAnneeCreated"
          />
        </div>

        <div class="field">
          <label>Type</label>
          <select v-model="form.type">
            <option value="bourse">Bourse</option>
            <option value="remise famille">Remise famille</option>
            <option value="mérite">Mérite</option>
            <option value="social">Social</option>
            <option value="autre">Autre</option>
          </select>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Pourcentage (%)</label>
            <input v-model.number="form.pourcentage" type="number" min="0" max="100" step="0.01" />
          </div>
          <div class="field">
            <label>Montant fixe (GNF, optionnel)</label>
            <input v-model="form.montant_fixe" type="number" step="0.01" />
          </div>
        </div>

        <div class="field">
          <label>Motif</label>
          <input v-model="form.motif" required />
        </div>

        <div class="field">
          <label>Date d'attribution</label>
          <input v-model="form.date_attribution" type="date" required />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
