import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { LayoutDashboard, Map, CloudSun, Bell, Leaf, Droplets, Thermometer, Wind, Activity, RefreshCw } from "lucide-react";
import { api } from "./lib/api";
import type { Analysis, Parcel } from "./lib/types";
import "./styles.css";

const fallbackParcel: Parcel = { id: "DEMO", name: "Parcela piloto", latitude: -8.8383, longitude: 13.2344, area_hectares: 5, crop: "maize" };

function App(){
  const [parcels,setParcels]=useState<Parcel[]>([]);
  const [selected,setSelected]=useState<Parcel|null>(null);
  const [analysis,setAnalysis]=useState<Analysis|null>(null);
  const [loading,setLoading]=useState(true);
  const [error,setError]=useState("");

  const load=async()=>{
    setLoading(true); setError("");
    try{
      let ps=await api.listParcels();
      if(!ps.length){ const p=await api.createParcel({name:fallbackParcel.name,latitude:fallbackParcel.latitude,longitude:fallbackParcel.longitude,area_hectares:fallbackParcel.area_hectares,crop:fallbackParcel.crop}); ps=[p]; }
      setParcels(ps); setSelected(ps[0]); setAnalysis(await api.analysis(ps[0].id));
    }catch(e){setError(e instanceof Error?e.message:"Unable to reach the API");}
    finally{setLoading(false);}
  };
  useEffect(()=>{load()},[]);

  const select=async(p:Parcel)=>{
    setSelected(p); setLoading(true); setError("");
    try{setAnalysis(await api.analysis(p.id));}catch(e){setError(e instanceof Error?e.message:"Analysis unavailable");}
    finally{setLoading(false);}
  };
  const suitability=analysis?.suitability ?? [];
  const risks=analysis?.risks ?? [];
  const totalArea=useMemo(()=>parcels.reduce((s,p)=>s+p.area_hectares,0),[parcels]);

  return <div className="app">
    <aside><div className="brand"><div className="mark"><Leaf size={19}/></div><div><b>AGROCULT</b><span>AI / AGRICULTURAL INTELLIGENCE</span></div></div>
      <nav>{[[LayoutDashboard,"Overview"],[Map,"Parcels"],[CloudSun,"Climate"],[Activity,"AI Analysis"],[Bell,"Alerts"]].map(([I,t],i)=><div className={i===0?"nav active":"nav"} key={String(t)}><I size={18}/>{String(t)}</div>)}</nav>
      <div className="sidebar-foot">ANGOLA CULTIVA<br/><small>Decision support platform</small></div>
    </aside>
    <main>
      <header><div><div className="eyebrow">AGRICULTURAL INTELLIGENCE / LIVE MVP</div><h1>Decision intelligence for better agriculture.</h1><p>Real weather data, transparent rules and parcel-level agricultural signals.</p></div><button className="profile" onClick={load} title="Refresh"><RefreshCw size={15}/></button></header>
      {error&&<div className="error">API connection issue: {error}. Start the backend and refresh.</div>}
      <section className="stats">{[[String(parcels.length),"Parcels monitored"],[totalArea.toFixed(1)+" ha","Area registered"],[String(parcels.length),"Pilot records"],[String(risks.length).padStart(2,"0"),"Active climate signals"]].map(x=><div className="stat" key={x[1]}><strong>{x[0]}</strong><span>{x[1]}</span></div>)}</section>
      <section className="grid">
        <div className="card map-card"><div className="card-head"><div><b>AGRICULTURAL MAP</b><span>Registered parcel coordinates</span></div><span className="live-badge">LIVE DATA</span></div><div className="map"><div className="map-grid"/>{parcels.map((p,i)=><button key={p.id} className={"pin p"+(i%3+1)} onClick={()=>select(p)}>{p.id}</button>)}<div className="map-label">Pilot coordinates · Angola</div></div></div>
        <div className="card"><div className="card-head"><div><b>CLIMATE STATUS</b><span>{selected?.id ?? "—"} · Open-Meteo forecast</span></div><span className="live-badge">OPEN DATA</span></div><div className="weather"><div><Thermometer/><strong>—</strong><span>Temperature</span></div><div><Droplets/><strong>—</strong><span>Precipitation</span></div><div><Wind/><strong>—</strong><span>Wind</span></div></div><div className="risk"><div><i/>{loading?"Loading analysis…":risks[0]?.message??"No active rule-based climate risk detected"}</div><span>Forecast</span></div></div>
      </section>
      <section className="grid bottom">
        <div className="card"><div className="card-head"><div><b>AI CROP SUITABILITY</b><span>{selected?.id ?? "—"} · Transparent rule-based MVP</span></div><span className="live-badge">CALCULATED</span></div><div className="crop-list">{suitability.map(c=><div className="crop" key={c.crop}><div><b>{c.crop}</b><span>{c.class_name}</span></div><strong>{c.score}<small>/100</small></strong><div className="bar"><i style={{width:c.score+"%"}}/></div></div>)}{!suitability.length&&!loading&&<div className="empty">No suitability result available.</div>}</div></div>
        <div className="card alert-card"><div className="card-head"><div><b>RECENT ALERTS</b><span>Generated from current forecast rules</span></div></div>{risks.length?risks.map((r,i)=><div className="alert" key={i}><div className="alert-dot"/><div><b>{r.type}</b><span>{r.message}</span></div><time>Live</time></div>):<div className="empty">No active climate signals for this parcel.</div>}</div>
      </section>
      <footer>AgroCult AI · MVP 0.3 · Open-data decision support, not autonomous agronomic advice.</footer>
    </main>
  </div>
}
createRoot(document.getElementById("root")!).render(<App/>);
