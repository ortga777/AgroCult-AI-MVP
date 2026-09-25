import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { LayoutDashboard, Map, CloudSun, Bell, Leaf, Droplets, Thermometer, Wind, Activity, RefreshCw, Wheat } from "lucide-react";
import { MapContainer, Marker, Popup, TileLayer, useMap } from "react-leaflet";
import L from "leaflet";
import { api } from "./lib/api";
import type { Analysis, Parcel, PlantingWindow, ProductionCycle, WeatherPoint, Alert, ImpactSummary } from "./lib/types";
import "leaflet/dist/leaflet.css";
import "./styles.css";

const fallbackParcel: Parcel = { id: "DEMO", name: "Parcela piloto", latitude: -8.8383, longitude: 13.2344, area_hectares: 5, crop: "maize" };

const parcelIcon = L.divIcon({
  className: "parcel-marker",
  html: "<span></span>",
  iconSize: [18, 18],
  iconAnchor: [9, 9],
});

function MapViewport({ parcel }: { parcel: Parcel | null }) {
  const map = useMap();
  useEffect(() => {
    if (parcel) map.flyTo([parcel.latitude, parcel.longitude], Math.max(map.getZoom(), 12), { duration: 0.7 });
  }, [parcel, map]);
  return null;
}

function App() {
  const [parcels, setParcels] = useState<Parcel[]>([]);
  const [selected, setSelected] = useState<Parcel | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [weather, setWeather] = useState<WeatherPoint[]>([]);
  const [planting, setPlanting] = useState<PlantingWindow[]>([]);
  const [production, setProduction] = useState<ProductionCycle[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [impact, setImpact] = useState<ImpactSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [alertActionError, setAlertActionError] = useState("");

  const loadParcelData = async (p: Parcel) => {
    const [a, w, pw, prod] = await Promise.all([
      api.analysis(p.id),
      api.weather(p.id),
      api.plantingWindow(p.id, p.crop ?? undefined),
      api.listProduction(p.id),
    ]);
    setAnalysis(a);
    setWeather(w.points);
    setPlanting(pw);
    setProduction(prod);
    setAlerts(await api.listAlerts(p.id));
    setImpact(await api.impactSummary());
  };

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      let ps = await api.listParcels();
      if (!ps.length) {
        const p = await api.createParcel({
          name: fallbackParcel.name,
          latitude: fallbackParcel.latitude,
          longitude: fallbackParcel.longitude,
          area_hectares: fallbackParcel.area_hectares,
          crop: fallbackParcel.crop,
        });
        ps = [p];
      }
      setParcels(ps);
      setSelected(ps[0]);
      await loadParcelData(ps[0]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to reach the API");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const select = async (p: Parcel) => {
    setSelected(p);
    setLoading(true);
    setError("");
    setAlertActionError("");
    try { await loadParcelData(p); }
    catch (e) { setError(e instanceof Error ? e.message : "Analysis unavailable"); }
    finally { setLoading(false); }
  };

  const markAlertRead = async (alertId: string) => {
    if (!selected) return;
    setAlertActionError("");
    try {
      await api.markAlertRead(alertId);
      setAlerts(await api.listAlerts(selected.id));
    } catch (e) {
      setAlertActionError(e instanceof Error ? e.message : "Unable to update alert status");
    }
  };

  const suitability = analysis?.suitability ?? [];
  const risks = analysis?.risks ?? [];
  const totalArea = useMemo(() => parcels.reduce((s, p) => s + p.area_hectares, 0), [parcels]);
  const totalCultivated = useMemo(() => production.reduce((s, p) => s + p.area_cultivated_hectares, 0), [production]);
  const next24 = weather.slice(0, 24);
  const avgTemp = next24.length ? next24.reduce((s, p) => s + (p.temperature_c ?? 0), 0) / next24.length : null;
  const rain24 = next24.reduce((s, p) => s + (p.precipitation_mm ?? 0), 0);
  const windMax = next24.reduce((m, p) => Math.max(m, p.wind_kmh ?? 0), 0);
  const activeProduction = production.find(p => p.status !== "closed") ?? production[0];
  const unreadAlerts = alerts.filter(a => a.status === "unread");

  useEffect(() => {
    if (!selected) return;
    const refreshAlerts = async () => {
      try {
        await api.refreshAlerts(selected.id);
        setAlerts(await api.listAlerts(selected.id));
      } catch {
        // Keep the current notification state if the background refresh fails.
      }
    };
    const timer = window.setInterval(refreshAlerts, 60000);
    return () => window.clearInterval(timer);
  }, [selected]);

  const alertCountByLevel = (level: string) => alerts.filter(a => a.level === level && a.status === "unread").length;

  return <div className="app">
    <aside>
      <div className="brand"><div className="mark"><Leaf size={19}/></div><div><b>AGROCULT</b><span>AI / AGRICULTURAL INTELLIGENCE</span></div></div>
      <nav>{[[LayoutDashboard, "Overview"], [Map, "Parcels"], [Wheat, "Production"], [CloudSun, "Climate"], [Activity, "AI Analysis"], [Bell, "Alerts"]].map(([I, t], i) => <div
          className={i === 0 ? "nav active" : "nav"}
          key={String(t)}
          onClick={() => t === "Alerts" && document.getElementById("notification-center")?.scrollIntoView({ behavior: "smooth", block: "start" })}
          role={t === "Alerts" ? "button" : undefined}
          tabIndex={t === "Alerts" ? 0 : undefined}
          onKeyDown={e => { if (t === "Alerts" && (e.key === "Enter" || e.key === " ")) document.getElementById("notification-center")?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
        ><I size={18}/>{String(t)}{t === "Alerts" && unreadAlerts.length > 0 ? <span className="nav-count">{unreadAlerts.length}</span> : null}</div>)}</nav>
      <div className="sidebar-foot">ANGOLA CULTIVA<br/><small>Decision support platform</small></div>
    </aside>

    <main>
      <header>
        <div><div className="eyebrow">AGRICULTURAL INTELLIGENCE / LIVE MVP</div><h1>Decision intelligence for better agriculture.</h1><p>Real weather data, production tracking and transparent agricultural signals.</p></div>
        <button className="profile" onClick={load} title="Refresh"><RefreshCw size={15}/></button>
      </header>

      {error && <div className="error">API connection issue: {error}. Start the backend and refresh.</div>}

      <section className="stats">
        {[
          [String(parcels.length), "Parcels monitored"],
          [totalArea.toFixed(1) + " ha", "Area registered"],
          [totalCultivated.toFixed(1) + " ha", "Area in production"],
          [String(unreadAlerts.length).padStart(2, "0"), "Unread alerts"],
        ].map(x => <div className="stat" key={x[1]}><strong>{x[0]}</strong><span>{x[1]}</span></div>)}
      </section>

      <section className="grid">
        <div className="card map-card">
          <div className="card-head"><div><b>AGRICULTURAL MAP</b><span>OpenStreetMap · registered parcel coordinates</span></div><span className="live-badge">LIVE DATA</span></div>
          <div className="map real-map">
            <MapContainer center={[-8.8383, 13.2344]} zoom={6} scrollWheelZoom={true} className="leaflet-map">
              <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              <MapViewport parcel={selected} />
              {parcels.map(p => <Marker key={p.id} position={[p.latitude, p.longitude]} icon={parcelIcon} eventHandlers={{ click: () => select(p) }}>
                <Popup><strong>{p.name}</strong><br/>{p.id}<br/>{p.area_hectares} ha{p.crop ? <><br/>Crop: {p.crop}</> : null}</Popup>
              </Marker>)}
            </MapContainer>
            <div className="map-label">Click a parcel to inspect climate and crop signals</div>
          </div>
        </div>

        <div className="card">
          <div className="card-head"><div><b>CLIMATE STATUS</b><span>{selected?.id ?? "—"} · Open-Meteo forecast</span></div><span className="live-badge">OPEN DATA</span></div>
          <div className="weather">
            <div><Thermometer/><strong>{avgTemp === null ? "—" : avgTemp.toFixed(1) + "°"}</strong><span>Avg. next 24h</span></div>
            <div><Droplets/><strong>{weather.length ? rain24.toFixed(1) + " mm" : "—"}</strong><span>Rain next 24h</span></div>
            <div><Wind/><strong>{weather.length ? windMax.toFixed(0) + " km/h" : "—"}</strong><span>Max wind 24h</span></div>
          </div>
          <div className="risk"><div><i/>{loading ? "Loading analysis…" : risks[0]?.message ?? "No active rule-based climate risk detected"}</div><span>Forecast</span></div>
        </div>
      </section>

      <section className="grid bottom">
        <div className="card">
          <div className="card-head"><div><b>PRODUCTION CYCLE</b><span>{selected?.id ?? "—"} · field production records</span></div><span className="live-badge">TRACKED</span></div>
          {activeProduction ? <div className="crop-list">
            <div className="crop"><div><b>{activeProduction.crop}</b><span>{activeProduction.status} · {activeProduction.campaign ?? "current campaign"}</span></div><strong>{activeProduction.area_cultivated_hectares}<small> ha</small></strong><div className="bar"><i style={{width: Math.min(100, (activeProduction.actual_quantity_kg ?? 0) / Math.max(activeProduction.expected_quantity_kg ?? 1, 1) * 100) + "%"}}/></div></div>
            <div className="alert"><div className="alert-dot"/><div><b>Expected</b><span>{activeProduction.expected_quantity_kg == null ? "Not recorded" : activeProduction.expected_quantity_kg.toLocaleString() + " kg"}</span></div><time>{activeProduction.productivity_kg_per_hectare == null ? "—" : activeProduction.productivity_kg_per_hectare.toLocaleString() + " kg/ha"}</time></div>
            <div className="alert"><div className="alert-dot"/><div><b>Harvested</b><span>{activeProduction.actual_quantity_kg == null ? "Not recorded" : activeProduction.actual_quantity_kg.toLocaleString() + " kg"}</span></div><time>{activeProduction.loss_rate_percent == null ? "—" : activeProduction.loss_rate_percent + "% loss"}</time></div>
          </div> : <div className="empty"><Wheat size={18}/>No production cycle registered for this parcel yet.</div>}
        </div>

        <div className="card">
          <div className="card-head"><div><b>AI CROP SUITABILITY</b><span>{selected?.id ?? "—"} · Transparent rule-based MVP</span></div><span className="live-badge">CALCULATED</span></div>
          <div className="crop-list">{suitability.map(c => <div className="crop" key={c.crop}><div><b>{c.crop}</b><span>{c.class_name}</span></div><strong>{c.score}<small>/100</small></strong><div className="bar"><i style={{width: c.score + "%"}}/></div></div>)}{!suitability.length && !loading && <div className="empty">No suitability result available.</div>}</div>
        </div>
      </section>

      <section className="grid bottom">
        <div className="card">
          <div className="card-head"><div><b>PLANTING WINDOW</b><span>Historical climate rule · {selected?.crop ?? "all crops"}</span></div><span className="live-badge">HISTORICAL</span></div>
          {planting.map(p => <div className="alert" key={p.crop}><div className="alert-dot"/><div><b>{p.crop}</b><span>{p.window_start && p.window_end ? p.window_start + " → " + p.window_end : "No indicative window found"}</span></div><time>{p.score}/100</time></div>)}{!planting.length && !loading && <div className="empty">No planting-window result available.</div>}
        </div>
        <div id="notification-center" className="card alert-card">
          <div className="card-head"><div><b>NOTIFICATION CENTER</b><span>{selected?.id ?? "—"} · persistent climate alerts</span></div><span className="live-badge">{unreadAlerts.length} UNREAD</span></div>
          <div className="alert-summary"><span>High <b>{alertCountByLevel("high")}</b></span><span>Moderate <b>{alertCountByLevel("moderate")}</b></span><span>Low <b>{alertCountByLevel("low")}</b></span></div>
          {alertActionError && <div className="error">Alert update issue: {alertActionError}</div>}
          {alerts.slice(0, 5).map(a => <div className={"alert notification " + a.level} key={a.id}>
            <div className="alert-dot"/>
            <div><b>{a.title}</b><span>{a.message}</span><small>{new Date(a.created_at).toLocaleString()}</small></div>
            {a.status === "unread" ? <button className="read-btn" onClick={() => markAlertRead(a.id)}>Mark read</button> : <time>read</time>}
          </div>)}{!alerts.length && !loading && <div className="empty"><Bell size={18}/>No persistent alerts for this parcel.</div>}
        </div>
      </section>


      <section className="card impact-card">
        <div className="card-head"><div><b>IMPACT DASHBOARD</b><span>Operational indicators calculated from Angola Cultiva data</span></div><span className="live-badge">MEASURABLE</span></div>
        <div className="impact-grid">
          <div><Leaf/><strong>{impact ? impact.hectares_activated.toFixed(1) + " ha" : "—"}</strong><span>Hectares activated</span></div>
          <div><Wheat/><strong>{impact ? impact.production_kg.toLocaleString() + " kg" : "—"}</strong><span>Production recorded</span></div>
          <div><Activity/><strong>{impact ? impact.commercialized_kg.toLocaleString() + " kg" : "—"}</strong><span>Commercialized</span></div>
          <div><strong>{impact ? impact.sales_value.toLocaleString() : "—"}</strong><span>Sales value</span></div>
          <div><strong>{impact ? impact.producers : "—"}</strong><span>Producers</span></div>
          <div><strong>{impact ? impact.buyers : "—"}</strong><span>Buyers</span></div>
          <div><strong>{impact ? impact.completed_sales : "—"}</strong><span>Completed sales</span></div>
          <div><strong>{impact ? impact.logistics_loss_kg.toLocaleString() + " kg" : "—"}</strong><span>Logistics losses</span></div>
        </div>
      </section>

      <footer>AgroCult AI · MVP 0.9 · Open-data decision support, not autonomous agronomic advice.</footer>
    </main>
  </div>;
}

createRoot(document.getElementById("root")!).render(<App/>);
