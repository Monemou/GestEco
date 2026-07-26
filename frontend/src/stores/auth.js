import { defineStore } from "pinia";
import axios from "axios";
import client from "../api/client";
import { personnel as personnelApi } from "../api/resources";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    username: localStorage.getItem("ep_username") || null,
    isAuthenticated: !!localStorage.getItem("ep_access_token"),
    // Profil Personnel de l'utilisateur connecté (direction/enseignant/administratif), s'il existe.
    profilePersonnel: null,
    loading: false,
    error: null,
  }),

  getters: {
    posteType: (state) => state.profilePersonnel?.poste_type || null,
    posteIntitule: (state) => state.profilePersonnel?.poste_intitule || null,
    isDirection: (state) => state.profilePersonnel?.poste_type === "direction",
    isEnseignant: (state) => state.profilePersonnel?.poste_type === "enseignant",
    displayName: (state) =>
      state.profilePersonnel ? `${state.profilePersonnel.prenom} ${state.profilePersonnel.nom}` : state.username,
  },

  actions: {
    async login(username, password) {
      this.loading = true;
      this.error = null;
      try {
        const { data } = await axios.post(`${API_BASE_URL}/api/auth/login/`, { username, password });
        localStorage.setItem("ep_access_token", data.access);
        localStorage.setItem("ep_refresh_token", data.refresh);
        localStorage.setItem("ep_username", username);
        this.username = username;
        this.isAuthenticated = true;
        await this.loadProfile();
        return true;
      } catch (err) {
        this.error = "Identifiants incorrects. Vérifiez votre nom d'utilisateur et votre mot de passe.";
        return false;
      } finally {
        this.loading = false;
      }
    },

    async loadProfile() {
      try {
        const res = await personnelApi.list();
        // Le backend filtre déjà : un membre du personnel ne voit que sa propre fiche.
        this.profilePersonnel = res.results?.[0] || null;
      } catch {
        this.profilePersonnel = null;
      }
    },

    logout() {
      localStorage.removeItem("ep_access_token");
      localStorage.removeItem("ep_refresh_token");
      localStorage.removeItem("ep_username");
      this.username = null;
      this.isAuthenticated = false;
      this.profilePersonnel = null;
    },
  },
});
