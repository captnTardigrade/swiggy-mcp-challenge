import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import re
from pathlib import Path

# ============================================================
#  Design Tokens — Swiggy theme
# ============================================================
ORANGE = "#fc8019"
ORANGE_DARK = "#e67312"
ORANGE_LIGHT = "#fff4eb"
ORANGE_MID = "#ff9a3d"
ORANGE_SOFT = "#ffb56b"
CHARCOAL = "#282c3f"
GRAY_700 = "#3d4152"
GRAY_500 = "#6b6e7d"
GRAY_400 = "#93959f"
GRAY_200 = "#e7e7ec"
GRAY_100 = "#f2f2f2"
WHITE = "#ffffff"
CREAM = "#fffaf3"
CREAM_DEEP = "#fff2e1"
GREEN = "#3a8a26"
GREEN_BRIGHT = "#60b246"
GREEN_SOFT = "#e7f5df"
RED = "#e23744"
RED_SOFT = "#fde7e9"
AMBER = "#db7c38"
AMBER_SOFT = "#fcecdc"

RIBBON = f"linear-gradient(90deg, {ORANGE} 0%, {ORANGE_MID} 50%, {ORANGE_SOFT} 100%)"
SHADOW_WARM = "0 8px 24px -12px rgba(252,128,25,0.28)"
SHADOW_LIFT = "0 14px 30px -12px rgba(40,44,63,0.22)"

PLOTLY_PAIR = [ORANGE, CHARCOAL, GREEN_BRIGHT, RED, AMBER, GRAY_400, "#8a5cf5", "#2196f3"]

