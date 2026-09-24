export type Parcel = {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  area_hectares: number;
  crop?: string | null;
  soil_type?: string | null;
  water_source?: string | null;
  producer_id?: string | null;
};

export type ProductionCycle = {
  id: string;
  parcel_id: string;
  producer_id?: string | null;
  crop: string;
  campaign?: string | null;
  planting_date?: string | null;
  expected_harvest_date?: string | null;
  area_cultivated_hectares: number;
  expected_quantity_kg?: number | null;
  actual_quantity_kg?: number | null;
  losses_kg?: number | null;
  status: string;
  notes?: string | null;
  productivity_kg_per_hectare?: number | null;
  loss_rate_percent?: number | null;
  created_at: string;
  updated_at: string;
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

export type Alert = {
  id: string;
  parcel_id: string;
  alert_type: string;
  level: string;
  title: string;
  message: string;
  source: string;
  evidence: Record<string, unknown>;
  status: "read" | "unread";
  created_at: string;
  valid_until?: string | null;
};


export type ImpactSummary = {
  period: string;
  hectares_activated: number;
  producers: number;
  youth_producers: number;
  women_producers: number;
  production_kg: number;
  commercialized_kg: number;
  sales_value: number;
  logistics_loss_kg: number;
  buyers: number;
  completed_sales: number;
  calculated_at: string;
};


export type Buyer = { id:string; name:string; phone?:string|null; province?:string|null; municipality?:string|null; buyer_type:string; created_at:string };
export type MarketDemand = { id:string; buyer_id:string; crop:string; quantity_kg:number; target_price_per_kg?:number|null; delivery_location?:string|null; status:string; notes?:string|null; created_at:string };
export type MarketOffer = { id:string; demand_id:string; production_id:string; quantity_kg:number; price_per_kg?:number|null; status:string; note?:string|null; created_at:string; updated_at:string };
export type Sale = { id:string; offer_id:string; quantity_kg:number; price_per_kg:number; total_value:number; status:string; delivery_status:string; notes?:string|null; created_at:string; updated_at:string };
export type Logistics = { id:string; sale_id:string; pickup_location?:string|null; delivery_location?:string|null; distance_km?:number|null; transport_cost?:number|null; quantity_kg:number; delivered_quantity_kg?:number|null; loss_quantity_kg:number; loss_rate_percent:number; status:string; tracking_reference?:string|null; notes?:string|null; active:boolean; created_at:string; updated_at:string };
