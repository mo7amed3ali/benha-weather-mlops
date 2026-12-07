import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from src.config import (
    CITY_NAME,
    HISTORICAL_DATA_PATH,
    METRICS_PATH,
    PREDICTIONS_PATH,
)

st.set_page_config(
    page_title=f"{CITY_NAME} Weather AI",
    page_icon="🌤️",
    layout="wide",
)


def detect_weather_mode(temp_max: float, rain: float) -> str:
    if rain >= 0.5:
        return "rainy"
    if temp_max >= 30:
        return "hot"
    if temp_max < 18:
        return "cold"
    return "mild"


def get_weather_style(temp_max: float, rain: float) -> tuple[str, str]:
    if rain >= 2.0:
        return "🌧️", "Rainy"
    if rain >= 0.15:
        return "🌦️", "Light Showers"
    if temp_max >= 35:
        return "🔥", "Hot & Sunny"
    if temp_max >= 30:
        return "☀️", "Hot & Clear"
    if temp_max >= 18:
        return "🌤️", "Mild & Clear"
    return "❄️", "Cold & Chilly"


def get_hero_svg(mode: str) -> str:
    """يرجع أيقونة SVG متحركة احترافية لكل حالة جو."""
    if mode == "hot":
        return """
        <svg class="hero-svg" viewBox="0 0 120 120" width="96" height="96">
            <g class="spin-slow" transform-origin="60 60">
                <line x1="60" y1="8" x2="60" y2="24" stroke="#fde047" stroke-width="5" stroke-linecap="round"/>
                <line x1="60" y1="96" x2="60" y2="112" stroke="#fde047" stroke-width="5" stroke-linecap="round"/>
                <line x1="8" y1="60" x2="24" y2="60" stroke="#fde047" stroke-width="5" stroke-linecap="round"/>
                <line x1="96" y1="60" x2="112" y2="60" stroke="#fde047" stroke-width="5" stroke-linecap="round"/>
                <line x1="23" y1="23" x2="34" y2="34" stroke="#fb923c" stroke-width="5" stroke-linecap="round"/>
                <line x1="86" y1="86" x2="97" y2="97" stroke="#fb923c" stroke-width="5" stroke-linecap="round"/>
                <line x1="97" y1="23" x2="86" y2="34" stroke="#fb923c" stroke-width="5" stroke-linecap="round"/>
                <line x1="34" y1="86" x2="23" y2="97" stroke="#fb923c" stroke-width="5" stroke-linecap="round"/>
            </g>
            <circle cx="60" cy="60" r="26" fill="url(#sunGrad)"/>
            <defs>
                <radialGradient id="sunGrad"><stop offset="0%" stop-color="#fef08a"/><stop offset="100%" stop-color="#f97316"/></radialGradient>
            </defs>
        </svg>"""
    if mode == "cold":
        return """
        <svg class="hero-svg" viewBox="0 0 120 120" width="96" height="96">
            <g class="spin-slow" transform-origin="60 60" stroke="#bae6fd" stroke-width="4.5" stroke-linecap="round">
                <line x1="60" y1="14" x2="60" y2="106"/>
                <line x1="14" y1="60" x2="106" y2="60"/>
                <line x1="27" y1="27" x2="93" y2="93"/>
                <line x1="93" y1="27" x2="27" y2="93"/>
                <circle cx="60" cy="60" r="10" fill="#38bdf8" stroke="#e0f2fe" stroke-width="3"/>
            </g>
        </svg>"""
    if mode == "rainy":
        return """
        <svg class="hero-svg" viewBox="0 0 120 120" width="96" height="96">
            <path class="float-gentle" d="M32 68h54a18 18 0 0 0 2-36 24 24 0 0 0-46-6 16 16 0 0 0-10 42z" fill="#94a3b8"/>
            <line class="svg-drop d1" x1="40" y1="78" x2="34" y2="98" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>
            <line class="svg-drop d2" x1="60" y1="78" x2="54" y2="98" stroke="#7dd3fc" stroke-width="4" stroke-linecap="round"/>
            <line class="svg-drop d3" x1="80" y1="78" x2="74" y2="98" stroke="#38bdf8" stroke-width="4" stroke-linecap="round"/>
        </svg>"""
    # mild
    return """
    <svg class="hero-svg" viewBox="0 0 120 120" width="96" height="96">
        <circle class="pulse-soft" cx="76" cy="42" r="20" fill="#fde047"/>
        <path class="float-gentle" d="M26 80h58a18 18 0 0 0 2-36 24 24 0 0 0-46-6 16 16 0 0 0-14 42z" fill="rgba(241,245,249,0.92)"/>
    </svg>"""


