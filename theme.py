"""Visual system for the retail sales dashboard.

The retail dashboard follows the Bank Churn Intelligence visual language:
warm paper canvas, Fraunces display type, IBM Plex Mono telemetry labels, and a
deep-navy hero with gold, teal and rose accents.
"""
from __future__ import annotations

import html
import textwrap

import streamlit as st

# ------------------------------------------------------------------ palette ---
BG = "#FFFFFF"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#F1ECE0"
BORDER = "#E3DACA"
BORDER_SOFT = "#EFE9DD"

INK = "#0B1F3A"
NAVY = "#0B1F3A"
NAVY_LIGHT = "#15324F"
TITLE = "#0B1F3A"
SUBTITLE = "#3B4A5A"
MUTED = "#5F6F80"
FAINT = "#8B98A5"

GOLD = "#B08A2E"
GOLD_BRIGHT = "#D4AF37"
GOLD_SOFT = "#E8D9AE"
TEAL = "#226E62"
TEAL_BRIGHT = "#2E9B88"
TEAL_SOFT = "#D8EAE4"
ROSE = "#B23A3A"
ROSE_BRIGHT = "#D25A4E"
ROSE_SOFT = "#F5DED9"

# Backward-compatible names used by the retail app and chart module.
VIOLET = GOLD
VIOLET_SOFT = GOLD_SOFT
CORAL = ROSE
AMBER = GOLD_BRIGHT
BLUE = "#1F4E79"
GREEN = TEAL_BRIGHT
PINK = ROSE_BRIGHT
ORANGE = ROSE_BRIGHT

DIVISION_COLORS = {
    "Scholar Footwear": GOLD,
    "Femme Footwear": ROSE,
    "Junior Apparel": TEAL,
}

SALES_TYPE_COLORS = {
    "Full Price": NAVY,
    "Promo": GOLD,
    "Markdown Tier 1": TEAL,
    "Markdown Tier 2": ROSE_BRIGHT,
    "Clearance": ROSE,
}

