import os
import requests
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800&family=Poppins:wght@300;400;500;600;700&display=swap');

:root {
    --purple: #a78bfa;
    --pink: #f472b6;
    --cyan: #67e8f9;
    --blue: #60a5fa;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 10%, #38206d 0%, transparent 35%),
        radial-gradient(ellipse at 90% 30%, #142c67 0%, transparent 38%),
        radial-gradient(ellipse at 50% 100%, #35134e 0%, transparent 45%),
        #070b1c;
    color: #f8fafc;
    font-family: 'Poppins', sans-serif;
}

.block-container {
    max-width: 1150px;
    padding: 2rem 2rem 3rem;
}

/* Animated star background */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(2px 2px at 20px 40px, white, transparent),
        radial-gradient(1px 1px at 100px 120px, #67e8f9, transparent),
        radial-gradient(2px 2px at 190px 70px, #c4b5fd, transparent),
        radial-gradient(1px 1px at 240px 160px, white, transparent);
    background-size: 280px 200px;
    animation: starMove 18s linear infinite;
    opacity: 0.5;
}

@keyframes starMove {
    from { transform: translateY(0); }
    to { transform: translateY(-200px); }
}

/* Hero */
.hero {
    text-align: center;
    padding: 35px 15px 20px;
}

.hero-icon {
    font-size: clamp(2.8rem, 7vw, 5rem);
    animation: floatPlanet 4s ease-in-out infinite;
    filter: drop-shadow(0 0 18px #a78bfa);
}

@keyframes floatPlanet {
    0%, 100% { transform: translateY(0) rotate(-5deg); }
    50% { transform: translateY(-15px) rotate(5deg); }
}

.hero h1 {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(2rem, 6vw, 4rem);
    font-weight: 800;
    background: linear-gradient(90deg, #67e8f9, #c4b5fd, #f9a8d4, #67e8f9);
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 6s linear infinite;
    margin: 10px 0;
}

@keyframes gradientMove {
    to { background-position: 250% center; }
}

.hero p {
    color: #cbd5e1;
    font-size: clamp(0.9rem, 2vw, 1.1rem);
    line-height: 1.7;
}

/* Cards */
.cosmic-card {
    background: linear-gradient(135deg,
        rgba(99, 102, 241, 0.20),
        rgba(236, 72, 153, 0.10));
    border: 1px solid rgba(167, 139, 250, 0.4);
    border-radius: 20px;
    padding: 22px;
    margin: 15px 0;
    box-shadow: 0 8px 30px rgba(76, 29, 149, 0.15);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.cosmic-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 35px rgba(139, 92, 246, 0.3);
}

.cosmic-card h3 {
    color: #c4b5fd;
    margin-top: 0;
}

.cosmic-card p {
    color: #e2e8f0;
    line-height: 1.8;
}

.section-heading {
    color: #c4b5fd;
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(1.1rem, 3vw, 1.5rem);
    margin: 25px 0 12px;
}

/* Inputs */
div[data-testid="stTextInput"] input {
    background: rgba(15, 23, 42, 0.9);
    color: white;
    border: 1px solid #8b5cf6;
    border-radius: 13px;
    min-height: 48px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #67e8f9;
    box-shadow: 0 0 12px rgba(103, 232, 249, 0.3);
}

/* Buttons */
div[data-testid="stButton"] button {
    background: linear-gradient(100deg, #6366f1, #9333ea, #ec4899);
    color: white;
    border: 0;
    border-radius: 13px;
    font-weight: 600;
    min-height: 46px;
    transition: all 0.25s ease;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 22px rgba(192, 132, 252, 0.6);
    color: white;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #11142e, #17102c);
    border-right: 1px solid rgba(167, 139, 250, 0.3);
}

/* Images */
div[data-testid="stImage"] img {
    border-radius: 16px;
    border: 1px solid rgba(167, 139, 250, 0.4);
}

/* Answer area */
div[data-testid="stMarkdownContainer"] {
    line-height: 1.8;
}

hr {
    border-color: rgba(167, 139, 250, 0.25);
}

.footer {
    text-align: center;
    color: #a5b4fc;
    padding: 30px 5px 10px;
    font-size: 0.85rem;
}

/* Mobile responsive adjustments */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem 0.8rem 2rem;
    }

    .hero {
        padding: 20px 5px;
    }

    .cosmic-card {
        padding: 16px;
        border-radius: 15px;
    }

    div[data-testid="stButton"] button {
        width: 100%;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- NASA IMAGE SEARCH ----------------
@st.cache_data(ttl=3600, show_spinner=False)
def get_space_images(query):
    url = "https://images-api.nasa.gov/search"

    try:
        response = requests.get(
            url,
            params={
                "q": query,
                "media_type": "image",
                "page_size": 5
            },
            timeout=15
        )
        response.raise_for_status()

        data = response.json()
        results = data.get("collection", {}).get("items", [])

        images = []

        for item in results:
            image_data = item.get("data", [{}])[0]
            image_links = item.get("links", [])

            if not image_links:
                continue

            image_url = image_links[0].get("href", "")
            description = image_data.get("title", "Space image")

            if image_url.startswith("https://"):
                images.append({
                    "url": image_url,
                    "title": description
                })

        return images

    except requests.RequestException:
        return []
    except (ValueError, KeyError, IndexError, TypeError):
        return []


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🛸 Mission Control")
    st.caption("Customize your learning experience.")

    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get your key from console.groq.com/keys"
    )

    model_choice = st.selectbox(
        "AI Model",
        options=[
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b"
        ],
        index=0
    )

    level = st.radio(
        "Explanation Level",
        options=[
            "Like I'm 10",
            "High School / Beginner",
            "Technical Overview"
        ],
        index=1
    )

    st.divider()
    st.markdown("### 🌌 Explore & Learn")
    st.caption("Ask questions. Discover images. Understand space.")


# ---------------- HERO SECTION ----------------
st.markdown("""
<div class="hero">
    <div class="hero-icon">🪐</div>
    <h1>CosmoExplain AI</h1>
    <p>
        Discover the universe through AI-powered explanations
        and real space imagery.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- INTRODUCTION ----------------
st.markdown("""
<div class="cosmic-card">
    <h3>✨ Welcome, Space Explorer!</h3>
    <p>
        From distant galaxies to mysterious black holes,
        explore astronomy in a simple and engaging way.
        Ask a question and let AI guide your cosmic journey.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- QUESTION INPUT ----------------
st.markdown(
    '<div class="section-heading">🔭 What would you like to discover?</div>',
    unsafe_allow_html=True
)

topic = st.text_input(
    "Enter a space-related question",
    placeholder="Example: How are black holes formed?",
    label_visibility="collapsed"
)

explain_button = st.button(
    "🚀 Explore with AI",
    type="primary",
    use_container_width=True
)


# ---------------- AI RESPONSE ----------------
if explain_button:

    if not api_key:
        st.error("Please enter your Groq API key in Mission Control.")

    elif not topic.strip():
        st.warning("Please enter a question first.")

    else:
        try:
            client = Groq(api_key=api_key)

            system_prompt = (
                f"You are CosmoExplain AI, a friendly and scientifically "
                f"accurate astronomy teacher. Explain the user's question "
                f"at a '{level}' level. Use clear headings, short bullet "
                f"points, simple examples and relatable analogies. "
                f"Explain difficult scientific terms. Keep the answer "
                f"engaging and easy to understand. If something is uncertain, "
                f"say so honestly."
            )

            with st.spinner("🌠 Preparing your cosmic discovery..."):

                stream = client.chat.completions.create(
                    model=model_choice,
                    messages=[
                        {
                            "role": "system",
                            "content": system_prompt
                        },
                        {
                            "role": "user",
                            "content": topic
                        }
                    ],
                    temperature=0.6,
                    max_tokens=1200,
                    stream=True
                )

                st.markdown("---")
                st.markdown(
                    '<div class="section-heading">💫 Your Cosmic Explanation</div>',
                    unsafe_allow_html=True
                )

                def stream_generator():
                    for chunk in stream:
                        content = chunk.choices[0].delta.content
                        if content:
                            yield content

                st.write_stream(stream_generator())

            # Search for relevant NASA images
            st.markdown("---")
            st.markdown(
                '<div class="section-heading">🖼️ Explore Through Images</div>',
                unsafe_allow_html=True
            )

            with st.spinner("Searching NASA's image collection..."):
                images = get_space_images(topic)

            if images:
                image_columns = st.columns(
                    min(3, len(images))
                )

                for index, image_data in enumerate(images[:3]):
                    with image_columns[index]:
                        try:
                            st.image(
                                image_data["url"],
                                caption=image_data["title"],
                                use_container_width=True
                            )
                        except Exception:
                            st.caption("This image could not be displayed.")

                st.caption(
                    "Image results from NASA's public image collection. "
                    "Check individual image credits and usage information."
                )

            else:
                st.info(
                    "No NASA images were found for this question. "
                    "You can still enjoy the AI explanation."
                )

        except Exception:
            st.error(
                "We couldn't generate your explanation. "
                "Please check your API key, model availability "
                "and internet connection, then try again."
            )


# ---------------- FOOTER ----------------
st.markdown("""
<hr>
<div class="footer">
    🪐 CosmoExplain AI
    <br>
    Explore • Learn • Understand
    <br>
    Made with curiosity and a love for the universe ✨
</div>
""", unsafe_allow_html=True)
