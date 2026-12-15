import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700&family=Poppins:wght@300;400;500;600&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 20% 20%, #172554 0%, transparent 45%),
        radial-gradient(ellipse at 80% 70%, #312e81 0%, transparent 40%),
        linear-gradient(135deg, #030712, #0f172a, #111827);
    color: #f8fafc;
    font-family: 'Poppins', sans-serif;
}

/* Animated stars */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(2px 2px at 20px 30px, white, transparent),
        radial-gradient(1px 1px at 90px 80px, white, transparent),
        radial-gradient(2px 2px at 160px 130px, #93c5fd, transparent),
        radial-gradient(1px 1px at 220px 40px, white, transparent);
    background-size: 260px 180px;
    animation: stars 8s linear infinite;
    opacity: 0.5;
}

@keyframes stars {
    from { transform: translateY(0); }
    to { transform: translateY(-180px); }
}

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    position: relative;
    z-index: 1;
}

h1, h2, h3 {
    color: #e0e7ff !important;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    text-align: center;
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 700;
    color: #c4b5fd;
    text-shadow: 0 0 12px #818cf8, 0 0 30px #6366f1;
    animation: glow 3s ease-in-out infinite alternate;
}

@keyframes glow {
    from { text-shadow: 0 0 10px #818cf8; }
    to { text-shadow: 0 0 25px #a78bfa, 0 0 40px #6366f1; }
}

.subtitle {
    text-align: center;
    color: #cbd5e1;
    font-size: 1.05rem;
    margin-bottom: 25px;
}

.planet {
    text-align: center;
    font-size: 3rem;
    animation: float 4s ease-in-out infinite;
    margin: 8px;
}

@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-12px); }
}

div[data-testid="stTextInput"] input {
    background: rgba(15, 23, 42, 0.85);
    color: white;
    border: 1px solid #818cf8;
    border-radius: 12px;
}

div[data-testid="stButton"] button {
    background: linear-gradient(90deg, #6366f1, #9333ea);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.65rem 2rem;
    font-weight: 600;
    transition: all 0.3s ease;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-3px);
    box-shadow: 0 0 20px #818cf8;
    border: none;
}

div[data-testid="stSidebar"] {
    background: #0b1120;
}

.info-card {
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid rgba(129, 140, 248, 0.5);
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0;
    box-shadow: 0 0 18px rgba(99, 102, 241, 0.12);
}

.footer {
    text-align: center;
    color: #94a3b8;
    padding: 30px 0 10px;
    font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)

# Sidebar settings
with st.sidebar:
    st.header("⚙️ Settings")

    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get a free API key at console.groq.com/keys"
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

    st.caption("🚀 Explore the universe with AI.")

# Hero section
st.markdown("""
<div class="planet">🪐 ✨ 🌌</div>
<div class="hero-title">CosmoExplain AI</div>
<div class="subtitle">
Your AI companion for understanding the mysteries of the universe.
</div>
""", unsafe_allow_html=True)

# Space image
st.image(
    "https://images.unsplash.com/photo-1462331940025-496dfbfc7564",
    caption="Explore the beauty and mysteries of the universe",
    use_container_width=True
)

# Main content
st.markdown("""
<div class="info-card">
    <h3>🌠 Ask the Universe</h3>
    <p>Curious about black holes, galaxies, stars or the mysteries of space?
    Ask your question and let AI explain it in simple language.</p>
</div>
""", unsafe_allow_html=True)

topic = st.text_input(
    "🔭 What do you want to understand?",
    placeholder="Example: How are black holes formed?"
)

if st.button("✨ Explain with AI", type="primary"):
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar.")
    elif not topic.strip():
        st.warning("Please enter a question first.")
    else:
        try:
            client = Groq(api_key=api_key)

            system_prompt = (
                f"You are CosmoExplain AI, a clear and engaging space "
                f"and science teacher. Explain the user's topic at a "
                f"'{level}' level. Use a relatable real-world analogy, "
                f"break complex ideas into short bullet points, and "
                f"keep the explanation concise and easy to understand. "
                f"Be scientifically accurate and acknowledge uncertainty."
            )

            with st.spinner("🌌 Exploring the universe..."):
                stream = client.chat.completions.create(
                    model=model_choice,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Explain: {topic}"}
                    ],
                    temperature=0.6,
                    max_tokens=1024,
                    stream=True,
                )

                def stream_generator():
                    for chunk in stream:
                        content = chunk.choices[0].delta.content
                        if content:
                            yield content

                st.markdown("### 🌟 Your Cosmic Explanation")
                st.write_stream(stream_generator())

        except Exception as e:
            st.error(f"Error communicating with Groq API: {e}")

# Footer
st.markdown("""
<div class="footer">
    Made with 💜 and curiosity about the universe.
    <br>CosmoExplain AI | Learn • Explore • Understand
</div>
""", unsafe_allow_html=True)
