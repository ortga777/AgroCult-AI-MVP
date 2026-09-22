import type { Analysis, Parcel } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(API_BASE + path, { headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) }, ...init });
  if (!response.ok) throw new Error((await response.text()) || ("API error " + response.status));
  return response.json() as Promise<T>;
}
export const api = { listParcels: () => request<Parcel[]>("/parcels"), createParcel: (payload: Omit<Parcel, "id">) => request<Parcel>("/parcels", { method: "POST", body: JSON.stringify(payload) }), analysis: (id: string) => request<Analysis>("/parcels/" + id + "/analysis") };
