<script setup>
import { ref, computed, onMounted } from "vue";
import { emploisTemps, classes, anneesScolaires } from "../../api/resources";
import { anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const classesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ classe: null, annee: null, version: 1, est_actif: true });
const form = ref(emptyForm());

const columns = [
  { key: "classe_libelle", label: "Classe" },
  { key: "version", label: "Version" },
  { key: "est_actif", label: "Statut" },
];

async function createAnnee(payload) {
  return anneesScolaires.create(payload);
}
function onAnneeCreated(created) {
  anneesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [et, c, a] = await Promise.all([
      emploisTemps.list({ page_size: 100 }),
      classes.list({ page_size: 100 }),
      anneesScolaires.list({ page_size: 20 }),
    ]);
    rows.value = et.results;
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
  editingId.value = row.id_edt;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await emploisTemps.update(editingId.value, form.value);
    else await emploisTemps.create(form.value);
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
  if (!confirm("Supprimer cet emploi du temps ?")) return;
  await emploisTemps.remove(row.id_edt);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Emplois du temps</span>
        <h1>Emplois du temps par classe</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvel emploi du temps</button>
    </div>

    <p style="color: var(--color-slate); font-size: 13px; margin-bottom: 16px">
      Créez d'abord un emploi du temps pour une classe, puis ajoutez ses créneaux depuis la page « Créneaux ».
    </p>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-est_actif="{ row }">
        <StatusBadge :label="row.est_actif ? 'actif' : 'inactif'" :tone="row.est_actif ? 'positif' : 'neutre'" />
      </template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier' : 'Nouvel emploi du temps'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Classe</label>
          <select v-model="form.classe" required>
            <option v-for="c in classesList" :key="c.id_classe" :value="c.id_classe">{{ c.libelle }}</option>
          </select>
        </div>

        <div class="field-row">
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
          <div class="field">
            <label>Version</label>
            <input v-model.number="form.version" type="number" min="1" required />
          </div>
        </div>

        <div class="field">
          <label>Actif ?</label>
          <select v-model="form.est_actif">
            <option :value="true">Oui</option>
            <option :value="false">Non</option>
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
