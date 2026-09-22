export type Parcel = { id: string; name: string; latitude: number; longitude: number; area_hectares: number; crop?: string | null; };
export type Risk = { type: string; severity: string; message: string };
export type Suitability = { crop: string; score: number; class_name: string; reasons: string[] };
export type Analysis = { parcel_id: string; source: string; generated_at: string; risks: Risk[]; suitability: Suitability[] };