CHANNEL_COLORS = {
    "Online": BLUE,
    "Channel Alpha": GOLD,
    "Channel Beta": TEAL,
    "Channel Gamma": ROSE,
    "Channel Delta": "#7A8B99",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root{
  --bg:#FFFFFF; --surface:#FFFFFF; --surface-alt:#F4F5F7;
  --border:#E3DACA; --border-soft:#EFE9DD;
  --ink:#0B1F3A; --title:#0B1F3A; --subtitle:#3B4A5A;
  --muted:#5F6F80; --faint:#8B98A5;
  --navy:#0B1F3A; --navy-light:#15324F;
  --gold:#B08A2E; --gold-bright:#D4AF37; --gold-soft:#E8D9AE;
  --teal:#226E62; --teal-bright:#2E9B88; --teal-soft:#D8EAE4;
  --rose:#B23A3A; --rose-bright:#D25A4E; --rose-soft:#F5DED9;
  --violet:#B08A2E; --violet-soft:#E8D9AE;
  --coral:#B23A3A; --amber:#D4AF37; --blue:#1F4E79;
  --serif:'Fraunces',Georgia,'Times New Roman',serif;
  --sans:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
  --mono:'IBM Plex Mono','SFMono-Regular',Menlo,monospace;
}

html, body, .stApp, [data-testid="stAppViewContainer"]{
  background-color:var(--bg) !important; color:var(--ink);
}
.stApp{
  background-image:none;
}
[data-testid="stHeader"]{ background:transparent !important; }
#MainMenu, footer, [data-testid="stDecoration"]{ visibility:hidden !important; height:0 !important; }
[data-testid="stToolbar"]{ visibility:visible; }
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"]{ display:none !important; }
.block-container, [data-testid="stMainBlockContainer"]{
  padding-top:1rem; padding-bottom:2.5rem; max-width:1360px;
}
[data-testid="stSidebar"]{ width:310px !important; }

h1,h2,h3,h4{ font-family:var(--sans) !important; color:var(--title); }
p,li,label,span,div,input,button,textarea,td,th{ font-family:var(--sans); }
a{ color:var(--teal); }

/* ---------------------------------------------------------------- sidebar --- */
[data-testid="stSidebar"]{
  background:#FFFFFF !important;
  border-right:1px solid #C4CAD3;
}
[data-testid="stSidebar"] .block-container{ padding-top:.8rem; }
[data-testid="stSidebar"] hr{ border-color:var(--border-soft); margin:.85rem 0; }
[data-testid="stSidebar"] [data-testid="stSidebarNav"]{ padding-top:.1rem; }
[data-testid="stSidebarNav"] a{
  border-radius:9px !important; padding:7px 10px !important;
  transition:background .15s ease;
}
[data-testid="stSidebarNav"] a:hover{ background:var(--surface-alt) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"]{
  background:linear-gradient(90deg, rgba(11,31,58,.10), rgba(11,31,58,.02)) !important;
  box-shadow:inset 3px 0 0 var(--gold);
}
[data-testid="stSidebarNav"] a[aria-current="page"] span{
  color:var(--navy) !important; font-weight:600 !important;
}
[data-testid="stSidebarNav"] span{ font-size:13px !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stRadio label,
section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p{
  font-size:12px !important; color:var(--subtitle) !important;
}

.sidebar-brand{
  display:flex; align-items:center; gap:11px;
  padding:2px 0 17px; border-bottom:1px solid var(--border);
  margin-bottom:15px;
}
.sidebar-mark{
  width:38px; height:38px; border-radius:12px;
  background:linear-gradient(135deg,var(--navy),var(--navy-light));
  color:#F3D98B; display:flex; align-items:center; justify-content:center;
  font-family:var(--serif); font-size:18px; font-weight:600;
  border:1px solid rgba(212,175,55,.4);
  box-shadow:0 8px 18px -12px rgba(11,31,58,.65);
}
.sidebar-name{
  font-family:var(--sans); font-size:16px; font-weight:600;
  color:var(--navy); letter-spacing:-.01em; line-height:1.2;
}
.sidebar-sub{
  font-family:var(--mono); font-size:9px; color:var(--muted);
  letter-spacing:.11em; text-transform:uppercase; margin-top:2px;
}
.sidebar-heading{
  font-family:var(--mono); font-size:9.5px; letter-spacing:.16em;
  text-transform:uppercase; color:#6D28D9; font-weight:600;
  margin:17px 0 6px;
}
.sidebar-note{
  font-size:11.5px; color:#5B6B7B; line-height:1.55; margin-top:4px;
}
.st-key-section_nav{
  display:flex; flex-direction:column; gap:5px;
  margin:1px 0 7px;
}
.st-key-section_nav [data-testid="stVerticalBlock"]{ gap:5px; }
.st-key-section_nav div.stButton > button{
  justify-content:flex-start !important; text-align:left !important;
  min-height:34px; padding:7px 10px !important;
  border:1px solid var(--border) !important; border-radius:9px !important;
  background:var(--surface) !important; color:var(--subtitle) !important;
  font-size:12px !important; font-weight:500 !important; box-shadow:none !important;
}
.st-key-section_nav div.stButton > button > div{
  width:100% !important; justify-content:flex-start !important; gap:8px !important;
}
.st-key-section_nav div.stButton > button:hover{
  background:#F7F3FF !important; border-color:#DED3F8 !important;
  color:#4B3A8F !important;
}
.st-key-section_nav div.stButton > button[kind="primary"]{
  background:linear-gradient(100deg,#6D28D9,#7C3AED) !important;
  border-color:#6D28D9 !important; color:#FFFFFF !important;
  box-shadow:0 8px 18px -14px rgba(109,40,217,.85) !important;
}
.st-key-section_nav div.stButton > button[kind="primary"]:hover{
  background:linear-gradient(100deg,#5B21B6,#6D28D9) !important;
  border-color:#5B21B6 !important; color:#FFFFFF !important;
}
.st-key-section_nav div.stButton > button p{
  text-align:left !important; font-size:12px !important;
}
.sidebar-snapshot{
  border:1px solid var(--border); border-radius:12px; background:var(--surface);
  padding:11px 12px; margin-top:14px;
}
.sidebar-snapshot .k{
  font-family:var(--mono); font-size:8.5px; letter-spacing:.08em;
  text-transform:uppercase; color:var(--faint);
}
.sidebar-snapshot .v{
  font-family:var(--serif); font-size:18px; font-weight:600;
  color:var(--navy); margin-top:1px;
}
section[data-testid="stSidebar"] > div{ padding-top:1.1rem; }
section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
section[data-testid="stSidebar"] div[data-baseweb="input"] > div,
section[data-testid="stSidebar"] div[data-baseweb="base-input"]{
  background:var(--surface) !important;
  border-color:var(--border) !important;
  border-radius:10px !important;
}
[data-testid="stMultiSelect"] [data-tag]{
  background:var(--gold-soft) !important; color:#6B5217 !important;
  border:1px solid #D9C68B !important; border-radius:8px !important;
  font-size:11.5px !important;
}
[data-testid="stMultiSelect"] [data-tag] span{ color:#6B5217 !important; }
[data-testid="stMultiSelect"] [data-tag] button{ color:#8A6A1D !important; }

/* ------------------------------------------------------------------- hero --- */
.bc-hero{
  position:relative; overflow:hidden; border-radius:14px;
  background:#FFFFFF;
  border:1px solid #E4DDF6;
  color:var(--ink); padding:.8rem 1.1rem .75rem;
  box-shadow:0 12px 28px -26px rgba(76,29,149,.24);
  margin-bottom:.65rem;
}
.bc-hero::after{
  content:""; position:absolute; right:-90px; top:-110px; width:340px; height:340px;
  border-radius:50%;
  background:radial-gradient(circle, rgba(109,40,217,.14), transparent 65%);
  pointer-events:none;
}
.bc-hero-top{
  display:flex; justify-content:space-between; align-items:center;
  gap:10px; margin-bottom:7px; position:relative; z-index:1;
}
.bc-eyebrow{
  display:inline-flex; align-items:center; gap:6px;
  font-family:var(--mono); font-size:8.5px; letter-spacing:.14em;
  text-transform:uppercase; color:#6D28D9;
  background:rgba(109,40,217,.07); border:1px solid rgba(109,40,217,.20);
  padding:3px 8px; border-radius:999px;
}
.bc-eyebrow .dot{ width:5px; height:5px; border-radius:50%; background:#6D28D9; }
.bc-hero-meta{
  font-family:var(--mono); font-size:9px; letter-spacing:.06em;
  color:#7B8494; text-transform:uppercase; white-space:nowrap;
}
.bc-hero-main{ display:flex; align-items:center; gap:11px; position:relative; z-index:1; }
.bc-hero-mark{
  flex:0 0 auto; width:40px; height:40px; border-radius:11px;
  display:grid; place-items:center; color:#6D28D9;
  background-color:#F3EEFF;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%236D28D9' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 24h40l-3.5 28h-33z'/%3E%3Cpath d='M22 24a10 10 0 0 1 20 0'/%3E%3Cpath d='M24 38h16M24 45h10'/%3E%3C/svg%3E");
  background-repeat:no-repeat; background-position:center; background-size:24px 24px;
  border:1px solid #DED3F8;
}
.bc-hero-mark svg, .bc-hero-mark img{ width:24px; height:24px; display:block; }
.bc-title{
  font-family:var(--sans) !important; font-weight:600;
  font-size:clamp(1.25rem,1.8vw,1.6rem); line-height:1.08;
  letter-spacing:-.015em; margin:0 0 3px; color:#1B1533;
}
.bc-title em{ font-style:italic; color:#6D28D9; }
.bc-lede{
  margin:0; max-width:100%; color:#5F6F80; font-size:11.5px; line-height:1.45;
}
.bc-hero-pills{ display:flex; flex-wrap:wrap; gap:5px; margin-top:7px; position:relative; z-index:1; }
.bc-hero-pill{
  font-family:var(--mono); font-size:9px; letter-spacing:.04em;
  color:#4B3A8F; background:#F6F2FF;
  border:1px solid #E2D9F7; border-radius:999px; padding:2px 7px;
}
.bc-hero-pill b{ color:#6D28D9; font-weight:600; }

/* Legacy hero classes retained for any cached render. */
.hero{
  position:relative; overflow:hidden; border-radius:18px;
  background:linear-gradient(118deg,#0B1F3A 0%,#102E4A 52%,#134E5E 100%);
  color:#F7F4EC; padding:1.55rem 1.8rem 1.45rem;
  box-shadow:0 18px 40px -26px rgba(11,31,58,.55); margin-bottom:1.1rem;
}
.hero h1{ font-family:var(--serif) !important; color:#FBF8EF !important; }
.hero-kicker{ font-family:var(--mono); color:#F0E3BE; letter-spacing:.18em; text-transform:uppercase; font-size:9.5px; }
.hero-row{ display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; }
.hero-tags{ display:flex; flex-wrap:wrap; gap:7px; }
.hero-tag{ font-family:var(--mono); font-size:10px; color:#DCE7ED; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.14); border-radius:999px; padding:4px 10px; }
.hero-tag b{ color:#F3D98B; }

/* ------------------------------------------------------------------- kpis --- */
.bc-kpis{
  display:grid; grid-template-columns:repeat(var(--cols,6),minmax(0,1fr));
  gap:8px; margin:10px 0 0;
}
@media (max-width:1000px){ .bc-kpis{ grid-template-columns:repeat(3,minmax(0,1fr)) !important; } }
@media (max-width:620px){ .bc-kpis{ grid-template-columns:repeat(2,minmax(0,1fr)) !important; } }
.bc-kpi{
  background:var(--surface);
  border:1px solid color-mix(in srgb,var(--accent) 28%,var(--border));
  border-radius:11px; padding:8px 10px 7px; position:relative; overflow:hidden;
  box-shadow:0 1px 2px rgba(11,31,58,.03);
}
.bc-kpi::before{
  content:""; position:absolute; left:0; top:0; bottom:0; width:3px;
  background:var(--accent,var(--gold));
}
.bc-kpi-label{
  font-family:var(--sans); font-size:8.5px; letter-spacing:.09em;
  text-transform:uppercase; color:color-mix(in srgb,var(--accent) 58%,var(--muted));
  font-weight:600; margin-bottom:3px;
}
.bc-kpi-value{
  font-family:var(--sans); font-size:clamp(16px,1.35vw,20px);
  font-weight:600; color:var(--navy);
  line-height:1.05; letter-spacing:-.02em;
}
.bc-kpi-value small{ font-family:var(--sans); font-size:10px; color:var(--muted); font-weight:500; margin-left:2px; }
.bc-kpi-sub{ font-family:var(--sans); font-size:9.5px; color:var(--muted); margin-top:3px; line-height:1.35; }

/* Legacy KPI classes map onto the bank-churn card. */
.kpi-card{
  background:var(--surface); border:1px solid var(--border); border-radius:13px;
  padding:12px 14px 11px; position:relative; overflow:hidden;
  box-shadow:0 1px 2px rgba(11,31,58,.03), 0 14px 26px -26px rgba(11,31,58,.45);
}
.kpi-card::before{ content:""; position:absolute; left:0; top:0; bottom:0; width:3px; background:var(--accent,var(--gold)); }
.kpi-label{ font-family:var(--mono); font-size:9px; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); font-weight:500; margin-bottom:6px; }
.kpi-value{ font-family:var(--serif); font-size:clamp(20px,1.85vw,27px); font-weight:600; color:var(--navy); line-height:1.05; }
.kpi-sub{ font-size:10.5px; color:var(--muted); margin-top:6px; line-height:1.45; }

/* ---------------------------------------------------------------- sections --- */
.bc-section{ margin:26px 0 8px; }
.bc-kicker, .section-kicker{
  font-family:var(--mono); font-size:9.5px; letter-spacing:.18em;
  text-transform:uppercase; color:var(--gold); font-weight:600; margin-bottom:4px;
}
.bc-section h3, .section-title{
  font-family:var(--sans) !important; font-size:21px; font-weight:600;
  margin:0 0 4px; color:var(--title); letter-spacing:-.01em;
}
.bc-section p, .section-text{ font-size:13px; color:var(--subtitle); margin:0; max-width:940px; line-height:1.6; }

/* --------------------------------------------------------------- insights --- */
.insight, .bc-note{
  background:#FCF8EE; border:1px solid var(--border); border-left:3px solid var(--gold);
  border-radius:10px; padding:11px 14px; font-size:12px; color:var(--subtitle);
  line-height:1.6; margin:10px 0;
}
.insight strong, .bc-note b{ color:var(--navy); }
.mini-pill{
  display:inline-block; font-family:var(--mono); font-size:9px; letter-spacing:.09em;
  text-transform:uppercase; color:#6B5217; background:var(--gold-soft);
  border:1px solid #D9C68B; border-radius:999px; padding:3px 8px;
  margin-left:6px; font-weight:600;
}
.mini-stat{
  padding:2px 2px; margin:0; min-height:82px;
  display:flex; flex-direction:column; justify-content:flex-start;
}
.mini-stat .label{
  font-family:var(--mono); font-size:9px; letter-spacing:.12em;
  text-transform:uppercase; color:var(--muted);
}
.mini-stat .value{
  font-family:var(--serif); font-size:22px; font-weight:600;
  color:var(--navy); margin-top:4px; line-height:1.1;
}
.mini-stat .sub{ font-size:10.5px; color:var(--muted); margin-top:4px; line-height:1.35; }

/* ------------------------------------------------------------------ cards --- */
div[data-testid="stVerticalBlockBorderWrapper"]{
  background:transparent;
  border:1px solid #C4CAD3 !important;
  border-radius:12px !important;
  padding:6px 8px 2px;
  box-shadow:0 14px 30px -24px rgba(11,31,58,.24), 0 2px 5px rgba(11,31,58,.03);
}
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has([data-testid="stPlotlyChart"]){
  background:transparent;
  border:1px solid #C4CAD3 !important;
  border-radius:12px !important;
  padding:6px 8px 2px;
  box-shadow:0 14px 30px -24px rgba(11,31,58,.24), 0 2px 5px rgba(11,31,58,.03);
  height:fit-content;
  align-self:flex-start;
  gap:.35rem;
}
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has([data-testid="stDataFrame"]),
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.mini-stat),
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has([data-testid="stSelectbox"]){
  background:transparent;
  border:1px solid #C4CAD3 !important;
  border-radius:12px !important;
  padding:6px 8px 2px;
  box-shadow:0 14px 30px -24px rgba(11,31,58,.24), 0 2px 5px rgba(11,31,58,.03);
  height:fit-content;
  align-self:flex-start;
  gap:.35rem;
}
.chart-title{
  font-family:var(--sans); font-size:12.5px; font-weight:500;
  color:var(--navy); letter-spacing:-.005em;
}
.chart-sub{
  font-size:11.5px; color:var(--muted);
  margin-top:2px; margin-bottom:5px; line-height:1.45;
}

/* ------------------------------------------------------------------- tabs --- */
[data-baseweb="tab-list"], .stTabs [role="tablist"]{
  gap:4px; background:var(--surface-alt); padding:4px; border-radius:11px;
  border:1px solid var(--border);
}
[data-baseweb="tab"], .stTabs [data-testid="stTab"]{
  border-radius:8px !important; padding:7px 15px !important;
  font-size:12px !important; color:var(--muted) !important;
  font-family:var(--sans) !important; font-weight:500 !important;
}
[data-baseweb="tab"][aria-selected="true"], .stTabs [data-testid="stTab"][aria-selected="true"]{
  background:var(--surface) !important; color:var(--navy) !important;
  box-shadow:0 1px 3px rgba(11,31,58,.10);
}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ display:none; }

/* --------------------------------------------------------------- controls --- */
div.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button{
  border-radius:10px !important; font-weight:600 !important;
  border:1px solid var(--border) !important; background:var(--surface) !important;
  color:var(--navy) !important;
}
div.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"]{
  background:linear-gradient(100deg,#0B1F3A,#173F5C) !important;
  border:1px solid #173F5C !important; color:#F7F0DA !important;
  box-shadow:0 8px 18px -12px rgba(11,31,58,.7);
}
div.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover{
  border-color:var(--gold) !important; color:#FFF !important;
}

/* ---------------------------------------------------------------- tables --- */
[data-testid="stDataFrame"], div[data-testid="stDataFrame"]{
  border:1px solid #C4CAD3 !important; border-radius:11px !important;
  overflow:hidden; background:var(--surface);
}
[data-testid="stExpander"]{
  background:var(--surface); border:1px solid #C4CAD3 !important;
  border-radius:12px !important;
}
[data-testid="stAlert"]{ border-radius:11px; }
[data-testid="stMetric"]{
  background:var(--surface); border:1px solid var(--border); border-radius:12px;
  padding:10px 12px;
}
[data-testid="stMetricLabel"] p{ font-size:11px !important; color:var(--muted) !important; }
[data-testid="stMetricValue"]{ font-family:var(--serif) !important; color:var(--navy) !important; }

/* --------------------------------------------------------------- forecast --- */
.forecast-card{
  position:relative; overflow:hidden; border-radius:16px;
  padding:1.35rem 1.5rem; color:#FFF;
  background:linear-gradient(118deg,#0B1F3A,#173F5C);
  box-shadow:0 16px 34px -22px rgba(11,31,58,.6);
}
.forecast-card.quiet{ background:linear-gradient(118deg,#1B5B51,#2E9B88); }
.forecast-card.steady{ background:linear-gradient(118deg,#0B1F3A,#173F5C); }
.forecast-card.peak{ background:linear-gradient(118deg,#7F2424,#C45145); }
.forecast-label{
  font-family:var(--mono); font-size:9.5px; letter-spacing:.16em;
  text-transform:uppercase; color:rgba(255,255,255,.85);
}
.forecast-value{
  font-family:var(--serif); font-size:46px; font-weight:600; line-height:1.05;
  margin:4px 0 2px; letter-spacing:-.02em;
}
.forecast-date{ font-size:13px; color:rgba(255,255,255,.9); }
.forecast-band{
  display:inline-block; margin-top:12px; background:rgba(255,255,255,.12);
  border:1px solid rgba(255,255,255,.22); border-radius:999px;
  padding:5px 12px; font-family:var(--mono); font-size:10px;
  font-weight:600; letter-spacing:.08em; text-transform:uppercase;
}
.forecast-meta{
  display:flex; flex-wrap:wrap; align-items:center; gap:8px;
  margin-top:12px; font-family:var(--mono); font-size:10.5px;
  color:var(--muted); letter-spacing:.01em;
}
.forecast-meta strong{ color:var(--navy); font-weight:600; }
.forecast-meta-sep{ color:#C4C9D4; }
.band-panel{
  border:1px solid var(--border); border-radius:14px; background:var(--surface);
  padding:15px 17px; margin-top:14px; box-shadow:0 1px 2px rgba(11,31,58,.03);
}
.band-panel-title{
  font-family:var(--serif); font-size:16px; font-weight:600;
  color:var(--navy); letter-spacing:-.01em;
}
.band-panel-sub{
  font-family:var(--mono); font-size:9px; letter-spacing:.12em;
  text-transform:uppercase; color:var(--faint); margin-top:3px;
}
.band-list{ display:flex; flex-direction:column; gap:8px; margin-top:12px; }
.band-row{
  display:grid; grid-template-columns:9px 92px 150px minmax(0,1fr);
  gap:10px; align-items:center; border:1px solid var(--border-soft);
  border-radius:11px; background:#FCFAF5; padding:10px 12px;
}
.band-dot{ width:8px; height:8px; border-radius:999px; background:#CBD5E1; }
.band-row.quiet .band-dot{ background:var(--teal); }
.band-row.steady .band-dot{ background:var(--gold); }
.band-row.peak .band-dot{ background:var(--rose); }
.band-name{ font-family:var(--serif); font-size:13px; font-weight:600; color:var(--navy); }
.band-range{ font-family:var(--mono); font-size:9.5px; color:var(--muted); white-space:nowrap; }
.band-action{ font-size:11.5px; color:var(--muted); line-height:1.45; }
.band-row.quiet.active{ background:var(--teal-soft); border-color:#A9CEC4; }
.band-row.steady.active{ background:#FCF3D9; border-color:#DCC47F; }
.band-row.peak.active{ background:var(--rose-soft); border-color:#E0B4AC; }
.band-row.quiet.active .band-name{ color:#1B5B51; }
.band-row.steady.active .band-name{ color:#6B5217; }
.band-row.peak.active .band-name{ color:#7F2424; }
.band-panel-note{ margin-top:10px; font-size:10.5px; color:var(--faint); }
.demand-callout{
  border-radius:12px; padding:12px 15px; margin-top:12px; font-size:12px;
  line-height:1.55; font-weight:600; border:1px solid var(--border);
  background:#FCF8EE; color:var(--subtitle);
}
.demand-callout.quiet{ background:var(--teal-soft); border-color:#A9CEC4; color:#1B5B51; }
.demand-callout.steady{ background:#FCF3D9; border-color:#DCC47F; color:#6B5217; }
.demand-callout.peak{ background:var(--rose-soft); border-color:#E0B4AC; color:#7F2424; }

/* -------------------------------------------------------------- responsive --- */
@media (max-width:1100px){
  [data-testid="stHorizontalBlock"]{ flex-wrap:wrap !important; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]{
    flex:1 1 100% !important; width:100% !important; min-width:100% !important;
  }
}
@media (max-width:640px){
  .bc-hero{ padding:1.2rem 1.2rem 1.1rem; }
  .bc-hero-main{ gap:12px; align-items:flex-start; }
  .bc-hero-mark{ width:46px; height:46px; }
  .bc-hero-meta{ display:none; }
  .bc-title{ font-size:1.6rem; }
  .band-row{ grid-template-columns:9px 1fr; }
  .band-row .band-range,
  .band-row .band-action{ grid-column:2; }
  .band-row .band-range{ margin-top:2px; }
}
</style>
"""


_HERO_ICON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none"
  stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M12 24h40l-3.5 28h-33z"/>
  <path d="M22 24a10 10 0 0 1 20 0"/>
  <path d="M24 38h16M24 45h10"/>
</svg>
"""


def md(html_text: str) -> None:
    st.html(textwrap.dedent(html_text).strip())


def money(value: float, compact: bool = True, decimals: int = 2) -> str:
    sign = "-" if value < 0 else ""
    v = abs(float(value))
    if compact and v >= 1_000_000:
        return f"{sign}${v / 1_000_000:,.{decimals}f}M"
    if compact and v >= 1_000:
        return f"{sign}${v / 1_000:,.1f}K"
    return f"{sign}${v:,.{decimals}f}"


def number(value: float) -> str:
    return f"{value:,.0f}"


def percent(value: float, decimals: int = 2) -> str:
    return f"{value:,.{decimals}f}%"


def header(
    title: str,
    lede: str,
    *,
    eyebrow: str = "RETAIL INTELLIGENCE · SALES ANALYTICS",
    meta: str = "",
    pills: list[str] | None = None,
) -> None:
    """Render the dark bank-churn-style hero used at the top of the page."""
    pill_html = "".join(f'<span class="bc-hero-pill">{p}</span>' for p in (pills or []))
    md(
        f"""
        <div class="bc-hero">
          <div class="bc-hero-top">
            <span class="bc-eyebrow"><span class="dot"></span>{html.escape(eyebrow)}</span>
            <span class="bc-hero-meta">{html.escape(meta)}</span>
          </div>
          <div class="bc-hero-main">
            <div class="bc-hero-mark">{_HERO_ICON_SVG}</div>
            <div>
              <h1 class="bc-title">{title}</h1>
              <p class="bc-lede">{lede}</p>
            </div>
          </div>
          <div class="bc-hero-pills">{pill_html}</div>
        </div>
        """
    )


def kpi_card(label: str, value: str, sub: str, accent: str) -> str:
    return f"""
    <div class="bc-kpi" style="--accent:{accent}">
      <div class="bc-kpi-label">{html.escape(label)}</div>
      <div class="bc-kpi-value">{value}</div>
      <div class="bc-kpi-sub">{sub}</div>
    </div>
    """


def kpis(items: list[dict], columns: int | None = None) -> None:
    """Render a responsive KPI grid in the bank-churn visual language."""
    cols = columns or len(items)
    cards = "".join(
        kpi_card(
            item["label"],
            item["value"],
            item.get("sub", ""),
            item.get("accent", GOLD),
        )
        for item in items
    )
    md(f'<div class="bc-kpis" style="--cols:{cols}">' + cards + "</div>")


def section(kicker: str, title: str, text: str) -> None:
    # Kept as a no-op because the dashboard uses tab-level context instead of
    # repeated section intros.
    return


def chart_header(title: str, subtitle: str = "") -> None:
    subtitle_html = (
        f'<div class="chart-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    )
    md(f'<div class="chart-title">{html.escape(title)}</div>{subtitle_html}')