def build_scene_assets(mode: str) -> tuple[str, str]:
    themes = {
        "hot": {
            "bg": "linear-gradient(-45deg, #1f0804, #4a1508, #7c2d12, #2b0c05)",
            "hero": "linear-gradient(135deg, rgba(251, 146, 60, 0.25), rgba(239, 68, 68, 0.14))",
            "accent": "#fb923c",
            "glow": "rgba(251, 146, 60, 0.35)",
        },
        "mild": {
            "bg": "linear-gradient(-45deg, #071226, #0d2544, #12385c, #09172e)",
            "hero": "linear-gradient(135deg, rgba(56, 189, 248, 0.20), rgba(251, 146, 60, 0.13))",
            "accent": "#38bdf8",
            "glow": "rgba(56, 189, 248, 0.30)",
        },
        "cold": {
            "bg": "linear-gradient(-45deg, #050d1e, #0c1f3d, #163561, #08142b)",
            "hero": "linear-gradient(135deg, rgba(147, 197, 253, 0.24), rgba(56, 189, 248, 0.15))",
            "accent": "#93c5fd",
            "glow": "rgba(147, 197, 253, 0.35)",
        },
        "rainy": {
            "bg": "linear-gradient(-45deg, #050a14, #0d1a2e, #152844, #081120)",
            "hero": "linear-gradient(135deg, rgba(56, 189, 248, 0.22), rgba(99, 102, 241, 0.18))",
            "accent": "#60a5fa",
            "glow": "rgba(96, 165, 250, 0.35)",
        },
    }
    t = themes[mode]

    if mode == "hot":
        embers = "".join(
            f'<span class="ember" style="left:{(i * 3.7 + 2) % 97:.1f}%; width:{4 + i % 6}px; height:{4 + i % 6}px; animation-delay:{(i * 0.35) % 5:.2f}s; animation-duration:{3.5 + (i % 4)}s;"></span>'
            for i in range(28)
        )
        particles_html = (
            '<div class="weather-layer">'
            '<div class="sun-orb"></div>'
            '<div class="heat-haze"></div>'
            f'{embers}</div>'
        )
    elif mode == "mild":
        clouds = "".join(
            f'<div class="cloud" style="top:{6 + i * 11}%; width:{180 + (i % 3) * 90}px; height:{48 + (i % 3) * 20}px; opacity:{0.05 + (i % 3) * 0.025}; animation-duration:{26 + i * 7}s; animation-delay:-{i * 6}s;"></div>'
            for i in range(6)
        )
        motes = "".join(
            f'<span class="mote" style="left:{(i * 6.3 + 4) % 94:.1f}%; top:{(i * 11 + 8) % 85}%; animation-delay:{(i * 0.5) % 4:.1f}s;"></span>'
            for i in range(16)
        )
        particles_html = f'<div class="weather-layer"><div class="mild-glow"></div>{clouds}{motes}</div>'
    elif mode == "cold":
        flakes = "".join(
            f'<span class="snowflake" style="left:{(i * 2.5 + 1) % 98:.1f}%; font-size:{9 + (i % 15)}px; opacity:{0.4 + (i % 5) * 0.12:.2f}; animation-delay:{(i * 0.28) % 7:.2f}s; animation-duration:{5 + (i % 6)}s;">❄</span>'
            for i in range(40)
        )
        particles_html = f'<div class="weather-layer"><div class="frost-vignette"></div>{flakes}</div>'
    else:  # rainy
        drops = "".join(
            f'<span class="raindrop" style="left:{(i * 1.7 + 1) % 99:.1f}%; height:{24 + (i % 24)}px; animation-delay:{(i * 0.09) % 1.8:.2f}s; animation-duration:{0.55 + (i % 4) * 0.15:.2f}s;"></span>'
            for i in range(60)
        )
        particles_html = f'<div class="weather-layer"><div class="lightning-flash"></div>{drops}</div>'

    theme_css = f"""
    .stApp {{
        background: {t['bg']};
        background-size: 300% 300%;
        animation: skyShift 16s ease infinite;
        color: #f8fafc;
    }}
    .hero-card {{ background: {t['hero']}; }}
    .day-card.is-today {{
        border-color: {t['accent']};
        box-shadow: 0 0 22px {t['glow']};
        background: rgba(255, 255, 255, 0.11);
    }}
    .day-card:hover {{
        border-color: {t['accent']};
        box-shadow: 0 12px 28px {t['glow']};
    }}
    .today-pill {{
        background: {t['accent']};
        color: #0b1120;
    }}
    """
    return theme_css, particles_html


