<script setup>
import { ref, computed, onMounted } from "vue";
import { classes, niveaux, filieres, salles, personnel, postes } from "../../api/resources";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";
import DetailModal from "../../components/DetailModal.vue";

const rows = ref([]);
const niveauxList = ref([]);
const filieresList = ref([]);
const sallesList = ref([]);
const enseignantsList = ref([]);
const postesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({ libelle: "", niveau: null, filiere: null, salle: null, effectif_max: 35, enseignant_principal: null });
const form = ref(emptyForm());

const columns = [
  { key: "libelle", label: "Classe" },
  { key: "niveau_libelle", label: "Niveau" },
  { key: "filiere_code", label: "Filière" },
  { key: "effectif_actuel", label: "Effectif" },
  { key: "effectif_max", label: "Capacité" },
];

const showDetailModal = ref(false);
const detailRow = ref(null);
const detailFields = ref([]);

function enseignantNom(id) {
  const p = enseignantsList.value.find((x) => x.id_personnel === id);
  return p ? `${p.nom} ${p.prenom}` : null;
}
function salleNom(id) {
  const s = sallesList.value.find((x) => x.id_salle === id);
  return s ? `${s.nom} (${s.batiment})` : null;
}

function openDetail(row) {
  detailRow.value = { ...row, enseignant_nom: enseignantNom(row.enseignant_principal), salle_nom: salleNom(row.salle) };
  detailFields.value = [
    { key: "libelle", label: "Classe" },
    { key: "niveau_libelle", label: "Niveau" },
    { key: "filiere_code", label: "Filière" },
    { key: "salle_nom", label: "Salle" },
    { key: "enseignant_nom", label: "Enseignant principal" },
    { key: "effectif_actuel", label: "Effectif actuel" },
    { key: "effectif_max", label: "Capacité maximale" },
  ];
  showDetailModal.value = true;
}

// La filière n'a de sens que pour les niveaux du lycée (1ère, Terminale...).
const filiereApplicable = computed(() => niveauxList.value.find((n) => n.id_niveau === form.value.niveau)?.cycle === "lycée");

// --- Options pour les selects avec création rapide ---
const sallesOptions = computed(() => sallesList.value.map((s) => ({ value: s.id_salle, label: `${s.nom} (${s.batiment})` })));
const enseignantsOptions = computed(() =>
  enseignantsList.value
    .filter((p) => p.poste_type === "enseignant")
    .map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))
);

// Le poste "Enseignant" est déduit automatiquement pour la création rapide d'un
// enseignant depuis ce formulaire (on ne redemande pas le poste, il est implicite).
const posteEnseignantId = computed(() => postesList.value.find((p) => p.intitule === "Enseignant")?.id_poste ?? null);

const salleCreateFields = [
  { key: "nom", label: "Nom", type: "text", required: true },
  {
    key: "type",
    label: "Type",
    type: "select",
    required: true,
    default: "cours",
    options: [
      { value: "cours", label: "Cours" },
      { value: "laboratoire", label: "Laboratoire" },
      { value: "sport", label: "Sport" },
      { value: "informatique", label: "Informatique" },
      { value: "bibliothèque", label: "Bibliothèque" },
      { value: "polyvalente", label: "Polyvalente" },
    ],
  },
  { key: "capacite", label: "Capacité", type: "number", required: true, default: 30 },
  { key: "batiment", label: "Bâtiment", type: "text", required: true },
  { key: "etage", label: "Étage", type: "number", required: false, default: 0 },
];

const enseignantCreateFields = [
  { key: "nom", label: "Nom", type: "text", required: true },
  { key: "prenom", label: "Prénom", type: "text", required: true },
  { key: "matricule_rh", label: "Matricule RH", type: "text", required: true },
  { key: "date_naissance", label: "Date de naissance", type: "date", required: true },
  {
    key: "sexe",
    label: "Sexe",
    type: "select",
    required: true,
    default: "F",
    options: [
      { value: "F", label: "Féminin" },
      { value: "M", label: "Masculin" },
    ],
  },
  { key: "telephone", label: "Téléphone", type: "text", required: true },
  { key: "email", label: "Email", type: "email", required: true },
  { key: "adresse", label: "Adresse", type: "text", required: true },
  { key: "date_embauche", label: "Date d'embauche", type: "date", required: true },
];

