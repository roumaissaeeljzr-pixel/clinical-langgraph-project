import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_ollama import ChatOllama


BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")


def get_llm():
    model_name = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
    base_url = os.getenv("OLLAMA_BASE_URL")

    llm_options = {
        "model": model_name,
        "temperature": 0.2,
    }

    if base_url:
        llm_options["base_url"] = base_url

    return ChatOllama(**llm_options)


def generate_with_llm(prompt: str) -> str:
    try:
        llm = get_llm()
        response = llm.invoke(prompt)
        return response.content

    except Exception:
        return (
            "Texte généré en mode standard : le modèle LLM local est indisponible. "
            "Le système continue avec une génération simple et prudente."
        )
