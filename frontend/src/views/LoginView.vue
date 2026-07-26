<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";

const username = ref("");
const password = ref("");
const auth = useAuthStore();
const router = useRouter();

async function handleSubmit() {
  const success = await auth.login(username.value, password.value);
  if (success) router.push("/");
}
</script>

<template>
  <div class="login-screen">
    <div class="login-card">
      <div class="login-card__stamp">EP</div>
      <h1 class="login-card__title">École Privée</h1>
      <p class="login-card__subtitle">Registre administratif — connexion</p>

      <form @submit.prevent="handleSubmit">
        <div class="form-error" v-if="auth.error">{{ auth.error }}</div>

        <div class="field">
          <label for="username">Nom d'utilisateur</label>
          <input id="username" v-model="username" type="text" autocomplete="username" required />
        </div>
        <div class="field">
          <label for="password">Mot de passe</label>
          <input id="password" v-model="password" type="password" autocomplete="current-password" required />
        </div>

        <button class="btn btn-primary login-card__submit" type="submit" :disabled="auth.loading">
          {{ auth.loading ? "Connexion…" : "Se connecter" }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-screen {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-indigo);
  background-image: radial-gradient(circle at 20% 20%, rgba(227, 160, 8, 0.12), transparent 45%);
  padding: 20px;
}

.login-card {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: 36px 34px 30px;
  width: 100%;
  max-width: 380px;
  box-shadow: var(--shadow-modal);
}

.login-card__stamp {
  width: 44px;
  height: 44px;
  border: 2px solid var(--color-amber);
  outline: 1px solid var(--color-amber);
  outline-offset: 3px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 15px;
  color: var(--color-amber);
  transform: rotate(-2deg);
  margin-bottom: 18px;
}

.login-card__title {
  font-size: 22px;
  margin-bottom: 2px;
}

.login-card__subtitle {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-slate);
  margin: 0 0 26px;
  letter-spacing: 0.02em;
}

.login-card__submit {
  width: 100%;
  justify-content: center;
  padding: 11px;
  margin-top: 6px;
}
</style>
