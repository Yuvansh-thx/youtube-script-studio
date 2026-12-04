import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from utils import build_llm, generate_script

load_dotenv()

LOCAL_MODELS = ["qwen2.5:1.5b", "llama3.2:1b"]
STARTER_TOPICS = [
    "How AI Agents Actually Work in 2026",
    "5 Python Productivity Tricks You Didn't Know",
    "Building Local AI Apps with Ollama for Free",
]
CLOUD_PRESETS = {
    "Groq (Free tier available)": {
        "base_url": "https://api.groq.com/openai/v1",
        "default_model": "llama-3.1-8b-instant",
        "suggested_models": ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"],
    },
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "default_model": "gpt-4o-mini",
        "suggested_models": ["gpt-4o-mini", "gpt-4o"],
    },
    "Google Gemini (OpenAI endpoint)": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "default_model": "gemini-2.0-flash",
        "suggested_models": ["gemini-2.0-flash", "gemini-2.5-flash"],
    },
    "Custom OpenAI-Compatible": {
        "base_url": "",
        "default_model": "",
        "suggested_models": [],
    },
}


def get_setting(key: str, default: str = "") -> str:
    """Read a setting from environment variables first, then Streamlit secrets."""
    env_val = os.getenv(key)
    if env_val:
        return env_val
    try:
        secret_val = st.secrets.get(key)
        if secret_val:
            return str(secret_val)
    except Exception:
        pass
    return default


@st.cache_data(ttl=120, show_spinner=False)
def fetch_cloud_models(api_key: str, base_url: str) -> list[str]:
    """Query the OpenAI-compatible /models endpoint for accessible models."""
    client = OpenAI(api_key=api_key, base_url=base_url or None)
    return sorted(m.id for m in client.models.list().data if getattr(m, "id", None))


st.set_page_config(page_title="YouTube Script Studio", page_icon="🎬", layout="wide")

