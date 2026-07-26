import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
});

client.interceptors.request.use((config) => {
  const access = localStorage.getItem("ep_access_token");
  if (access) {
    config.headers.Authorization = `Bearer ${access}`;
  }
  return config;
});

let refreshPromise = null;

async function refreshAccessToken() {
  const refresh = localStorage.getItem("ep_refresh_token");
  if (!refresh) throw new Error("Aucun jeton de rafraîchissement disponible");

  const { data } = await axios.post(`${API_BASE_URL}/api/auth/refresh/`, { refresh });
  localStorage.setItem("ep_access_token", data.access);
  return data.access;
}

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    if (error.response?.status === 401 && !original._retry && localStorage.getItem("ep_refresh_token")) {
      original._retry = true;
      try {
        refreshPromise = refreshPromise || refreshAccessToken();
        const newAccess = await refreshPromise;
        refreshPromise = null;
        original.headers.Authorization = `Bearer ${newAccess}`;
        return client(original);
      } catch (refreshError) {
        refreshPromise = null;
        localStorage.removeItem("ep_access_token");
        localStorage.removeItem("ep_refresh_token");
        window.location.href = "/login";
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default client;
