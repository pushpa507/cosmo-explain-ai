import json
import os
import re
import requests
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="centered",
)

# ---------------------------------------------------------------------------
# 1. Responsive Animated Hero Header (Scoped CSS inside st.html - zero DOM bugs)
# ---------------------------------------------------------------------------
st.html(
    """
    <style>
      @keyframes cosmo-orbit {
        0% { transform: rotate(0deg) translateX(22px) rotate(0deg); }
        100% { transform: rotate(360deg) translateX(22px) rotate(-360deg); }
      }
      @keyframes cosmo-float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
      }
      @keyframes cosmo-glow {
        0%, 100% { opacity: 0.45; transform: scale(0.95); }
        50% { opacity: 0.95; transform: scale(1.08); }
      }
      @keyframes cosmo-shimmer {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
      }
      .cosmo-banner {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 20px 22px;
        border-radius: 18px;
        border: 1px solid rgba(129, 140, 248, 0.32);
        background: linear-gradient(125deg, rgba(79, 70, 229, 0.16), rgba(14, 165, 233, 0.12), rgba(168, 85, 247, 0.14));
        background-size: 200% 200%;
        animation: cosmo-shimmer 8s ease infinite;
        margin-bottom: 10px;
      }
      .cosmo-planet-box {
        position: relative;
        width: 64px;
        height: 64px;
        flex-shrink: 0;
        display: grid;
        place-items: center;
      }
      .cosmo-halo {
        position: absolute;
        inset: 4px;
        border-radius: 999px;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.55), transparent 70%);
        animation: cosmo-glow 3s ease-in-out infinite;
      }
      .cosmo-planet {
        position: relative;
        animation: cosmo-float 3.4s ease-in-out infinite;
      }
      .cosmo-moon {
        position: absolute;
        width: 9px;
        height: 9px;
        border-radius: 999px;
        background: #FBBF24;
        box-shadow: 0 0 8px #FBBF24;
        animation: cosmo-orbit 4.5s linear infinite;
      }
      .cosmo-heading {
        margin: 0;
        font-size: clamp(1.35rem, 3.2vw, 1.75rem);
        font-weight: 800;
        letter-spacing: -0.02em;
        line-height: 1.2;
      }
      .cosmo-tagline {
        margin: 5px 0 0 0;
        font-size: clamp(0.86rem, 2.1vw, 0.96rem);
        opacity: 0.86;
        line-height: 1.4;
      }
      .cosmo-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 10px;
      }
      .cosmo-badge {
        font-size: 0.74rem;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
        border: 1px solid rgba(129, 140, 248, 0.35);
        background: rgba(99, 102, 241, 0.12);
      }
      @media (max-width: 520px) {
        .cosmo-banner {
          flex-direction: column;
          text-align: center;
          padding: 16px;
          gap: 12px;
        }
        .cosmo-badges {
          justify-content: center;
        }
      }
    </style>

    <div class="cosmo-banner">
      <div class="cosmo-planet-box">
        <div class="cosmo-halo"></div>
        <div class="cosmo-planet">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none" aria-hidden="true">
            <defs>
              <linearGradient id="planetGrad" x1="10" y1="10" x2="38" y2="38" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#38BDF8" />
                <stop offset="100%" stop-color="#6366F1" />
              </linearGradient>
            </defs>
            <circle cx="24" cy="24" r="12" fill="url(#planetGrad)" />
            <ellipse cx="24" cy="24" rx="22" ry="7" transform="rotate(-22 24 24)" stroke="#A78BFA" stroke-width="2.4" />
          </svg>
        </div>
        <div class="cosmo-moon"></div>
      </div>
      <div>
        <h1 class="cosmo-heading">CosmoExplain AI</h1>
        <p class="cosmo-tagline">Turn any complex concept into clear text, live animated diagrams, and visual cards.</p>
        <div class="cosmo-badges">
          <span class="cosmo-badge">⚡ Groq Free Tier</span>
          <span class="cosmo-badge">🎞️ Animated Diagrams</span>
          <span class="cosmo-badge">🖼️ Visual Reference</span>
        </div>
      </div>
    </div>
    """
)


# ---------------------------------------------------------------------------
# 2. Helper Functions (API Key, Wikipedia Reference Image, Safe SVG Sanitizer)
# ---------------------------------------------------------------------------
def get_api_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_visual_reference(query: str) -> dict | None:
    """Fetch a free educational thumbnail + summary from Wikipedia API (no key needed)."""
    headers = {"User-Agent": "CosmoExplainAI/1.0 (educational-streamlit-app)"}
    try:
        search_resp = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": 3,
                "format": "json",
            },
            headers=headers,
            timeout=5,
        )
        results = search_resp.json().get("query", {}).get("search", [])
        for item in results:
            title = item.get("title", "")
            summary_resp = requests.get(
                f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}",
                headers=headers,
                timeout=5,
            )
            if summary_resp.status_code
