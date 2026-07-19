import axios from "axios";

const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(
  /\/$/,
  ""
);

const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 120_000,
});

export function getErrorMessage(error) {
  if (!error) return "Неизвестная ошибка";

  if (error.response?.data) {
    const data = error.response.data;
    if (typeof data === "string" && data.trim()) return data;
    if (typeof data.detail === "string") return data.detail;
    if (data.detail != null) return JSON.stringify(data.detail);
    if (typeof data.message === "string") return data.message;
    if (data.error != null) return String(data.error);
  }

  if (error.code === "ECONNABORTED") {
    return "Превышено время ожидания. Анализ сайта занимает дольше обычного.";
  }

  if (error.message === "Network Error") {
    return "Нет связи с backend. Проверьте VITE_API_URL и что API запущен.";
  }

  return error.message || "Неизвестная ошибка запроса";
}

/** Вызов UX-агента: POST /review { url } → { pros, cons, recommendations } */
export async function reviewUrl(url) {
  const { data } = await api.post("/review", { url });
  return data;
}

export { API_URL };
export default api;
