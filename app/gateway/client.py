import logfire
from portkey_ai import Portkey, createHeaders, PORTKEY_GATEWAY_URL
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from app.config import settings


# Route directly through Portkey to Groq using a virtual key.
portkey_client = Portkey(
    api_key=settings.PORTKEY_API_KEY,
    provider="groq",
    virtual_key=settings.GROQ_SLUG
)


def get_langchain_llm(feature: str = "rag") -> ChatOpenAI:
    """Return a ChatOpenAI client routed by Portkey directly to Groq."""
    if not settings.PORTKEY_API_KEY:
        raise RuntimeError("PORTKEY_API_KEY is not configured.")
    if not settings.GROQ_SLUG:
        raise RuntimeError("GROQ_SLUG is not configured.")

    portkey_api_key = settings.PORTKEY_API_KEY

    return ChatOpenAI(
        api_key=SecretStr(portkey_api_key),
        base_url=PORTKEY_GATEWAY_URL,
        model=settings.GROQ_MODEL,
        temperature=0,
        default_headers=createHeaders(
            api_key=settings.PORTKEY_API_KEY,
            provider="groq",
            virtual_key=settings.GROQ_SLUG,
            metadata={
                "feature": feature,
                "_user": "rag-system",
                "environment": "production"
            }
        )
    )

def extract_cache_status(response) -> str:
    """
    Pull x-portkey-cache-status from the Portkey native client response headers.
    Tries multiple attribute paths defensively — returns 'MISS' if not found.
    """
    for attr in ("_raw_response", "_response", "_http_response"):
        raw = getattr(response, attr, None)
        if raw is not None:
            status = getattr(raw, "headers", {}).get("x-portkey-cache-status", "")
            if status:
                return status.upper()
    return "MISS"