def style_chart(fig: go.Figure, title: str = "", y_title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#f8fafc")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0", family="Plus Jakarta Sans, sans-serif"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)", title=y_title),
        hovermode="x unified",
        margin=dict(l=16, r=16, t=48, b=16),
        legend=dict(orientation="h", y=1.13, x=0),
    )
    return fig


if not PREDICTIONS_PATH.exists() or not HISTORICAL_DATA_PATH.exists():
    st.warning("Run `python -m src.fetch_data` and `python -m src.predict` first.")
    st.stop()

hist_df = pd.read_csv(HISTORICAL_DATA_PATH, parse_dates=["date"])
preds_df = pd.read_csv(PREDICTIONS_PATH, parse_dates=["run_date", "target_date"])

latest_run = preds_df["run_date"].max()
latest_preds = preds_df[preds_df["run_date"] == latest_run].sort_values("target_date")
today = latest_preds.iloc[0]

# Sidebar
auto_mode = detect_weather_mode(today["pred_temp_max"], today["pred_rain"])
with st.sidebar:
    st.markdown("### 🎨 Atmosphere Control")
    scene_choice = st.radio(
        "Weather Scene",
        options=["Auto (Live Forecast)", "🔥 Hot", "🌤️ Mild", "❄️ Cold", "🌧️ Rainy"],
        index=0,
    )
    mode_map = {
        "Auto (Live Forecast)": auto_mode,
        "🔥 Hot": "hot",
        "🌤️ Mild": "mild",
        "❄️ Cold": "cold",
        "🌧️ Rainy": "rainy",
    }
    active_mode = mode_map[scene_choice]
    st.markdown("---")
    st.caption(f"📍 City: **{CITY_NAME}, Egypt**")
    st.caption(f"🤖 Model: **LightGBM Multi-Output**")
    st.caption(f"🔄 Updated: **{latest_run.strftime('%Y-%m-%d')}**")

theme_css, particles_html = build_scene_assets(active_mode)

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-variant-numeric: tabular-nums;
}
.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1320px !important;
}
header[data-testid="stHeader"] { background: transparent !important; }
section[data-testid="stSidebar"] {
    background: rgba(8, 13, 26, 0.78) !important;
    backdrop-filter: blur(18px);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}

