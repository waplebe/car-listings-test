import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface Car {
  id: number;
  make: string;
  model: string;
  year: number;
  price: number;
  color?: string | null;
  url: string;
}

export async function login(username: string, password: string): Promise<string> {
  const form = new URLSearchParams();
  form.append("username", username);
  form.append("password", password);
  form.append("grant_type", "");
  const res = await api.post("/api/login", form, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return res.data.access_token as string;
}

export async function fetchCars(): Promise<Car[]> {
  const res = await api.get("/api/cars");
  return res.data as Car[];
}

