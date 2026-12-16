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
            if summary_resp.status_code == 200:
                data = summary_resp.json()
                thumb = data.get("originalimage") or data.get("thumbnail")
                if thumb and thumb.get("source"):
                    return {
                        "image_url": thumb["source"],
                        "title": data.get("title", title),
                        "caption": data.get("description") or "Wikimedia Commons Reference Visual",
                        "page_url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                    }
    except Exception:
        return None
    return None


def sanitize_svg(raw_svg: str) -> str:
    """Keep only safe SVG markup and strip any script tags or event handlers."""
    if not raw_svg or "<svg" not in raw_svg.lower():
        return ""
    match = re.search(r"<svg[\s\S]*?</svg>", raw_svg, flags=re.IGNORECASE)
    if not match:
        return ""
    svg = match.group(0)
    svg = re.sub(r"<script[\s\S]*?</script>", "", svg, flags=re.IGNORECASE)
    svg = re.sub(r"\son\w+\s*=\s*(['\"]).*?\1", "", svg, flags=re.IGNORECASE)
    return svg


def render_animated_diagram(svg_code: str, diagram_title: str, diagram_caption: str):
    """Render a responsive, animated SVG diagram inside a scoped st.html container."""
    clean_svg = sanitize_svg(svg_code)
    if not clean_svg:
        return

    st.html(
        f"""
        <style>
          @keyframes cosmo-card-in {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
          }}
          @keyframes cosmo-dash-flow {{
            to {{ stroke-dashoffset: -28; }}
          }}
          @keyframes cosmo-node-pulse {{
            0%, 100% {{ transform: scale(1); opacity: 0.92; }}
            50% {{ transform: scale(1.03); opacity: 1; }}
          }}
          .cosmo-diagram-card {{
            border-radius: 16px;
            padding: 16px;
            border: 1px solid rgba(99, 102, 241, 0.32);
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.92), rgba(30, 27, 75, 0.88));
            color: #F8FAFC;
            animation: cosmo-card-in 0.55s ease-out both;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.22);
          }}
          .cosmo-diagram-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
            gap: 8px;
          }}
          .cosmo-diagram-title {{
            font-size: 0.92rem;
            font-weight: 700;
            color: #E0E7FF;
            margin: 0;
          }}
          .cosmo-live-pill {{
            font-size: 0.7rem;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.2);
            color: #7DD3FC;
            border: 1px solid rgba(56, 189, 248, 0.4);
            white-space: nowrap;
          }}
          .cosmo-svg-stage svg {{
            width: 100%;
            height: auto;
            max-height: 290px;
            display: block;
            border-radius: 10px;
          }}
          /* Animate dashed connectors & pulsing elements generated by the model */
          .cosmo-svg-stage svg line[stroke-dasharray],
          .cosmo-svg-stage svg path[stroke-dasharray] {{
            animation: cosmo-dash-flow 1.6s linear infinite;
          }}
          .cosmo-svg-stage svg .pulse {{
            transform-box: fill-box;
            transform-origin: center;
            animation: cosmo-node-pulse 2.4s ease-in-out infinite;
          }}
          .cosmo-diagram-cap {{
            margin: 10px 0 0 0;
            font-size: 0.8rem;
            color: #CBD5E1;
            line-height: 1.4;
          }}
        </style>

        <div class="cosmo-diagram-card">
          <div class="cosmo-diagram-header">
            <p class="cosmo-diagram-title">🎞️ {diagram_title}</p>
            <span class="cosmo-live-pill">● LIVE DIAGRAM</span>
          </div>
          <div class="cosmo-svg-stage">
            {clean_svg}
          </div>
          <p class="cosmo-diagram-cap">{diagram_caption}</p>
        </div>
        """
    )


def render_step_cards(steps: list[dict]):
    """Render responsive, staggered animated step cards."""
    if not steps:
        return

    cards_html = []
    for idx, step in enumerate(steps[:4]):
        delay = idx * 0.12
        icon = step.get("icon", "✨")
        title = step.get("title", f"Step {idx + 1}")
        detail = step.get("detail", "")
        cards_html.append(
            f"""
            <div class="cosmo-step" style="animation-delay: {delay:.2f}s;">
              <div class="cosmo-step-top">
                <span class="cosmo-step-icon">{icon}</span>
                <span class="cosmo-step-num">0{idx + 1}</span>
              </div>
              <div class="cosmo-step-title">{title}</div>
              <div class="cosmo-step-desc">{detail}</div>
            </div>
            """
        )

    st.html(
        f"""
        <style>
          @keyframes cosmo-step-rise {{
            from {{ opacity: 0; transform: translateY(12px) scale(0.98); }}
            to {{ opacity: 1; transform: translateY(0) scale(1); }}
          }}
          .cosmo-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin: 6px 0 4px 0;
          }}
          .cosmo-step {{
            padding: 14px 15px;
            border-radius: 14px;
            border: 1px solid rgba(129, 140, 248, 0.28);
            background: rgba(99, 102, 241, 0.07);
            animation: cosmo-step-rise 0.45s ease-out both;
            transition: transform 0.2s ease, border-color 0.2s ease;
          }}
          .cosmo-step:hover {{
            transform: translateY(-3px);
            border-color: rgba(56, 189, 248, 0.65);
          }}
          .cosmo-step-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
          }}
          .cosmo-step-icon {{
            font-size: 1.25rem;
          }}
          .cosmo-step-num {{
            font-size: 0.72rem;
            font-weight: 700;
            opacity: 0.65;
          }}
          .cosmo-step-title {{
            font-weight: 700;
            font-size: 0.94rem;
            margin-bottom: 4px;
          }}
          .cosmo-step-desc {{
            font-size: 0.84rem;
            opacity: 0.86;
            line-height: 1.42;
          }}
          @media (max-width: 600px) {{
            .cosmo-grid {{
              grid-template-columns: 1fr;
            }}
          }}
        </style>
        <div class="cosmo-grid">
          {''.join(cards_html)}
        </div>
        """
    )


# ---------------------------------------------------------------------------
# 3. Sidebar Configuration
# ---------------------------------------------------------------------------
default_key = get_api_key()

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Groq API Key",
        value=default_key,
        type="password",
        placeholder="gsk_...",
        help="Get a free API key at console.groq.com/keys",
    )

    model_choice = st.selectbox(
        "Groq Free-Tier Model",
        options=[
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
        ],
        index=0,
        help="Active production models supported on Groq's free tier.",
    )

    level = st.radio(
        "Explanation Depth",
        options=["Like I'm 10", "Student / Beginner", "Technical Overview"],
        index=1,
    )

    show_wiki_image = st.toggle("Show Real-World Reference Image", value=True)


