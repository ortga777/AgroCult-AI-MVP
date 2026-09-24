import type { Analysis, ClimateDaily, Parcel, PlantingWindow, ProductionCycle, WeatherPoint, Alert, ImpactSummary } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(API_BASE + path, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!response.ok) throw new Error((await response.text()) || ("API error " + response.status));
  return response.json() as Promise<T>;
}

export const api = {
  listParcels: () => request<Parcel[]>("/parcels"),
  createParcel: (payload: Omit<Parcel, "id">) =>
    request<Parcel>("/parcels", { method: "POST", body: JSON.stringify(payload) }),
  analysis: (id: string) => request<Analysis>("/parcels/" + id + "/analysis"),
  weather: (id: string) => request<{ source: string; timezone: string; points: WeatherPoint[] }>("/parcels/" + id + "/weather"),
  climateHistory: (id: string, days = 365) =>
    request<ClimateDaily[]>("/parcels/" + id + "/climate/history?days=" + days),
  plantingWindow: (id: string, crop?: string, days = 365) =>
    request<PlantingWindow[]>("/parcels/" + id + "/planting-window?days=" + days + (crop ? "&crop=" + encodeURIComponent(crop) : "")),
  listProduction: (parcelId?: string) =>
    request<ProductionCycle[]>("/production" + (parcelId ? "?parcel_id=" + encodeURIComponent(parcelId) : "")),
  listAlerts: (parcelId?: string, unreadOnly = false) =>
    request<Alert[]>("/alerts?" + new URLSearchParams({
      ...(parcelId ? { parcel_id: parcelId } : {}),
      ...(unreadOnly ? { unread_only: "true" } : {}),
    }).toString()),
  refreshAlerts: (parcelId: string) =>
    request<Alert[]>("/alerts/" + encodeURIComponent(parcelId) + "/refresh", { method: "POST" }),
  impactSummary: () => request<ImpactSummary>("/impact/summary"),
  markAlertRead: (id: string) =>
    request<Alert>("/alerts/" + encodeURIComponent(id) + "/read", {
      method: "PATCH",
      body: JSON.stringify({ status: "read" }),
    }),
};
