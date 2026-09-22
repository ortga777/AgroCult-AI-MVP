export type Parcel = {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  area_hectares: number;
  crop?: string | null;
};

export type Risk = {
  type: string;
  level: string;
  title: string;
  message: string;
  evidence: Record<string, unknown>;
};

export type Suitability = {
  crop: string;
  score: number;
  class_name: string;
  factors: string[];
};

export type Analysis = {
  parcel_id: string;
  source: string;
  generated_at: string;
  risks: Risk[];
  suitability: Suitability[];
};

export type WeatherPoint = {
  time: string;
  temperature_c?: number | null;
  precipitation_mm?: number | null;
  wind_kmh?: number | null;
  humidity_pct?: number | null;
  et0_mm?: number | null;
};

export type ClimateDaily = {
  day: string;
  temperature_min_c?: number | null;
  temperature_mean_c?: number | null;
  temperature_max_c?: number | null;
  precipitation_mm?: number | null;
  et0_mm?: number | null;
};

export type PlantingWindow = {
  crop: string;
  score: number;
  window_start?: string | null;
  window_end?: string | null;
  method: string;
  note: string;
};
