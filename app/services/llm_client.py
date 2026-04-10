from __future__ import annotations

import httpx

from app.config import Settings


async def chat_completion(
    settings: Settings,
    *,
    system: str,
    user: str,
) -> str:
    url = settings.llama_base_url.rstrip("/") + "/v1/chat/completions"
    payload = {
        "model": settings.llama_model_name,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.1,
    }
    timeout = httpx.Timeout(settings.llama_http_timeout_s)
    async with httpx.AsyncClient(timeout=timeout) as client:
        r = await client.post(url, json=payload)
        r.raise_for_status()
        data = r.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"Unexpected llama-server response: {data!r}") from e