st.set_page_config(
    page_title="MenuGPT — AI Restaurant Strategist",
    page_icon=":fork_and_knife:",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
#  Inline SVG icons (Lucide-style, stroke=currentColor)
# ============================================================
_ICON_PATHS = {
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "alert-triangle": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" x2="12" y1="9" y2="13"/><line x1="12" x2="12.01" y1="17" y2="17"/>',
    "alert-circle": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "trending-up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "trending-down": '<polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/>',
    "arrow-up-right": '<line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/>',
    "arrow-right": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "rupee": '<path d="M6 3h12"/><path d="M6 8h12"/><path d="M6 13l8.5 8"/><path d="M6 13h3a5 5 0 0 0 0-10"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><polyline points="21 15 16 10 5 21"/>',
    "type": '<polyline points="4 7 4 4 20 4 20 7"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/>',
    "list": '<line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><circle cx="3.5" cy="6" r="1"/><circle cx="3.5" cy="12" r="1"/><circle cx="3.5" cy="18" r="1"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "refresh": '<polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10"/><path d="M20.49 15a9 9 0 0 1-14.85 3.36L1 14"/>',
    "tag": '<path d="M20.59 13.41 13.42 20.58a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82Z"/><line x1="7" y1="7" x2="7.01" y2="7"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "user-x": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="18" y1="8" x2="23" y2="13"/><line x1="23" y1="8" x2="18" y2="13"/>',
    "thumbs-down": '<path d="M10 15v4a3 3 0 0 0 3 3l4-9V2H5.72a2 2 0 0 0-2 1.7l-1.38 9a2 2 0 0 0 2 2.3zm7-13h2.67A2.31 2.31 0 0 1 22 4v7a2.31 2.31 0 0 1-2.33 2H17"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "log-out": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>',
    "balance": '<path d="M16 16l3-8 3 8c-2 1-4 1-6 0z"/><path d="M2 16l3-8 3 8c-2 1-4 1-6 0z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "menu": '<line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>',
    "award": '<circle cx="12" cy="8" r="6"/><polyline points="15.477 12.89 17 22 12 19 7 22 8.523 12.89"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "trash": '<polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
    "headphones": '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1v-6h3zM3 19a2 2 0 0 0 2 2h1v-6H3z"/>',
    "credit-card": '<rect x="1" y="4" width="22" height="16" rx="2" ry="2"/><line x1="1" y1="10" x2="23" y2="10"/>',
    "smartphone": '<rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>',
    "package": '<path d="M16.5 9.4l-9-5.19"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>',
}


def icon(name: str, size: int = 18, color: str = "currentColor", stroke: float = 1.8) -> str:
    body = _ICON_PATHS.get(name, _ICON_PATHS["alert-circle"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke}" '
        f'stroke-linecap="round" stroke-linejoin="round" style="display:inline-block; vertical-align:middle">'
        f'{body}</svg>'
    )


# ============================================================
#  Global CSS
# ============================================================
st.markdown(
    f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Hanken+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

  html, body, [class*="css"], .stApp, .main {{
    font-family: 'Hanken Grotesk', -apple-system, system-ui, sans-serif;
    color: {CHARCOAL};
  }}

  .stApp, .main {{
    background:
      radial-gradient(1200px 600px at 110% -10%, rgba(252,128,25,0.07), transparent 60%),
      radial-gradient(900px 500px at -10% 110%, rgba(252,128,25,0.05), transparent 60%),
      {CREAM};
  }}

  .block-container {{
    padding-top: 1.4rem;
    padding-bottom: 4rem;
    max-width: 1320px;
  }}

  h1, h2, h3, h4, h5 {{
    font-family: 'Bricolage Grotesque', 'Hanken Grotesk', sans-serif;
    color: {CHARCOAL};
    letter-spacing: -0.01em;
  }}
  h2 {{ font-weight: 700; font-size: 1.7rem; }}
  h3 {{ font-weight: 700; font-size: 1.3rem; }}
  h5 {{ font-weight: 600; font-size: 1rem; color: {GRAY_700}; }}

  /* ---------- sidebar ---------- */
  section[data-testid="stSidebar"] {{
    background:
      radial-gradient(420px 220px at 50% 0%, rgba(252,128,25,0.18), transparent 70%),
      {CHARCOAL};
    border-right: 1px solid rgba(255,255,255,0.04);
  }}
  section[data-testid="stSidebar"] * {{ color: {WHITE}; }}
  section[data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.10); }}

  .sb-wordmark {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 1.85rem;
    letter-spacing: -0.02em; color: {WHITE}; line-height: 1;
  }}
  .sb-wordmark .accent {{ color: {ORANGE}; }}
  .sb-wordmark-rule {{
    width: 44px; height: 3px; border-radius: 2px;
    background: {RIBBON}; margin: 8px auto 0;
  }}
  .sb-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: rgba(255,255,255,0.55);
    margin-top: 8px;
  }}

  .sb-brand {{
    margin: 18px 4px 6px; padding: 14px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    display: flex; gap: 12px; align-items: flex-start;
  }}
  .sb-monogram {{
    width: 44px; height: 44px; border-radius: 12px;
    background: {RIBBON}; color: {WHITE};
    display:flex; align-items:center; justify-content:center;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 1.1rem;
    box-shadow: 0 6px 18px -6px rgba(252,128,25,0.55);
    flex-shrink: 0;
  }}
  .sb-brand .name {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 1.02rem;
    color: {WHITE}; line-height: 1.15;
  }}
  .sb-brand .meta {{
    font-size: 0.78rem; color: rgba(255,255,255,0.6);
    margin-top: 4px; line-height: 1.4;
  }}
  .sb-brand .rating-chip {{
    display: inline-flex; align-items: center; gap: 4px;
    margin-top: 8px;
    padding: 2px 10px; border-radius: 999px;
    background: rgba(96,178,70,0.18); color: #a7e08a;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem; font-weight: 600;
  }}

  .sb-section-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: rgba(255,255,255,0.4);
    padding: 14px 8px 6px;
  }}

  section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: 4px; }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label {{
    border-radius: 10px;
    padding: 8px 10px 8px 14px;
    margin: 2px 0;
    transition: background 0.18s, transform 0.18s;
    position: relative;
    border: 1px solid transparent;
  }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
    background: rgba(252,128,25,0.10);
    border-color: rgba(252,128,25,0.18);
  }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
    background: rgba(252,128,25,0.16);
    border-color: rgba(252,128,25,0.45);
  }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked)::before {{
    content: ""; position: absolute; left: 0; top: 8px; bottom: 8px;
    width: 3px; border-radius: 2px; background: {RIBBON};
  }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{ display: none; }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label p {{
    font-weight: 500; font-size: 0.95rem;
  }}

  .sb-foot {{
    margin-top: 18px; padding-top: 12px;
    border-top: 1px solid rgba(255,255,255,0.08);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; color: rgba(255,255,255,0.45);
    letter-spacing: 0.05em; line-height: 1.7;
  }}

  /* ---------- hero band (slim) ---------- */
  .hero-band {{
    position: relative;
    margin: 4px 0 14px;
    padding: 18px 24px 18px;
    background:
      radial-gradient(420px 220px at 100% 0%, rgba(252,128,25,0.16), transparent 65%),
      linear-gradient(180deg, {CREAM_DEEP} 0%, {CREAM} 100%);
    border: 1px solid rgba(252,128,25,0.18);
    border-radius: 16px;
    overflow: hidden;
    animation: rise 0.45s ease-out both;
  }}
  .hero-band::before {{
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 4px;
    background: {RIBBON};
  }}
  .hero-eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; letter-spacing: 0.22em;
    text-transform: uppercase; color: {ORANGE_DARK};
  }}
  .hero-title {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 1.7rem;
    line-height: 1.15; letter-spacing: -0.02em;
    color: {CHARCOAL}; margin: 4px 0 0;
  }}
  .hero-kicker {{
    margin-top: 6px; font-size: 0.92rem; color: {GRAY_700};
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
  }}
  .hero-kicker .dot {{ color: {ORANGE}; opacity: 0.55; }}
  .hero-kicker .chip {{
    display: inline-flex; align-items: center; gap: 4px;
    padding: 2px 9px; border-radius: 999px;
    background: rgba(96,178,70,0.14); color: {GREEN};
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.76rem;
  }}

  @keyframes rise {{
    from {{ opacity: 0; transform: translateY(6px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
  }}

  /* ---------- punchline / diagnosis card ---------- */
  .diag {{
    position: relative;
    display: grid; grid-template-columns: auto 1fr auto;
    gap: 18px; align-items: center;
    padding: 18px 22px;
    margin-bottom: 16px;
    background: linear-gradient(135deg, {CHARCOAL} 0%, #1d2030 100%);
    border-radius: 16px;
    color: {WHITE};
    overflow: hidden;
    box-shadow: 0 14px 30px -16px rgba(40,44,63,0.4);
    animation: rise 0.5s ease-out both;
  }}
  .diag::before {{
    content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px;
    background: {RIBBON};
  }}
  .diag .ic {{
    width: 46px; height: 46px; border-radius: 12px;
    background: rgba(252,128,25,0.18);
    color: {ORANGE_SOFT};
    display:flex; align-items:center; justify-content:center;
    flex-shrink: 0;
  }}
  .diag .label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: rgba(255,255,255,0.55);
  }}
  .diag .head {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 1.15rem;
    line-height: 1.3; margin: 4px 0 4px;
  }}
  .diag .sub {{ color: rgba(255,255,255,0.7); font-size: 0.92rem; line-height: 1.5; }}
  .diag .cta {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 8px 14px; border-radius: 999px;
    background: {ORANGE}; color: {WHITE};
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.78rem;
    letter-spacing: 0.04em; text-transform: uppercase;
    box-shadow: 0 6px 18px -6px rgba(252,128,25,0.6);
    flex-shrink: 0;
  }}

  /* ---------- KPI cards ---------- */
  .kpi-row {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
    margin-bottom: 14px;
  }}
  .kpi-row.cols-3 {{ grid-template-columns: repeat(3, 1fr); }}
  @media (max-width: 1100px) {{ .kpi-row {{ grid-template-columns: repeat(2, 1fr); }} }}

  .kpi-card {{
    background: {WHITE};
    border: 1px solid {GRAY_200};
    border-radius: 14px;
    padding: 14px 16px 14px;
    position: relative;
    box-shadow: 0 1px 2px rgba(40,44,63,0.04);
    transition: transform 0.2s, box-shadow 0.2s;
    animation: rise 0.5s ease-out both;
    overflow: hidden;
  }}
  .kpi-card:hover {{ transform: translateY(-2px); box-shadow: {SHADOW_WARM}; }}
  .kpi-card:nth-child(2) {{ animation-delay: 50ms; }}
  .kpi-card:nth-child(3) {{ animation-delay: 100ms; }}
  .kpi-card:nth-child(4) {{ animation-delay: 150ms; }}
  .kpi-head {{
    display: flex; justify-content: space-between; align-items: center;
    color: {GRAY_400};
  }}
  .kpi-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: {GRAY_400};
  }}
  .kpi-value {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 1.75rem;
    color: {CHARCOAL};
    margin: 6px 0 4px; letter-spacing: -0.02em; line-height: 1.05;
  }}
  .kpi-delta {{
    display: inline-flex; align-items: center; gap: 4px;
    padding: 2px 8px; border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.72rem;
  }}
  .kpi-delta.up   {{ background: {GREEN_SOFT}; color: {GREEN}; }}
  .kpi-delta.down {{ background: {RED_SOFT}; color: {RED}; }}
  .kpi-delta.flat {{ background: {GRAY_100}; color: {GRAY_700}; }}

  /* ---------- compact insight row ---------- */
  .ins {{
    display: grid; grid-template-columns: 36px 1fr auto;
    gap: 14px; align-items: center;
    background: {WHITE};
    border: 1px solid {GRAY_200};
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 8px;
    position: relative;
    overflow: hidden;
    transition: transform 0.18s, box-shadow 0.18s;
  }}
  .ins:hover {{ transform: translateY(-1px); box-shadow: {SHADOW_LIFT}; }}
  .ins::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; }}
  .ins.crit::before {{ background: {RED}; }}
  .ins.warn::before {{ background: {AMBER}; }}
  .ins.good::before {{ background: {GREEN_BRIGHT}; }}
  .ins .ic {{
    width: 36px; height: 36px; border-radius: 10px;
    display:flex; align-items:center; justify-content:center;
  }}
  .ins.crit .ic {{ background: {RED_SOFT}; color: {RED}; }}
  .ins.warn .ic {{ background: {AMBER_SOFT}; color: {AMBER}; }}
  .ins.good .ic {{ background: {GREEN_SOFT}; color: {GREEN}; }}
  .ins .body {{ min-width: 0; }}
  .ins .ttl {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 0.96rem; color: {CHARCOAL};
    line-height: 1.2; margin-bottom: 2px;
  }}
  .ins .det {{
    color: {GRAY_500}; font-size: 0.84rem; line-height: 1.4;
    overflow: hidden; text-overflow: ellipsis;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
  }}
  .ins .act {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 11px; border-radius: 999px;
    background: {ORANGE_LIGHT}; color: {ORANGE_DARK};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem; font-weight: 600;
    border: 1px solid rgba(252,128,25,0.25);
    white-space: nowrap;
  }}

  /* ---------- generic card ---------- */
  .card {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 14px; padding: 18px 22px; margin-bottom: 12px;
    transition: transform 0.2s, box-shadow 0.2s;
    box-shadow: 0 1px 2px rgba(40,44,63,0.04);
  }}
  .card:hover {{ transform: translateY(-2px); box-shadow: {SHADOW_LIFT}; }}
  .card-critical {{ border-left: 4px solid {RED}; }}
  .card h4 {{
    margin: 0 0 6px 0; font-size: 1.05rem; color: {CHARCOAL};
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
  }}
  .card p {{ margin: 0 0 6px 0; color: {GRAY_700}; font-size: 0.92rem; line-height: 1.55; }}

  /* ---------- AI callout ---------- */
  .ai-callout {{
    position: relative; margin: 14px 0;
    padding: 18px 22px; background: linear-gradient(135deg, {CREAM_DEEP}, {CREAM});
    border: 1px solid rgba(252,128,25,0.22);
    border-radius: 14px; overflow: hidden;
  }}
  .ai-callout::before {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: {RIBBON};
  }}
  .ai-callout .ai-chip {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 10px; border-radius: 999px;
    background: {ORANGE}; color: {WHITE};
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.7rem;
    letter-spacing: 0.12em; margin-bottom: 8px;
  }}
  .ai-callout h4 {{
    margin: 0 0 6px; color: {CHARCOAL};
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
    font-size: 1.1rem;
  }}
  .ai-callout p {{ margin: 0; color: {GRAY_700}; line-height: 1.6; font-size: 0.92rem; }}

  /* ---------- comparison grid ---------- */
  .cmp {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 14px; padding: 6px;
  }}
  .cmp-row {{
    display: grid; grid-template-columns: 110px 1fr 1fr;
    align-items: center; padding: 10px 14px;
    border-bottom: 1px solid {GRAY_100};
  }}
  .cmp-row:last-child {{ border-bottom: 0; }}
  .cmp-row .label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem; letter-spacing: 0.1em;
    text-transform: uppercase; color: {GRAY_400};
  }}
  .cmp-bar {{
    position: relative; height: 24px;
    background: {GRAY_100}; border-radius: 6px;
    margin-right: 8px; overflow: hidden;
  }}
  .cmp-bar .fill {{ position: absolute; left: 0; top: 0; bottom: 0; border-radius: 6px; }}
  .cmp-bar .fill.you  {{ background: {RIBBON}; }}
  .cmp-bar .fill.them {{ background: {CHARCOAL}; opacity: 0.85; }}
  .cmp-bar .val {{
    position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.76rem; color: {WHITE};
    text-shadow: 0 1px 2px rgba(0,0,0,0.25);
  }}
  .cmp-head {{
    display: grid; grid-template-columns: 110px 1fr 1fr;
    padding: 6px 14px 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem; letter-spacing: 0.1em;
    text-transform: uppercase; color: {GRAY_400};
  }}
  .cmp-head .leg {{ display:flex; gap:6px; align-items:center; }}
  .cmp-dot {{ width: 8px; height: 8px; border-radius: 50%; }}
  .cmp-dot.you {{ background: {ORANGE}; }}
  .cmp-dot.them {{ background: {CHARCOAL}; }}

  /* ---------- listing/before-after cards ---------- */
  .listing-card {{
    border: 1px solid {GRAY_200};
    border-radius: 14px; padding: 18px 20px;
    background: {WHITE};
    transition: transform 0.2s, box-shadow 0.2s;
  }}
  .listing-card:hover {{ transform: translateY(-2px); box-shadow: {SHADOW_LIFT}; }}
  .listing-card.bad  {{ border-color: rgba(226,55,68,0.30); background: #fff7f7; }}
  .listing-card.good {{ border-color: rgba(96,178,70,0.30); background: #f7faf2; }}
  .listing-card .photo-ph {{
    width: 100%; height: 90px; border-radius: 10px; margin-bottom: 10px;
    background:
      repeating-linear-gradient(45deg, rgba(252,128,25,0.06) 0 10px, rgba(252,128,25,0.02) 10px 20px),
      {CREAM_DEEP};
    display: flex; align-items: center; justify-content: center;
    color: {GRAY_400}; font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase;
    border: 1px dashed rgba(252,128,25,0.25);
  }}
  .listing-card.good .photo-ph {{
    background: radial-gradient(circle at 30% 30%, #ffd9aa, #fc8019 70%);
    color: rgba(255,255,255,0.95); border-style: solid; border-color: rgba(252,128,25,0.5);
  }}
  .listing-card .badge {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 3px 10px; border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.1em;
  }}
  .badge-best {{ background: {ORANGE}; color: {WHITE}; }}
  .badge-miss {{ background: {RED_SOFT}; color: {RED}; }}

  .ba-arrow {{ display: flex; align-items: center; justify-content: center; height: 100%; }}
  .ba-arrow span {{
    display: inline-flex; align-items: center; justify-content: center;
    width: 48px; height: 48px; border-radius: 50%;
    background: {RIBBON}; color: {WHITE};
    box-shadow: {SHADOW_WARM};
  }}

  /* ---------- score ring ---------- */
  .score-ring {{
    width: 170px; height: 170px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto; position: relative;
  }}
  .score-ring .inner {{
    width: 132px; height: 132px; border-radius: 50%;
    background: {WHITE};
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    box-shadow: inset 0 0 0 1px {GRAY_200}, 0 8px 22px -10px rgba(40,44,63,0.18);
  }}
  .score-ring .num {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 2.5rem;
    line-height: 1; letter-spacing: -0.02em;
  }}
  .score-ring .lbl {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem; letter-spacing: 0.18em;
    text-transform: uppercase; color: {GRAY_400};
    margin-top: 6px;
  }}

  /* ---------- segmented progress ---------- */
  .seg-row {{ margin-bottom: 12px; }}
  .seg-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 6px;
  }}
  .seg-head .nm {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 0.96rem; color: {CHARCOAL};
  }}
  .seg-head .vl {{
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600; font-size: 0.78rem; color: {GRAY_700};
  }}
  .seg-bar {{
    display: grid; grid-template-columns: repeat(10, 1fr); gap: 3px;
    margin-bottom: 6px;
  }}
  .seg-cell {{ height: 8px; border-radius: 3px; background: {GRAY_100}; }}
  .seg-cell.on {{ background: {RIBBON}; }}
  .seg-detail {{ font-size: 0.84rem; color: {GRAY_500}; line-height: 1.45; }}
  .seg-tip {{
    margin-top: 4px; font-size: 0.82rem; color: {ORANGE_DARK};
    font-weight: 600;
  }}

  /* ---------- menu compare list ---------- */
  .menu-list {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 14px; padding: 4px; margin-bottom: 10px;
    max-height: 420px; overflow-y: auto;
  }}
  .menu-row {{
    display: grid; grid-template-columns: 56px 1fr auto; gap: 12px;
    align-items: center; padding: 10px 12px;
    border-bottom: 1px solid {GRAY_100};
  }}
  .menu-row:last-child {{ border-bottom: 0; }}
  .menu-row .ph {{
    width: 48px; height: 48px; border-radius: 10px;
    background: {CREAM_DEEP};
    display:flex; align-items:center; justify-content:center;
    color: {ORANGE_DARK}; opacity: 0.55;
  }}
  .menu-row .ph.on {{
    background: radial-gradient(circle at 30% 30%, #ffd9aa, #fc8019 75%);
    color: {WHITE}; opacity: 1;
  }}
  .menu-row .nm {{
    font-weight: 600; font-size: 0.92rem; color: {CHARCOAL};
    line-height: 1.25;
  }}
  .menu-row .meta {{
    font-size: 0.74rem; color: {GRAY_400};
    margin-top: 3px; display: flex; gap: 6px; align-items: center; flex-wrap: wrap;
  }}
  .menu-row .pill {{
    display: inline-flex; align-items: center; gap: 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; padding: 1px 7px; border-radius: 999px;
    background: {GRAY_100}; color: {GRAY_700};
  }}
  .menu-row .pill.miss {{ background: {RED_SOFT}; color: {RED}; }}
  .menu-row .pill.has  {{ background: {GREEN_SOFT}; color: {GREEN}; }}
  .menu-row .price {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 0.95rem; color: {CHARCOAL};
  }}

  .stat-chips {{ display: flex; gap: 8px; margin-top: 4px; flex-wrap: wrap; }}
  .stat-chip {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 10px; padding: 6px 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem; color: {GRAY_700};
  }}
  .stat-chip b {{ color: {CHARCOAL}; font-weight: 700; }}

  /* ---------- timeline ---------- */
  .tl {{ position: relative; padding-left: 24px; margin: 4px 0 0; }}
  .tl::before {{
    content: ""; position: absolute; left: 8px; top: 6px; bottom: 6px;
    width: 3px; border-radius: 2px; background: {RIBBON};
  }}
  .tl-item {{ position: relative; padding: 4px 0 12px; }}
  .tl-item::before {{
    content: ""; position: absolute; left: -20px; top: 10px;
    width: 11px; height: 11px; border-radius: 50%;
    background: {WHITE}; border: 3px solid {ORANGE};
  }}
  .tl-item .num {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem; letter-spacing: 0.12em;
    color: {ORANGE_DARK}; font-weight: 600;
  }}
  .tl-item .body {{
    margin-top: 2px; font-size: 0.92rem; color: {CHARCOAL}; line-height: 1.5;
  }}

  /* ---------- selectbox ---------- */
  div[data-baseweb="select"] > div {{
    border-radius: 10px !important;
    border-color: {GRAY_200} !important;
    background: {WHITE} !important;
  }}
  div[data-baseweb="select"] > div:hover {{ border-color: {ORANGE} !important; }}
  div[data-baseweb="select"]:focus-within > div {{
    border-color: {ORANGE} !important;
    box-shadow: 0 0 0 3px rgba(252,128,25,0.18) !important;
  }}

  /* ---------- expander ---------- */
  details, .streamlit-expander {{
    background: {WHITE} !important;
    border: 1px solid {GRAY_200} !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
  }}
  .streamlit-expanderHeader {{
    font-family: 'Hanken Grotesk', sans-serif;
    font-weight: 600 !important; color: {CHARCOAL} !important;
  }}
  details[open] .streamlit-expanderHeader {{
    border-left: 3px solid {ORANGE};
    background: {CREAM_DEEP};
  }}

  /* ---------- section header ---------- */
  .section-hdr {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: {GRAY_400};
    margin: 14px 0 6px;
    display: flex; align-items: center; gap: 10px;
  }}
  .section-hdr::after {{
    content: ""; flex: 1; height: 1px; background: {GRAY_200};
  }}

  /* ---------- big stat block ---------- */
  .big-stat {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 14px; padding: 22px 24px;
    display: flex; gap: 24px; align-items: center;
    border-left: 4px solid {RED};
  }}
  .big-stat .num {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 3.2rem; color: {RED};
    line-height: 1; letter-spacing: -0.03em;
  }}
  .big-stat .body h4 {{
    margin: 0 0 4px; font-size: 1.05rem;
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700;
  }}
  .big-stat .body p {{
    margin: 0; color: {GRAY_500}; font-size: 0.9rem; line-height: 1.5;
  }}

  /* ---------- dataframe ---------- */
  .stDataFrame {{
    border-radius: 12px; overflow: hidden;
    border: 1px solid {GRAY_200};
  }}

  /* ---------- progress fallback ---------- */
  .stProgress > div > div {{ background: {ORANGE} !important; }}

  /* ---------- hide chrome ---------- */
  #MainMenu, header[data-testid="stHeader"], footer {{ display: none; }}

  [data-testid="stMetric"] {{
    background: {WHITE}; border: 1px solid {GRAY_200};
    border-radius: 12px; padding: 12px 16px;
  }}
  [data-testid="stMetricLabel"] {{
    font-family: 'JetBrains Mono', monospace;
    color: {GRAY_400} !important;
    font-size: 0.64rem !important;
    letter-spacing: 0.18em;
    text-transform: uppercase;
  }}
  [data-testid="stMetricValue"] {{
    font-family: 'Bricolage Grotesque', sans-serif !important;
    color: {CHARCOAL} !important;
    font-weight: 700 !important;
  }}
  [data-testid="stMetricDelta"] svg {{ display:none; }}
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
#  Helpers — all return HTML starting at column 0 (no leading whitespace)
#  CRITICAL: leading 4-space indent makes Streamlit's markdown
#  treat the block as a code fence. Keep everything flush-left.
# ============================================================
def html(s: str) -> None:
    """Render an HTML string flush-left (defensive against markdown code-block bug)."""
    st.markdown(s.lstrip(), unsafe_allow_html=True)


