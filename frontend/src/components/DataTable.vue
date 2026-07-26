<script setup>
const props = defineProps({
  columns: { type: Array, required: true }, // [{ key, label, mono?: bool }]
  rows: { type: Array, required: true },
  loading: { type: Boolean, default: false },
  emptyLabel: { type: String, default: "Aucun enregistrement pour l'instant." },
  showDetail: { type: Boolean, default: false }, // active le bouton "Détail" (ⓘ)
  showEdit: { type: Boolean, default: true },
  showDelete: { type: Boolean, default: true },
});

defineEmits(["detail", "edit", "delete"]);
</script>

<template>
  <div class="datatable">
    <table>
      <thead>
        <tr>
          <th v-for="col in columns" :key="col.key">{{ col.label }}</th>
          <th class="datatable__actions-col">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-if="loading">
          <td :colspan="columns.length + 1" class="datatable__state">Chargement…</td>
        </tr>
        <tr v-else-if="!rows.length">
          <td :colspan="columns.length + 1" class="datatable__state">{{ emptyLabel }}</td>
        </tr>
        <tr v-for="row in rows" :key="row.id ?? row.pk ?? JSON.stringify(row)" v-else>
          <td v-for="col in columns" :key="col.key" :class="{ 'datatable__mono': col.mono }">
            <slot :name="`cell-${col.key}`" :row="row">{{ row[col.key] }}</slot>
          </td>
          <td class="datatable__actions">
            <button v-if="showDetail" class="btn-icon" title="Détail" @click="$emit('detail', row)">ⓘ</button>
            <slot name="row-actions-extra" :row="row" />
            <button v-if="showEdit" class="btn-icon" title="Modifier" @click="$emit('edit', row)">✎</button>
            <button v-if="showDelete" class="btn-icon btn-icon--danger" title="Supprimer" @click="$emit('delete', row)">✕</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.datatable {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}

thead th {
  text-align: left;
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--color-slate);
  padding: 11px 16px;
  border-bottom: 1.5px solid var(--color-border-strong);
  background: #fbfaf7;
}

tbody td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border);
  vertical-align: middle;
}

tbody tr:last-child td {
  border-bottom: none;
}

tbody tr:hover {
  background: #fbfaf6;
}

.datatable__mono {
  font-family: var(--font-mono);
  font-size: 12.5px;
}

.datatable__state {
  text-align: center;
  padding: 32px;
  color: var(--color-slate);
}

.datatable__actions-col {
  width: 90px;
}

.datatable__actions {
  display: flex;
  gap: 6px;
  white-space: nowrap;
}

.btn-icon {
  width: 26px;
  height: 26px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--color-border);
  background: var(--color-surface);
  cursor: pointer;
  color: var(--color-slate);
  font-size: 12px;
  line-height: 1;
  transition: all 0.12s ease;
}

.btn-icon:hover {
  border-color: var(--color-indigo);
  color: var(--color-indigo);
}

.btn-icon--danger:hover {
  border-color: var(--color-clay);
  color: var(--color-clay);
}
</style>
