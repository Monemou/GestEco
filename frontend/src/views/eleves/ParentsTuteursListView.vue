<script setup>
import { ref, computed, onMounted } from "vue";
import { parentsTuteurs, eleves, niveaux } from "../../api/resources";
import { eleveFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const elevesList = ref([]);
const niveauxList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  nom: "", prenom: "", lien_parente: "père", telephone: "", telephone2: "",
  email: "", profession: "", adresse: "", eleve: null, est_contact_urgence: false,
});
const form = ref(emptyForm());

const columns = [
  { key: "nom", label: "Nom" },
  { key: "prenom", label: "Prénom" },
  { key: "lien_parente_display", label: "Lien" },
  { key: "telephone", label: "Téléphone" },
  { key: "eleve", label: "Enfant" },
];

function eleveNom(id) {
  const e = elevesList.value.find((x) => x.id_eleve === id);
  return e ? `${e.nom} ${e.prenom}` : id;
}

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = ref([]);

function openDetail(row) {
  detailRow.value = { ...row, eleve_nom: eleveNom(row.eleve) };
  detailFields.value = [
    { key: "nom", label: "Nom" },
    { key: "prenom", label: "Prénom" },
    { key: "lien_parente_display", label: "Lien de parenté" },
    { key: "eleve_nom", label: "Enfant" },
    { key: "telephone", label: "Téléphone", mono: true },
    { key: "telephone2", label: "Téléphone secondaire", mono: true },
    { key: "email", label: "Email" },
    { key: "profession", label: "Profession" },
    { key: "adresse", label: "Adresse" },
    { key: "est_contact_urgence", label: "Contact d'urgence" },
  ];
  showDetailModal.value = true;
}

const niveauxOptions = computed(() => niveauxList.value.map((n) => ({ value: n.id_niveau, label: n.libelle })));

async function createEleve(payload) {
  return eleves.create({ ...payload, statut: "actif", nationalite: "Guinéenne" });
}
function onEleveCreated(created) {
  elevesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [p, e, n] = await Promise.all([
      parentsTuteurs.list({ page_size: 100 }),
      eleves.list({ page_size: 200 }),
      niveaux.list({ page_size: 100, ordering: "ordre" }),
    ]);
    rows.value = p.results;
    elevesList.value = e.results;
    niveauxList.value = n.results;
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
  editingId.value = row.id_parent;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await parentsTuteurs.update(editingId.value, form.value);
    else await parentsTuteurs.create(form.value);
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
  if (!confirm(`Supprimer la fiche de ${row.nom} ${row.prenom} ?`)) return;
  await parentsTuteurs.remove(row.id_parent);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Élèves & Inscriptions</span>
        <h1>Parents & tuteurs</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau contact</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-eleve="{ row }">{{ eleveNom(row.eleve) }}</template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail du contact" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le contact' : 'Nouveau parent/tuteur'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <QuickCreateSelect
          v-model="form.eleve"
          label="Élève rattaché"
          :options="elevesList.map((e) => ({ value: e.id_eleve, label: `${e.nom} ${e.prenom} — ${e.matricule}` }))"
          create-title="Nouvel élève"
          create-button-label="Créer l'élève"
          :fields="eleveFields(niveauxOptions)"
          :on-submit="createEleve"
          :map-to-option="(e) => ({ value: e.id_eleve, label: `${e.nom} ${e.prenom} — ${e.matricule}` })"
          @created="onEleveCreated"
        />

        <div class="field-row">
          <div class="field">
            <label>Nom</label>
            <input v-model="form.nom" required />
          </div>
          <div class="field">
            <label>Prénom</label>
            <input v-model="form.prenom" required />
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Lien de parenté</label>
            <select v-model="form.lien_parente">
              <option value="père">Père</option>
              <option value="mère">Mère</option>
              <option value="tuteur légal">Tuteur légal</option>
              <option value="autre">Autre</option>
            </select>
          </div>
          <div class="field">
            <label>Contact d'urgence ?</label>
            <select v-model="form.est_contact_urgence">
              <option :value="false">Non</option>
              <option :value="true">Oui</option>
            </select>
          </div>
        </div>

        <div class="field-row">
          <div class="field">
            <label>Téléphone</label>
            <input v-model="form.telephone" required />
          </div>
          <div class="field">
            <label>Téléphone secondaire</label>
            <input v-model="form.telephone2" />
          </div>
        </div>

        <div class="field">
          <label>Email</label>
          <input v-model="form.email" type="email" required />
        </div>

        <div class="field">
          <label>Profession</label>
          <input v-model="form.profession" />
        </div>

        <div class="field">
          <label>Adresse</label>
          <input v-model="form.adresse" />
        </div>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
