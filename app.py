import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.config import (
    CITY_NAME,
    HISTORICAL_DATA_PATH,
    METRICS_PATH,
    PREDICTIONS_PATH,
)

st.set_page_config(
    page_title=f"{CITY_NAME} Weather",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Remove all Streamlit chrome so the custom scene is full-bleed
st.markdown(
    """
<style>
#MainMenu, footer, header, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
.stApp { background: #050b16; }
.block-container { padding: 0 !important; max-width: 100% !important; }
iframe { border: 0 !important; display: block; width: 100%; }
[data-testid="stVerticalBlock"] { gap: 0 !important; }
</style>
""",
    unsafe_allow_html=True,
)

if not PREDICTIONS_PATH.exists() or not HISTORICAL_DATA_PATH.exists():
    st.warning("Run `python -m src.fetch_data` and `python -m src.predict` first.")
    st.stop()


def recs(df: pd.DataFrame) -> list:
    return json.loads(df.to_json(orient="records", date_format="iso"))


hist_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
preds_df = pd.read_csv(PREDICTIONS_PATH, parse_dates=["run_date", "target_date"])

latest_run = preds_df["run_date"].max()
latest_preds = preds_df[preds_df["run_date"] == latest_run].sort_values("target_date")

recent_hist = hist_df.tail(30)

climate_df = hist_df.copy()
climate_df["month_num"] = climate_df["date"].dt.month
climate_df["month_name"] = climate_df["date"].dt.strftime("%b")
monthly = (
    climate_df.groupby(["month_num", "month_name"], as_index=False)
    .agg(
        avg_max=("temperature_2m_max", "mean"),
        avg_min=("temperature_2m_min", "mean"),
        avg_rain=("precipitation_sum", "mean"),
    )
    .sort_values("month_num")
)
monthly["rain_month"] = monthly["avg_rain"] * 30

metrics = None
if METRICS_PATH.exists():
    mdf = pd.read_csv(METRICS_PATH)
    if not mdf.empty:
        metrics = {
            "mae_max": float(mdf["abs_err_max"].mean()),
            "mae_min": float(mdf["abs_err_min"].mean()),
            "rows": recs(mdf.tail(30)[["target_date", "temperature_2m_max", "pred_temp_max"]]),
        }

payload = {
    "city": CITY_NAME,
    "run": latest_run.strftime("%d %b %Y"),
    "run_iso": latest_run.strftime("%Y-%m-%d"),
    "forecast": recs(latest_preds[["target_date", "pred_temp_max", "pred_temp_min", "pred_rain"]]),
    "hist": recs(
        recent_hist[
            [
                "date",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "wind_speed_10m_max",
                "shortwave_radiation_sum",
            ]
        ]
    ),
    "monthly": recs(monthly[["month_name", "avg_max", "avg_min", "rain_month"]]),
    "metrics": metrics,
}

HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700;800&display=swap');

:root {
  --a: #38bdf8; --b: #fb923c;
  --bg1: #06122a; --bg2: #0e3a63;
  --glow: rgba(56, 189, 248, .35);
}
* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
html, body { margin: 0; }
body {
  background: radial-gradient(1100px 650px at 85% -10%, var(--bg2), transparent 62%), var(--bg1);
  color: #eaf2ff;
  font-family: 'Sora', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  overflow-x: hidden;
  position: relative;
}
button { font-family: inherit; color: inherit; }

/* Ambient background */
.aurora i {
  position: absolute; border-radius: 50%; filter: blur(90px); opacity: .42;
  animation: drift 20s ease-in-out infinite alternate; pointer-events: none;
}
.aurora i:nth-child(1) { width: 420px; height: 420px; top: 40px; left: -120px; background: var(--a); }
.aurora i:nth-child(2) { width: 380px; height: 380px; top: 360px; right: -120px; background: var(--b); animation-delay: -7s; opacity: .26; }
.aurora i:nth-child(3) { width: 340px; height: 340px; top: 980px; left: 20%; background: var(--a); animation-delay: -12s; opacity: .22; }
@keyframes drift { from { transform: translate(0, 0) scale(1); } to { transform: translate(60px, 40px) scale(1.18); } }

#fx {
  position: absolute; top: 0; left: 0; width: 100%; height: 1000px; pointer-events: none; z-index: 0;
  -webkit-mask-image: linear-gradient(#000 60%, transparent);
  mask-image: linear-gradient(#000 60%, transparent);
}
.wrap { position: relative; z-index: 1; max-width: 1180px; margin: 0 auto; padding: 22px 18px 56px; }

/* Glass */
.glass {
  background: linear-gradient(145deg, rgba(255,255,255,.09), rgba(255,255,255,.03));
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 26px;
  -webkit-backdrop-filter: blur(18px); backdrop-filter: blur(18px);
  box-shadow: 0 20px 60px rgba(0,0,0,.35);
}
.pad { padding: 22px; }

/* Top bar */
.top { display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; margin-bottom: 18px; }
.brand { display: flex; align-items: center; gap: 12px; }
.brand small { display: block; font-size: .64rem; letter-spacing: .22em; color: #9fb4d6; }
.brand b { font-size: 1.15rem; font-weight: 700; }
.dot { width: 10px; height: 10px; border-radius: 50%; background: #22c55e; animation: ping 2s infinite; }
@keyframes ping { 0% { box-shadow: 0 0 0 0 rgba(34,197,94,.7); } 70% { box-shadow: 0 0 0 10px rgba(34,197,94,0); } 100% { box-shadow: 0 0 0 0 rgba(34,197,94,0); } }
.modes { display: flex; gap: 6px; padding: 5px; border-radius: 999px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.1); overflow-x: auto; max-width: 100%; }
.modes button { border: 0; background: transparent; padding: 8px 16px; border-radius: 999px; font-size: .8rem; font-weight: 600; color: #9fb4d6; cursor: pointer; transition: all .25s; white-space: nowrap; }
.modes button.on { background: var(--a); color: #06101f; box-shadow: 0 6px 22px var(--glow); }

/* Hero */
.hero { display: grid; grid-template-columns: 1.25fr 1fr; gap: 10px; align-items: center; padding: 34px 38px; position: relative; overflow: hidden; animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }
.hero::before { content: ""; position: absolute; inset: -40% -10% auto auto; width: 70%; height: 120%; background: radial-gradient(closest-side, var(--glow), transparent); opacity: .7; pointer-events: none; }
@keyframes rise { from { opacity: 0; transform: translateY(30px) scale(.98); } to { opacity: 1; transform: none; } }
.eyebrow { font-size: .78rem; letter-spacing: .18em; text-transform: uppercase; color: #a9bddd; }
.bigtemp { font-size: clamp(5.5rem, 19vw, 11.5rem); font-weight: 800; line-height: .95; letter-spacing: -.05em; margin: 10px 0 6px;
  background: linear-gradient(180deg, #fff 0%, var(--a) 62%, var(--b) 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.bigtemp sup { font-size: .26em; font-weight: 600; letter-spacing: 0; vertical-align: top; position: relative; top: .35em; margin-left: 6px; }
.cond { font-size: 1.5rem; font-weight: 300; margin-bottom: 18px; }
.chips { display: flex; flex-wrap: wrap; gap: 10px; }
.chips span { padding: 9px 16px; border-radius: 999px; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.12); font-size: .82rem; color: #bcd0ee; }
.chips b { color: #fff; margin-left: 6px; font-weight: 700; }
.ring { position: relative; width: min(320px, 72vw); aspect-ratio: 1; margin: 0 auto; }
.ring svg.r { width: 100%; height: 100%; transform: rotate(135deg); overflow: visible; }
.ring .trk { stroke: rgba(255,255,255,.09); }
.ring .prg { stroke: url(#gRing); transition: stroke-dashoffset 1.6s cubic-bezier(.2,.8,.2,1); filter: drop-shadow(0 0 10px var(--a)); }
.ring .ic { position: absolute; inset: 0; display: grid; place-items: center; }
.ring .scale { position: absolute; left: 0; right: 0; bottom: 6%; display: flex; justify-content: space-between; padding: 0 17%; font-size: .68rem; color: #8da2c7; }

/* Section labels */
.label { margin: 38px 4px 14px; font-size: .74rem; letter-spacing: .24em; text-transform: uppercase; color: #9fb4d6; display: flex; align-items: center; gap: 14px; }
.label::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(255,255,255,.22), transparent); }

/* Reveal */
.reveal { opacity: 0; transform: translateY(28px); transition: opacity .8s ease, transform .8s cubic-bezier(.2,.8,.2,1); }
.reveal.in { opacity: 1; transform: none; }

/* Day strip */
.strip { display: flex; gap: 12px; overflow-x: auto; padding: 8px 4px 16px; scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch; }
.strip::-webkit-scrollbar { height: 4px; }
.strip::-webkit-scrollbar-thumb { background: rgba(255,255,255,.18); border-radius: 4px; }
.day { flex: 0 0 124px; scroll-snap-align: start; cursor: pointer; text-align: center; padding: 14px 10px 16px; border-radius: 22px;
  border: 1px solid rgba(255,255,255,.12); background: rgba(255,255,255,.05); display: flex; flex-direction: column; align-items: center; gap: 2px;
  transition: transform .3s cubic-bezier(.2,.8,.2,1), border-color .3s, background .3s, box-shadow .3s; animation: rise .7s both; animation-delay: calc(var(--i) * 70ms + 200ms); }
.day:hover { transform: translateY(-6px); }
.day.on { border-color: var(--a); background: rgba(255,255,255,.11); box-shadow: 0 14px 40px var(--glow); transform: translateY(-6px); }
.day em { font-style: normal; font-size: .58rem; letter-spacing: .14em; font-weight: 800; padding: 3px 9px; border-radius: 999px; background: var(--a); color: #06101f; margin-bottom: 4px; }
.day em.g { background: transparent; }
.day b { font-size: .95rem; }
.day small { color: #94a8cb; font-size: .72rem; }
.day .hl { display: flex; gap: 10px; font-weight: 700; font-size: 1.05rem; margin-top: 4px; }
.day .lo { color: #7ccdf5; font-weight: 600; }
.day .hl span:first-child { color: var(--b); }
.rng { width: 80%; height: 5px; border-radius: 9px; background: rgba(255,255,255,.1); position: relative; margin: 6px 0; overflow: hidden; }
.rng i { position: absolute; top: 0; bottom: 0; border-radius: 9px; background: linear-gradient(90deg, #38bdf8, #fb923c); }

/* Charts */
.ch-h { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 8px; }
.ch-h h3 { margin: 0; font-size: 1.05rem; font-weight: 600; }
.ch-h p { margin: 4px 0 0; font-size: .78rem; color: #8da2c7; }
.lg { display: flex; gap: 14px; font-size: .74rem; color: #a9bddd; }
.lg i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; }
.host { position: relative; width: 100%; }
.host svg { display: block; overflow: visible; }
.host svg rect { touch-action: pan-y; }
.ax { fill: #8da2c7; font-size: 11px; font-family: inherit; }
.gl { stroke: rgba(255,255,255,.07); }
.xh { stroke: rgba(255,255,255,.35); stroke-dasharray: 3 4; opacity: 0; }
.hd { opacity: 0; stroke: #fff; stroke-width: 2; transition: opacity .15s; }
.tip { position: absolute; top: 0; opacity: 0; pointer-events: none; padding: 8px 12px; border-radius: 12px; background: rgba(8,14,28,.92);
  border: 1px solid rgba(255,255,255,.14); font-size: .74rem; display: flex; flex-direction: column; gap: 3px; white-space: nowrap; transition: opacity .15s; z-index: 3; }
.tip i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }

.draw { stroke-dasharray: var(--len); stroke-dashoffset: var(--len); }
.in .draw { animation: dash 1.8s cubic-bezier(.3,.7,.2,1) forwards; animation-delay: var(--d, 0ms); }
@keyframes dash { to { stroke-dashoffset: 0; } }
.area, .pt { opacity: 0; }
.in .area { animation: fade 1.2s .7s forwards; }
.in .pt { animation: fade .6s 1.4s forwards; }
@keyframes fade { to { opacity: 1; } }
.bar { transform-box: fill-box; transform-origin: bottom; transform: scaleY(0); }
.in .bar { animation: grow .9s cubic-bezier(.2,.9,.3,1.15) forwards; animation-delay: var(--d); }
@keyframes grow { to { transform: scaleY(1); } }
.bv { fill: #cfe0fb; font-size: 10.5px; opacity: 0; }
.in .bv { animation: fade .5s 1s forwards; }

.grid2 { display: grid; grid-template-columns: 1.55fr 1fr; gap: 18px; }
.grid2.even { grid-template-columns: 1fr 1fr; }
@media (max-width: 880px) { .grid2, .grid2.even { grid-template-columns: 1fr; } }

/* Tiles */
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 18px; }
.tile { padding: 18px 20px; border-radius: 20px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.11); position: relative; overflow: hidden; }
.tile::after { content: ""; position: absolute; right: -30px; top: -30px; width: 90px; height: 90px; border-radius: 50%; background: var(--c); opacity: .22; filter: blur(18px); }
.tile .k { font-size: .68rem; letter-spacing: .16em; text-transform: uppercase; color: #94a8cb; }
.tile .num { font-size: 2rem; font-weight: 800; margin-top: 8px; color: var(--c); }
.tile .num small { font-size: .85rem; font-weight: 600; margin-left: 4px; color: #bcd0ee; }

/* Heat strip */
.heat { display: flex; gap: 3px; height: 54px; }
.heat i { flex: 1; border-radius: 6px; transform: scaleY(0); transform-origin: bottom; }
.in .heat i { animation: grow .7s cubic-bezier(.2,.9,.3,1.15) forwards; animation-delay: calc(var(--i) * 28ms); }
.heatleg { display: flex; align-items: center; gap: 10px; margin-top: 12px; font-size: .7rem; color: #8da2c7; }
.heatleg div { flex: 1; height: 6px; border-radius: 9px; background: linear-gradient(90deg, rgb(96,165,250), rgb(56,189,248), rgb(163,230,53), rgb(251,191,36), rgb(251,146,60), rgb(239,68,68)); }

/* Wheel */
.wheel { display: grid; place-items: center; }
.wheel text { font-family: inherit; }

/* Icon animations */
.spin { animation: spin 26s linear infinite; }
.bob { animation: bob 4s ease-in-out infinite; }
.pulse { animation: pulse 4s ease-in-out infinite; transform-origin: center; transform-box: fill-box; }
.drop { animation: dropf 1.1s linear infinite; }
.drop.d2 { animation-delay: .35s; } .drop.d3 { animation-delay: .7s; }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes bob { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
@keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.1); } }
@keyframes dropf { 0% { transform: translateY(-6px); opacity: 0; } 40% { opacity: 1; } 100% { transform: translateY(14px); opacity: 0; } }

.stale { margin: 0 0 14px; padding: 11px 16px; border-radius: 14px; background: rgba(251,191,36,.12); border: 1px solid rgba(251,191,36,.35); color: #fde68a; font-size: .8rem; }
.foot { text-align: center; color: #7f94b8; font-size: .72rem; margin-top: 40px; letter-spacing: .08em; }
.note { color: #9fb4d6; font-size: .9rem; padding: 10px 2px; }

@media (max-width: 760px) {
  .wrap { padding: 16px 12px 44px; }
  .hero { grid-template-columns: 1fr; padding: 24px 20px; text-align: center; }
  .hero .ring { order: -1; width: min(250px, 64vw); }
  .chips { justify-content: center; }
  .cond { font-size: 1.2rem; }
  .pad { padding: 16px; }
  .day { flex-basis: 108px; }
  .top { justify-content: center; }
  .aurora i { filter: blur(70px); }
}
@media (min-width: 1000px) {
  .strip { display: grid; grid-template-columns: repeat(7, 1fr); overflow: visible; }
  .day { flex: initial; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition: none !important; }
  #fx { display: none; }
}
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute">
  <defs>
    <radialGradient id="gSun"><stop offset="0" stop-color="#fef08a"/><stop offset="1" stop-color="#f97316"/></radialGradient>
    <linearGradient id="gRing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset=".55" stop-color="#fbbf24"/><stop offset="1" stop-color="#ef4444"/></linearGradient>
  </defs>
</svg>

<div class="aurora"><i></i><i></i><i></i></div>
<canvas id="fx"></canvas>

<main class="wrap">
  <header class="top">
    <div class="brand"><span class="dot"></span><div><small>LIVE FORECAST &middot; LIGHTGBM</small><b id="city"></b></div></div>
    <nav class="modes" id="modes"></nav>
  </header>
  <div id="stale" class="stale" hidden></div>

  <section class="hero glass">
    <div>
      <div class="eyebrow" id="hDate"></div>
      <div class="bigtemp"><span id="hTemp">0</span><sup>&deg;C</sup></div>
      <div class="cond" id="hCond"></div>
      <div class="chips">
        <span>Night low<b id="hMin"></b></span>
        <span>Rainfall<b id="hRain"></b></span>
        <span>Updated<b id="hRun"></b></span>
      </div>
    </div>
    <div class="ring">
      <svg class="r" viewBox="0 0 220 220">
        <circle class="trk" cx="110" cy="110" r="92" fill="none" stroke-width="12" stroke-linecap="round" id="rTrk"/>
        <circle class="prg" cx="110" cy="110" r="92" fill="none" stroke-width="12" stroke-linecap="round" id="rPrg"/>
      </svg>
      <div class="ic bob" id="hIcon"></div>
      <div class="scale"><span>0&deg;</span><span>50&deg;</span></div>
    </div>
  </section>

  <div class="label">Next 7 days &middot; tap a day</div>
  <section class="strip" id="strip"></section>

  <div class="label">Temperature outlook</div>
  <section class="glass pad reveal">
    <div class="ch-h">
      <div><h3>Max and min, day by day</h3><p>Touch or hover the chart to inspect any day</p></div>
      <div class="lg"><span><i style="background:#fb923c"></i>Max</span><span><i style="background:#38bdf8"></i>Min</span></div>
    </div>
    <div class="grid2">
      <div class="host" id="ch1"></div>
      <div>
        <div class="ch-h"><div><h3>Rainfall</h3><p>Predicted mm per day</p></div></div>
        <div class="host" id="ch2"></div>
      </div>
    </div>
  </section>

  <div class="label">Last 30 days</div>
  <section class="reveal">
    <div class="tiles" id="tiles"></div>
    <div class="glass pad" style="margin-bottom:18px">
      <div class="ch-h"><div><h3>Heat strip</h3><p>Each cell is one day, colored by its max temperature</p></div></div>
      <div class="heat" id="heat"></div>
      <div class="heatleg"><span id="hlMin"></span><div></div><span id="hlMax"></span></div>
    </div>
    <div class="grid2 even">
      <div class="glass pad">
        <div class="ch-h"><div><h3>Actual temperatures</h3></div><div class="lg"><span><i style="background:#fb923c"></i>Max</span><span><i style="background:#38bdf8"></i>Min</span></div></div>
        <div class="host" id="ch3"></div>
      </div>
      <div class="glass pad">
        <div class="ch-h"><div><h3>Wind speed</h3><p>Daily peak, km/h</p></div></div>
        <div class="host" id="ch4"></div>
      </div>
    </div>
  </section>

  <div class="label">Climate &middot; multi-year average</div>
  <section class="reveal">
    <div class="grid2 even">
      <div class="glass pad">
        <div class="ch-h"><div><h3>Climate wheel</h3><p>Bar length and color show average max by month. Tap a month.</p></div></div>
        <div class="wheel host" id="wheel"></div>
      </div>
      <div class="glass pad">
        <div class="ch-h"><div><h3>Monthly rain</h3><p>Average mm per month</p></div></div>
        <div class="host" id="ch5"></div>
      </div>
    </div>
  </section>

  <div class="label">Model accuracy</div>
  <section class="reveal" id="acc"></section>

  <div class="foot" id="foot"></div>
</main>

<script>
const D = __DATA__;
const $ = s => document.querySelector(s);

/* ---------- Data ---------- */
const dayKey = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const todayStr = new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo' }).format(new Date());
const ALL = D.forecast.map(r => ({ d: new Date(r.target_date), max: r.pred_temp_max, min: r.pred_temp_min, rain: r.pred_rain }));
let F = ALL.filter(f => dayKey(f.d) >= todayStr);   // drop days that already passed
if (!F.length) F = ALL;                              // everything is old: still show something
const H = D.hist.map(r => ({ d: new Date(r.date), max: r.temperature_2m_max, min: r.temperature_2m_min, rain: r.precipitation_sum, wind: r.wind_speed_10m_max }));
const M = D.monthly;
const fmtD = (d, o) => d.toLocaleDateString('en-GB', o);

const modeOf = (t, r) => r >= .5 ? 'rain' : t >= 30 ? 'hot' : t < 18 ? 'cold' : 'mild';
function cond(t, r) {
  if (r >= 2) return ['rain', 'Rainy'];
  if (r >= .15) return ['drizzle', 'Light showers'];
  if (t >= 35) return ['hot', 'Hot and sunny'];
  if (t >= 30) return ['sun', 'Hot and clear'];
  if (t >= 18) return ['mild', 'Mild and clear'];
  return ['cold', 'Cold and chilly'];
}
const STOPS = [[0,[96,165,250]],[14,[56,189,248]],[22,[163,230,53]],[28,[251,191,36]],[34,[251,146,60]],[40,[239,68,68]]];
function tempColor(t) {
  if (t <= STOPS[0][0]) return `rgb(${STOPS[0][1].join(',')})`;
  for (let i = 1; i < STOPS.length; i++) {
    if (t <= STOPS[i][0]) {
      const [a, ca] = STOPS[i-1], [b, cb] = STOPS[i], k = (t - a) / (b - a);
      return `rgb(${ca.map((v, j) => Math.round(v + (cb[j] - v) * k)).join(',')})`;
    }
  }
  return 'rgb(239,68,68)';
}

/* ---------- Themes ---------- */
const TH = {
  hot:  { a: '#fb923c', b: '#fde047', bg1: '#1a0805', bg2: '#6a2410', glow: 'rgba(251,146,60,.42)' },
  mild: { a: '#38bdf8', b: '#fb923c', bg1: '#06122a', bg2: '#0e3a63', glow: 'rgba(56,189,248,.35)' },
  cold: { a: '#93c5fd', b: '#e0f2fe', bg1: '#050c1c', bg2: '#1a4278', glow: 'rgba(147,197,253,.38)' },
  rain: { a: '#60a5fa', b: '#818cf8', bg1: '#04080f', bg2: '#182c52', glow: 'rgba(96,165,250,.38)' }
};
function applyTheme(mode) {
  const t = TH[mode], s = document.documentElement.style;
  s.setProperty('--a', t.a); s.setProperty('--b', t.b);
  s.setProperty('--bg1', t.bg1); s.setProperty('--bg2', t.bg2); s.setProperty('--glow', t.glow);
  fxMode = mode; seed();
}

/* ---------- Icons ---------- */
function icon(k, s = 96) {
  const cloudR = 'M32 68h54a18 18 0 0 0 2-36 24 24 0 0 0-46-6 16 16 0 0 0-10 42z';
  const cloudM = 'M26 80h58a18 18 0 0 0 2-36 24 24 0 0 0-46-6 16 16 0 0 0-14 42z';
  let g = '';
  if (k === 'hot' || k === 'sun') {
    g = `<g class="spin" style="transform-origin:60px 60px">${[0,45,90,135,180,225,270,315].map(a =>
      `<line x1="60" y1="8" x2="60" y2="23" stroke="${a % 90 ? '#fb923c' : '#fde047'}" stroke-width="5" stroke-linecap="round" transform="rotate(${a} 60 60)"/>`).join('')}</g>
      <circle class="pulse" cx="60" cy="60" r="26" fill="url(#gSun)"/>`;
  } else if (k === 'mild') {
    g = `<circle class="pulse" cx="78" cy="42" r="20" fill="url(#gSun)"/><path d="${cloudM}" fill="rgba(241,245,249,.94)"/>`;
  } else if (k === 'rain' || k === 'drizzle') {
    g = `<path d="${cloudR}" fill="#94a3b8"/>
      <line class="drop d1" x1="40" y1="78" x2="34" y2="98" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>
      <line class="drop d2" x1="60" y1="78" x2="54" y2="98" stroke="#7dd3fc" stroke-width="4" stroke-linecap="round"/>
      ${k === 'rain' ? '<line class="drop d3" x1="80" y1="78" x2="74" y2="98" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>' : ''}`;
  } else {
    g = `<g class="spin" style="transform-origin:60px 60px" stroke="#bae6fd" stroke-width="4.5" stroke-linecap="round">
      <line x1="60" y1="14" x2="60" y2="106"/><line x1="14" y1="60" x2="106" y2="60"/>
      <line x1="27" y1="27" x2="93" y2="93"/><line x1="93" y1="27" x2="27" y2="93"/>
      <circle cx="60" cy="60" r="10" fill="#38bdf8" stroke="#e0f2fe" stroke-width="3"/></g>`;
  }
  return `<svg viewBox="0 0 120 120" width="${s}" height="${s}">${g}</svg>`;
}

/* ---------- Counters ---------- */
function count(el, to, dec = 0, dur = 1300) {
  const from = el._v ?? 0; el._v = to; const t0 = performance.now();
  (function step(t) {
    const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
    el.textContent = (from + (to - from) * e).toFixed(dec);
    if (p < 1) requestAnimationFrame(step);
  })(t0);
}

/* ---------- Hero ---------- */
const R = 92, C = 2 * Math.PI * R, ARC = C * .75;
['rTrk', 'rPrg'].forEach(id => { const e = $('#' + id); e.style.strokeDasharray = `${ARC} ${C}`; });
$('#rPrg').style.strokeDashoffset = ARC;
let sel = 0, manual = 'auto';

function paintHero() {
  const f = F[sel], [k, label] = cond(f.max, f.rain);
  $('#hDate').textContent = fmtD(f.d, { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' });
  count($('#hTemp'), f.max, 0);
  $('#hCond').textContent = label;
  $('#hMin').textContent = f.min.toFixed(1) + '°C';
  $('#hRain').textContent = f.rain.toFixed(2) + ' mm';
  $('#hRun').textContent = D.run.split(' ').slice(0, 2).join(' ');
  $('#hIcon').innerHTML = icon(k, 130);
  const frac = Math.max(0, Math.min(1, f.max / 50));
  $('#rPrg').style.strokeDashoffset = ARC * (1 - frac);
}
function syncTheme() {
  const f = F[sel];
  applyTheme(manual === 'auto' ? modeOf(f.max, f.rain) : manual);
}

/* Mode pills */
const MODES = [['auto', 'Auto'], ['hot', 'Hot'], ['mild', 'Mild'], ['cold', 'Cold'], ['rain', 'Rain']];
$('#modes').innerHTML = MODES.map(([k, l]) => `<button data-m="${k}" class="${k === 'auto' ? 'on' : ''}">${l}</button>`).join('');
$('#modes').onclick = e => {
  const b = e.target.closest('button'); if (!b) return;
  manual = b.dataset.m;
  [...$('#modes').children].forEach(x => x.classList.toggle('on', x === b));
  syncTheme();
};

/* ---------- Day strip ---------- */
function renderStrip() {
  const wmin = Math.min(...F.map(f => f.min)), wmax = Math.max(...F.map(f => f.max)), span = Math.max(wmax - wmin, 1);
  $('#strip').innerHTML = F.map((f, i) => {
    const [k] = cond(f.max, f.rain);
    const l = (f.min - wmin) / span * 100, w = Math.max((f.max - f.min) / span * 100, 14);
    return `<button class="day ${i === sel ? 'on' : ''}" data-i="${i}" style="--i:${i}">
      ${dayKey(f.d) === todayStr ? '<em>TODAY</em>' : '<em class="g">&nbsp;</em>'}
      <b>${fmtD(f.d, { weekday: 'short' })}</b><small>${fmtD(f.d, { day: '2-digit', month: 'short' })}</small>
      ${icon(k, 52)}
      <div class="hl"><span>${Math.round(f.max)}°</span><span class="lo">${Math.round(f.min)}°</span></div>
      <div class="rng"><i style="left:${l}%;width:${w}%"></i></div>
      <small>${f.rain >= .05 ? f.rain.toFixed(2) + ' mm' : 'Dry'}</small></button>`;
  }).join('');
}
$('#strip').onclick = e => {
  const b = e.target.closest('.day'); if (!b) return;
  sel = +b.dataset.i;
  [...$('#strip').children].forEach((x, i) => x.classList.toggle('on', i === sel));
  paintHero(); syncTheme();
  window.scrollTo && 0;
};

/* ---------- Chart helpers ---------- */
let uid = 0;
function smooth(p) {
  if (p.length < 2) return '';
  let d = `M${p[0][0]},${p[0][1]}`;
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[i - 1] || p[i], p1 = p[i], p2 = p[i + 1], p3 = p[i + 2] || p2;
    d += ` C${p1[0] + (p2[0] - p0[0]) / 6},${p1[1] + (p2[1] - p0[1]) / 6} ${p2[0] - (p3[0] - p1[0]) / 6},${p2[1] - (p3[1] - p1[1]) / 6} ${p2[0]},${p2[1]}`;
  }
  return d;
}

function lineChart(host, o) {
  const w = Math.max(host.clientWidth, 260), h = o.h || 280, m = { l: 40, r: 14, t: 16, b: 30 };
  const n = o.labels.length, id = 'c' + (++uid);
  const vals = o.series.flatMap(s => s.data).filter(v => v != null);
  let lo = Math.min(...vals), hi = Math.max(...vals);
  const pad = (hi - lo) * .18 || 1; lo = o.zero ? 0 : lo - pad; hi += pad;
  const X = i => m.l + (n < 2 ? 0 : i * (w - m.l - m.r) / (n - 1));
  const Y = v => m.t + (1 - (v - lo) / (hi - lo)) * (h - m.t - m.b);
  const pts = s => s.data.map((v, i) => v == null ? null : [X(i), Y(v)]).filter(Boolean);
  let g = '';
  for (let k = 0; k <= 4; k++) {
    const v = lo + (hi - lo) * k / 4, y = Y(v);
    g += `<line x1="${m.l}" x2="${w - m.r}" y1="${y}" y2="${y}" class="gl"/><text x="${m.l - 8}" y="${y + 4}" class="ax" text-anchor="end">${v.toFixed(o.dec ?? 0)}</text>`;
  }
  const step = Math.ceil(n / Math.max(2, Math.floor((w - m.l) / 64)));
  for (let i = 0; i < n; i += step) g += `<text x="${X(i)}" y="${h - 8}" class="ax" text-anchor="middle">${o.labels[i]}</text>`;
  let defs = '', body = '';
  o.series.forEach((s, j) => {
    const p = pts(s), col = s.color, d = smooth(p);
    defs += `<linearGradient id="${id}g${j}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".45"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient>`;
    if (o.band && j === 0) {
      const q = pts(o.series[1]).slice().reverse();
      body += `<path class="area" d="${d} L${q[0][0]},${q[0][1]} ${smooth(q).replace(/^M[^C]*/, '')} Z" fill="${col}" fill-opacity=".16"/>`;
    } else if (s.fill) {
      body += `<path class="area" d="${d} L${p[p.length - 1][0]},${h - m.b} L${p[0][0]},${h - m.b} Z" fill="url(#${id}g${j})"/>`;
    }
    body += `<path class="draw" d="${d}" fill="none" stroke="${col}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="--d:${j * 250}ms;filter:drop-shadow(0 0 6px ${col})"/>`;
    if (o.dots) p.forEach(([x, y]) => body += `<circle class="pt" cx="${x}" cy="${y}" r="4" fill="#0b1220" stroke="${col}" stroke-width="2.5"/>`);
  });
  host.innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><defs>${defs}</defs>${g}${body}
    <line id="${id}x" class="xh" y1="${m.t}" y2="${h - m.b}" x1="0" x2="0"/>
    ${o.series.map((s, j) => `<circle id="${id}d${j}" r="5.5" fill="${s.color}" class="hd" cx="0" cy="0"/>`).join('')}
    <rect x="${m.l}" y="0" width="${w - m.l - m.r}" height="${h}" fill="transparent" id="${id}r"/></svg><div class="tip" id="${id}t"></div>`;
  host.querySelectorAll('.draw').forEach(p => p.style.setProperty('--len', Math.ceil(p.getTotalLength()) + 2));

  const r = host.querySelector('#' + id + 'r'), t = host.querySelector('#' + id + 't'), xl = host.querySelector('#' + id + 'x');
  const mv = e => {
    const b = host.getBoundingClientRect();
    let i = Math.round((e.clientX - b.left - m.l) / ((w - m.l - m.r) / (n - 1 || 1)));
    i = Math.max(0, Math.min(n - 1, i));
    xl.setAttribute('x1', X(i)); xl.setAttribute('x2', X(i)); xl.style.opacity = 1;
    o.series.forEach((s, j) => {
      const c = host.querySelector('#' + id + 'd' + j);
      if (s.data[i] == null) { c.style.opacity = 0; return; }
      c.setAttribute('cx', X(i)); c.setAttribute('cy', Y(s.data[i])); c.style.opacity = 1;
    });
    t.innerHTML = `<b>${o.labels[i]}</b>` + o.series.map(s => `<span><i style="background:${s.color}"></i>${s.name} <b>${s.data[i] == null ? '-' : s.data[i].toFixed(o.dec2 ?? 1)}${o.unit || ''}</b></span>`).join('');
    t.style.opacity = 1;
    const tw = t.offsetWidth;
    t.style.left = Math.min(Math.max(X(i) - tw / 2, 0), w - tw) + 'px';
  };
  const lv = () => { xl.style.opacity = 0; t.style.opacity = 0; host.querySelectorAll('.hd').forEach(c => c.style.opacity = 0); };
  r.addEventListener('pointermove', mv); r.addEventListener('pointerdown', mv); r.addEventListener('pointerleave', lv);
}

function barChart(host, o) {
  const w = Math.max(host.clientWidth, 220), h = o.h || 240, m = { l: 34, r: 8, t: 24, b: 28 };
  const n = o.data.length, id = 'b' + (++uid);
  const hi = Math.max(...o.data, .1) * 1.22, bw = (w - m.l - m.r) / n;
  const Y = v => m.t + (1 - v / hi) * (h - m.t - m.b);
  let s = `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.color}"/><stop offset="1" stop-color="${o.color}" stop-opacity=".25"/></linearGradient></defs>`;
  for (let k = 0; k <= 3; k++) {
    const v = hi * k / 3, y = Y(v);
    s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y}" y2="${y}" class="gl"/><text x="${m.l - 6}" y="${y + 4}" class="ax" text-anchor="end">${v.toFixed(o.dec ?? 1)}</text>`;
  }
  o.data.forEach((v, i) => {
    const x = m.l + i * bw + bw * .16, ww = bw * .68, y = Y(v);
    s += `<rect class="bar" x="${x}" y="${y}" width="${ww}" height="${Math.max(h - m.b - y, 1)}" rx="${Math.min(8, ww / 2)}" fill="url(#${id})" style="--d:${i * 70}ms"/>`;
    if (n <= 12) s += `<text class="bv" x="${x + ww / 2}" y="${y - 6}" text-anchor="middle">${v.toFixed(o.dec ?? 1)}</text>`;
    s += `<text class="ax" x="${x + ww / 2}" y="${h - 8}" text-anchor="middle">${o.labels[i]}</text>`;
  });
  host.innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${s}</svg>`;
}

function wheel(host) {
  const S = Math.min(host.clientWidth, 440), c = S / 2, r0 = S * .2, rmax = S * .39;
  const mx = Math.max(...M.map(m => m.avg_max)), mn = Math.min(...M.map(m => m.avg_max)) - 3;
  const sw = S * .052;
  let s = `<circle cx="${c}" cy="${c}" r="${r0 - 12}" fill="none" stroke="rgba(255,255,255,.08)"/>`;
  M.forEach((m, i) => {
    const a = (i / 12) * 2 * Math.PI - Math.PI / 2 + Math.PI / 12, ca = Math.cos(a), sa = Math.sin(a);
    const r1 = r0 + (m.avg_max - mn) / (mx - mn) * (rmax - r0), len = Math.ceil(r1 - r0) + 2;
    const lx = c + (rmax + S * .065) * ca, ly = c + (rmax + S * .065) * sa;
    s += `<line x1="${c + r0 * ca}" y1="${c + r0 * sa}" x2="${c + rmax * ca}" y2="${c + rmax * sa}" stroke="rgba(255,255,255,.06)" stroke-width="${sw}" stroke-linecap="round"/>
      <line class="draw wl" data-i="${i}" x1="${c + r0 * ca}" y1="${c + r0 * sa}" x2="${c + r1 * ca}" y2="${c + r1 * sa}" stroke="${tempColor(m.avg_max)}" stroke-width="${sw}" stroke-linecap="round" style="--len:${len};--d:${i * 90}ms;cursor:pointer;filter:drop-shadow(0 0 6px ${tempColor(m.avg_max)})"/>
      <text x="${lx}" y="${ly + 4}" class="ax" text-anchor="middle">${m.month_name}</text>`;
  });
  s += `<text id="wm" x="${c}" y="${c - 8}" text-anchor="middle" fill="#fff" font-size="${S * .06}" font-weight="700"></text>
        <text id="wt" x="${c}" y="${c + S * .045}" text-anchor="middle" fill="#9fb4d6" font-size="${S * .032}"></text>`;
  host.innerHTML = `<svg viewBox="0 0 ${S} ${S}" width="${S}" height="${S}">${s}</svg>`;
  const show = i => {
    const m = M[i];
    $('#wm').textContent = m.month_name + '  ' + m.avg_max.toFixed(1) + '°';
    $('#wt').textContent = 'Low ' + m.avg_min.toFixed(1) + '°  ·  Rain ' + m.rain_month.toFixed(0) + ' mm';
  };
  host.querySelectorAll('.wl').forEach(l => {
    l.addEventListener('pointerenter', () => show(+l.dataset.i));
    l.addEventListener('click', () => show(+l.dataset.i));
  });
  show(M.reduce((b, m, i) => m.avg_max > M[b].avg_max ? i : b, 0));
}

/* ---------- Sections ---------- */
function tilesHTML(items) {
  return items.map(([k, v, dec, suf, col]) =>
    `<div class="tile" style="--c:${col}"><div class="k">${k}</div><div class="num"><span data-count="${v}" data-dec="${dec}">0</span><small>${suf}</small></div></div>`).join('');
}

function renderCharts() {
  const fl = F.map(f => fmtD(f.d, { weekday: 'short', day: '2-digit' }));
  lineChart($('#ch1'), { labels: fl, h: 300, dots: true, band: true, dec: 0, unit: '°C', series: [
    { name: 'Max', data: F.map(f => f.max), color: '#fb923c' },
    { name: 'Min', data: F.map(f => f.min), color: '#38bdf8' }] });
  barChart($('#ch2'), { labels: F.map(f => fmtD(f.d, { weekday: 'short' })), data: F.map(f => f.rain), color: '#38bdf8', dec: 2, h: 300 });

  const hl = H.map(r => fmtD(r.d, { day: '2-digit', month: 'short' }));
  lineChart($('#ch3'), { labels: hl, h: 260, band: true, unit: '°C', series: [
    { name: 'Max', data: H.map(r => r.max), color: '#fb923c' },
    { name: 'Min', data: H.map(r => r.min), color: '#38bdf8' }] });
  lineChart($('#ch4'), { labels: hl, h: 260, unit: ' km/h', series: [
    { name: 'Wind', data: H.map(r => r.wind), color: '#a78bfa', fill: true }] });

  wheel($('#wheel'));
  barChart($('#ch5'), { labels: M.map(m => m.month_name), data: M.map(m => m.rain_month), color: '#60a5fa', dec: 0, h: 300 });
}

function renderStatic() {
  $('#city').textContent = D.city + ', Egypt';
  if (D.run_iso < todayStr) {
    const el = $('#stale');
    el.hidden = false;
    el.textContent = 'Forecast was generated on ' + D.run + '. Run the prediction pipeline to get today\u2019s numbers.';
  }
  $('#foot').textContent = 'LightGBM Multi-Output  ·  Updated ' + D.run;

  const mx = a => Math.max(...a.filter(v => v != null)), mi = a => Math.min(...a.filter(v => v != null));
  $('#tiles').innerHTML = tilesHTML([
    ['30-day high', mx(H.map(r => r.max)), 1, '°C', '#fb923c'],
    ['30-day low', mi(H.map(r => r.min)), 1, '°C', '#38bdf8'],
    ['30-day rain', H.reduce((a, r) => a + (r.rain || 0), 0), 1, 'mm', '#7dd3fc'],
    ['Peak wind', mx(H.map(r => r.wind)), 1, 'km/h', '#a78bfa']]);

  const lo = mi(H.map(r => r.max)), hi = mx(H.map(r => r.max));
  $('#heat').innerHTML = H.map((r, i) => `<i style="background:${tempColor(r.max)};--i:${i}" title="${fmtD(r.d, { day: '2-digit', month: 'short' })}: ${r.max.toFixed(1)}°C"></i>`).join('');
  $('#hlMin').textContent = lo.toFixed(0) + '°C'; $('#hlMax').textContent = hi.toFixed(0) + '°C';

  const acc = $('#acc');
  if (D.metrics) {
    acc.innerHTML = `<div class="tiles" style="grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">${tilesHTML([
      ['Max temp MAE', D.metrics.mae_max, 2, '°C', '#fb923c'],
      ['Min temp MAE', D.metrics.mae_min, 2, '°C', '#38bdf8']])}</div>
      <div class="glass pad"><div class="ch-h"><div><h3>Predicted vs actual max temperature</h3></div>
      <div class="lg"><span><i style="background:#22c55e"></i>Actual</span><span><i style="background:#fb923c"></i>Predicted</span></div></div>
      <div class="host" id="ch6"></div></div>`;
  } else {
    acc.innerHTML = `<div class="glass pad"><div class="note">Live accuracy charts will appear automatically once actual weather data arrives.</div></div>`;
  }
}
function renderAccuracy() {
  if (!D.metrics || !$('#ch6')) return;
  const rows = D.metrics.rows;
  lineChart($('#ch6'), { labels: rows.map(r => fmtD(new Date(r.target_date), { day: '2-digit', month: 'short' })), h: 280, unit: '°C', series: [
    { name: 'Actual', data: rows.map(r => r.temperature_2m_max), color: '#22c55e' },
    { name: 'Predicted', data: rows.map(r => r.pred_temp_max), color: '#fb923c' }] });
}

/* ---------- Reveal on scroll ---------- */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  e.target.classList.add('in');
  e.target.querySelectorAll('[data-count]').forEach(el => count(el, +el.dataset.count, +el.dataset.dec, 1500));
  io.unobserve(e.target);
}), { threshold: .12 });

/* ---------- Canvas weather scene ---------- */
const cv = $('#fx'), cx = cv.getContext('2d');
let W = 0, FH = 1000, P = [], fxMode = 'mild', flash = 0, splashes = [], tt = 0;
function fxResize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  W = window.innerWidth; FH = 1000;
  cv.width = W * dpr; cv.height = FH * dpr;
  cx.setTransform(dpr, 0, 0, dpr, 0, 0);
  seed();
}
function seed() {
  const k = W < 600 ? .5 : 1, r = Math.random; P = []; splashes = [];
  if (fxMode === 'hot') for (let i = 0; i < 55 * k; i++) P.push({ x: r() * W, y: r() * FH, r: 1.5 + r() * 3.5, vy: .5 + r() * 1.4, ph: r() * 6.28 });
  if (fxMode === 'mild') {
    for (let i = 0; i < 7; i++) P.push({ t: 'c', x: r() * W, y: 60 + r() * 520, r: 70 + r() * 90, vx: .12 + r() * .25 });
    for (let i = 0; i < 34 * k; i++) P.push({ t: 'm', x: r() * W, y: r() * 800, r: 1 + r() * 2.2, ph: r() * 6.28 });
  }
  if (fxMode === 'cold') for (let i = 0; i < 130 * k; i++) P.push({ x: r() * W, y: r() * FH, r: .8 + r() * 3, vy: .5 + r() * 1.3, ph: r() * 6.28, sw: .4 + r() });
  if (fxMode === 'rain') for (let i = 0; i < 190 * k; i++) P.push({ x: r() * (W + 200), y: r() * FH, l: 14 + r() * 22, vy: 9 + r() * 9, a: .25 + r() * .5 });
}
function loop() {
  requestAnimationFrame(loop);
  if (document.hidden) return;
  tt += .016; cx.clearRect(0, 0, W, FH);
  if (fxMode === 'hot') {
    const g = cx.createRadialGradient(W * .86, 70, 10, W * .86, 70, 320 + Math.sin(tt * 1.4) * 30);
    g.addColorStop(0, 'rgba(253,224,71,.55)'); g.addColorStop(.4, 'rgba(251,146,60,.22)'); g.addColorStop(1, 'rgba(251,146,60,0)');
    cx.fillStyle = g; cx.fillRect(0, 0, W, FH);
    cx.globalCompositeOperation = 'lighter';
    P.forEach(p => {
      p.y -= p.vy; p.x += Math.sin(tt * 1.6 + p.ph) * .5;
      if (p.y < -10) { p.y = FH + 10; p.x = Math.random() * W; }
      const al = Math.min(1, p.y / 300) * .85;
      cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28);
      cx.fillStyle = `rgba(253,186,60,${al})`; cx.shadowColor = '#fb923c'; cx.shadowBlur = 12; cx.fill();
    });
    cx.shadowBlur = 0; cx.globalCompositeOperation = 'source-over';
  } else if (fxMode === 'mild') {
    const g = cx.createRadialGradient(W * .8, 40, 10, W * .8, 40, 340);
    g.addColorStop(0, 'rgba(125,211,252,.28)'); g.addColorStop(1, 'rgba(125,211,252,0)');
    cx.fillStyle = g; cx.fillRect(0, 0, W, FH);
    P.forEach(p => {
      if (p.t === 'c') {
        p.x += p.vx; if (p.x - p.r > W) p.x = -p.r;
        const cg = cx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r);
        cg.addColorStop(0, 'rgba(255,255,255,.12)'); cg.addColorStop(1, 'rgba(255,255,255,0)');
        cx.fillStyle = cg; cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28); cx.fill();
      } else {
        const y = p.y + Math.sin(tt + p.ph) * 16;
        cx.beginPath(); cx.arc(p.x, y, p.r, 0, 6.28);
        cx.fillStyle = `rgba(186,230,253,${.35 + Math.sin(tt * 1.5 + p.ph) * .3})`; cx.fill();
      }
    });
  } else if (fxMode === 'cold') {
    const g = cx.createRadialGradient(W / 2, FH * .3, 100, W / 2, FH * .3, W * .9);
    g.addColorStop(0, 'rgba(147,197,253,0)'); g.addColorStop(1, 'rgba(147,197,253,.12)');
    cx.fillStyle = g; cx.fillRect(0, 0, W, FH);
    P.forEach(p => {
      p.y += p.vy; p.x += Math.sin(tt * p.sw + p.ph) * .7;
      if (p.y > FH + 8) { p.y = -8; p.x = Math.random() * W; }
      cx.beginPath(); cx.arc(p.x, p.y, p.r, 0, 6.28);
      cx.fillStyle = `rgba(224,242,254,${.35 + p.r / 5})`; cx.shadowColor = '#93c5fd'; cx.shadowBlur = 8; cx.fill();
    });
    cx.shadowBlur = 0;
  } else {
    if (Math.random() < .004) flash = 1;
    if (flash > 0) { cx.fillStyle = `rgba(210,230,255,${flash * .2})`; cx.fillRect(0, 0, W, FH); flash -= .045; }
    cx.lineWidth = 1.4; cx.lineCap = 'round';
    P.forEach(p => {
      p.y += p.vy; p.x -= p.vy * .22;
      cx.strokeStyle = `rgba(147,205,255,${p.a})`;
      cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(p.x + p.l * .22, p.y - p.l); cx.stroke();
      if (p.y > FH - 120 && Math.random() < .02) splashes.push({ x: p.x, y: p.y, t: 0 });
      if (p.y > FH) { p.y = -20; p.x = Math.random() * (W + 200); }
    });
    splashes = splashes.filter(s => (s.t += .06) < 1);
    splashes.forEach(s => { cx.strokeStyle = `rgba(147,205,255,${(1 - s.t) * .5})`; cx.beginPath(); cx.ellipse(s.x, s.y, s.t * 12, s.t * 4, 0, 0, 6.28); cx.stroke(); });
  }
}

/* ---------- Auto height inside Streamlit iframe ---------- */
function fit() {
  try {
    const f = window.frameElement; if (!f) return;
    f.style.height = (document.body.offsetHeight + 2) + 'px';
    document.documentElement.style.overflowY = 'hidden';
  } catch (e) {}
}

/* ---------- Boot ---------- */
renderStatic();
paintHero();
renderStrip();
renderCharts();
renderAccuracy();
document.querySelectorAll('.reveal').forEach(el => io.observe(el));
syncTheme();
fxResize();
loop();
setInterval(() => {
  const now = new Intl.DateTimeFormat('en-CA', { timeZone: 'Africa/Cairo' }).format(new Date());
  if (now !== todayStr) window.location.reload();
}, 60000);
new ResizeObserver(fit).observe(document.body);
fit(); setTimeout(fit, 400); setTimeout(fit, 1500);

let lastW = window.innerWidth, rt;
window.addEventListener('resize', () => {
  clearTimeout(rt);
  rt = setTimeout(() => {
    fxResize();
    if (Math.abs(window.innerWidth - lastW) > 20) {
      lastW = window.innerWidth; renderCharts(); renderAccuracy();
      document.querySelectorAll('.reveal.in').forEach(el => el.classList.add('in'));
    }
    fit();
  }, 200);
});
</script>
</body>
</html>
"""

data_json = json.dumps(payload).replace("</", "<\\/")
components.html(HTML.replace("__DATA__", data_json), height=2900, scrolling=True)