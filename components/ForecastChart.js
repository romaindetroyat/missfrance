"use client";
import { useEffect, useMemo, useState } from "react";
import { useApp } from "@/app/providers";
import { supabase } from "@/lib/supabase";

// Évolution des pronostics (admin) : chances selon l'IA et part des joueurs, jour par jour, pour quelques candidates.
// Deux graphiques côte à côte à la même échelle (jamais deux axes sur un même graphique).
// Couleurs : palette catégorielle validée (ordre fixe) ; une couleur reste attachée à sa candidate.
const PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"];
const MAX_SERIES = PALETTE.length;
const pct = (x) => (x == null ? "–" : `${Math.round(x * 100)} %`);
const dayLabel = (d) => new Date(d + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "short" });

export default function ForecastChart() {
  const app = useApp();
  const [rows, setRows] = useState(null);
  const [err, setErr] = useState(null);
  const [metric, setMetric] = useState("top5");
  const [colorOf, setColorOf] = useState(null); // candidate_id -> couleur
  const [hover, setHover] = useState(null); // index du jour survolé

  useEffect(() => {
    supabase.rpc("forecast_history").then(({ data, error }) => (error ? setErr(error.message) : setRows(data || [])));
  }, []);

  const days = useMemo(() => (rows ? [...new Set(rows.map((r) => r.day))] : []), [rows]);
  const by = useMemo(() => {
    const m = {};
    for (const r of rows || []) (m[r.candidate_id] ||= {})[r.day] = r;
    return m;
  }, [rows]);
  const last = days[days.length - 1];

  // Sélection par défaut : les 6 candidates les plus en vue (IA ou joueurs) au dernier jour
  useEffect(() => {
    if (!rows || colorOf) return;
    const score = (id) => Math.max(Number(by[id]?.[last]?.ia_top5 || 0), Number(by[id]?.[last]?.j_top5 || 0));
    const top = Object.keys(by).sort((a, b) => score(b) - score(a)).slice(0, 6);
    setColorOf(Object.fromEntries(top.map((id, i) => [id, PALETTE[i]])));
  }, [rows, by, last, colorOf]);

  if (err) return <p className="error">{err}</p>;
  if (!rows || !colorOf) return <p className="muted small">Chargement des courbes…</p>;
  if (!days.length) return <p className="muted small">Pas encore de données.</p>;

  const selected = Object.keys(colorOf);
  const key = metric === "top5" ? ["ia_top5", "j_top5"] : ["ia_win", "j_win"];
  const val = (id, d, k) => { const v = by[id]?.[d]?.[k]; return v == null ? null : Number(v); };
  const ymax = Math.max(0.1, ...selected.flatMap((id) => days.flatMap((d) => [val(id, d, key[0]) || 0, val(id, d, key[1]) || 0])));
  const yTop = Math.min(1, Math.ceil(ymax * 10) / 10);

  const toggle = (id) => {
    setColorOf((m) => {
      const next = { ...m };
      if (next[id]) { delete next[id]; return next; }
      if (Object.keys(next).length >= MAX_SERIES) return m;
      const used = new Set(Object.values(next));
      next[id] = PALETTE.find((c) => !used.has(c));
      return next;
    });
  };
  const nameOf = (id) => app.byId[id]?.nom || id;
  const regionOf = (id) => app.byId[id]?.region || id;
  const nPlayers = by[selected[0]]?.[last]?.n_joueurs ?? 0;

  return (
    <section className="block fc">
      <h2>Évolution des pronostics <span className="muted small">(visible par toi seul)</span></h2>
      <div className="fc-bar">
        <div className="seg" role="group" aria-label="Mesure">
          <button className={metric === "top5" ? "on" : ""} onClick={() => setMetric("top5")}>Dans le Top 5</button>
          <button className={metric === "win" ? "on" : ""} onClick={() => setMetric("win")}>Élue Miss France</button>
        </div>
        <span className="muted small">{nPlayers} Top 5 de joueurs au {dayLabel(last)}</span>
      </div>
      <div className="fc-legend" aria-label="Légende">
        {selected.map((id) => (
          <button key={id} type="button" className="fc-key" onClick={() => toggle(id)} title="Retirer de la courbe">
            <i style={{ background: colorOf[id] }} />{regionOf(id)} · {nameOf(id)} <span aria-hidden>×</span>
          </button>
        ))}
      </div>
      <div className="fc-grid">
        <Chart title={metric === "top5" ? "IA : chance d'être dans le Top 5" : "IA : chance d'être élue"} days={days} ids={selected} colorOf={colorOf}
          get={(id, d) => val(id, d, key[0])} yTop={yTop} hover={hover} setHover={setHover} nameOf={nameOf} />
        <Chart title={metric === "top5" ? "Joueurs : part qui la met dans son Top 5" : "Joueurs : part qui la voit Miss France"} days={days} ids={selected} colorOf={colorOf}
          get={(id, d) => val(id, d, key[1])} yTop={yTop} hover={hover} setHover={setHover} nameOf={nameOf} />
      </div>
      <details className="fc-more">
        <summary>Ajouter ou retirer des candidates ({selected.length}/{MAX_SERIES})</summary>
        <div className="fc-picks">
          {app.candidates.map((c) => (
            <button key={c.id} type="button" className={colorOf[c.id] ? "on" : ""} onClick={() => toggle(c.id)}
              disabled={!colorOf[c.id] && selected.length >= MAX_SERIES}>
              {colorOf[c.id] && <i style={{ background: colorOf[c.id] }} />}{c.region}
            </button>
          ))}
        </div>
      </details>
      <details className="fc-more">
        <summary>Tableau des valeurs au {dayLabel(last)}</summary>
        <table className="fc-table">
          <thead><tr><th>Candidate</th><th>IA</th><th>Joueurs</th></tr></thead>
          <tbody>
            {selected.map((id) => (
              <tr key={id}><td><i style={{ background: colorOf[id] }} />{nameOf(id)}</td><td>{pct(val(id, last, key[0]))}</td><td>{pct(val(id, last, key[1]))}</td></tr>
            ))}
          </tbody>
        </table>
      </details>
      <p className="muted small">
        IA : probabilités du modèle à chaque recalcul des cotes. Joueurs : part des Top 5 enregistrés ce jour-là
        (avant le 29 novembre, chaque joueur est compté avec son Top 5 tel qu'il était à sa dernière modification).
      </p>
    </section>
  );
}

// Un graphique en lignes (SVG), crosshair et infobulle au survol
export function Chart({ title, days, ids, colorOf, get, yTop, hover, setHover, nameOf }) {
  const W = 460, H = 240, L = 44, R = 14, T = 12, B = 28;
  const x = (i) => L + (days.length === 1 ? (W - L - R) / 2 : (i * (W - L - R)) / (days.length - 1));
  const y = (v) => T + (1 - v / yTop) * (H - T - B);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => f * yTop);
  const step = Math.max(1, Math.ceil(days.length / 6));
  const onMove = (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * W;
    const i = Math.round(((px - L) / (W - L - R)) * (days.length - 1));
    setHover(Math.max(0, Math.min(days.length - 1, i)));
  };
  const hv = hover != null && hover < days.length ? hover : null;
  const tip = hv != null
    ? ids.map((id) => ({ id, v: get(id, days[hv]) })).filter((t) => t.v != null).sort((a, b) => b.v - a.v)
    : [];
  return (
    <figure className="fc-chart">
      <figcaption>{title}</figcaption>
      <div className="fc-wrap">
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={title} onMouseMove={onMove} onMouseLeave={() => setHover(null)}
          onTouchStart={(e) => onMove(e.touches[0] && { clientX: e.touches[0].clientX, currentTarget: e.currentTarget })}>
          {ticks.map((t) => (
            <g key={t}>
              <line x1={L} x2={W - R} y1={y(t)} y2={y(t)} className="fc-gridline" />
              <text x={L - 6} y={y(t) + 4} className="fc-axis" textAnchor="end">{Math.round(t * 100)}%</text>
            </g>
          ))}
          {days.map((d, i) => (i % step === 0 || i === days.length - 1) && (
            <text key={d} x={x(i)} y={H - 6} className="fc-axis" textAnchor={i === 0 ? "start" : i === days.length - 1 ? "end" : "middle"}>{dayLabel(d)}</text>
          ))}
          {hv != null && <line x1={x(hv)} x2={x(hv)} y1={T} y2={H - B} className="fc-cross" />}
          {ids.map((id) => {
            const pts = days.map((d, i) => [i, get(id, d)]).filter(([, v]) => v != null);
            if (!pts.length) return null;
            const path = pts.map(([i, v], k) => `${k ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
            const [li, lv] = pts[pts.length - 1];
            return (
              <g key={id}>
                <path d={path} fill="none" stroke={colorOf[id]} strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" />
                <circle cx={x(li)} cy={y(lv)} r="4" fill={colorOf[id]} stroke="#fff" strokeWidth="2" />
                {hv != null && get(id, days[hv]) != null && (
                  <circle cx={x(hv)} cy={y(get(id, days[hv]))} r="4" fill={colorOf[id]} stroke="#fff" strokeWidth="2" />
                )}
              </g>
            );
          })}
        </svg>
        {hv != null && tip.length > 0 && (
          <div className={`fc-tip ${x(hv) > W / 2 ? "to-left" : "to-right"}`} style={{ left: `${(x(hv) / W) * 100}%` }}>
            <strong>{dayLabel(days[hv])}</strong>
            {tip.map((t) => (
              <span key={t.id}><i style={{ background: colorOf[t.id] }} />{nameOf(t.id)} <b>{pct(t.v)}</b></span>
            ))}
          </div>
        )}
      </div>
    </figure>
  );
}
