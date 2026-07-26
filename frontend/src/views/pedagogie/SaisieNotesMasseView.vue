<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { notes, eleves, matieres, periodesEval, classes, inscriptions } from "../../api/resources";

const router = useRouter();

const mode = ref("eleve"); // "eleve" | "matiere"
const periode = ref(null);
const periodesList = ref([]);
const matieresList = ref([]);
const elevesList = ref([]);
const classesList = ref([]);
const loading = ref(true);
const saving = ref(false);
const formError = ref(null);
const sessionNotes = ref([]); // notes enregistrées durant cette session, pour affichage

// --- Mode "Par élève" ---
const eleveSelectionne = ref(null);
const eleveForm = ref({ matiere: null, type_eval: "devoir surveillé", date_eval: "", valeur: "" });

// --- Mode "Par matière (classe entière)" ---
const classeSelectionnee = ref(null);
const matiereSelectionnee = ref(null);
const rosterClasse = ref([]); // élèves de la classe, avec statut "noté" ou non
const indexEleveCourant = ref(0);
const matiereForm = ref({ type_eval: "devoir surveillé", date_eval: "", valeur: "" });

const periodeSelectionnee = computed(() => periodesList.value.find((p) => p.id_periode === periode.value));
const eleveCourantClasse = computed(() => rosterClasse.value[indexEleveCourant.value] || null);
const progressionClasse = computed(() => `${indexEleveCourant.value + 1} / ${rosterClasse.value.length}`);

async function loadRefs() {
  loading.value = true;
  try {
    const [p, m, e, c] = await Promise.all([
      periodesEval.list({ page_size: 50 }),
      matieres.list({ page_size: 200 }),
      eleves.list({ page_size: 300 }),
      classes.list({ page_size: 100 }),
    ]);
    periodesList.value = p.results;
    matieresList.value = m.results;
    elevesList.value = e.results;
    classesList.value = c.results;
  } finally {
    loading.value = false;
  }
}
onMounted(loadRefs);

function resetSession() {
  sessionNotes.value = [];
  eleveSelectionne.value = null;
  eleveForm.value = { matiere: null, type_eval: "devoir surveillé", date_eval: "", valeur: "" };
  classeSelectionnee.value = null;
  matiereSelectionnee.value = null;
  rosterClasse.value = [];
  indexEleveCourant.value = 0;
  matiereForm.value = { type_eval: "devoir surveillé", date_eval: "", valeur: "" };
  formError.value = null;
}

async function chargerRosterClasse() {
  if (!classeSelectionnee.value) return;
  const res = await inscriptions.list({ classe: classeSelectionnee.value, statut: "validée", page_size: 200 });
  rosterClasse.value = res.results.map((i) => ({ id_eleve: i.eleve, eleve_nom: i.eleve_nom }));
  indexEleveCourant.value = 0;
}

function eleveNom(id) {
  const e = elevesList.value.find((x) => x.id_eleve === id);
  return e ? `${e.nom} ${e.prenom}` : "";
}

