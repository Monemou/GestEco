<script setup>
import { ref, computed, onMounted } from "vue";
import { depenses, personnel, anneesScolaires, postes } from "../../api/resources";
import { personnelFields, anneeScolaireFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import StatusBadge from "../../components/StatusBadge.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const personnelList = ref([]);
const anneesList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ libelle: "", categorie: "fournitures", montant: "", date_depense: "", responsable: null, annee: null, statut: "réalisé" });
const form = ref(emptyForm());

const columns = [
  { key: "libelle", label: "Libellé" },
  { key: "categorie", label: "Catégorie" },
  { key: "montant", label: "Montant (GNF)" },
  { key: "date_depense", label: "Date" },
  { key: "statut", label: "Statut" },
];

const statutTone = { "réalisé": "positif", "prévu": "attente", "annulé": "negatif" };

const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = ref([]);

function openDetail(row) {
  const responsable = personnelList.value.find((p) => p.id_personnel === row.responsable);
  detailRow.value = { ...row, responsable_nom: responsable ? `${responsable.nom} ${responsable.prenom}` : null };
  detailFields.value = [
    { key: "libelle", label: "Libellé" },
    { key: "categorie", label: "Catégorie" },
    { key: "montant", label: "Montant (GNF)", mono: true },
    { key: "date_depense", label: "Date", mono: true },
    { key: "responsable_nom", label: "Responsable" },
    { key: "statut", label: "Statut" },
  ];
  showDetailModal.value = true;
}

async function createPersonnel(payload) {
  return personnel.create({ ...payload, statut: "actif" });
}
function onPersonnelCreated(created) {
  personnelList.value.push(created);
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
    const [d, p, a, po] = await Promise.all([
      depenses.list({ ordering: "-date_depense", page_size: 100 }),
      personnel.list({ page_size: 200 }),
      anneesScolaires.list({ page_size: 20 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = d.results;
    personnelList.value = p.results;
    anneesList.value = a.results;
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
  editingId.value = row.id_depense;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await depenses.update(editingId.value, form.value);
    else await depenses.create(form.value);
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
  if (!confirm(`Supprimer la dépense "${row.libelle}" ?`)) return;
  await depenses.remove(row.id_depense);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Finances</span>
        <h1>Dépenses</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle dépense</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-montant="{ row }"><span class="datatable__mono">{{ row.montant }}</span></template>
      <template #cell-statut="{ row }"><StatusBadge :label="row.statut" :tone="statutTone[row.statut] || 'neutre'" /></template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail de la dépense" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la dépense' : 'Nouvelle dépense'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Libellé</label>
          <input v-model="form.libelle" required />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Catégorie</label>
            <select v-model="form.categorie">
              <option value="fournitures">Fournitures</option>
              <option value="salaires">Salaires</option>
              <option value="entretien">Entretien</option>
              <option value="énergie">Énergie</option>
              <option value="communication">Communication</option>
              <option value="équipements">Équipements</option>
              <option value="autre">Autre</option>
            </select>
          </div>
          <div class="field">
            <label>Montant (GNF)</label>
            <input v-model="form.montant" type="number" step="0.01" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Date</label>
            <input v-model="form.date_depense" type="date" required />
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

        <QuickCreateSelect
          v-model="form.responsable"
          label="Responsable"
          :options="personnelList.map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))"
          create-title="Nouveau membre du personnel"
          create-button-label="Créer la fiche"
          :fields="personnelFields(postesOptions)"
          :on-submit="createPersonnel"
          :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
          @created="onPersonnelCreated"
        />

        <div class="field">
          <label>Statut</label>
          <select v-model="form.statut">
            <option value="prévu">Prévu</option>
            <option value="réalisé">Réalisé</option>
            <option value="annulé">Annulé</option>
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
