<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { notes, eleves, matieres, periodesEval, anneesScolaires } from "../../api/resources";
import { matiereFields, periodeEvalFields } from "../../api/quickCreateFields";
import DataTable from "../../components/DataTable.vue";
import BaseModal from "../../components/BaseModal.vue";
import QuickCreateSelect from "../../components/QuickCreateSelect.vue";

const rows = ref([]);
const elevesList = ref([]);
const matieresList = ref([]);
const periodesList = ref([]);
const anneesList = ref([]);
const loading = ref(true);
const showModal = ref(false);
const editingId = ref(null);
const saving = ref(false);
const formError = ref(null);
const search = ref("");

const emptyForm = () => ({ eleve: null, matiere: null, periode: null, valeur: "", type_eval: "devoir surveillé", date_eval: "", commentaire: "" });
const form = ref(emptyForm());

const columns = [
  { key: "eleve_nom", label: "Élève" },
  { key: "matiere_libelle", label: "Matière" },
  { key: "valeur", label: "Note /20" },
  { key: "type_eval", label: "Type" },
  { key: "date_eval", label: "Date" },
];

const anneesOptions = computed(() => anneesList.value.map((a) => ({ value: a.id_annee, label: a.libelle })));

// Période sélectionnée — sert à borner et pré-remplir la date d'évaluation.
const selectedPeriode = computed(() => periodesList.value.find((p) => p.id_periode === form.value.periode));

// Quand on choisit une période (à la création), la date bascule par défaut sur
// son premier jour ; en modification on ne touche pas à une date déjà saisie.
watch(
  () => form.value.periode,
  (newPeriodeId) => {
    if (!newPeriodeId) return;
    const periode = periodesList.value.find((p) => p.id_periode === newPeriodeId);
    if (!periode) return;
    if (!editingId.value || !form.value.date_eval) {
      form.value.date_eval = periode.date_debut;
    }
  }
);

async function createMatiere(payload) {
  return matieres.create(payload);
}
function onMatiereCreated(created) {
  matieresList.value.push(created);
}
async function createPeriode(payload) {
  return periodesEval.create(payload);
}
function onPeriodeCreated(created) {
  periodesList.value.push(created);
}

async function loadRefs() {
  const [e, m, p, a] = await Promise.all([
    eleves.list({ page_size: 200 }),
    matieres.list({ page_size: 100 }),
    periodesEval.list({ page_size: 50 }),
    anneesScolaires.list({ page_size: 20 }),
  ]);
  elevesList.value = e.results;
  matieresList.value = m.results;
  periodesList.value = p.results;
  anneesList.value = a.results;
}

async function loadNotes() {
  loading.value = true;
  try {
    const res = await notes.list({ search: search.value || undefined, ordering: "-date_eval", page_size: 50 });
    rows.value = res.results;
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await Promise.all([loadRefs(), loadNotes()]);
});

let t;
watch(search, () => {
  clearTimeout(t);
  t = setTimeout(loadNotes, 300);
});

function openCreate() {
  editingId.value = null;
  form.value = emptyForm();
  formError.value = null;
  showModal.value = true;
}

function openEdit(row) {
  editingId.value = row.id_note;
  form.value = {
    eleve: row.eleve,
    matiere: row.matiere,
    periode: row.periode,
    valeur: row.valeur,
    type_eval: row.type_eval,
    date_eval: row.date_eval,
    commentaire: row.commentaire || "",
  };
  formError.value = null;
  showModal.value = true;
}

async function handleSubmit() {
  saving.value = true;
  formError.value = null;
  try {
    if (editingId.value) {
      await notes.update(editingId.value, form.value);
    } else {
      await notes.create(form.value);
    }
    showModal.value = false;
    await loadNotes();
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}

async function handleDelete(row) {
  if (!confirm("Supprimer cette note ?")) return;
  await notes.remove(row.id_note);
  await loadNotes();
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Notes</h1>
      </div>
      <div style="display: flex; gap: 8px">
        <RouterLink to="/notes/saisie-masse" class="btn btn-ghost">Saisie en lot →</RouterLink>
        <button class="btn btn-accent" @click="openCreate">+ Saisir une note</button>
      </div>
    </div>

    <div class="toolbar">
      <input class="search-input" v-model="search" type="search" placeholder="Rechercher un élève…" />
    </div>

    <DataTable :columns="columns" :rows="rows" :loading="loading" @edit="openEdit" @delete="handleDelete">
      <template #cell-valeur="{ row }"><span class="datatable__mono">{{ row.valeur }}</span></template>
    </DataTable>

    <BaseModal v-if="showModal" :title="editingId ? 'Modifier la note' : 'Saisir une note'" @close="showModal = false">
      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="formError">{{ formError }}</div>

        <div class="field">
          <label>Élève</label>
          <select v-model="form.eleve" required>
            <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }}</option>
          </select>
        </div>

        <div class="field-row">
          <QuickCreateSelect
            v-model="form.matiere"
            label="Matière"
            :options="matieresList.map((m) => ({ value: m.id_matiere, label: m.libelle }))"
            create-title="Nouvelle matière"
            create-button-label="Créer la matière"
            :fields="matiereFields"
            :on-submit="createMatiere"
            :map-to-option="(m) => ({ value: m.id_matiere, label: m.libelle })"
            @created="onMatiereCreated"
          />
          <QuickCreateSelect
            v-model="form.periode"
            label="Période"
            :options="periodesList.map((p) => ({ value: p.id_periode, label: p.libelle }))"
            create-title="Nouvelle période d'évaluation"
            create-button-label="Créer la période"
            :fields="periodeEvalFields(anneesOptions)"
            :on-submit="createPeriode"
            :map-to-option="(p) => ({ value: p.id_periode, label: p.libelle })"
            @created="onPeriodeCreated"
          />
        </div>

        <div class="field-row">
          <div class="field">
            <label>Note (/20)</label>
            <input v-model="form.valeur" type="number" step="0.25" min="0" max="20" required />
          </div>
          <div class="field">
            <label>Type d'évaluation</label>
            <select v-model="form.type_eval">
              <option value="devoir surveillé">Devoir surveillé</option>
              <option value="examen">Examen</option>
              <option value="oral">Oral</option>
              <option value="travaux pratiques">Travaux pratiques</option>
              <option value="contrôle continu">Contrôle continu</option>
              <option value="projet">Projet</option>
            </select>
          </div>
        </div>

        <div class="field">
          <label>Date de l'évaluation</label>
          <input
            v-model="form.date_eval"
            type="date"
            required
            :min="selectedPeriode?.date_debut"
            :max="selectedPeriode?.date_fin"
          />
          <small v-if="selectedPeriode" style="color: var(--color-slate); font-size: 11px">
            Doit être comprise entre le {{ selectedPeriode.date_debut }} et le {{ selectedPeriode.date_fin }}.
          </small>
        </div>

        <div class="field">
          <label>Commentaire</label>
          <input v-model="form.commentaire" />
        </div>

        <p style="font-size: 12px; color: var(--color-slate); margin-top: -6px">
          L'enseignant est déduit automatiquement de votre compte connecté.
        </p>

        <div class="form-actions">
          <button type="button" class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