/* Keyframes */
@keyframes skyShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes floatIcon {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-7px); }
}
@keyframes spinSlow {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
@keyframes pulseDot {
    0% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.8); }
    70% { box-shadow: 0 0 0 9px rgba(34, 197, 94, 0); }
    100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
}
@keyframes sunPulse {
    0%, 100% { transform: scale(1); opacity: 0.6; }
    50% { transform: scale(1.18); opacity: 0.9; }
}
@keyframes riseEmber {
    0% { transform: translateY(105vh) translateX(0px) scale(0.5); opacity: 0; }
    20% { opacity: 0.9; }
    50% { transform: translateY(50vh) translateX(18px) scale(1); }
    100% { transform: translateY(-10vh) translateX(-12px) scale(1.2); opacity: 0; }
}
@keyframes driftCloud {
    0% { transform: translateX(-30vw); }
    100% { transform: translateX(125vw); }
}
@keyframes moteFloat {
    0%, 100% { transform: translateY(0px) scale(0.9); opacity: 0.25; }
    50% { transform: translateY(-22px) scale(1.3); opacity: 0.75; }
}
@keyframes snowFall {
    0% { transform: translateY(-10vh) translateX(0px) rotate(0deg); opacity: 0; }
    12% { opacity: 0.85; }
    50% { transform: translateY(50vh) translateX(28px) rotate(180deg); }
    100% { transform: translateY(106vh) translateX(-18px) rotate(360deg); opacity: 0; }
}
@keyframes rainFall {
    0% { transform: translateY(-15vh) translateX(0px); opacity: 0; }
    15% { opacity: 0.65; }
    100% { transform: translateY(108vh) translateX(-45px); opacity: 0; }
}
@keyframes lightningFlash {
    0%, 92%, 95%, 100% { opacity: 0; }
    93% { opacity: 0.16; }
    94% { opacity: 0.04; }
    94.5% { opacity: 0.22; }
}
@keyframes svgDropFall {
    0% { transform: translateY(-6px); opacity: 0; }
    40% { opacity: 1; }
    100% { transform: translateY(12px); opacity: 0; }
}

