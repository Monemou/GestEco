<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import client from "../../api/client";
import { bulletins, eleves, periodesEval, notes as notesApi } from "../../api/resources";

const route = useRoute();
const router = useRouter();

const loading = ref(true);
const errorMsg = ref(null);
const bulletin = ref(null);
const eleve = ref(null);
const periode = ref(null);
const detail = ref([]); // [{ matiere_libelle, valeur, coefficient, type_eval, date_eval }]

const totalPondere = computed(() => detail.value.reduce((s, d) => s + d.valeur * d.coefficient, 0));
const totalCoeff = computed(() => detail.value.reduce((s, d) => s + d.coefficient, 0));

async function charger() {
  loading.value = true;
  errorMsg.value = null;
  try {
    const b = await bulletins.get(route.params.id);
    bulletin.value = b;

    const [e, p, notesRes, calc] = await Promise.all([
      eleves.get(b.eleve),
      periodesEval.get(b.periode),
      notesApi.list({ eleve: b.eleve, periode: b.periode, page_size: 200 }),
      client.get("/api/pedagogie/bulletins/calculer/", { params: { eleve: b.eleve, periode: b.periode } }),
    ]);
    eleve.value = e;
    periode.value = p;

    const coeffParNote = new Map((calc.data.detail || []).map((d) => [d.note_id, d.coefficient]));
    detail.value = notesRes.results.map((n) => ({
      matiere_libelle: n.matiere_libelle,
      valeur: parseFloat(n.valeur),
      coefficient: parseFloat(coeffParNote.get(n.id_note) ?? 1),
      type_eval: n.type_eval,
      date_eval: n.date_eval,
    }));
  } catch (err) {
    errorMsg.value = "Impossible de charger ce bulletin.";
  } finally {
    loading.value = false;
  }
}

onMounted(charger);

function imprimer() {
  window.print();
}
</script>

<template>
  <div class="print-page">
    <div class="print-toolbar no-print">
      <button class="btn btn-ghost" @click="router.back()">← Retour</button>
      <button class="btn btn-primary" @click="imprimer">⎙ Imprimer / Télécharger en PDF</button>
    </div>

    <div v-if="loading" class="print-state">Chargement…</div>
    <div v-else-if="errorMsg" class="print-state print-state--error">{{ errorMsg }}</div>

    <div v-else class="bulletin-sheet">
      <header class="bulletin-header">
        <div class="bulletin-header__ecole">
          <div class="bulletin-header__stamp">EP</div>
          <div>
            <div class="bulletin-header__nom">École Privée</div>
            <div class="bulletin-header__sous">Bulletin de notes</div>
          </div>
        </div>
        <div class="bulletin-header__periode">
          <div>{{ periode.libelle }}</div>
          <div class="bulletin-header__annee">Année scolaire {{ periode.annee_libelle || "" }}</div>
        </div>
      </header>

      <section class="bulletin-eleve">
        <div><span>Élève</span><strong>{{ eleve.nom }} {{ eleve.prenom }}</strong></div>
        <div><span>Matricule</span><strong>{{ eleve.matricule }}</strong></div>
        <div><span>Niveau</span><strong>{{ eleve.niveau_libelle }}</strong></div>
      </section>

      <table class="bulletin-table">
        <thead>
          <tr><th>Matière</th><th>Note /20</th><th>Coefficient</th><th>Total pondéré</th></tr>
        </thead>
        <tbody>
          <tr v-for="(d, i) in detail" :key="i">
            <td>{{ d.matiere_libelle }}</td>
            <td class="num">{{ d.valeur.toFixed(2) }}</td>
            <td class="num">{{ d.coefficient }}</td>
            <td class="num">{{ (d.valeur * d.coefficient).toFixed(2) }}</td>
          </tr>
          <tr v-if="!detail.length"><td colspan="4" class="bulletin-table__empty">Aucune note enregistrée pour cette période.</td></tr>
        </tbody>
        <tfoot v-if="detail.length">
          <tr>
            <td colspan="2"></td>
            <td class="num"><strong>{{ totalCoeff.toFixed(2) }}</strong></td>
            <td class="num"><strong>{{ totalPondere.toFixed(2) }}</strong></td>
          </tr>
        </tfoot>
      </table>

      <section class="bulletin-resultat">
        <div class="bulletin-resultat__case">
          <span>Moyenne générale</span>
          <strong>{{ bulletin.moyenne_generale }} / 20</strong>
        </div>
        <div class="bulletin-resultat__case">
          <span>Rang</span>
          <strong>{{ bulletin.rang || "—" }}</strong>
        </div>
        <div class="bulletin-resultat__case">
          <span>Décision</span>
          <strong>{{ bulletin.decision }}</strong>
        </div>
      </section>

      <section class="bulletin-appreciation" v-if="bulletin.appreciation">
        <span>Appréciation</span>
        <p>{{ bulletin.appreciation }}</p>
      </section>

      <section class="bulletin-appreciation" v-if="bulletin.appreciation_conseil">
        <span>Appréciation du conseil de classe</span>
        <p>{{ bulletin.appreciation_conseil }}</p>
      </section>

      <footer class="bulletin-signature">
        <div>Le Directeur</div>
        <div>Cachet de l'établissement</div>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.print-page {
  min-height: 100vh;
  background: var(--color-paper);
  padding: 24px;
}

