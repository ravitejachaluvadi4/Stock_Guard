import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("stockguard_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("stockguard_token");
      localStorage.removeItem("stockguard_user");
      // Reload the app at its root so App initializes into the signed-out state.
      if (window.location.pathname !== "/") window.location.assign("/");
      else window.location.reload();
    }
    return Promise.reject(error);
  },
);

export default api;