async function enregistrerNoteEleve(terminer) {
  if (!periode.value || !eleveSelectionne.value || !eleveForm.value.matiere || !eleveForm.value.valeur) {
    formError.value = "Veuillez renseigner l'élève, la matière et la note.";
    return;
  }
  saving.value = true;
  formError.value = null;
  try {
    const created = await notes.create({
      eleve: eleveSelectionne.value,
      matiere: eleveForm.value.matiere,
      periode: periode.value,
      type_eval: eleveForm.value.type_eval,
      date_eval: eleveForm.value.date_eval,
      valeur: eleveForm.value.valeur,
    });
    sessionNotes.value.unshift({
      eleve_nom: eleveNom(eleveSelectionne.value),
      matiere_libelle: created.matiere_libelle,
      valeur: created.valeur,
      date_eval: created.date_eval,
    });
    // Réinitialise le formulaire pour la note suivante du même élève.
    eleveForm.value = { matiere: null, type_eval: eleveForm.value.type_eval, date_eval: eleveForm.value.date_eval, valeur: "" };
    if (terminer) router.push("/notes");
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}

async function enregistrerNoteClasse(terminer) {
  if (!periode.value || !matiereSelectionnee.value || !eleveCourantClasse.value || !matiereForm.value.valeur) {
    formError.value = "Veuillez renseigner la classe, la matière et la note.";
    return;
  }
  saving.value = true;
  formError.value = null;
  try {
    const created = await notes.create({
      eleve: eleveCourantClasse.value.id_eleve,
      matiere: matiereSelectionnee.value,
      periode: periode.value,
      type_eval: matiereForm.value.type_eval,
      date_eval: matiereForm.value.date_eval,
      valeur: matiereForm.value.valeur,
    });
    sessionNotes.value.unshift({
      eleve_nom: eleveCourantClasse.value.eleve_nom,
      matiere_libelle: created.matiere_libelle,
      valeur: created.valeur,
      date_eval: created.date_eval,
    });
    // Ne réinitialise que la note — type d'évaluation et date restent (souvent
    // communs à toute la classe pour une même évaluation).
    matiereForm.value.valeur = "";
    if (indexEleveCourant.value < rosterClasse.value.length - 1) {
      indexEleveCourant.value += 1;
    }
    if (terminer) router.push("/notes");
  } catch (err) {
    const data = err?.response?.data;
    formError.value = data ? Object.values(data).flat().join(" ") : "Une erreur est survenue.";
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <div>
    <div class="page-header">
      <div>
        <span class="page-header__eyebrow">Pédagogie</span>
        <h1>Saisie de notes en lot</h1>
      </div>
      <button class="btn btn-ghost" @click="router.push('/notes')">← Retour aux notes</button>
    </div>

    <div class="mode-tabs">
      <button type="button" class="mode-tabs__item" :class="{ 'mode-tabs__item--active': mode === 'eleve' }" @click="mode = 'eleve'; resetSession()">
        Par élève
      </button>
      <button type="button" class="mode-tabs__item" :class="{ 'mode-tabs__item--active': mode === 'matiere' }" @click="mode = 'matiere'; resetSession()">
        Par matière (classe entière)
      </button>
    </div>

    <div class="card" style="margin-top: 16px; max-width: 640px">
      <div class="form-error" v-if="formError">{{ formError }}</div>

      <div class="field">
        <label>Période d'évaluation</label>
        <select v-model="periode">
          <option :value="null">— Sélectionner —</option>
          <option v-for="p in periodesList" :key="p.id_periode" :value="p.id_periode">{{ p.libelle }}</option>
        </select>
      </div>

      <!-- Mode Par élève -->
      <template v-if="mode === 'eleve'">
        <div class="field">
          <label>Élève</label>
          <select v-model="eleveSelectionne">
            <option :value="null">— Sélectionner —</option>
            <option v-for="e in elevesList" :key="e.id_eleve" :value="e.id_eleve">{{ e.nom }} {{ e.prenom }} — {{ e.matricule }}</option>
          </select>
        </div>

        <template v-if="eleveSelectionne && periode">
          <hr class="divider" />
          <p class="hint-text">Saisie pour <strong>{{ eleveNom(eleveSelectionne) }}</strong> — enchaînez les notes sans refermer le formulaire.</p>

          <div class="field-row">
            <div class="field">
              <label>Matière</label>
              <select v-model="eleveForm.matiere">
                <option :value="null">— Sélectionner —</option>
                <option v-for="m in matieresList" :key="m.id_matiere" :value="m.id_matiere">{{ m.libelle }}</option>
              </select>
            </div>
            <div class="field">
              <label>Type d'évaluation</label>
              <select v-model="eleveForm.type_eval">
                <option value="devoir surveillé">Devoir surveillé</option>
                <option value="examen">Examen</option>
                <option value="oral">Oral</option>
                <option value="travaux pratiques">Travaux pratiques</option>
                <option value="contrôle continu">Contrôle continu</option>
                <option value="projet">Projet</option>
              </select>
            </div>
          </div>

          <div class="field-row">
            <div class="field">
              <label>Date</label>
              <input v-model="eleveForm.date_eval" type="date" :min="periodeSelectionnee?.date_debut" :max="periodeSelectionnee?.date_fin" />
            </div>
            <div class="field">
              <label>Note (/20)</label>
              <input v-model="eleveForm.valeur" type="number" step="0.25" min="0" max="20" />
            </div>
          </div>

          <div class="form-actions" style="border-top: none; padding-top: 0">
            <button type="button" class="btn btn-ghost" @click="router.push('/notes')">Terminer</button>
            <button type="button" class="btn btn-primary" :disabled="saving" @click="enregistrerNoteEleve(false)">
              {{ saving ? "Enregistrement…" : "Enregistrer" }}
            </button>
          </div>
        </template>
      </template>

      <!-- Mode Par matière / classe -->
      <template v-if="mode === 'matiere'">
        <div class="field-row">
          <div class="field">
            <label>Classe</label>
            <select v-model="classeSelectionnee" @change="chargerRosterClasse">
              <option :value="null">— Sélectionner —</option>
              <option v-for="c in classesList" :key="c.id_classe" :value="c.id_classe">{{ c.libelle }}</option>
            </select>
          </div>
          <div class="field">
            <label>Matière</label>
            <select v-model="matiereSelectionnee">
              <option :value="null">— Sélectionner —</option>
              <option v-for="m in matieresList" :key="m.id_matiere" :value="m.id_matiere">{{ m.libelle }}</option>
            </select>
          </div>
        </div>

        <template v-if="matiereSelectionnee && periode && rosterClasse.length">
          <hr class="divider" />
          <p class="hint-text">
            Élève {{ progressionClasse }} — <strong>{{ eleveCourantClasse?.eleve_nom }}</strong>
          </p>

          <div class="field-row">
            <div class="field">
              <label>Type d'évaluation</label>
              <select v-model="matiereForm.type_eval">
                <option value="devoir surveillé">Devoir surveillé</option>
                <option value="examen">Examen</option>
                <option value="oral">Oral</option>
                <option value="travaux pratiques">Travaux pratiques</option>
                <option value="contrôle continu">Contrôle continu</option>
                <option value="projet">Projet</option>
              </select>
            </div>
            <div class="field">
              <label>Date</label>
              <input v-model="matiereForm.date_eval" type="date" :min="periodeSelectionnee?.date_debut" :max="periodeSelectionnee?.date_fin" />
            </div>
          </div>

          <div class="field">
            <label>Note (/20)</label>
            <input v-model="matiereForm.valeur" type="number" step="0.25" min="0" max="20" />
          </div>

          <div class="form-actions" style="border-top: none; padding-top: 0">
            <button type="button" class="btn btn-ghost" @click="router.push('/notes')">Terminer</button>
            <button type="button" class="btn btn-primary" :disabled="saving" @click="enregistrerNoteClasse(false)">
              {{ saving ? "Enregistrement…" : "Enregistrer & suivant" }}
            </button>
          </div>
        </template>
        <p v-else-if="classeSelectionnee && !rosterClasse.length" class="hint-text">
          Aucun élève inscrit (statut validée) dans cette classe.
        </p>
      </template>
    </div>

    <div class="card" style="margin-top: 16px; max-width: 640px" v-if="sessionNotes.length">
      <h3 style="font-size: 14px; margin-bottom: 12px">Notes enregistrées durant cette session ({{ sessionNotes.length }})</h3>
      <table class="session-table">
        <thead><tr><th>Élève</th><th>Matière</th><th>Note</th><th>Date</th></tr></thead>
        <tbody>
          <tr v-for="(n, i) in sessionNotes" :key="i">
            <td>{{ n.eleve_nom }}</td>
            <td>{{ n.matiere_libelle }}</td>
            <td class="datatable__mono">{{ n.valeur }}</td>
            <td>{{ n.date_eval }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.mode-tabs {
  display: flex;
  gap: 8px;
}

.mode-tabs__item {
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border-strong);
  background: var(--color-surface);
  font-size: 13.5px;
  font-weight: 600;
  color: var(--color-slate);
  cursor: pointer;
}

.mode-tabs__item--active {
  background: var(--color-indigo);
  border-color: var(--color-indigo);
  color: #fff;
}

.divider {
  border: none;
  border-top: 1px solid var(--color-border);
  margin: 16px 0;
}

.hint-text {
  font-size: 12.5px;
  color: var(--color-slate);
  margin: 0 0 14px;
}

.session-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.session-table th {
  text-align: left;
  font-size: 11px;
  text-transform: uppercase;
  color: var(--color-slate);
  padding: 6px 8px;
  border-bottom: 1px solid var(--color-border-strong);
}

.session-table td {
  padding: 7px 8px;
  border-bottom: 1px solid var(--color-border);
}
</style>
