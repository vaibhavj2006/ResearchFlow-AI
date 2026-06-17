"""
LLM wrapper — uses Groq (free tier) with llama-3.3-70b-versatile.
Drop-in replacement for Azure OpenAI: just swap the class below.
"""
import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()


def get_llm(temperature: float = 0.3) -> ChatGroq:
    """Return a configured Groq LLM instance."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY not set. Get a free key at https://console.groq.com"
        )
    return ChatGroq(
        model="llama-3.3-70b-versatile",   # free, very capable
        temperature=temperature,
        api_key=api_key,
    )
