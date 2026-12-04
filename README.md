# YouTube Script Studio (LangChain LCEL + Web Search + Streamlit)

An AI-powered YouTube script generator that researches any topic live on the web, crafts a high-CTR title, and writes a structured script with hook, chapters, `[B-ROLL / VISUAL]` cues, and outro.

Supports **100% local execution via Ollama** (`qwen2.5:1.5b` / `llama3.2:1b`) as well as **OpenAI-compatible Cloud APIs** (Groq, OpenAI, Google Gemini) with automatic `/models` discovery for **Streamlit Community Cloud**.

---

## Features

- **🎬 Chained LCEL Generation:** Uses LangChain Expression Language (`PromptTemplate | llm | StrOutputParser()`) to generate an optimized title first, then build a chaptered script around it.
- **🔍 Live Web Research (`ddgs`):** Fetches up-to-date web snippets and displays clickable source cards (with graceful fallback if search is unavailable).
- **🎛️ Creator Controls:** Customize target duration (minutes), tone/style, target audience, creativity (`temperature`), and toggle live web search on/off.
- **⬇️ Export & History:** Download generated scripts as Markdown (`.md`) and review previous drafts in session history.

---

## Run Locally

```bash
ollama pull qwen2.5:1.5b
git clone https://github.com/Yuvansh-thx/youtube-script-studio.git
cd youtube-script-studio

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
streamlit run app.py
```

---

## Deploy on Streamlit Community Cloud

1. Go to **https://share.streamlit.io/** and sign in with GitHub (`Yuvansh-thx`).
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Select repository `Yuvansh-thx/youtube-script-studio`, branch `main`, main file `app.py`.
4. Under **Advanced settings → Secrets**, add your cloud provider config (for example, Groq):
   ```toml
   LLM_PROVIDER = "Cloud API (OpenAI-Compatible)"
   OPENAI_BASE_URL = "https://api.groq.com/openai/v1"
   CLOUD_MODEL = "llama-3.1-8b-instant"
   OPENAI_API_KEY = "your_groq_api_key_here"
   ```
5. Click **Deploy**.

---

## Project Structure

```text
.
├── .streamlit/
│   └── config.toml          # Light YouTube Studio theme configuration
├── app.py                   # Streamlit UI, topic starters, research view & Markdown export
├── utils.py                 # LCEL title & script chains, ddgs search & LLM builder
├── Youtube.jpg              # Sidebar banner graphic
├── requirements.txt         # Python dependencies
├── .env.example             # Sample environment variables
├── .gitignore               # Excludes .venv, .env, and cache files
├── LICENSE                  # MIT License
└── README.md                # Documentation
```
