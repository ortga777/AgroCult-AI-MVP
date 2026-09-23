import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { LayoutDashboard, Map, CloudSun, Bell, Leaf, Droplets, Thermometer, Wind, Activity, RefreshCw } from "lucide-react";
import { MapContainer, Marker, Popup, TileLayer, useMap } from "react-leaflet";
import L from "leaflet";
import { api } from "./lib/api";
import type { Analysis, Parcel, PlantingWindow, WeatherPoint } from "./lib/types";
import "leaflet/dist/leaflet.css";
import "./styles.css";

const fallbackParcel: Parcel = { id: "DEMO", name: "Parcela piloto", latitude: -8.8383, longitude: 13.2344, area_hectares: 5, crop: "maize" };

const parcelIcon = L.divIcon({
  className: "parcel-marker",
  html: '<span></span>',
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

function App(){
  const [parcels,setParcels]=useState<Parcel[]>([]);
  const [selected,setSelected]=useState<Parcel|null>(null);
  const [analysis,setAnalysis]=useState<Analysis|null>(null);
  const [weather,setWeather]=useState<WeatherPoint[]>([]);
  const [planting,setPlanting]=useState<PlantingWindow[]>([]);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");

  const loadParcelData=async(p:Parcel)=>{
    const [a,w,pw]=await Promise.all([
      api.analysis(p.id),
      api.weather(p.id),
      api.plantingWindow(p.id,p.crop ?? undefined),
    ]);
    setAnalysis(a); setWeather(w.points); setPlanting(pw);
  };

  const load=async()=>{
    setLoading(true); setError("");
    try{
      let ps=await api.listParcels();
      if(!ps.length){
        const p=await api.createParcel({
          name:fallbackParcel.name,
          latitude:fallbackParcel.latitude,
          longitude:fallbackParcel.longitude,
          area_hectares:fallbackParcel.area_hectares,
          crop:fallbackParcel.crop
        });
        ps=[p];
      }
      setParcels(ps); setSelected(ps[0]);
      await loadParcelData(ps[0]);
    }catch(e){setError(e instanceof Error?e.message:"Unable to reach the API");}
    finally{setLoading(false);}
  };

  useEffect(()=>{load()},[]);

  const select=async(p:Parcel)=>{
    setSelected(p); setLoading(true); setError("");
    try{await loadParcelData(p);}
    catch(e){setError(e instanceof Error?e.message:"Analysis unavailable");}
    finally{setLoading(false);}
  };

  const suitability=analysis?.suitability ?? [];
  const risks=analysis?.risks ?? [];
  const totalArea=useMemo(()=>parcels.reduce((s,p)=>s+p.area_hectares,0),[parcels]);
  const latest=weather[0];
  const next24=weather.slice(0,24);
  const avgTemp=next24.length ? next24.reduce((s,p)=>s+(p.temperature_c??0),0)/next24.length : null;
  const rain24=next24.reduce((s,p)=>s+(p.precipitation_mm??0),0);
  const windMax=next24.reduce((m,p)=>Math.max(m,p.wind_kmh??0),0);

  return <div className="app">
    <aside><div className="brand"><div className="mark"><Leaf size={19}/></div><div><b>AGROCULT</b><span>AI / AGRICULTURAL INTELLIGENCE</span></div></div>
      <nav>{[[LayoutDashboard,"Overview"],[Map,"Parcels"],[CloudSun,"Climate"],[Activity,"AI Analysis"],[Bell,"Alerts"]].map(([I,t],i)=><div className={i===0?"nav active":"nav"} key={String(t)}><I size={18}/>{String(t)}</div>)}</nav>
      <div className="sidebar-foot">ANGOLA CULTIVA<br/><small>Decision support platform</small></div>
    </aside>
    <main>
      <header><div><div className="eyebrow">AGRICULTURAL INTELLIGENCE / LIVE MVP</div><h1>Decision intelligence for better agriculture.</h1><p>Real weather data, transparent rules and parcel-level agricultural signals.</p></div><button className="profile" onClick={load} title="Refresh"><RefreshCw size={15}/></button></header>
      {error&&<div className="error">API connection issue: {error}. Start the backend and refresh.</div>}
      <section className="stats">{[[String(parcels.length),"Parcels monitored"],[totalArea.toFixed(1)+" ha","Area registered"],[latest?new Date(latest.time).toLocaleDateString():"—","Latest weather point"],[String(risks.length).padStart(2,"0"),"Active climate signals"]].map(x=><div className="stat" key={x[1]}><strong>{x[0]}</strong><span>{x[1]}</span></div>)}</section>
      <section className="grid">
        <div className="card map-card"><div className="card-head"><div><b>AGRICULTURAL MAP</b><span>OpenStreetMap · registered parcel coordinates</span></div><span className="live-badge">LIVE DATA</span></div>
          <div className="map real-map">
            <MapContainer center={[-8.8383,13.2344]} zoom={6} scrollWheelZoom={true} className="leaflet-map">
              <TileLayer attribution='&copy; OpenStreetMap contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
              <MapViewport parcel={selected} />
              {parcels.map(p=><Marker key={p.id} position={[p.latitude,p.longitude]} icon={parcelIcon} eventHandlers={{click:()=>select(p)}}><Popup><strong>{p.name}</strong><br/>{p.id}<br/>{p.area_hectares} ha{p.crop ? <><br/>Crop: {p.crop}</> : null}</Popup></Marker>)}
            </MapContainer>
            <div className="map-label">Click a parcel to inspect climate and crop signals</div>
          </div>
        </div>
        <div className="card"><div className="card-head"><div><b>CLIMATE STATUS</b><span>{selected?.id ?? "—"} · Open-Meteo forecast</span></div><span className="live-badge">OPEN DATA</span></div><div className="weather"><div><Thermometer/><strong>{avgTemp===null?"—":avgTemp.toFixed(1)+"°"}</strong><span>Avg. next 24h</span></div><div><Droplets/><strong>{weather.length?rain24.toFixed(1)+" mm":"—"}</strong><span>Rain next 24h</span></div><div><Wind/><strong>{weather.length?windMax.toFixed(0)+" km/h":"—"}</strong><span>Max wind 24h</span></div></div><div className="risk"><div><i/>{loading?"Loading analysis…":risks[0]?.message??"No active rule-based climate risk detected"}</div><span>Forecast</span></div></div>
      </section>
      <section className="grid bottom">
        <div className="card"><div className="card-head"><div><b>AI CROP SUITABILITY</b><span>{selected?.id ?? "—"} · Transparent rule-based MVP</span></div><span className="live-badge">CALCULATED</span></div><div className="crop-list">{suitability.map(c=><div className="crop" key={c.crop}><div><b>{c.crop}</b><span>{c.class_name}</span></div><strong>{c.score}<small>/100</small></strong><div className="bar"><i style={{width:c.score+"%"}}/></div></div>)}{!suitability.length&&!loading&&<div className="empty">No suitability result available.</div>}</div></div>
        <div className="card alert-card"><div className="card-head"><div><b>PLANTING WINDOW</b><span>Historical climate rule · {selected?.crop ?? "all crops"}</span></div><span className="live-badge">HISTORICAL</span></div>{planting.map(p=><div className="alert" key={p.crop}><div className="alert-dot"/><div><b>{p.crop}</b><span>{p.window_start&&p.window_end ? p.window_start+" → "+p.window_end : "No indicative window found"}</span></div><time>{p.score}/100</time></div>)}{!planting.length&&!loading&&<div className="empty">No planting-window result available.</div>}</div>
      </section>
      <footer>AgroCult AI · MVP 0.5 · Open-data decision support, not autonomous agronomic advice.</footer>
    </main>
  </div>
}
createRoot(document.getElementById("root")!).render(<App/>);
