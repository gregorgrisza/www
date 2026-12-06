import os
import requests


def generate_text(prompt: str) -> str:
    """Generate short text via a small hosted LLM API, with a clean local fallback."""
    clean_prompt = prompt.strip()
    if not clean_prompt:
        return "Please provide a short prompt to generate text."

    api_url = os.getenv("LLM_API_URL", "").strip()
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()

    if api_url and api_key:
        try:
            response = requests.post(
                api_url,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You write clear, concise, well-structured text.",
                        },
                        {"role": "user", "content": clean_prompt},
                    ],
                    "max_tokens": 350,
                    "temperature": 0.7,
                },
                timeout=20,
            )
            response.raise_for_status()
            data = response.json()
            choices = data.get("choices") or []
            if choices:
                content = choices[0].get("message", {}).get("content", "").strip()
                if content:
                    return content
        except Exception as exc:
            return (
                f"[Fallback note — LLM request did not complete: {exc}]\n\n"
                f"Draft topic: {clean_prompt}. Configure LLM_API_URL and LLM_API_KEY "
                "in .env to enable live small-LLM text generation."
            )

    return (
        f"Draft note for '{clean_prompt}': This placeholder text was generated locally "
        "because no external small-LLM API key is configured yet. Add LLM_API_URL and "
        "LLM_API_KEY to your .env file to generate live content."
    )


def interpret_text(text: str) -> str | None:
    """Send the raw text to the LLM for interpretation / transformation.

    Returns the interpreted string on success, or ``None`` if the LLM API is
    unavailable or an error occurs (caller should fall back to the original).
    """
    if not text:
        return None

    api_url = os.getenv("LLM_API_URL", "").strip()
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()

    if not (api_url and api_key):
        return None

    try:
        response = requests.post(
            api_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a text interpreter.  Read the supplied text and output "
                            "an interpreted, transformed version — no preamble, no quotes, "
                            "no explanation.  Preserve the original meaning but rewrite it "
                            "with your own perspective."
                        ),
                    },
                    {"role": "user", "content": text},
                ],
                "max_tokens": 1500,
                "temperature": 0.6,
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        choices = data.get("choices") or []
        if choices:
            content = choices[0].get("message", {}).get("content", "").strip()
            if content:
                return content
    except Exception:
        pass

    return None
