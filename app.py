import streamlit as st
import requests
from groq import Groq

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700&family=Poppins:wght@300;400;500;600;700&display=swap');

:root {
    --bg: #080d20;
    --panel: #141d3b;
    --purple: #a78bfa;
    --cyan: #67e8f9;
    --pink: #f0abfc;
    --white: #f8fafc;
    --muted: #cbd5e1;
}

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 15% 10%, #28205d 0%, transparent 35%),
        radial-gradient(ellipse at 90% 30%, #142b59 0%, transparent 38%),
        linear-gradient(140deg, #080d20, #10152f 55%, #17102c);
    color: var(--white);
    font-family: 'Poppins', sans-serif;
}

.block-container {
    max-width: 1150px;
    padding: 2rem 2rem 3rem;
}

/* Subtle animated stars */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    opacity: .35;
    background-image:
        radial-gradient(2px 2px at 30px 40px, white, transparent),
        radial-gradient(1px 1px at 120px 100px, #67e8f9, transparent),
        radial-gradient(2px 2px at 200px 60px, #c4b5fd, transparent);
    background-size: 260px 190px;
    animation: stars 20s linear infinite;
}

@keyframes stars {
    from { transform: translateY(0); }
    to { transform: translateY(-190px); }
}

/* Hero */
.hero {
    text-align: center;
    padding: 25px 10px;
}

.hero-icon {
    font-size: clamp(3rem, 7vw, 5rem);
    animation: float 4s ease-in-out infinite;
    filter: drop-shadow(0 0 16px #a78bfa);
}

@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(2rem, 6vw, 3.8rem);
    font-weight: 700;
    background: linear-gradient(90deg, #67e8f9, #c4b5fd, #f0abfc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 10px 0;
}

.hero-subtitle {
    color: #dbeafe;
    font-size: clamp(.9rem, 2vw, 1.1rem);
}

/* Sidebar - explicitly readable */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #18234a, #251744 65%, #171b3b) !important;
    border-right: 1px solid rgba(167, 139, 250, .35);
}

section[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {
    color: #e2e8f0 !important;
}

section[data-testid="stSidebar"] input {
    background: #0c1530 !important;
    color: white !important;
    border: 1px solid #8b7be8 !important;
    border-radius: 10px !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background: #0c1530 !important;
    border: 1px solid #8b7be8 !important;
    border-radius: 10px !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,.045);
    padding: 8px 10px;
    border-radius: 9px;
    margin-bottom: 5px;
}

/* Cards */
.cosmic-card {
    background: linear-gradient(135deg,
        rgba(66, 75, 145, .35),
        rgba(93, 42, 126, .25));
    border: 1px solid rgba(167, 139, 250, .4);
    border-radius: 18px;
    padding: 22px;
    margin: 18px 0;
    box-shadow: 0 10px 30px rgba(0,0,0,.15);
}

.cosmic-card h3 {
    color: #c4b5fd !important;
}

.cosmic-card p {
    color: #e2e8f0 !important;
    line-height: 1.8;
}

.section-title {
    color: #c4b5fd;
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(1.1rem, 3vw, 1.5rem);
    margin: 25px 0 12px;
}

/* Main inputs */
div[data-testid="stTextInput"] input {
    background: #111b38 !important;
    color: white !important;
    border: 1px solid #8172d8 !important;
    border-radius: 12px !important;
    min-height: 48px;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #aab5d1 !important;
}

/* Buttons */
div[data-testid="stButton"] button {
    background: linear-gradient(100deg, #6366f1, #8b5cf6, #c026d3);
    color: white !important;
    border: none;
    border-radius: 12px;
    min-height: 46px;
    font-weight: 600;
    transition: all .25s ease;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 0 20px rgba(167,139,250,.4);
}

/* Images */
div[data-testid="stImage"] img {
    border-radius: 15px;
    border: 1px solid rgba(167,139,250,.35);
}

/* General text */
.stMarkdown, .stMarkdown p, .stMarkdown li {
    color: #e2e8f0;
    line-height: 1.8;
}

hr {
    border-color: rgba(167,139,250,.25);
}

.footer {
    text-align: center;
    color: #c4b5fd;
    padding: 30px 5px 10px;
}

/* Mobile */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem .8rem 2rem;
    }

    .hero {
        padding: 15px 5px;
    }

    .cosmic-card {
        padding: 16px;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- NASA IMAGE SEARCH ----------------
@st.cache_data(ttl=3600, show_spinner=False)
def search_nasa_images(topic):
    try:
        response = requests.get(
            "https://images-api.nasa.gov/search",
            params={
                "q": topic,
                "media_type": "image",
                "page_size": 8
            },
            timeout=15
        )
        response.raise_for_status()

        items = response.json().get(
            "collection", {}
        ).get("items", [])

        results = []

        for item in items:
            data = item.get("data", [{}])[0]
            links = item.get("links", [])

            if not links:
                continue

            image_url = links[0].get("href", "")

            if image_url.startswith("https://"):
                results.append({
                    "url": image_url,
                    "title": data.get("title", "NASA space image"),
                    "description": data.get("description", "")
                })

        return results

    except (requests.RequestException, ValueError, TypeError):
        return []


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🛸 Mission Control")
    st.caption("Personalize your cosmic learning experience.")

    st.markdown("### 🧠 AI Configuration")

    model_choice = st.selectbox(
        "AI Model",
        [
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b"
        ],
        index=0
    )

    level = st.radio(
        "Explanation level",
        [
            "Like I'm 10",
            "High School / Beginner",
            "Technical Overview"
        ],
        index=1
    )

    st.divider()

    st.markdown("### 🌌 Your Journey")
    st.caption("Ask questions, explore real space images and learn something new.")


# ---------------- PRIVATE API KEY ----------------
try:
    api_key = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    st.error("The app owner needs to configure the Groq API key in Streamlit Secrets.")
    st.stop()


# ---------------- HERO ----------------
st.markdown("""
<div class="hero">
    <div class="hero-icon">🪐</div>
    <div class="hero-title">CosmoExplain AI</div>
    <div class="hero-subtitle">
        Explore the universe. Understand the science. Discover the extraordinary.
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- WELCOME CARD ----------------
st.markdown("""
<div class="cosmic-card">
    <h3>✨ Welcome to your cosmic classroom</h3>
    <p>
        Curious about black holes, distant galaxies, mysterious planets
        or the birth of stars? Ask a question and explore the universe
        through simple AI explanations and real astronomy images.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- QUESTION ----------------
st.markdown(
    '<div class="section-title">🔭 What would you like to discover?</div>',
    unsafe_allow_html=True
)

topic = st.text_input(
    "Your space question",
    placeholder="Example: How are black holes formed?",
    label_visibility="collapsed"
)

explore = st.button(
    "🚀 Explore with CosmoExplain AI",
    type="primary",
    use_container_width=True
)


# ---------------- AI EXPLANATION ----------------
if explore:

    if not topic.strip():
        st.warning("Please enter a question first.")

    else:
        try:
            client = Groq(api_key=api_key)

            system_prompt = (
                f"You are CosmoExplain AI, a friendly and scientifically "
                f"accurate astronomy teacher. Explain the user's question "
                f"at a '{level}' level. Use clear headings, short bullet "
                f"points, simple analogies and examples. Explain difficult "
                f"scientific terms in simple language. Keep the answer "
                f"engaging and organized. Never invent scientific facts."
            )

            with st.spinner("🌠 Preparing your cosmic explanation..."):

                stream = client.chat.completions.create(
                    model=model_choice,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": topic}
                    ],
                    temperature=0.6,
                    max_tokens=1200,
                    stream=True
                )

                st.markdown("---")
                st.markdown(
                    '<div class="section-title">💫 Your explanation</div>',
                    unsafe_allow_html=True
                )

                def generate_response():
                    for chunk in stream:
                        content = chunk.choices[0].delta.content
                        if content:
                            yield content

                st.write_stream(generate_response())

            # ---------------- RELATED IMAGES ----------------
            st.markdown("---")
            st.markdown(
                '<div class="section-title">🖼️ Explore the topic visually</div>',
                unsafe_allow_html=True
            )

            with st.spinner("Searching NASA's image collection..."):
                images = search_nasa_images(topic)

            if images:
                columns = st.columns(min(3, len(images)))

                for index, image in enumerate(images[:3]):
                    with columns[index]:
                        st.image(
                            image["url"],
                            caption=image["title"],
                            use_container_width=True
                        )

            else:
                st.info(
                    "We couldn't find matching NASA images right now. "
                    "Your AI explanation is still available."
                )

            st.caption(
                "Images retrieved from NASA's public image library. "
                "Please check individual image credits and usage information."
            )

        except Exception:
            st.error(
                "We couldn't generate your explanation. "
                "Please try again or check the API configuration and model availability."
            )


# ---------------- FOOTER ----------------
st.markdown("""
<hr>
<div class="footer">
    🪐 <b>CosmoExplain AI</b>
    <br>
    Explore • Learn • Understand
    <br>
    Made with curiosity and a love for the universe ✨
</div>
""", unsafe_allow_html=True)
