# app.py — Katastrofi-Agentti (5G Supply Chain) — EN UI, Analysis before lists

import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

import os, json, time, re
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv

from agents.news_agent import fetch_news
from agents.alerts_agent import fetch_alerts
from core.llm import analyze_texts
from core.scoring import finalize_analysis

# ---------- setup ----------
load_dotenv()
st.set_page_config(page_title="Crisis Agent — 5G Supply Chain", layout="wide")

# Minimal CSS for card layout + badge
st.markdown("""
<style>
.card{padding:1rem;border:1px solid #e6e6e6;border-radius:14px;margin-bottom:12px;}
.card h3{margin:0 0 .25rem 0;font-size:1.05rem}
.meta{font-size:.85rem;color:#777;margin-bottom:.5rem}
.badge{display:inline-block;padding:.15rem .45rem;border-radius:999px;font-size:.75rem;background:#eef;}
</style>
""", unsafe_allow_html=True)

# Utility: pretty cards
import humanize
def render_item_card(it):
    published = ""
    if getattr(it, "published", None):
        try:
            published = humanize.naturaltime(datetime.utcnow() - it.published)
        except Exception:
            try:
                published = it.published.strftime("%Y-%m-%d %H:%M")
            except Exception:
                published = ""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    if getattr(it, "url", None):
        st.markdown(f'### [{it.title}]({it.url})')
    else:
        st.markdown(f"### {it.title}")
    st.markdown(f'<div class="meta">{it.source} · {published}</div>', unsafe_allow_html=True)
    if getattr(it, "summary", None):
        st.caption(it.summary)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------- header ----------
st.title("📡 Crisis Agent — 5G Supply Chain")
st.caption("Prototype: scans telecom/supply-chain news & alerts, summarizes impact, and scores risk for 5G deployments.")

# ---------- search settings ----------
st.subheader("🔎 Search Settings")
colA, colB = st.columns(2)
with colA:
    companies = st.text_input(
        "Companies to monitor (comma-separated):",
        "Nokia, Ericsson, Huawei, ZTE"
    )
with colB:
    geo = st.text_input(
        "Geographic filter (e.g., Finland, EU, China) — leave empty for global:",
        "EU"
    )

keywords_input = st.text_input(
    "Additional keywords (comma-separated):",
    "5g, antenna, radio unit, base station, rf module, chip shortage, export control, sanction, lead time"
)
st.info("Tip: To follow trade war / de-risking topics, try keywords such as: trade war, tariff, de-risking, decoupling, anti-dumping, entity list.")

# ---------- action buttons ----------
col1, col2, col3 = st.columns(3)
with col1:
    fetch_news_btn = st.button("📰 Fetch News")
with col2:
    fetch_alerts_btn = st.button("⚠️ Fetch Alerts")
with col3:
    scan_all_btn = st.button("🚀 Scan All")

# ---------- session state ----------
if "news" not in st.session_state: st.session_state["news"] = []
if "alerts" not in st.session_state: st.session_state["alerts"] = []

def parse_csv_list(s: str):
    return [x.strip() for x in s.split(",") if x.strip()]

# ---------- fetch handlers ----------
if fetch_news_btn or scan_all_btn:
    with st.spinner("Fetching news…"):
        start = time.perf_counter()
        q_keywords = parse_csv_list(keywords_input)
        q_companies = parse_csv_list(companies)
        news = fetch_news(q_keywords, geo=geo.strip() or None, companies=q_companies)
        st.session_state["news"] = news
        st.success(f"News fetched: {len(news)} (took {time.perf_counter()-start:.1f}s)")

if fetch_alerts_btn or scan_all_btn:
    with st.spinner("Fetching alerts…"):
        start = time.perf_counter()
        alerts = fetch_alerts()
        st.session_state["alerts"] = alerts
        st.success(f"Alerts fetched: {len(alerts)} (took {time.perf_counter()-start:.1f}s)")

# ---------- ANALYSIS FIRST ----------
st.markdown("---")
analyze_btn = st.button("🧠 Analyze Impact (LLM)")