# ---------------------------------------------------------------------------
# 4. Topic Input & Interactive Sample Chips
# ---------------------------------------------------------------------------
sample_topic = st.pills(
    "Explore a visual topic",
    options=[
        "How Black Holes Work",
        "How Wi-Fi Sends Data",
        "Photosynthesis",
        "Recursion in Programming",
    ],
    selection_mode="single",
)

if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

if sample_topic and sample_topic != st.session_state.topic_input:
    st.session_state.topic_input = sample_topic

topic = st.text_input(
    "What would you like explained visually?",
    key="topic_input",
    placeholder="e.g., How a CPU executes instructions, Solar eclipses, Blockchain...",
)

col1, col2 = st.columns([3, 1])
with col1:
    go = st.button("Explain Visually", type="primary", width="stretch")
with col2:
    if st.button("Reset", width="stretch"):
        st.session_state.topic_input = ""
        st.rerun()


# ---------------------------------------------------------------------------
# 5. Generate Visual + Text Explanation
# ---------------------------------------------------------------------------
if go:
    clean_key = (api_key or "").strip()
    clean_topic = (topic or "").strip()

    if not clean_key:
        st.error("Please enter your Groq API key in the sidebar (or add GROQ_API_KEY in Streamlit Secrets).")
    elif not clean_topic:
        st.warning("Please enter or pick a topic first.")
    else:
        system_prompt = (
            "You are CosmoExplain AI, a visual educator. Respond ONLY with valid JSON (no markdown fences) "
            "matching this exact schema:\n"
            "{\n"
            '  "summary": "2-3 sentence clear overview tailored to the requested depth.",\n'
            '  "analogy": "One vivid real-world analogy.",\n'
            '  "steps": [\n'
            '    {"icon": "emoji", "title": "Short step title", "detail": "1-2 sentence explanation"}\n'
            "  ],\n"
            '  "diagram_title": "Short title for the visual diagram",\n'
            '  "diagram_caption": "1 sentence explaining what the animated diagram shows",\n'
            '  "svg": "<svg viewBox=\'0 0 600 260\' xmlns=\'http://www.w3.org/2000/svg\'>...</svg>"\n'
            "}\n"
            "Rules for the SVG:\n"
            "- Must use viewBox='0 0 600 260' and self-contained shapes (<rect>, <circle>, <ellipse>, <path>, <line>, <text>).\n"
            "- Use high-contrast colors on a dark background (#38BDF8, #818CF8, #34D399, #FBBF24, #F8FAFC text).\n"
            "- Add stroke-dasharray='6 6' on flow arrows/lines so they animate automatically, and class='pulse' on key focal nodes.\n"
            "- Keep text labels short (1-3 words) so nothing overlaps. Include 3 to 4 steps in 'steps'."
        )

        with st.status("Building animated diagram & explanation...", expanded=True) as status:
            try:
                client = Groq(api_key=clean_key)
                completion = client.chat.completions.create(
                    model=model_choice,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {
                            "role": "user",
                            "content": f"Depth: {level}\nTopic to explain visually: {clean_topic}",
                        },
                    ],
                    temperature=0.5,
                    max_tokens=1600,
                    response_format={"type": "json_object"},
                )

                raw_json = completion.choices[0].message.content or "{}"
                data = json.loads(raw_json)

                wiki_media = fetch_visual_reference(clean_topic) if show_wiki_image else None
                status.update(label="Visual explanation ready!", state="complete", expanded=False)

            except Exception as exc:
                status.update(label="Generation failed", state="error", expanded=True)
                st.error(f"Error: {exc}")
                st.stop()

        # Render Output Card
        with st.container(border=True):
            st.markdown(f"## 🪐 {clean_topic}")
            st.caption(f"Level: **{level}** · Powered by `{model_choice}`")

            # 1. Plain-English Summary + Analogy
            st.write(data.get("summary", ""))
            if data.get("analogy"):
                st.info(f"**Real-World Analogy:** {data['analogy']}")

            # 2. Visual Section: Custom Animated Diagram + Optional Reference Photo
            st.markdown("### 🎨 Visual Breakdown")
            if wiki_media:
                left_vis, right_vis = st.columns([3, 2], vertical_alignment="top")
                with left_vis:
                    render_animated_diagram(
                        data.get("svg", ""),
                        data.get("diagram_title", f"{clean_topic} Diagram"),
                        data.get("diagram_caption", ""),
                    )
                with right_vis:
                    st.image(
                        wiki_media["image_url"],
                        caption=f"{wiki_media['title']} — {wiki_media['caption']}",
                        width="stretch",
                    )
                    if wiki_media.get("page_url"):
                        st.caption(f"[Read more on Wikipedia]({wiki_media['page_url']})")
            else:
                render_animated_diagram(
                    data.get("svg", ""),
                    data.get("diagram_title", f"{clean_topic} Diagram"),
                    data.get("diagram_caption", ""),
                )

            # 3. Animated Step-by-Step Cards
            st.markdown("### 🧩 Step-by-Step Flow")
            render_step_cards(data.get("steps", []))