/* Fullscreen Weather Layer */
.weather-layer { position: fixed; inset: 0; pointer-events: none; overflow: hidden; z-index: 0; }
.sun-orb {
    position: absolute; top: -90px; right: -70px; width: 380px; height: 380px; border-radius: 50%;
    background: radial-gradient(circle, rgba(253, 224, 71, 0.55) 0%, rgba(251, 146, 60, 0.25) 45%, transparent 72%);
    animation: sunPulse 5s ease-in-out infinite;
}
.heat-haze {
    position: absolute; bottom: -40px; left: 0; right: 0; height: 140px;
    background: linear-gradient(to top, rgba(251, 146, 60, 0.18), transparent);
    animation: sunPulse 4s ease-in-out infinite;
}
.ember {
    position: absolute; bottom: 0; border-radius: 50%;
    background: radial-gradient(circle, #fef08a, #fb923c);
    box-shadow: 0 0 12px #fb923c;
    animation: riseEmber linear infinite;
}
.mild-glow {
    position: absolute; top: -90px; right: 10%; width: 340px; height: 340px; border-radius: 50%;
    background: radial-gradient(circle, rgba(56, 189, 248, 0.22), transparent 70%);
    animation: sunPulse 7s ease-in-out infinite;
}
.cloud {
    position: absolute; background: #ffffff; border-radius: 999px;
    filter: blur(22px); animation: driftCloud linear infinite;
}
.mote {
    position: absolute; width: 5px; height: 5px; border-radius: 50%;
    background: #bae6fd; box-shadow: 0 0 8px #38bdf8;
    animation: moteFloat 5s ease-in-out infinite;
}
.frost-vignette {
    position: absolute; inset: 0;
    box-shadow: inset 0 0 120px rgba(147, 197, 253, 0.18);
}
.snowflake {
    position: absolute; top: -10vh; color: #e0f2fe;
    text-shadow: 0 0 10px rgba(147, 197, 253, 0.85);
    animation: snowFall linear infinite;
}
.raindrop {
    position: absolute; top: -15vh; width: 2px;
    background: linear-gradient(to bottom, transparent, rgba(125, 211, 252, 0.8));
    transform: rotate(13deg); animation: rainFall linear infinite;
}
.lightning-flash {
    position: absolute; inset: 0; background: #e0f2fe;
    animation: lightningFlash 9s infinite;
}

/* SVG Animations */
.spin-slow { animation: spinSlow 22s linear infinite; }
.float-gentle { animation: floatIcon 3.5s ease-in-out infinite; }
.pulse-soft { animation: sunPulse 4s ease-in-out infinite; }
.svg-drop { animation: svgDropFall 1.1s linear infinite; }
.d2 { animation-delay: 0.35s; }
.d3 { animation-delay: 0.7s; }

/* Hero Card (Clean 3-Zone Grid) */
.hero-card {
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 26px;
    padding: 26px 34px;
    backdrop-filter: blur(18px);
    display: grid;
    grid-template-columns: 1.3fr auto 1.1fr;
    align-items: center;
    gap: 24px;
    margin-bottom: 24px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.38);
    animation: fadeUp 0.6s ease-out both;
}
@media (max-width: 820px) {
    .hero-card { grid-template-columns: 1fr; text-align: center; }
    .hero-right { justify-content: center; }
}
.hero-city {
    font-size: 0.82rem; font-weight: 700; letter-spacing: 1.8px;
    text-transform: uppercase; color: #94a3b8; margin-bottom: 6px;
}
.hero-date { font-size: 1.65rem; font-weight: 800; color: #f8fafc; margin-bottom: 12px; line-height: 1.2; }
.badge-row { display: flex; flex-wrap: wrap; gap: 8px; }
.hero-badge {
    display: inline-flex; align-items: center; gap: 7px;
    background: rgba(255, 255, 255, 0.09); color: #e0f2fe;
    border: 1px solid rgba(255, 255, 255, 0.18);
    padding: 5px 13px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
}
.live-dot {
    width: 8px; height: 8px; background: #22c55e; border-radius: 50%;
    display: inline-block; animation: pulseDot 2s infinite;
}
.hero-center { display: flex; justify-content: center; align-items: center; }
.hero-right {
    display: flex; align-items: center; justify-content: flex-end; gap: 22px;
}
.hero-temp-main {
    font-size: 4.2rem; font-weight: 800; line-height: 1;
    background: linear-gradient(90deg, #fb923c, #fde047);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-divider { width: 1px; height: 64px; background: rgba(255, 255, 255, 0.16); }
.hero-mini-stats { display: flex; flex-direction: column; gap: 8px; font-size: 0.9rem; color: #cbd5e1; }
.hero-mini-stats b { color: #f8fafc; font-weight: 700; }

/* Section Header */
.section-title {
    font-size: 1.1rem; font-weight: 700; color: #e2e8f0;
    letter-spacing: 0.4px; margin: 6px 0 14px 2px;
}

/* 7-Day Forecast Cards */
.day-card {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 20px;
    padding: 16px 12px;
    text-align: center;
    backdrop-filter: blur(12px);
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease, box-shadow 0.25s ease, background 0.25s ease;
    animation: fadeUp 0.55s ease-out both;
    position: relative;
}
.day-card:hover { transform: translateY(-8px) scale(1.03); background: rgba(255, 255, 255, 0.11); }
.today-pill {
    display: inline-block; font-size: 0.65rem; font-weight: 800;
    letter-spacing: 0.8px; padding: 2px 8px; border-radius: 999px;
    margin-bottom: 6px;
}
.day-name { font-size: 0.98rem; font-weight: 700; color: #f8fafc; }
.day-date { font-size: 0.76rem; color: #94a3b8; margin-bottom: 6px; }
.day-icon { font-size: 2.1rem; margin: 6px 0; display: inline-block; animation: floatIcon 4s ease-in-out infinite; transition: transform 0.25s ease; }
.day-card:hover .day-icon { transform: scale(1.25); }
.day-temps { display: flex; justify-content: center; gap: 10px; font-size: 1.02rem; font-weight: 700; margin: 6px 0 8px 0; }
.temp-hi { color: #fb923c; }
.temp-lo { color: #38bdf8; font-weight: 600; }
.range-track {
    width: 100%; height: 5px; background: rgba(255, 255, 255, 0.1);
    border-radius: 999px; overflow: hidden; margin-bottom: 8px; position: relative;
}
.range-fill {
    position: absolute; top: 0; bottom: 0; border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8, #fb923c);
}
.day-rain { font-size: 0.76rem; color: #94a3b8; font-weight: 500; }

/* Stat Cards */
.stat-card {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 18px 20px;
    backdrop-filter: blur(12px);
    transition: transform 0.25s ease, border-color 0.25s ease;
    animation: fadeUp 0.5s ease-out both;
}
.stat-card:hover { transform: translateY(-4px); border-color: rgba(251, 146, 60, 0.55); }
.stat-label { font-size: 0.8rem; font-weight: 600; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.6px; }
.stat-val { font-size: 1.7rem; font-weight: 800; color: #f8fafc; margin-top: 6px; }

/* Sleek Pill Tabs */
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 8px 18px;
    color: #cbd5e1;
    font-weight: 600;
    margin-right: 8px;
    transition: all 0.2s ease;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: rgba(56, 189, 248, 0.2) !important;
    border-color: rgba(56, 189, 248, 0.55) !important;
    color: #f8fafc !important;
}
</style>
"""

st.markdown(BASE_CSS + f"<style>{theme_css}</style>" + particles_html, unsafe_allow_html=True)

hero_icon, hero_label = get_weather_style(today["pred_temp_max"], today["pred_rain"])
hero_svg = get_hero_svg(active_mode)

# 1. Hero Card (3-Zone Layout)
st.markdown(
    f"""
<div class="hero-card">
    <div>
        <div class="hero-city">📍 {CITY_NAME}, Egypt</div>
        <div class="hero-date">{today['target_date'].strftime('%A, %d %b %Y')}</div>
        <div class="badge-row">
            <span class="hero-badge">{hero_icon} {hero_label}</span>
            <span class="hero-badge"><span class="live-dot"></span> LIVE • LightGBM</span>
        </div>
    </div>
    <div class="hero-center">{hero_svg}</div>
    <div class="hero-right">
        <div class="hero-temp-main">{today['pred_temp_max']:.0f}°</div>
        <div class="hero-divider"></div>
        <div class="hero-mini-stats">
            <div>🌙 Night Low: <b>{today['pred_temp_min']:.1f}°C</b></div>
            <div>💧 Rainfall: <b>{today['pred_rain']:.2f} mm</b></div>
            <div>🕒 Updated: <b>{latest_run.strftime('%d %b')}</b></div>
        </div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# 2. 7-Day Forecast Strip مع شريط حراري نسبي
st.markdown('<div class="section-title">7-Day Forecast</div>', unsafe_allow_html=True)
week_min = float(latest_preds["pred_temp_min"].min())
week_max = float(latest_preds["pred_temp_max"].max())
week_span = max(week_max - week_min, 1.0)

cols = st.columns(len(latest_preds))
for idx, (col, (_, row)) in enumerate(zip(cols, latest_preds.iterrows())):
    icon, _ = get_weather_style(row["pred_temp_max"], row["pred_rain"])
    rain_text = f"💧 {row['pred_rain']:.2f} mm" if row["pred_rain"] >= 0.05 else "Dry"
    delay = round(idx * 0.07, 2)
    left_pct = ((row["pred_temp_min"] - week_min) / week_span) * 100
    width_pct = max(((row["pred_temp_max"] - row["pred_temp_min"]) / week_span) * 100, 12)
    today_cls = "is-today" if idx == 0 else ""
    today_badge = '<div class="today-pill">TODAY</div>' if idx == 0 else '<div style="height:22px;"></div>'

    col.markdown(
        f"""
<div class="day-card {today_cls}" style="animation-delay: {delay}s;">
    {today_badge}
    <div class="day-name">{row['target_date'].strftime('%a')}</div>
    <div class="day-date">{row['target_date'].strftime('%d %b')}</div>
    <div class="day-icon" style="animation-delay: {delay}s;">{icon}</div>
    <div class="day-temps">
        <span class="temp-hi">{row['pred_temp_max']:.0f}°</span>
        <span class="temp-lo">{row['pred_temp_min']:.0f}°</span>
    </div>
    <div class="range-track">
        <div class="range-fill" style="left:{left_pct:.1f}%; width:{width_pct:.1f}%;"></div>
    </div>
    <div class="day-rain">{rain_text}</div>
</div>
""",
        unsafe_allow_html=True,
    )

st.write("")

# 3. التبويبات مع الرسومات التفاعلية
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 7-Day Forecast", "🕒 Last 30 Days", "📅 5-Year Climate", "🎯 Live Accuracy"]
)

with tab1:
    c_left, c_right = st.columns([2, 1])
    with c_left:
        fig_temp = go.Figure()
        fig_temp.add_trace(
            go.Scatter(
                x=latest_preds["target_date"],
                y=latest_preds["pred_temp_max"],
                mode="lines+markers+text",
                text=[f"{v:.1f}°" for v in latest_preds["pred_temp_max"]],
                textposition="top center",
                name="Max Temp (°C)",
                line=dict(color="#fb923c", width=3, shape="spline"),
                marker=dict(size=8),
            )
        )
        fig_temp.add_trace(
            go.Scatter(
                x=latest_preds["target_date"],
                y=latest_preds["pred_temp_min"],
                mode="lines+markers+text",
                text=[f"{v:.1f}°" for v in latest_preds["pred_temp_min"]],
                textposition="bottom center",
                name="Min Temp (°C)",
                line=dict(color="#38bdf8", width=3, shape="spline"),
                marker=dict(size=8),
                fill="tonexty",
                fillcolor="rgba(251, 146, 60, 0.14)",
            )
        )
        st.plotly_chart(style_chart(fig_temp, "Temperature Range (Max vs Min)", "°C"))

    with c_right:
        fig_rain = go.Figure()
        fig_rain.add_trace(
            go.Bar(
                x=latest_preds["target_date"].dt.strftime("%a %d"),
                y=latest_preds["pred_rain"],
                text=[f"{v:.2f}" for v in latest_preds["pred_rain"]],
                textposition="outside",
                marker=dict(color="#38bdf8", line=dict(width=0)),
                name="Rain (mm)",
            )
        )
        st.plotly_chart(style_chart(fig_rain, "Predicted Rainfall", "mm"))

with tab2:
    recent_hist = hist_df.tail(30)
    s1, s2, s3, s4 = st.columns(4)
    s1.markdown(f'<div class="stat-card"><div class="stat-label">30-Day Highest</div><div class="stat-val" style="color:#fb923c;">{recent_hist["temperature_2m_max"].max():.1f}°C</div></div>', unsafe_allow_html=True)
    s2.markdown(f'<div class="stat-card"><div class="stat-label">30-Day Lowest</div><div class="stat-val" style="color:#38bdf8;">{recent_hist["temperature_2m_min"].min():.1f}°C</div></div>', unsafe_allow_html=True)
    s3.markdown(f'<div class="stat-card"><div class="stat-label">30-Day Rain</div><div class="stat-val" style="color:#7dd3fc;">{recent_hist["precipitation_sum"].sum():.1f} mm</div></div>', unsafe_allow_html=True)
    s4.markdown(f'<div class="stat-card"><div class="stat-label">Peak Wind</div><div class="stat-val" style="color:#a78bfa;">{recent_hist["wind_speed_10m_max"].max():.1f} km/h</div></div>', unsafe_allow_html=True)

    st.write("")
    r1, r2 = st.columns(2)
    with r1:
        hist_fig = go.Figure()
        hist_fig.add_trace(go.Scatter(x=recent_hist["date"], y=recent_hist["temperature_2m_max"], name="Actual Max", line=dict(color="#fb923c", width=2.5, shape="spline")))
        hist_fig.add_trace(go.Scatter(x=recent_hist["date"], y=recent_hist["temperature_2m_min"], name="Actual Min", line=dict(color="#38bdf8", width=2.5, shape="spline"), fill="tonexty", fillcolor="rgba(56, 189, 248, 0.12)"))
        st.plotly_chart(style_chart(hist_fig, "Actual Temperatures (Last 30 Days)", "°C"))

    with r2:
        ws_fig = make_subplots(specs=[[{"secondary_y": True}]])
        ws_fig.add_trace(go.Scatter(x=recent_hist["date"], y=recent_hist["wind_speed_10m_max"], name="Max Wind (km/h)", line=dict(color="#a78bfa", width=2.5, shape="spline")), secondary_y=False)
        ws_fig.add_trace(go.Bar(x=recent_hist["date"], y=recent_hist["shortwave_radiation_sum"], name="Solar Radiation (MJ/m²)", marker_color="rgba(253, 224, 71, 0.35)"), secondary_y=True)
        ws_fig.update_layout(title=dict(text="Wind Speed & Solar Radiation", font=dict(size=15, color="#f8fafc")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"), hovermode="x unified", margin=dict(l=16, r=16, t=48, b=16), legend=dict(orientation="h", y=1.13, x=0))
        ws_fig.update_yaxes(title_text="km/h", gridcolor="rgba(255,255,255,0.08)", secondary_y=False)
        ws_fig.update_yaxes(title_text="MJ/m²", showgrid=False, secondary_y=True)
        st.plotly_chart(ws_fig)

with tab3:
    climate_df = hist_df.copy()
    climate_df["month_num"] = climate_df["date"].dt.month
    climate_df["month_name"] = climate_df["date"].dt.strftime("%b")
    monthly = (
        climate_df.groupby(["month_num", "month_name"], as_index=False)
        .agg(avg_max=("temperature_2m_max", "mean"), avg_min=("temperature_2m_min", "mean"), avg_rain=("precipitation_sum", "mean"))
        .sort_values("month_num")
    )

    cl1, cl2 = st.columns(2)
    with cl1:
        clim_fig = make_subplots(specs=[[{"secondary_y": True}]])
        clim_fig.add_trace(go.Bar(x=monthly["month_name"], y=monthly["avg_rain"] * 30, name="Avg Monthly Rain (mm)", marker_color="rgba(56, 189, 248, 0.35)"), secondary_y=True)
        clim_fig.add_trace(go.Scatter(x=monthly["month_name"], y=monthly["avg_max"], name="Avg Max (°C)", line=dict(color="#fb923c", width=3, shape="spline"), mode="lines+markers"), secondary_y=False)
        clim_fig.add_trace(go.Scatter(x=monthly["month_name"], y=monthly["avg_min"], name="Avg Min (°C)", line=dict(color="#38bdf8", width=3, shape="spline"), mode="lines+markers"), secondary_y=False)
        clim_fig.update_layout(title=dict(text=f"{CITY_NAME} Monthly Climate (5-Year Avg)", font=dict(size=15, color="#f8fafc")), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"), hovermode="x unified", margin=dict(l=16, r=16, t=48, b=16), legend=dict(orientation="h", y=1.13, x=0))
        clim_fig.update_yaxes(title_text="°C", gridcolor="rgba(255,255,255,0.08)", secondary_y=False)
        clim_fig.update_yaxes(title_text="Rain (mm)", showgrid=False, secondary_y=True)
        st.plotly_chart(clim_fig)

    with cl2:
        box_fig = go.Figure()
        for m in monthly["month_name"].tolist():
            sub = climate_df[climate_df["month_name"] == m]
            box_fig.add_trace(go.Box(y=sub["temperature_2m_max"], name=m, marker_color="#fb923c", showlegend=False))
        st.plotly_chart(style_chart(box_fig, "Max Temp Distribution by Month", "°C"))

with tab4:
    if METRICS_PATH.exists():
        metrics_df = pd.read_csv(METRICS_PATH)
        if not metrics_df.empty:
            m1, m2 = st.columns(2)
            m1.markdown(f'<div class="stat-card"><div class="stat-label">Live Max Temp MAE</div><div class="stat-val" style="color:#fb923c;">{metrics_df["abs_err_max"].mean():.2f}°C</div></div>', unsafe_allow_html=True)
            m2.markdown(f'<div class="stat-card"><div class="stat-label">Live Min Temp MAE</div><div class="stat-val" style="color:#38bdf8;">{metrics_df["abs_err_min"].mean():.2f}°C</div></div>', unsafe_allow_html=True)
            st.write("")
            eval_fig = go.Figure()
            eval_fig.add_trace(go.Scatter(x=metrics_df["target_date"], y=metrics_df["temperature_2m_max"], name="Actual Max", line=dict(color="#22c55e", width=2.5)))
            eval_fig.add_trace(go.Scatter(x=metrics_df["target_date"], y=metrics_df["pred_temp_max"], name="Predicted Max", line=dict(color="#fb923c", width=2.5, dash="dot")))
            st.plotly_chart(style_chart(eval_fig, "Predicted vs Actual Max Temp", "°C"))
            st.dataframe(metrics_df.tail(14), hide_index=True)
        else:
            st.info("Live accuracy charts will populate automatically starting tomorrow once actual weather arrives.")