st.markdown(
    """
    <style>
    .yt-hero {
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF5F6 100%);
        border: 1px solid #E2E8F0;
        border-left: 6px solid #FF0033;
        border-radius: 18px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
        margin-bottom: 1.25rem;
    }
    .yt-hero h1 {
        margin: 0;
        font-size: 1.9rem;
        color: #0F172A;
    }
    .yt-hero h1 span {
        color: #FF0033;
    }
    .yt-hero p {
        margin: 0.35rem 0 0 0;
        color: #475569;
    }
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 999px !important;
        font-weight: 600 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="yt-hero">
      <h1>🎬 YouTube <span>Script Studio</span></h1>
      <p>Research any topic live on the web, generate a high-CTR title, and draft a chaptered script with B-roll cues.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "script_history" not in st.session_state:
    st.session_state.script_history = []
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

default_provider = get_setting("LLM_PROVIDER", "Ollama (Local / Remote)")
provider_options = ["Ollama (Local / Remote)", "Cloud API (OpenAI-Compatible)"]
provider_index = (
    provider_options.index(default_provider)
    if default_provider in provider_options
    else 0
)

with st.sidebar:
    if os.path.exists("Youtube.jpg"):
        st.image("Youtube.jpg", use_container_width=True)
    st.subheader("Model Settings")
    provider = st.radio("Provider", provider_options, index=provider_index)
    api_key = ""
    if provider == "Ollama (Local / Remote)":
        default_model = get_setting("OLLAMA_MODEL", "qwen2.5:1.5b")
        idx = LOCAL_MODELS.index(default_model) if default_model in LOCAL_MODELS else 0
        selected_model = st.selectbox("Ollama Model", LOCAL_MODELS, index=idx)
        custom_model = st.text_input("Or custom Ollama model", value="")
        model_name = custom_model.strip() or selected_model
        base_url = st.text_input(
            "Ollama Base URL",
            value=get_setting("OLLAMA_BASE_URL", "http://localhost:11434"),
        )
    else:
        preset_name = st.selectbox("Cloud Provider Preset", list(CLOUD_PRESETS.keys()))
        preset = CLOUD_PRESETS[preset_name]
        base_url = st.text_input(
            "API Base URL",
            value=get_setting("OPENAI_BASE_URL", "") or preset["base_url"],
            key=f"base_url_{preset_name}",
        )
        api_key = st.text_input(
            "API Key",
            value=get_setting("OPENAI_API_KEY", ""),
            type="password",
        )
        available_models = list(preset["suggested_models"])
        if api_key.strip():
            try:
                live = fetch_cloud_models(api_key.strip(), base_url.strip())
                if live:
                    available_models = live
            except Exception:
                pass
        default_cloud = get_setting("CLOUD_MODEL", "") or preset["default_model"]
        if available_models:
            idx = available_models.index(default_cloud) if default_cloud in available_models else 0
            selected_cloud = st.selectbox("Model", available_models, index=idx, key=f"sel_{preset_name}")
            custom_cloud = st.text_input("Or custom model ID", value="", key=f"cust_{preset_name}")
            model_name = custom_cloud.strip() or selected_cloud
        else:
            model_name = st.text_input("Model Name", value=default_cloud, key=f"mod_{preset_name}")

    creativity = st.slider(
        "Creativity (Temperature)",
        min_value=0.0,
        max_value=1.0,
        value=0.3,
        step=0.1,
    )

st.markdown("**Quick Topic Ideas:**")
chip_cols = st.columns(len(STARTER_TOPICS))
for i, starter in enumerate(STARTER_TOPICS):
    if chip_cols[i].button(starter, key=f"starter_{i}", use_container_width=True):
        st.session_state.topic_input = starter

with st.form("script_form"):
    topic = st.text_input(
        "Video Topic",
        key="topic_input",
        placeholder="e.g., How RAG (Retrieval-Augmented Generation) works in simple words",
    )
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    video_length = c1.number_input("Duration (minutes)", min_value=1, max_value=60, value=5)
    tone = c2.selectbox(
        "Tone / Style",
        ["Educational & Clear", "Energetic & Fast-Paced", "Storytelling", "Tech Deep-Dive"],
    )
    audience = c3.selectbox(
        "Audience",
        ["Beginners", "Developers / Tech", "General Audience", "Students"],
    )
    include_search = c4.checkbox("Use Live Web Research", value=True)
    submit = st.form_submit_button("🎬 Generate Script", type="primary", use_container_width=True)

if submit:
    if not topic.strip():
        st.warning("Please enter a video topic first.")
    elif provider != "Ollama (Local / Remote)" and not api_key.strip():
        st.warning("Please enter an API key in the sidebar or Secrets.")
    else:
        try:
            llm = build_llm(
                provider=provider,
                model_name=model_name.strip(),
                temperature=creativity,
                base_url=base_url.strip(),
                api_key=api_key.strip(),
            )
            with st.spinner(f"Researching and writing script with {model_name}..."):
                result = generate_script(
                    topic=topic.strip(),
                    video_length=int(video_length),
                    tone=tone,
                    audience=audience,
                    include_search=include_search,
                    llm=llm,
                )
            st.session_state.script_history.insert(
                0,
                {
                    "topic": topic.strip(),
                    "duration": int(video_length),
                    "tone": tone,
                    "audience": audience,
                    **result,
                },
            )
        except Exception as exc:
            st.error(f"Script generation failed ({model_name}): {exc}")

if st.session_state.script_history:
    latest = st.session_state.script_history[0]
    st.success("Script generated!")

    tab_script, tab_research, tab_history = st.tabs(
        ["📝 Generated Script", "🔍 Web Research", f"📚 History ({len(st.session_state.script_history)})"]
    )

    with tab_script:
        st.subheader(f"🔥 {latest['title']}")
        st.caption(
            f"Duration: ~{latest['duration']} min • Tone: {latest['tone']} • Audience: {latest['audience']}"
        )
        st.markdown(latest["script"])

        md_export = f"# {latest['title']}\n\n{latest['script']}\n"
        st.download_button(
            "⬇️ Download Script (.md)",
            data=md_export,
            file_name="youtube_script.md",
            mime="text/markdown",
        )

    with tab_research:
        if latest["search_results"]:
            for item in latest["search_results"]:
                with st.container(border=True):
                    st.markdown(f"**[{item['title']}]({item['href']})**")
                    st.write(item["body"])
        else:
            st.info(latest["search_context"])

    with tab_history:
        for idx, item in enumerate(st.session_state.script_history, start=1):
            with st.expander(f"{idx}. {item['title']} ({item['duration']} min)", expanded=False):
                st.markdown(item["script"])
