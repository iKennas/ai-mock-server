import os

import requests


def _stub(payload):
    if isinstance(payload, dict):
        payload = {**payload, "_polished": True}
    return payload


def polish(payload):
    """Optional LLM pass to tweak mock payloads. Offline stub by default."""
    key = os.environ.get("OPENAI_API_KEY") or os.environ.get("AIMOCK_API_KEY")
    base = os.environ.get("AIMOCK_BASE_URL", "https://api.openai.com/v1")
    if not key and "localhost" not in base and "127.0.0.1" not in base:
        return _stub(payload)

    model = os.environ.get("AIMOCK_MODEL", "gpt-4o-mini")
    prompt = (
        "Return the JSON object below with the same keys but slightly more "
        "realistic string values. Output JSON only.\n\n"
        f"{payload}"
    )
    resp = requests.post(
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key or 'local'}"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=60,
    )
    resp.raise_for_status()
    text = resp.json()["choices"][0]["message"]["content"]
    import json

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return payload
