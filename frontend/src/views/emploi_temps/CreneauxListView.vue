<script setup>
import { ref, computed, onMounted } from "vue";
import { creneaux, emploisTemps, matieres, personnel, salles, postes, enseignantMatiere } from "../../api/resources";
import { matiereFields, personnelFields, salleFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const edtList = ref([]);
const matieresList = ref([]);
const personnelList = ref([]);
const sallesList = ref([]);
const postesList = ref([]);
const affectationsList = ref([]); // toutes les associations EnseignantMatiere, pour filtrage dynamique
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);

const emptyForm = () => ({
  edt: null, matiere: null, enseignant: null, salle: null,
  jour: "Lundi", heure_debut: "08:00", heure_fin: "09:00", type_creneau: "cours",
});
const form = ref(emptyForm());

const columns = [
  { key: "jour", label: "Jour" },
  { key: "heure_debut", label: "Début" },
  { key: "heure_fin", label: "Fin" },
  { key: "matiere_libelle", label: "Matière" },
  { key: "enseignant_nom", label: "Enseignant" },
  { key: "salle_nom", label: "Salle" },
];

const postesOptions = computed(() => postesList.value.map((p) => ({ value: p.id_poste, label: p.intitule })));
const enseignantsOptions = computed(() =>
  personnelList.value
    .filter((p) => p.poste_type === "enseignant")
    .map((p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` }))
);
const posteEnseignantId = computed(() => postesList.value.find((p) => p.intitule === "Enseignant")?.id_poste ?? null);

// Matières filtrées selon les affectations de l'enseignant sélectionné : si cet
// enseignant a des affectations enregistrées (collège/lycée), on ne propose que
// ses matières ; sinon (primaire, ou pas encore configuré), on propose tout.
const matieresFiltrees = computed(() => {
  if (!form.value.enseignant) return matieresList.value;
  const idsAffectes = affectationsList.value
    .filter((a) => a.personnel === form.value.enseignant)
    .map((a) => a.matiere);
  if (idsAffectes.length === 0) return matieresList.value;
  return matieresList.value.filter((m) => idsAffectes.includes(m.id_matiere));
});

async function createMatiere(payload) {
  return matieres.create(payload);
}
function onMatiereCreated(created) {
  matieresList.value.push(created);
}
async function createEnseignant(payload) {
  // Poste déjà choisi dans le mini-formulaire (personnelFields inclut le champ poste).
  return personnel.create({ ...payload, statut: "actif" });
}
function onEnseignantCreated(created) {
  personnelList.value.push(created);
}
async function createSalle(payload) {
  return salles.create(payload);
}
function onSalleCreated(created) {
  sallesList.value.push(created);
}

async function loadAll() {
  loading.value = true;
  try {
    const [cr, et, m, p, s, po, aff] = await Promise.all([
      creneaux.list({ page_size: 200 }),
      emploisTemps.list({ page_size: 100 }),
      matieres.list({ page_size: 200 }),
      personnel.list({ page_size: 200 }),
      salles.list({ page_size: 100 }),
      postes.list({ page_size: 50 }),
      enseignantMatiere.list({ page_size: 500 }),
    ]);
    rows.value = cr.results;
    edtList.value = et.results;
    matieresList.value = m.results;
    personnelList.value = p.results;
    sallesList.value = s.results;
    postesList.value = po.results;
    affectationsList.value = aff.results;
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
  editingId.value = row.id_creneau;
  form.value = { ...row };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) await creneaux.update(editingId.value, form.value);
    else await creneaux.create(form.value);
    showModal.value = false;
    await loadAll();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue (conflit de salle ou d'enseignant ?).";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm("Supprimer ce créneau ?")) return;
  await creneaux.remove(row.id_creneau);
  await loadAll();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Emplois du temps</span>
        <h1>Créneaux</h1>
      </div>
      <button class="btn btn-accent" @click="openCreate">+ Nouveau créneau</button>
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete" />

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier le créneau' : 'Nouveau créneau'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Emploi du temps (classe)</label>
          <select v-model="form.edt" required>
            <option v-for="e in edtList" :key="e.id_edt" :value="e.id_edt">{{ e.classe_libelle }} — v{{ e.version }}</option>
          </select>
        </div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.enseignant"
            label="Enseignant"
            :options="enseignantsOptions"
            create-title="Nouvel enseignant"
            create-button-label="Créer l'enseignant"
            :fields="personnelFields(postesOptions).map((f) => (f.key === 'poste' ? { ...f, default: posteEnseignantId } : f))"
            :on-submit="createEnseignant"
            :map-to-option="(p) => ({ value: p.id_personnel, label: `${p.nom} ${p.prenom}` })"
            @created="onEnseignantCreated"
          />
          <QuickCreateSelect
            v-model="form.matiere"
            label="Matière"
            :options="matieresFiltrees.map((m) => ({ value: m.id_matiere, label: m.libelle }))"
            create-title="Nouvelle matière"
            create-button-label="Créer la matière"
            :fields="matiereFields"
            :on-submit="createMatiere"
            :map-to-option="(m) => ({ value: m.id_matiere, label: m.libelle })"
            @created="onMatiereCreated"
          />
        </div>
        <p v-if="form.enseignant" class="hint-text">
          {{ matieresFiltrees.length < matieresList.length
            ? "Matières filtrées selon les affectations pédagogiques de cet enseignant."
            : "Aucune affectation spécifique pour cet enseignant — toutes les matières sont proposées." }}
        </p>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.salle"
            label="Salle"
            :options="sallesList.map((s) => ({ value: s.id_salle, label: `${s.nom} (${s.batiment})` }))"
            create-title="Nouvelle salle"
            create-button-label="Créer la salle"
            :fields="salleFields"
            :on-submit="createSalle"
            :map-to-option="(s) => ({ value: s.id_salle, label: `${s.nom} (${s.batiment})` })"
            @created="onSalleCreated"
          />
          <div class="field">
            <label>Jour</label>
            <select v-model="form.jour">
              <option value="Lundi">Lundi</option>
              <option value="Mardi">Mardi</option>
              <option value="Mercredi">Mercredi</option>
              <option value="Jeudi">Jeudi</option>
              <option value="Vendredi">Vendredi</option>
              <option value="Samedi">Samedi</option>
            </select>
          </div>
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

        <div class="field">
          <label>Type</label>
          <select v-model="form.type_creneau">
            <option value="cours">Cours</option>
            <option value="TP">TP</option>
            <option value="TD">TD</option>
            <option value="examen">Examen</option>
            <option value="autre">Autre</option>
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

<style scoped>
.hint-text {
  font-size: 11.5px;
  color: var(--color-slate);
  margin: -8px 0 14px;
}
</style>