def hero_band(eyebrow: str, title: str, kicker_html: str = "") -> str:
    kicker = f'<div class="hero-kicker">{kicker_html}</div>' if kicker_html else ""
    return (
        f'<div class="hero-band">'
        f'<div class="hero-eyebrow">{eyebrow}</div>'
        f'<h1 class="hero-title">{title}</h1>'
        f'{kicker}'
        f'</div>'
    )


def diagnosis(label: str, head: str, sub: str, cta_text: str = "Next steps", icon_name: str = "target") -> str:
    return (
        f'<div class="diag">'
        f'<div class="ic">{icon(icon_name, 22, "currentColor")}</div>'
        f'<div>'
        f'<div class="label">{label}</div>'
        f'<div class="head">{head}</div>'
        f'<div class="sub">{sub}</div>'
        f'</div>'
        f'<div class="cta">{cta_text} {icon("arrow-right", 14, "currentColor")}</div>'
        f'</div>'
    )


def kpi_card(label: str, value: str, delta: str = "", tone: str = "flat", trail_icon: str = None) -> str:
    arrow_icon = {"up": "trending-up", "down": "trending-down", "flat": "alert-circle"}.get(tone, "alert-circle")
    delta_html = (
        f'<div class="kpi-delta {tone}">{icon(arrow_icon, 12, "currentColor")} {delta}</div>'
        if delta else ""
    )
    head_icon = (
        f'<span style="color:{ORANGE_DARK}">{icon(trail_icon, 16, "currentColor")}</span>'
        if trail_icon else ""
    )
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-head"><span class="kpi-label">{label}</span>{head_icon}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'{delta_html}'
        f'</div>'
    )