async function createSalle(payload) {
  return salles.create(payload);
}

async function createEnseignant(payload) {
  return personnel.create({ ...payload, poste: posteEnseignantId.value, statut: "actif" });
}

function onSalleCreated(created) {
  sallesList.value.push(created);
}

function onEnseignantCreated(created) {
  enseignantsList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [c, n, f, s, p, po] = await Promise.all([
      classes.list({ page_size: 100 }),
      niveaux.list({ page_size: 100, ordering: "ordre" }),
      filieres.list({ page_size: 20 }),
      salles.list({ page_size: 100 }),
      personnel.list({ page_size: 200 }),
      postes.list({ page_size: 50 }),
    ]);
    rows.value = c.results;
    niveauxList.value = n.results;
    filieresList.value = f.results;
    sallesList.value = s.results;
    enseignantsList.value = p.results;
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
  editingId.value = row.id_classe;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await classes.update(editingId.value, form.value);
    else await classes.create(form.value);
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
  if (!confirm(`Supprimer la classe ${row.libelle} ?`)) return;
  await classes.remove(row.id_classe);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Élèves & Inscriptions</span>
        <h1>Classes</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouvelle classe</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" show-detail @detail="openDetail" @edit="openEdit" @delete="handleDelete">
      <template #cell-filiere_code="{ row }">{{ row.filiere_code || "—" }}</template>
    </DataTable>

    <DetailModal v-if="showDetailModal" title="Détail de la classe" :row="detailRow" :fields="detailFields" @close="showDetailModal = false" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la classe' : 'Nouvelle classe'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Libellé</label>
          <input v-model="form.libelle" placeholder="Ex : 6ème A" required />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Niveau</label>
            <select v-model="form.niveau" required>
              <option v-for="n in niveauxList" :key="n.id_niveau" :value="n.id_niveau">{{ n.libelle }}</option>
            </select>
          </div>
          <div class="field">
            <label>Filière (lycée uniquement)</label>
            <select v-model="form.filiere" :disabled="!filiereApplicable">
              <option :value="null">— Non applicable —</option>
              <option v-for="f in filieresList" :key="f.id_filiere" :value="f.id_filiere">{{ f.libelle }}</option>
            </select>
          </div>
        </div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.salle"
            label="Salle"
            :options="sallesOptions"
            create-title="Nouvelle salle"
            create-button-label="Créer la salle"
            :fields="salleCreateFields"
            :on-submit="createSalle"
            :map-to-option="(s) => ({ value: s.id_salle, label: `${s.nom} (${s.batiment})` })"
            @created="onSalleCreated"
          />
          <div class="field">
            <label>Effectif maximum</label>
            <input v-model.number="form.effectif_max" type="number" min="1" required />
          </div>
        </div>

        <QuickCreateSelect
          v-model="form.enseignant_principal"
          label="Enseignant principal"
          :options="enseignantsOptions"
          create-title="Nouvel enseignant"
          create-button-label="Créer l'enseignant"
          :fields="enseignantCreateFields"
          :on-submit="createEnseignant"
          :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
          @created="onEnseignantCreated"
        />
        <p v-if="!posteEnseignantId" class="field-warning">
          Aucun poste « Enseignant » trouvé — la création rapide d'un enseignant échouera tant qu'il n'existe pas
          (créez-le depuis le module Personnel &amp; RH → Postes).
        </p>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>

<style scoped>
.field-warning {
  font-size: 11.5px;
  color: var(--color-clay);
  margin: -8px 0 14px;
}
</style>
