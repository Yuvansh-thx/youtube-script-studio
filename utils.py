from ddgs import DDGS
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI


def build_llm(
    provider: str,
    model_name: str,
    temperature: float,
    base_url: str,
    api_key: str = "",
):
    """Instantiate the selected LangChain chat model."""
    if provider == "Ollama (Local / Remote)":
        return ChatOllama(
            model=model_name,
            temperature=temperature,
            base_url=base_url,
        )
    return ChatOpenAI(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
        base_url=base_url or None,
    )


def search_web_context(topic: str, max_results: int = 5) -> tuple[list[dict], str]:
    """Fetch live web research snippets via DDGS with graceful fallback."""
    try:
        raw_results = list(
            DDGS().text(topic, max_results=max_results, backend="auto")
        )
    except Exception:
        raw_results = []

    if not raw_results:
        return [], "Live web search returned no snippets; using model knowledge."

    cleaned: list[dict] = []
    lines: list[str] = []
    for item in raw_results:
        title = (item.get("title") or "").strip()
        href = (item.get("href") or "").strip()
        body = (item.get("body") or "").strip()
        if title or body:
            cleaned.append({"title": title, "href": href, "body": body})
            lines.append(f"- {title}: {body}")

    return cleaned, "\n".join(lines) if lines else "No usable search snippets found."


def generate_script(
    topic: str,
    video_length: int,
    tone: str,
    audience: str,
    include_search: bool,
    llm,
) -> dict:
    """Generate a YouTube title, web research summary, and structured script using LCEL."""
    parser = StrOutputParser()

    title_prompt = PromptTemplate.from_template(
        "Come up with one punchy, high-CTR YouTube video title about: {subject}. "
        "Target audience: {audience}. Tone: {tone}. "
        "Return only the title text without quotes."
    )
    title_chain = title_prompt | llm | parser
    title = title_chain.invoke(
        {"subject": topic, "audience": audience, "tone": tone}
    ).strip()

    if include_search:
        search_results, search_context = search_web_context(topic)
    else:
        search_results, search_context = [], "Web research disabled by user."

    script_prompt = PromptTemplate.from_template(
        "Write a structured, engaging YouTube video script.\n"
        "Title: {title}\n"
        "Topic: {topic}\n"
        "Target Duration: {duration} minutes\n"
        "Tone: {tone}\n"
        "Target Audience: {audience}\n\n"
        "Research Notes:\n{search_context}\n\n"
        "Format the output cleanly with:\n"
        "1. **Hook (0:00 - 0:30)** — attention-grabbing opening\n"
        "2. **Intro & Promise** — what viewers will learn\n"
        "3. **Main Sections** — clear chapters with talking points and [B-ROLL / VISUAL] cues\n"
        "4. **Call to Action & Outro**\n"
    )
    script_chain = script_prompt | llm | parser
    script = script_chain.invoke(
        {
            "title": title,
            "topic": topic,
            "duration": video_length,
            "tone": tone,
            "audience": audience,
            "search_context": search_context,
        }
    ).strip()

    return {
        "title": title,
        "script": script,
        "search_results": search_results,
        "search_context": search_context,
    }