.print-toolbar {
  display: flex;
  justify-content: space-between;
  max-width: 760px;
  margin: 0 auto 20px;
}

.print-state {
  text-align: center;
  padding: 60px;
  color: var(--color-slate);
}

.print-state--error {
  color: var(--color-clay);
}

.bulletin-sheet {
  background: var(--color-surface);
  max-width: 760px;
  margin: 0 auto;
  padding: 40px 48px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-card);
}

.bulletin-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  border-bottom: 2px solid var(--color-indigo);
  padding-bottom: 18px;
  margin-bottom: 24px;
}

.bulletin-header__ecole {
  display: flex;
  align-items: center;
  gap: 12px;
}

.bulletin-header__stamp {
  width: 42px;
  height: 42px;
  border: 2px solid var(--color-amber);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--color-amber);
  transform: rotate(-2deg);
}

.bulletin-header__nom {
  font-family: var(--font-display);
  font-size: 19px;
  font-weight: 600;
  color: var(--color-indigo);
}

.bulletin-header__sous {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--color-slate);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.bulletin-header__periode {
  text-align: right;
  font-size: 13px;
  font-weight: 600;
}

.bulletin-header__annee {
  font-size: 11px;
  color: var(--color-slate);
  font-weight: 400;
}

.bulletin-eleve {
  display: flex;
  gap: 32px;
  margin-bottom: 22px;
  font-size: 13.5px;
}

.bulletin-eleve span {
  display: block;
  font-size: 10.5px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-slate);
  margin-bottom: 3px;
}

.bulletin-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  margin-bottom: 24px;
}

.bulletin-table th {
  text-align: left;
  font-size: 10.5px;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--color-slate);
  padding: 8px 10px;
  border-bottom: 1.5px solid var(--color-border-strong);
}

.bulletin-table td {
  padding: 8px 10px;
  border-bottom: 1px solid var(--color-border);
}

.bulletin-table .num {
  text-align: right;
  font-family: var(--font-mono);
}

.bulletin-table__empty {
  text-align: center;
  color: var(--color-slate);
  padding: 20px;
}

.bulletin-resultat {
  display: flex;
  gap: 16px;
  margin-bottom: 22px;
}

.bulletin-resultat__case {
  flex: 1;
  background: var(--color-paper);
  border-radius: var(--radius-md);
  padding: 12px 14px;
  text-align: center;
}

.bulletin-resultat__case span {
  display: block;
  font-size: 10.5px;
  text-transform: uppercase;
  color: var(--color-slate);
  margin-bottom: 4px;
}

.bulletin-resultat__case strong {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--color-indigo);
}

.bulletin-appreciation {
  margin-bottom: 16px;
}

.bulletin-appreciation span {
  display: block;
  font-size: 10.5px;
  text-transform: uppercase;
  color: var(--color-slate);
  margin-bottom: 4px;
}

.bulletin-appreciation p {
  font-size: 13px;
  margin: 0;
}

.bulletin-signature {
  display: flex;
  justify-content: space-between;
  margin-top: 50px;
  font-size: 12px;
  color: var(--color-slate);
}

@media print {
  .no-print {
    display: none !important;
  }
  .print-page {
    background: white;
    padding: 0;
  }
  .bulletin-sheet {
    box-shadow: none;
    border: none;
    max-width: 100%;
  }
}
</style>