def kpi_row(items, cols=4):
    cards = "".join(kpi_card(*it) for it in items)
    cls = "kpi-row" if cols == 4 else f"kpi-row cols-{cols}"
    return f'<div class="{cls}">{cards}</div>'


def insight(icon_name, title, detail, action, severity="warn"):
    sev_cls = {"critical": "crit", "warning": "warn", "success": "good"}.get(severity, severity)
    return (
        f'<div class="ins {sev_cls}">'
        f'<div class="ic">{icon(icon_name, 18)}</div>'
        f'<div class="body"><div class="ttl">{title}</div><div class="det">{detail}</div></div>'
        f'<div class="act">{action} {icon("arrow-right", 12)}</div>'
        f'</div>'
    )


def ai_callout(title, body):
    return (
        f'<div class="ai-callout">'
        f'<span class="ai-chip">{icon("zap", 12)} AI INSIGHT</span>'
        f'<h4>{title}</h4><p>{body}</p>'
        f'</div>'
    )


def section_hdr(text: str) -> str:
    return f'<p class="section-hdr">{text}</p>'


def plotly_defaults(fig, height=340):
    fig.update_layout(
        height=height,
        font_family="Hanken Grotesk, sans-serif",
        font_color=CHARCOAL,
        plot_bgcolor=CREAM,
        paper_bgcolor=CREAM,
        margin=dict(l=32, r=20, t=24, b=40),
        colorway=PLOTLY_PAIR,
        title=dict(text=""),
    )
    fig.update_xaxes(gridcolor="rgba(40,44,63,0.06)", zeroline=False, linecolor=GRAY_200)
    fig.update_yaxes(gridcolor="rgba(40,44,63,0.06)", zeroline=False, linecolor=GRAY_200)
    return fig


# Map theme keys → consistent icon names
THEME_ICON = {
    "Login / OTP": "lock",
    "Payout / Payment": "credit-card",
    "App Crashes / Bugs": "smartphone",
    "Customer Support": "headphones",
    "Order / Delivery": "package",
    "UI / Usability": "menu",
}


# ============================================================
#  Data
# ============================================================
@st.cache_data
def load_mock_data():
    base = Path("mock_data")
    with open(base / "restaurants.json", encoding="utf-8") as f:
        restaurants = json.load(f)
    with open(base / "menus.json", encoding="utf-8") as f:
        menus = json.load(f)
    with open(base / "insights.json", encoding="utf-8") as f:
        insights = json.load(f)
    return restaurants, menus, insights


@st.cache_data
def load_reviews():
    df = pd.read_csv("reviews_1777101634008808600.csv", encoding="utf-8")
    df["at"] = pd.to_datetime(df["at"])
    df["month"] = df["at"].dt.to_period("M").astype(str)
    df["content_lower"] = df["content"].fillna("").str.lower()
    return df


