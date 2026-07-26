<script setup>
import { ref, computed, onMounted } from "vue";
import { evenements, personnel, postes } from "../../api/resources";
import { personnelFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const personnelList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  titre: "", description: "", type: "académique", date_debut: "", date_fin: "",
  lieu: "", public_cible: "tous", statut: "planifié", organisateur: null,
});
const form = ref(emptyForm());

const columns = [
  { key: "titre", label: "Titre" },
  { key: "type", label: "Type" },
  { key: "date_debut", label: "Début" },
  { key: "lieu", label: "Lieu" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "planifié": "attente", "en cours": "positif", "terminé": "neutre", "annulé": "negatif", "reporté": "negatif" };

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = [
  { key: "titre", label: "Titre" },
  { key: "description", label: "Description" },
  { key: "type", label: "Type" },
  { key: "public_cible", label: "Public cible" },
  { key: "date_debut", label: "Début", mono: true },
  { key: "date_fin", label: "Fin", mono: true },
  { key: "lieu", label: "Lieu" },
  { key: "statut", label: "Statut" },
  { key: "capacite_max", label: "Capacité maximale" },
  { key: "budget_prevu", label: "Budget prévu (GNF)", mono: true },
];

function openDetail(row) {
  detailRow.value = row;
  showDetailModal.value = true;
}
const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));

async function createPersonnel(payload) {
  return personnel.create({ ...payload, statut: "actif" });
}
function onPersonnelCreated(created) {
  personnelList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [res, p, po] = await Promise.all([
      evenements.list({ ordering: "-date_debut", page_size: 50 }),
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = res.results;
    personnelList.value = p.results;
    postesList.value = po.results;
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
  editingId.value = row.id_evenement;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await evenements.update(editingId.value, form.value);
    else await evenements.create(form.value);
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
  if (!confirm(`Supprimer l'événement "${row.titre}" ?`)) return;
  await evenements.remove(row.id_evenement);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Événements</span>
        <h1>Calendrier des événements</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvel événement</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-statut="{ row }"><StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" /></template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail de l'événement" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier l\'événement' : 'Nouvel événement'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Titre</label>
          <input v-model="form.titre" required />
        </div>

        <div class="field">
          <label>Description</label>
          <textarea v-model="form.description" rows="3" required></textarea>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Type</label>
            <select v-model="form.type">
              <option value="sportif">Sportif</option>
              <option value="culturel">Culturel</option>
              <option value="académique">Académique</option>
              <option value="réunion parents">Réunion parents</option>
              <option value="sortie scolaire">Sortie scolaire</option>
              <option value="fête">Fête</option>
              <option value="formation">Formation</option>
            </select>
          </div>
          <div class="field">
            <label>Public cible</label>
            <select v-model="form.public_cible">
              <option value="tous">Tous</option>
              <option value="élèves">Élèves</option>
              <option value="parents">Parents</option>
              <option value="personnel">Personnel</option>
              <option value="élèves et parents">Élèves et parents</option>
            </select>
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Début</label>
            <input v-model="form.date_debut" type="datetime-local" required />
          </div>
          <div class="field">
            <label>Fin</label>
            <input v-model="form.date_fin" type="datetime-local" required />
          </div>
        </div>

        <div class="field">
          <label>Lieu</label>
          <input v-model="form.lieu" required />
        </div>

        <div class="field">
          <label>Statut</label>
          <select v-model="form.statut">
            <option value="planifié">Planifié</option>
            <option value="en cours">En cours</option>
            <option value="terminé">Terminé</option>
            <option value="annulé">Annulé</option>
            <option value="reporté">Reporté</option>
          </select>
        </div>

        <QuickCreateSelect
          v-model="form.organisateur"
          label="Organisateur"
          :options="personnelList.map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))"
          create-title="Nouveau membre du personnel"
          create-button-label="Créer la fiche"
          :fields="personnelFields(postesOptions)"
          :on-submit="createPersonnel"
          :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
          @created="onPersonnelCreated"
        />

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
