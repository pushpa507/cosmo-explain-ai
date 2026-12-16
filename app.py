import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="centered",
)

# Self-contained visual header with smooth CSS keyframe animation (no global Streamlit overrides)
st.html(
    """
    <style>
      @keyframes cosmo-float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-5px) rotate(6deg); }
      }
      @keyframes cosmo-pulse {
        0%, 100% { opacity: 0.55; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.08); }
      }
      .cosmo-hero {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 18px 20px;
        border-radius: 16px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.12), rgba(14, 165, 233, 0.08));
        margin-bottom: 12px;
      }
      .cosmo-orb-wrap {
        position: relative;
        width: 56px;
        height: 56px;
        flex-shrink: 0;
        display: grid;
        place-items: center;
      }
      .cosmo-glow {
        position: absolute;
        inset: 2px;
        border-radius: 999px;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.45), transparent 70%);
        animation: cosmo-pulse 2.8s ease-in-out infinite;
      }
      .cosmo-icon {
        position: relative;
        animation: cosmo-float 3.6s ease-in-out infinite;
      }
      .cosmo-title {
        margin: 0;
        font-size: 1.65rem;
        font-weight: 700;
        line-height: 1.2;
      }
      .cosmo-sub {
        margin: 4px 0 0 0;
        font-size: 0.92rem;
        opacity: 0.82;
      }
    </style>

    <div class="cosmo-hero">
      <div class="cosmo-orb-wrap">
        <div class="cosmo-glow"></div>
        <div class="cosmo-icon">
          <svg width="44" height="44" viewBox="0 0 48 48" fill="none" aria-hidden="true">
            <circle cx="24" cy="24" r="11" fill="#38BDF8" />
            <ellipse cx="24" cy="24" rx="21" ry="7" transform="rotate(-22 24 24)" stroke="#818CF8" stroke-width="2.5" />
            <circle cx="40" cy="15" r="3" fill="#FBBF24" />
          </svg>
        </div>
      </div>
      <div>
        <h1 class="cosmo-title">CosmoExplain AI</h1>
        <p class="cosmo-sub">Visual, step-by-step explanations powered by Groq's free tier.</p>
      </div>
    </div>
    """
)


def get_api_key() -> str:
    """Safely check Streamlit secrets, environment variables, or sidebar input."""
    try:
        if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()


default_key = get_api_key()

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input(
        "Groq API Key",
        value=default_key,
        type="password",
        placeholder="gsk_...",
        help="Get a free API key at console.groq.com/keys",
    )

    model_choice = st.selectbox(
        "Model",
        options=[
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b",
        ],
        index=0,
        help="Supported Groq models; free-tier rate limits apply per model.",
    )

    level = st.radio(
        "Explanation Depth",
        options=["Like I'm 10", "Beginner / Student", "Technical Overview"],
        index=1,
    )

    with st.expander("Free Tier Notes"):
        st.caption(
            "Groq's free plan uses per-model rate limits (RPM, RPD, TPM, TPD). "
            "Switch models above if you ever hit a temporary rate limit."
        )

# Quick sample chips using native Streamlit widget
sample_topic = st.pills(
    "Try a quick topic",
    options=[
        "How DNS works",
        "Big O notation",
        "Black holes",
        "Recursion vs loops",
    ],
    selection_mode="single",
)

if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

if sample_topic and sample_topic != st.session_state.topic_input:
    st.session_state.topic_input = sample_topic

topic = st.text_input(
    "Enter a concept or question",
    key="topic_input",
    placeholder="e.g., How HTTPS keeps data safe, Binary search trees...",
)

col_btn, col_clear = st.columns([3, 1])
with col_btn:
    explain_clicked = st.button("Generate Explanation", type="primary", width="stretch")
with col_clear:
    if st.button("Clear", width="stretch"):
        st.session_state.topic_input = ""
        st.rerun()

if explain_clicked:
    clean_key = (api_key or "").strip()
    clean_topic = (topic or "").strip()

    if not clean_key:
        st.error("Please add your Groq API key in the sidebar or in Streamlit Secrets.")
    elif not clean_topic:
        st.warning("Please type or select a topic first.")
    else:
        system_prompt = (
            "You are CosmoExplain AI, a clear, encouraging tutor. "
            f"Explain the topic at a '{level}' level. "
            "Structure the response cleanly with:\n"
            "1. A short plain-English summary\n"
            "2. A relatable real-world analogy\n"
            "3. Key takeaways as crisp bullet points\n"
            "4. A tiny concrete example or mental model\n"
            "Keep formatting clean and easy to scan."
        )

        with st.container(border=True):
            st.markdown(f"### {clean_topic}")
            st.caption(f"Depth: **{level}** · Model: `{model_choice}`")
            st.divider()

            try:
                client = Groq(api_key=clean_key)

                with st.status("Orbiting Groq LPUs for your explanation...", expanded=False) as status:
                    stream = client.chat.completions.create(
                        model=model_choice,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": f"Explain: {clean_topic}"},
                        ],
                        temperature=0.6,
                        max_tokens=1024,
                        stream=True,
                    )
                    status.update(label="Streaming response...", state="running")

                    def token_stream():
                        for chunk in stream:
                            if chunk.choices and chunk.choices[0].delta:
                                delta = chunk.choices[0].delta.content
                                if delta:
                                    yield delta

                    st.write_stream(token_stream())
                    status.update(label="Explanation ready", state="complete", expanded=False)

            except Exception as exc:
                st.error(f"Groq API error: {exc}")