restaurants, menus, insights_data = load_mock_data()
reviews_df = load_reviews()

partner = next(r for r in restaurants if r["is_partner"])
competitors = [r for r in restaurants if not r["is_partner"]]


def partner_kicker():
    return (
        f'<span><b>{partner["name"]}</b></span>'
        f'<span class="dot">●</span>'
        f'<span>{partner["area"]}</span>'
        f'<span class="dot">●</span>'
        f'<span class="chip">{icon("star", 12)} {partner["rating"]}</span>'
    )


# ============================================================
#  Sidebar
# ============================================================
monogram = "".join([w[0] for w in partner["name"].split()[:2]]).upper()

st.sidebar.markdown(
    f'<div style="text-align:center; padding: 10px 0 0;">'
    f'<div class="sb-wordmark">Menu<span class="accent">GPT</span></div>'
    f'<div class="sb-wordmark-rule"></div>'
    f'<div class="sb-tag">AI Restaurant Strategist</div>'
    f'</div>'
    f'<div class="sb-brand">'
    f'<div class="sb-monogram">{monogram}</div>'
    f'<div>'
    f'<div class="name">{partner["name"]}</div>'
    f'<div class="meta">{partner["area"]}<br>{", ".join(partner["cuisine"])}</div>'
    f'<span class="rating-chip">{icon("star", 11)} {partner["rating"]} · {partner["total_ratings"]} ratings</span>'
    f'</div>'
    f'</div>'
    f'<div class="sb-section-label">Workspace</div>',
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Market Intelligence",
        "Menu Optimizer",
        "Listing Score",
        "Track Changes",
        "Review Insights",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown(
    '<div class="sb-foot">Powered by Swiggy MCP · Claude AI<br>Demo build · simulated data</div>',
    unsafe_allow_html=True,
)


# ============================================================
#  PAGE: Dashboard
# ============================================================
if page == "Dashboard":
    html(hero_band("Overview · Today", "Your restaurant at a glance", partner_kicker()))

    # KPIs first — at-a-glance
    html(
        kpi_row([
            ("Search Rank", f"#{partner['search_rank']}", "−4 from last month", "down", "search"),
            ("Rating", f"{partner['rating']}", "+0.2", "up", "star"),
            ("Monthly Orders", f"{partner['monthly_orders']}", "+50%", "up", "trending-up"),
            ("Menu Items", f"{partner['menu_item_count']}", "+2", "up", "list"),
        ])
    )

    # Punchline directly below KPIs — what to do now
    html(
        diagnosis(
            "Diagnosis",
            "Your gap vs top performers is listing quality, not food quality.",
            f"Meghana Foods captures 14× your order volume with 47 items and 93% photos. "
            f"You sit at {partner['menu_item_count']} items, {partner['photo_count']} photos. "
            f"Move first on photos and combos.",
            cta_text="Open Menu Optimizer",
            icon_name="target",
        )
    )

    # Then evidence: comparison + scatter side-by-side
    col_left, col_right = st.columns([1, 1])

    with col_left:
        html(section_hdr("You vs Area Average"))

        comp_ratings = [r["rating"] for r in competitors]
        comp_items = [r["menu_item_count"] for r in competitors]
        comp_photos = [r["photo_count"] for r in competitors]
        comp_delivery = [r["delivery_time_min"] for r in competitors]

        cmp_rows = [
            ("Rating", partner["rating"], round(sum(comp_ratings) / len(comp_ratings), 1), 5.0),
            ("Menu Items", partner["menu_item_count"], round(sum(comp_items) / len(comp_items)), 60),
            ("Photos", partner["photo_count"], round(sum(comp_photos) / len(comp_photos)), 60),
            ("Delivery (min)", partner["delivery_time_min"], round(sum(comp_delivery) / len(comp_delivery)), 60),
        ]

        head_html = (
            '<div class="cmp-head">'
            '<span></span>'
            '<span class="leg"><span class="cmp-dot you"></span>You</span>'
            '<span class="leg"><span class="cmp-dot them"></span>Area Avg</span>'
            '</div>'
        )
        rows_html = ""
        for label, you, them, mx in cmp_rows:
            you_pct = max(8, min(100, (you / mx) * 100))
            them_pct = max(8, min(100, (them / mx) * 100))
            rows_html += (
                f'<div class="cmp-row">'
                f'<div class="label">{label}</div>'
                f'<div class="cmp-bar"><div class="fill you" style="width:{you_pct}%"></div><div class="val">{you}</div></div>'
                f'<div class="cmp-bar"><div class="fill them" style="width:{them_pct}%"></div><div class="val">{them}</div></div>'
                f'</div>'
            )
        html(f'<div class="cmp">{head_html}{rows_html}</div>')

    with col_right:
        html(section_hdr("Competitor Landscape"))
        comp_df = pd.DataFrame(competitors)
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=comp_df["rating"], y=comp_df["monthly_orders"],
                mode="markers+text",
                marker=dict(
                    size=[max(10, mi / 3) for mi in comp_df["menu_item_count"]],
                    color=CHARCOAL, opacity=0.55,
                    line=dict(width=1, color=WHITE),
                ),
                text=comp_df["name"],
                textposition="top center",
                textfont=dict(size=9, color=GRAY_400, family="Hanken Grotesk"),
                hovertext=[
                    f"{n}<br>★ {r}<br>{o:,} orders<br>{m} items"
                    for n, r, o, m in zip(comp_df["name"], comp_df["rating"],
                                          comp_df["monthly_orders"], comp_df["menu_item_count"])
                ],
                hoverinfo="text", name="",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[partner["rating"]], y=[partner["monthly_orders"]],
                mode="markers+text",
                marker=dict(size=22, color=ORANGE, symbol="star",
                            line=dict(width=3, color=WHITE)),
                text=["YOU"], textposition="top center",
                textfont=dict(color=ORANGE_DARK, size=12, family="Bricolage Grotesque"),
                name="",
            )
        )
        plotly_defaults(fig, 320)
        fig.update_layout(showlegend=False,
                          xaxis_title="Rating →",
                          yaxis_title="Monthly Orders →")
        st.plotly_chart(fig, use_container_width=True)


