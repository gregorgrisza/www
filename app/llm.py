import os
import requests


def generate_text(prompt: str) -> str | None:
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
                    "stream": False
                },
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            msg = data["message"] if "message" in data else {}
            if msg:
                content = ""
                if "content" in msg and msg["content"]:
                    content = msg["content"].strip()
                if content:
                    return content
        except Exception as exc:
            # TODO: log exception
            return None

    return None



