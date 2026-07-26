<script setup>
defineProps({
  title: { type: String, required: true },
});
defineEmits(["close"]);
</script>

<template>
  <Teleport to="body">
    <div class="modal-overlay" @click.self="$emit('close')">
      <div class="modal-panel" role="dialog" aria-modal="true">
        <header class="modal-panel__header">
          <h2>{{ title }}</h2>
          <button class="modal-panel__close" @click="$emit('close')" aria-label="Fermer">✕</button>
        </header>
        <div class="modal-panel__body">
          <slot />
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(20, 33, 61, 0.45);
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 5vh 16px;
  z-index: 100;
  overflow-y: auto;
}

.modal-panel {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  width: 100%;
  max-width: 560px;
  box-shadow: var(--shadow-modal);
  border: 1px solid var(--color-border);
}

.modal-panel__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 22px;
  border-bottom: 1px solid var(--color-border);
}

.modal-panel__header h2 {
  font-size: 18px;
}

.modal-panel__close {
  border: none;
  background: none;
  font-size: 15px;
  cursor: pointer;
  color: var(--color-slate);
  width: 28px;
  height: 28px;
  border-radius: var(--radius-sm);
}

.modal-panel__close:hover {
  background: var(--color-paper);
  color: var(--color-ink);
}

.modal-panel__body {
  padding: 20px 22px 24px;
}
</style>