# ============================================================
#  PAGE: Market Intelligence
# ============================================================
elif page == "Market Intelligence":
    html(hero_band("Market Intelligence", "Koramangala biryani segment",
                   '<span>10 restaurants tracked</span><span class="dot">●</span>'
                   '<span>updated daily</span>'))

    # Quick segment KPIs at the top
    html(
        kpi_row([
            ("Restaurants in Segment", "10", "tracked", "flat", "users"),
            ("Median Price", "₹239", "for 1 biryani", "flat", "tag"),
            ("Your Rank", f"#{partner['search_rank']} / 10",
             "by orders", "down", "trending-down"),
            ("Opportunities", f"{len(insights_data['market_trends']['insights'])}",
             "AI-flagged", "flat", "zap"),
        ])
    )

    # Punchline
    trends = insights_data["market_trends"]
    html(
        diagnosis(
            "Top Signal",
            "Combo meals are table stakes here — and you have zero.",
            "80% of 4★+ restaurants in Koramangala lead with combo sections. "
            "Three combos at ₹249 / ₹449 / ₹899 close the most expensive gap fastest.",
            cta_text="See all signals",
            icon_name="zap",
        )
    )

    # Insights + price chart side-by-side (above the fold)
    col_l, col_r = st.columns([1, 1.05])
    icon_for_type = {"critical": "alert-triangle", "warning": "alert-circle", "success": "check-circle"}
    with col_l:
        html(section_hdr("Required Actions"))
        ins_html = ""
        for ins in trends["insights"]:
            ins_html += insight(
                icon_for_type.get(ins["type"], "alert-circle"),
                ins["title"],
                ins["detail"],
                "Apply",
                severity=ins["type"],
            )
        html(ins_html)

    with col_r:
        html(section_hdr("Chicken Biryani · Price Positioning"))
        biryani_prices = {
            "Mani's Dum Biryani": 199, "Ammi's Biryani": 219,
            "Meghana Foods": 239, "The Biryani Pot": 239,
            "Paradise Biryani": 249, "HB House": 259,
            "Behrouz Biryani": 289, "Spice Kitchen (You)": 299,
        }
        price_df = pd.DataFrame(list(biryani_prices.items()),
                                 columns=["Restaurant", "Price"]).sort_values("Price")
        colors = [ORANGE if "You" in r else CHARCOAL for r in price_df["Restaurant"]]
        opac = [1.0 if "You" in r else 0.55 for r in price_df["Restaurant"]]

        fig = go.Figure(go.Bar(
            x=price_df["Restaurant"], y=price_df["Price"],
            marker=dict(color=colors, opacity=opac, line=dict(color=WHITE, width=1)),
            text=price_df["Price"].apply(lambda p: f"₹{p}"),
            textposition="outside",
            textfont=dict(family="JetBrains Mono", color=CHARCOAL, size=11),
            name="",
        ))
        fig.add_hline(y=239, line_dash="dot", line_color=GRAY_400,
                      annotation_text="Median ₹239",
                      annotation_font_color=GRAY_400,
                      annotation_font_family="JetBrains Mono")
        plotly_defaults(fig, 360)
        fig.update_layout(yaxis_title="Price (₹)", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    # Opportunity map full width
    html(section_hdr("Opportunity Map · lower index = more white space"))
    sat = pd.DataFrame({
        "Cuisine": ["Biryani", "North Indian", "Chinese", "South Indian",
                    "Mughlai", "Tandoor", "Kebabs", "Cafe"],
        "Restaurants": [8, 5, 3, 2, 2, 2, 2, 1],
        "Searches": [12000, 8500, 6000, 4500, 3000, 2500, 2000, 3500],
    })
    sat["Index"] = (sat["Restaurants"] / sat["Searches"] * 1000).round(2)
    sat = sat.sort_values("Index")
    bar_colors = [GREEN_BRIGHT if v < 0.5 else AMBER if v < 0.7 else RED for v in sat["Index"]]
    fig = go.Figure(go.Bar(
        x=sat["Cuisine"], y=sat["Index"],
        marker=dict(color=bar_colors, opacity=0.85, line=dict(color=WHITE, width=1)),
        text=sat["Index"], textposition="outside",
        textfont=dict(family="JetBrains Mono", size=11), name="",
    ))
    plotly_defaults(fig, 300)
    fig.update_layout(yaxis_title="Competition Index", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)


# ============================================================
#  PAGE: Menu Optimizer
# ============================================================
elif page == "Menu Optimizer":
    html(hero_band("Menu Optimizer", "Side-by-side with the competition",
                   '<span>Spot every missing photo, description, and combo</span>'))

    partner_menu = menus["partner_001"]

    # Stat strip first
    p_total = sum(len(c["items"]) for c in partner_menu["categories"])
    p_photos = sum(1 for c in partner_menu["categories"] for it in c["items"] if it.get("has_photo"))
    p_desc = sum(1 for c in partner_menu["categories"] for it in c["items"] if it.get("description"))

    # Compute top-competitor benchmark
    bench = {"items": 47, "photos_pct": 93, "desc_pct": 100}

    html(
        kpi_row([
            ("Items", f"{p_total}", f"vs {bench['items']} top competitor", "down", "list"),
            ("With Photo", f"{p_photos*100//p_total}%", f"vs {bench['photos_pct']}%", "down", "image"),
            ("With Description", f"{p_desc*100//p_total}%", f"vs {bench['desc_pct']}%", "down", "type"),
            ("Bestseller Tags", "0", "tag your top 3", "down", "tag"),
        ])
    )

    html(
        diagnosis(
            "Quickest Win",
            "Add photos to all 12 items + tag bestsellers → +20–30% expected order lift.",
            "Photos are the highest-leverage edit. After that: 3 combo meals, then descriptions everywhere.",
            cta_text="See the 5-step plan",
            icon_name="zap",
        )
    )

    comp_options = {k: v["restaurant"] for k, v in menus.items() if k != "partner_001"}
    selected_comp = st.selectbox("Compare with", list(comp_options.values()))
    comp_id = [k for k, v in comp_options.items() if v == selected_comp][0]
    comp_menu = menus[comp_id]

    def render_menu_list(menu_data, label_html):
        items_html = ""
        total = photos = descs = 0
        for cat in menu_data["categories"]:
            for item in cat["items"]:
                total += 1
                has_photo = bool(item.get("has_photo"))
                has_desc = bool(item.get("description"))
                if has_photo: photos += 1
                if has_desc: descs += 1
                ph_cls = "ph on" if has_photo else "ph"
                ph_glyph = icon("image", 18, "currentColor")
                photo_pill = ('<span class="pill has">photo</span>' if has_photo
                              else '<span class="pill miss">no photo</span>')
                desc_pill = ('<span class="pill has">desc</span>' if has_desc
                             else '<span class="pill miss">no desc</span>')
                items_html += (
                    f'<div class="menu-row">'
                    f'<div class="{ph_cls}">{ph_glyph}</div>'
                    f'<div>'
                    f'<div class="nm">{item["name"]}</div>'
                    f'<div class="meta"><span class="pill">{cat["name"]}</span>{photo_pill}{desc_pill}</div>'
                    f'</div>'
                    f'<div class="price">₹{item["price"]}</div>'
                    f'</div>'
                )
        photo_pct = (photos * 100 // total) if total else 0
        desc_pct = (descs * 100 // total) if total else 0
        chips = (
            f'<div class="stat-chips">'
            f'<div class="stat-chip"><b>{total}</b> items</div>'
            f'<div class="stat-chip"><b>{photo_pct}%</b> photos</div>'
            f'<div class="stat-chip"><b>{desc_pct}%</b> descriptions</div>'
            f'</div>'
        )
        return (
            f'<h5 style="margin:6px 0 8px">{label_html}</h5>'
            f'<div class="menu-list">{items_html}</div>{chips}'
        )

    col1, col2 = st.columns(2)
    with col1:
        html(render_menu_list(
            partner_menu,
            f'{partner_menu["restaurant"]} <span style="color:{ORANGE}; font-weight:700">· You</span>',
        ))
    with col2:
        html(render_menu_list(comp_menu, comp_menu["restaurant"]))

    # Head-to-head + AI recs side-by-side
    col_a, col_b = st.columns([1.05, 1])
    with col_a:
        html(section_hdr("Head to Head"))
        comparison = insights_data["menu_comparison"]
        comp_tbl = pd.DataFrame(comparison["comparison_points"])
        comp_tbl.columns = ["Aspect", partner_menu["restaurant"], "Top Competitor", "Verdict"]
        st.dataframe(comp_tbl, use_container_width=True, hide_index=True, height=300)

        partner_cats = {c["name"] for c in partner_menu["categories"]}
        comp_cats = {c["name"] for c in comp_menu["categories"]}
        missing = comp_cats - partner_cats
        if missing:
            html(insight(
                "list", "Missing categories",
                f"{selected_comp} has categories you don't: <b>{', '.join(missing)}</b>",
                "Add", severity="warning",
            ))

    with col_b:
        html(section_hdr("AI · Five Moves This Week"))
        recs = [
            ("01", "Add a <b>Bestsellers</b> section — feature your top 3 items at the top of the menu."),
            ("02", "Create <b>3 combo meals</b> — Solo (₹249), Couple (₹449), Family (₹899)."),
            ("03", "Rename items — 'Chicken Biryani' → '<b>Spice Kitchen Smoky Chicken Dum Biryani</b>'."),
            ("04", "Add descriptions to <b>every</b> item — cooking method, spice level, serving size."),
            ("05", "Add a <b>Budget Meals</b> section — Mini Biryani at ₹129 captures price-sensitive demand."),
        ]
        tl = '<div class="card"><div class="tl">'
        for n, body in recs:
            tl += f'<div class="tl-item"><div class="num">STEP {n}</div><div class="body">{body}</div></div>'
        tl += "</div></div>"
        html(tl)


# ============================================================
#  PAGE: Listing Score
# ============================================================
elif page == "Listing Score":
    opt = insights_data["listing_optimization"]
    score = opt["overall_score"]
    ring_color = RED if score < 40 else AMBER if score < 70 else GREEN_BRIGHT

    html(hero_band("Listing Score", "Optimization scorecard",
                   '<span>Every 10 points ≈ 15% more orders</span>'))

    # Score + diagnosis side-by-side
    col1, col2 = st.columns([1, 2])
    with col1:
        deg = int((score / 100) * 360)
        html(
            f'<div class="score-ring" style="background: conic-gradient({ring_color} 0deg, '
            f'{ring_color} {deg}deg, {GRAY_100} {deg}deg, {GRAY_100} 360deg);">'
            f'<div class="inner">'
            f'<div class="num" style="color:{ring_color}">{score}</div>'
            f'<div class="lbl">out of 100</div>'
            f'</div></div>'
        )
    with col2:
        worst = sorted(opt["categories"], key=lambda c: c["score"])[:3]
        worst_names = ", ".join(c["name"] for c in worst)
        html(
            diagnosis(
                "Where you stand",
                f"Score {score}/100 — top restaurants in Koramangala score 75–90.",
                f"Biggest gaps: <b>{worst_names}</b>. All three are fixable in days, not weeks.",
                cta_text="Fix the lowest first",
                icon_name="target",
            )
        )

    # Category breakdown + Before/After side-by-side
    col_a, col_b = st.columns([1.1, 1])

    with col_a:
        html(section_hdr("Category breakdown"))
        seg_html = '<div class="card">'
        for cat in opt["categories"]:
            pct = cat["score"]
            cells_filled = round(pct / 10)
            cells_html = "".join(
                f'<div class="seg-cell{" on" if i < cells_filled else ""}"></div>'
                for i in range(10)
            )
            seg_html += (
                f'<div class="seg-row">'
                f'<div class="seg-head">'
                f'<span class="nm">{cat["name"]}</span>'
                f'<span class="vl">{pct}/{cat["max"]}</span>'
                f'</div>'
                f'<div class="seg-bar">{cells_html}</div>'
                f'<div class="seg-detail">{cat["detail"]}</div>'
                f'<div class="seg-tip">{icon("arrow-right", 12, ORANGE_DARK)} {cat["recommendation"]}</div>'
                f'</div>'
            )
        seg_html += "</div>"
        html(seg_html)

    with col_b:
        html(section_hdr("Before & After"))
        html(
            f'<div class="listing-card bad" style="margin-bottom:12px">'
            f'<div class="photo-ph">No Photo</div>'
            f'<span class="badge badge-miss">{icon("alert-circle", 12)} Before</span>'
            f'<p style="font-weight:700; font-size:1rem; margin:8px 0 4px; '
            f'font-family: \'Bricolage Grotesque\', sans-serif">Chicken Biryani</p>'
            f'<p style="color:{GRAY_400}; font-family:\'JetBrains Mono\', monospace; '
            f'font-size:0.82rem; margin:0">₹299</p>'
            f'<p style="color:{GRAY_500}; font-style:italic; margin-top:8px; font-size:0.84rem">'
            f'No photo · No description · No bestseller tag</p>'
            f'</div>'
        )
        html(
            f'<div class="listing-card good">'
            f'<div class="photo-ph">{icon("image", 22, "white")}</div>'
            f'<span class="badge badge-best">{icon("award", 12)} Bestseller</span>'
            f'<p style="font-weight:700; font-size:1rem; margin:8px 0 4px; '
            f'font-family: \'Bricolage Grotesque\', sans-serif">'
            f"Spice Kitchen's Smoky Chicken Dum Biryani</p>"
            f'<p style="color:{GREEN}; font-family:\'JetBrains Mono\', monospace; '
            f'font-size:0.82rem; margin:0; font-weight:600">₹249 · was ₹299</p>'
            f'<p style="color:{GRAY_500}; margin-top:8px; font-size:0.86rem; line-height:1.5">'
            f'Slow-cooked Hyderabadi-style dum biryani with tender chicken, '
            f'aromatic basmati rice, and our house-special smoky masala. Serves 1.</p>'
            f'</div>'
        )


# ============================================================
#  PAGE: Track Changes
# ============================================================
elif page == "Track Changes":
    tracking = insights_data["change_tracking"]
    snapshots = tracking["snapshots"]
    imp = tracking["total_improvement"]

    html(hero_band("Track Changes", "Growth timeline",
                   f'<span>{len(snapshots)} snapshots · what you changed and what it moved</span>'))

    html(
        kpi_row([
            ("Search Rank", f"#{imp['search_rank']['to']}",
             imp["search_rank"]["change"], "up", "search"),
            ("Monthly Orders", f"{imp['monthly_orders']['to']}",
             imp["monthly_orders"]["change"], "up", "trending-up"),
            ("Avg Order Value", f"₹{imp['avg_order_value']['to']}",
             imp["avg_order_value"]["change"], "up", "rupee"),
            ("Est. Revenue", f"₹{imp['estimated_monthly_revenue']['to']:,}",
             imp["estimated_monthly_revenue"]["change"], "up", "award"),
        ])
    )

    html(
        diagnosis(
            "Trajectory",
            f"Rank moved from #{imp['search_rank']['from']} to #{imp['search_rank']['to']} in {len(snapshots)} snapshots.",
            f"Revenue is up {imp['estimated_monthly_revenue']['change']} since you started. "
            f"Orders are compounding — every snapshot stacks gains from the previous one.",
            cta_text="Review next experiments",
            icon_name="trending-up",
        )
    )

    snap_df = pd.DataFrame(snapshots)

    col_l, col_r = st.columns([1.1, 1])
    with col_l:
        html(section_hdr("Orders & AOV"))
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=snap_df["date"], y=snap_df["monthly_orders"],
            mode="lines+markers", name="Orders",
            line=dict(color=ORANGE, width=3, shape="spline"),
            marker=dict(size=8, color=ORANGE, line=dict(color=WHITE, width=2)),
            fill="tozeroy", fillcolor="rgba(252,128,25,0.10)",
        ))
        fig.add_trace(go.Scatter(
            x=snap_df["date"], y=snap_df["avg_order_value"],
            mode="lines+markers", name="AOV (₹)",
            line=dict(color=CHARCOAL, width=2, dash="dot"),
            marker=dict(size=6, color=CHARCOAL),
            yaxis="y2",
        ))
        plotly_defaults(fig, 320)
        fig.update_layout(
            yaxis=dict(title="Orders"),
            yaxis2=dict(title="AOV (₹)", overlaying="y", side="right"),
            legend=dict(orientation="h", y=1.14, font=dict(family="JetBrains Mono", size=11)),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        html(section_hdr("Search rank · climbing"))
        fig2 = go.Figure(go.Scatter(
            x=snap_df["date"], y=snap_df["search_rank"],
            mode="lines+markers+text",
            text=[f"#{r}" for r in snap_df["search_rank"]],
            textposition="top center",
            textfont=dict(size=11, color=ORANGE_DARK, family="JetBrains Mono"),
            line=dict(color=ORANGE, width=3, shape="spline"),
            marker=dict(size=10, color=ORANGE, line=dict(color=WHITE, width=2)),
            fill="tozeroy", fillcolor="rgba(252,128,25,0.08)",
            name="",
        ))
        fig2.add_hrect(y0=0.5, y1=5.5, fillcolor=GREEN_BRIGHT, opacity=0.06,
                       line_width=0,
                       annotation_text="Top 5", annotation_position="top left",
                       annotation_font=dict(family="JetBrains Mono", color=GREEN, size=10))
        plotly_defaults(fig2, 320)
        fig2.update_layout(yaxis=dict(autorange="reversed", title="Rank"), xaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)

    html(section_hdr("Change log"))
    for snap in snapshots:
        if snap["events"]:
            with st.expander(
                f"{snap['date']}  ·  Rank #{snap['search_rank']}  |  {snap['monthly_orders']} orders"
            ):
                for ev in snap["events"]:
                    st.markdown(f"- **{ev['action']}**  →  {ev['impact']}")


# ============================================================
#  PAGE: Review Insights
# ============================================================
elif page == "Review Insights":
    html(hero_band(
        "Review Insights · Voice of the partner",
        "12,700 real Swiggy Partner App reviews",
        '<span>Google Play Store</span><span class="dot">●</span>'
        '<span>2015 – 2026</span><span class="dot">●</span>'
        '<span>real data, not simulated</span>'
    ))

    avg = reviews_df["score"].mean()
    neg_pct = (reviews_df["score"] <= 2).mean() * 100
    span_yrs = (reviews_df["at"].max() - reviews_df["at"].min()).days // 365
    span = f"{reviews_df['at'].min().year}–{reviews_df['at'].max().year}"

    html(
        kpi_row([
            ("Total Reviews", f"{len(reviews_df):,}", "Google Play", "flat", "users"),
            ("Avg Rating", f"{avg:.2f}", "of 5.0", "down", "star"),
            ("% Negative", f"{neg_pct:.0f}%", "1–2 star", "down", "thumbs-down"),
            ("Span", span, f"{span_yrs}+ years", "flat", "refresh"),
        ])
    )

    # Compute churn first so the punchline can use it
    churn_phrases = {
        '"Never again" / "Worst ever"':
            ("alert-triangle", ["never again", "worst ever", "worst app ever", "total waste"]),
        "Warning others not to join":
            ("shield", ["don't join", "don't register", "stay away", "beware", "fraud", "scam"]),
        "Comparing unfavorably":
            ("balance", ["zomato is better", "better than swiggy", "compared to zomato"]),
        "Actively switching":
            ("log-out", ["switch to zomato", "shifting to zomato", "move to zomato", "left swiggy"]),
    }
    churn_cards = []
    churn_total = 0
    for sig, (icn, phrases) in churn_phrases.items():
        pat = "|".join(re.escape(p) for p in phrases)
        mask = reviews_df["content_lower"].str.contains(pat, regex=True)
        m = reviews_df[mask]
        churn_total += len(m)
        churn_cards.append((sig, icn, len(m), int(m["thumbsUpCount"].sum())))
    churn_cards.sort(key=lambda x: x[3], reverse=True)
    churn_pct = churn_total * 100 // len(reviews_df)

    # Punchline — the single most important finding
    html(
        diagnosis(
            "Voice of the partner",
            f"{churn_total:,} reviews ({churn_pct}%) carry active churn signals.",
            "Partners feel powerless — they can't see competition, can't optimize listings, "
            "can't track what works. MenuGPT is the answer to exactly this.",
            cta_text="See the breakdown",
            icon_name="user-x",
        )
    )

    # Distribution + YoY side-by-side
    col1, col2 = st.columns(2)
    with col1:
        html(section_hdr("Rating Distribution"))
        rating_counts = reviews_df["score"].value_counts().sort_index()
        bar_colors = [RED, "#e85a48", AMBER, "#9ec05a", GREEN_BRIGHT]
        fig = go.Figure(go.Bar(
            x=rating_counts.index, y=rating_counts.values,
            marker=dict(color=bar_colors, opacity=0.9, line=dict(color=WHITE, width=1)),
            text=[f"{v:,}" for v in rating_counts.values],
            textposition="outside",
            textfont=dict(family="JetBrains Mono", size=11),
            name="",
        ))
        plotly_defaults(fig, 280)
        fig.update_layout(xaxis_title="Stars", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        html(section_hdr("Year-over-year trend"))
        rdf = reviews_df.copy()
        rdf["year"] = rdf["at"].dt.year
        yearly = (rdf.groupby("year")
                     .agg(avg_rating=("score", "mean"), count=("score", "count"))
                     .reset_index())
        yearly = yearly[yearly["count"] >= 10]
        fig = go.Figure(go.Scatter(
            x=yearly["year"], y=yearly["avg_rating"],
            mode="lines+markers",
            line=dict(color=ORANGE, width=3, shape="spline"),
            marker=dict(size=8, color=ORANGE, line=dict(color=WHITE, width=2)),
            fill="tozeroy", fillcolor="rgba(252,128,25,0.08)",
            name="",
        ))
        fig.add_hline(y=3.0, line_dash="dot", line_color=RED,
                      annotation_text="Critical threshold",
                      annotation_font_color=RED,
                      annotation_font_family="JetBrains Mono")
        plotly_defaults(fig, 280)
        fig.update_layout(xaxis_title="Year", yaxis_title="Avg Rating")
        st.plotly_chart(fig, use_container_width=True)

    # Themes + Zomato side-by-side
    THEMES = {
        "Login / OTP": ["login", "otp", "log in", "sign in", "can't login", "unable to login"],
        "Payout / Payment": ["payout", "payment", "money", "deduction", "deducted",
                             "commission", "charges", "settlement", "earning"],
        "App Crashes / Bugs": ["crash", "hang", "freeze", "bug", "slow", "lag",
                               "not working", "not responding", "loading", "error", "stuck"],
        "Customer Support": ["support", "customer care", "helpline", "no response",
                             "ticket", "complaint", "resolve", "poc", "team"],
        "Order / Delivery": ["order", "delivery", "cancel", "cancelled", "delayed",
                             "late", "wrong order", "missing"],
        "UI / Usability": ["difficult", "confusing", "ui", "interface", "complicated",
                           "user friendly", "menu", "navigate"],
    }
    theme_data = []
    for theme, kws in THEMES.items():
        pat = "|".join(re.escape(k) for k in kws)
        mask = reviews_df["content_lower"].str.contains(pat, regex=True)
        m = reviews_df[mask]
        neg_m = m[m["score"] <= 2]
        theme_data.append({
            "Theme": theme, "Mentions": len(m), "Negative": len(neg_m),
            "Avg Rating": round(m["score"].mean(), 2) if len(m) else 0,
            "Total Upvotes": int(neg_m["thumbsUpCount"].sum()),
        })
    theme_df = pd.DataFrame(theme_data).sort_values("Total Upvotes", ascending=False)

    html(section_hdr("Pain points · ranked by upvotes on negative reviews"))
    fig = go.Figure(go.Bar(
        x=theme_df["Theme"], y=theme_df["Total Upvotes"],
        marker=dict(
            color=[ORANGE if i == 0 else CHARCOAL for i in range(len(theme_df))],
            opacity=[1.0 if i == 0 else 0.55 for i in range(len(theme_df))],
            line=dict(color=WHITE, width=1),
        ),
        text=[f"{v:,}" for v in theme_df["Total Upvotes"]],
        textposition="outside",
        textfont=dict(family="JetBrains Mono", size=11),
        name="",
    ))
    plotly_defaults(fig, 320)
    fig.update_layout(yaxis_title="Upvotes on negative reviews", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    # Zomato critical card + churn list side-by-side
    col_l, col_r = st.columns([1, 1])
    with col_l:
        html(section_hdr("Competitive sentiment"))
        zmask = reviews_df["content_lower"].str.contains("zomato", regex=False)
        zr = reviews_df[zmask]
        zomato_neg = (zr["score"] <= 2).mean() * 100
        html(
            f'<div class="big-stat">'
            f'<div class="num">{zomato_neg:.0f}%</div>'
            f'<div class="body">'
            f'<h4>of Zomato mentions are negative</h4>'
            f'<p>Across <b>{len(zr):,}</b> partner reviews mentioning Zomato. '
            f'Partners compare Swiggy unfavorably on UX, support, and menu management — '
            f'a clear churn-risk signal.</p>'
            f'</div></div>'
        )

    with col_r:
        html(section_hdr("Churn signals"))
        churn_html = ""
        for sig, icn, count, upv in churn_cards:
            churn_html += insight(
                icn, sig,
                f"<b>{count:,}</b> reviews · <b>{upv:,}</b> upvotes from other partners",
                "View",
                severity="critical",
            )
        html(churn_html)

    html(
        ai_callout(
            "Why this matters",
            f"<b>{churn_total:,} reviews ({churn_pct}%)</b> show active churn signals. "
            "The #1 theme: partners feel powerless. <b>MenuGPT</b> addresses this directly with "
            "competitive intelligence, listing optimization, and change tracking."
        )
    )