def _clean(s: str) -> str:
    if not s: return ""
    try:
        s = s.encode("utf-8","ignore").decode("utf-8","ignore")
    except:
        s = re.sub(r"[^\x00-\x7F]+", " ", s)
    return s[:800]

if analyze_btn:
    texts = []
    # modest cap to keep context small
    for it in (st.session_state["alerts"][:6] + st.session_state["news"][:14]):
        snippet = f"{getattr(it, 'title', '')}. {getattr(it, 'summary', '')}"
        if snippet.strip():
            texts.append(_clean(snippet))

    if not texts:
        st.warning("No data to analyze. Please fetch news or alerts first.")
    else:
        # Fallback if LLM call fails for any reason
        def fallback_analysis(_texts):
            text = " ".join(_texts).lower()
            score = 10
            bumps = [
                ("chip shortage", 50),
                ("component shortage", 40),
                ("export control", 40),
                ("sanction", 40),
                ("factory fire", 60),
                ("port congestion", 35),
                ("supplier insolvency", 45),
                ("lead time", 25),
            ]
            hit = []
            for kw, inc in bumps:
                if kw in text:
                    score = max(score, inc); hit.append(kw)
            level = "HIGH" if score>=70 else "MEDIUM" if score>=40 else "LOW"
            return {"summary":"Fallback analysis: potential supply-chain risks detected.",
                    "risk_score":score,"risk_level":level,"reasons":hit or ["No obvious keywords"]}

        try:
            with st.spinner("Analyzing with LLM…"):
                llm_json = analyze_texts(texts)
        except Exception as e:
            st.warning(f"LLM failed ({type(e).__name__}). Using fallback analysis instead.")
            llm_json = fallback_analysis(texts)

        analysis = finalize_analysis(llm_json)

        # Risk badge (color)
        color = {"LOW":"green","MEDIUM":"orange","HIGH":"red"}.get(analysis.risk_level,"gray")
        st.markdown(
            f"**Risk level:** <span class='badge' "
            f"style='background:{'rgba(0,128,0,.12)' if color=='green' else 'rgba(255,165,0,.18)' if color=='orange' else 'rgba(255,0,0,.12)'};"
            f"color:{color};border:1px solid {color}'>"
            f"{analysis.risk_level} ({analysis.risk_score}/100)</span>",
            unsafe_allow_html=True
        )

        st.write("### Summary")
        st.write(analysis.summary)

        st.write("### Key Reasons / Impact Factors")
        for r in analysis.top_reasons:
            st.write(f"- {r}")

        # Save JSON
        os.makedirs("data", exist_ok=True)
        with open("data/latest_analysis.json","w",encoding="utf-8") as f:
            json.dump({"analysis": llm_json,
                       "counts":{"news":len(st.session_state['news']),
                                 "alerts":len(st.session_state['alerts'])}},
                      f, ensure_ascii=False, indent=2)
        st.success("Saved: data/latest_analysis.json")

# ---------- disclaimer ----------
st.markdown("""
---
⚠️ **Disclaimer**

This prototype aggregates public news feeds and alert sources.  
The accuracy, completeness, legal compliance, and suitability of the information must be independently verified by the user.  
No warranties are provided, and neither the tool nor its creators accept liability for actions taken based on this analysis.
""")

# ---------- lists (after analysis) ----------
# News (with quick filter)
q = st.text_input("🔍 Filter news list (title/summary):", "")
def _match(it, q): 
    t = f"{getattr(it,'title','')} {getattr(it,'summary','')}".lower()
    return q.lower() in t

filtered = [it for it in st.session_state["news"] if not q or _match(it, q)]
st.subheader(f"📰 News ({len(filtered)}/{len(st.session_state['news'])})")
for it in filtered[:20]:
    render_item_card(it)

# Alerts
st.subheader(f"⚠️ Alerts ({len(st.session_state['alerts'])})")
for it in st.session_state["alerts"][:10]:
    render_item_card(it)
