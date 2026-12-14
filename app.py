import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from a .env file if present
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="CosmoExplain AI",
    page_icon="🪐",
    layout="centered"
)

st.title("🪐 CosmoExplain AI")
st.caption("Simple, beginner-friendly explanations powered by Groq.")

# Sidebar for API key and explanation style
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Groq API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get a free API key at console.groq.com/keys"
    )
    
    model_choice = st.selectbox(
        "Free Tier Model",
        options=[
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "qwen/qwen3.8-27b"
        ],
        index=0,
        help="Active models supported on Groq's free plan."
    )

    level = st.radio(
        "Explanation Level",
        options=["Like I'm 10", "High School / Beginner", "Technical Overview"],
        index=1
    )

# Main input area
topic = st.text_input(
    "What do you want explained?",
    placeholder="e.g., Black holes, Recursion in programming, How Wi-Fi works..."
)

if st.button("Explain", type="primary"):
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar (or set GROQ_API_KEY in .env).")
    elif not topic.strip():
        st.warning("Please enter a topic or question first.")
    else:
        try:
            client = Groq(api_key=api_key)

            system_prompt = (
                f"You are CosmoExplain AI, a clear and engaging teacher. "
                f"Explain the user's topic at a '{level}' level. "
                f"Use a relatable real-world analogy, break complex ideas into short bullet points, "
                f"and keep the explanation concise and easy to understand."
            )

            with st.spinner("Generating explanation..."):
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

                st.subheader(f"Explanation: {topic}")
                st.write_stream(stream_generator())

        except Exception as e:
            st.error(f"Error communicating with Groq API: {e}")
