import axios from "axios";

export const BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8080";

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});


// ===============================
// AUTH API
// ===============================

export const authApi = {
  login: (username, password) =>
    api.post("/api/auth/login", {
      username,
      password,
    }),
};


// ===============================
// STOCK API
// ===============================

export const stockApi = {

  // GET /stocks/universe
  getStocks: () =>
    api.get("/stocks/universe"),

  // POST /stocks/{symbol}/train-models
  train: (symbol, threshold = 0.03, future_days = 5) =>
    api.post(
      `/stocks/${encodeURIComponent(symbol)}/train-models`,
      null,
      {
        params: {
          threshold,
          future_days,
        },
      }
    ),

  // GET /stocks/{symbol}/predict
  predict: (symbol, model_name = "XGBoost") =>
    api.get(
      `/stocks/${encodeURIComponent(symbol)}/predict`,
      {
        params: {
          model: model_name,
        },
      }
    ),

  // GET /stocks/{symbol}/predict-all
  predictAll: (symbol) =>
    api.get(
      `/stocks/${encodeURIComponent(symbol)}/predict-all`
    ),
};


// ===============================
// ADMIN API
// ===============================

export const adminApi = {

  // POST /stocks/run-pipeline
  runPipeline: (threshold = 0.03, future_days = 5) =>
    api.post(
      "/stocks/run-pipeline",
      null,
      {
        params: {
          threshold,
          future_days,
        },
      }
    ),

  // POST /stocks/train-all-models
  trainAllModels: (threshold = 0.03, future_days = 5) =>
    api.post(
      "/stocks/train-all-models",
      null,
      {
        params: {
          threshold,
          future_days,
        },
      }
    ),
};

export default api;