import json
import os
import re
import urllib.request


def _load_local_env():
    """Read simple KEY=VALUE pairs from backend/.env without adding a dependency."""
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
    if not os.path.exists(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as handle:
            for raw in handle:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key, value = key.strip(), value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value
    except OSError:
        pass


def _settings():
    _load_local_env()
    return {
        "api_key": os.getenv("MEDISCAN_LLM_API_KEY"),
        "endpoint": os.getenv("MEDISCAN_LLM_ENDPOINT"),
        "model": os.getenv("MEDISCAN_LLM_MODEL", "gpt-4o-mini"),
    }


def _call_llm(messages, temperature=0):
    settings = _settings()
    if not settings["api_key"] or not settings["endpoint"]:
        return None

    payload = json.dumps({
        "model": settings["model"],
        "messages": messages,
        "temperature": temperature,
    }).encode("utf-8")

    req = urllib.request.Request(
        settings["endpoint"],
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {settings['api_key']}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except Exception as exc:
        print("LLM request skipped:", exc)
        return None


def _json_from_content(content):
    if not content:
        return None
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.I | re.M).strip()
    try:
        value = json.loads(cleaned)
        return value if isinstance(value, dict) else None
    except Exception:
        match = re.search(r"\{.*\}", cleaned, flags=re.S)
        if not match:
            return None
        try:
            value = json.loads(match.group(0))
            return value if isinstance(value, dict) else None
        except Exception:
            return None


def structured_extract(text):
    """Optional LLM enhancement for medicine-label OCR.
    Returns None when no LLM is configured or the provider fails.
    """
    if not text:
        return None
    prompt = """Extract medicine-label fields from OCR text.
Return JSON only with these keys:
medicine_name, composition, manufacturer, strength, batch_number,
manufacturing_date, expiry_date.
Keep dates exactly as written by OCR. Do not invent missing values; use null.
"""
    content = _call_llm([
        {"role": "system", "content": prompt},
        {"role": "user", "content": text},
    ])
    return _json_from_content(content)


def ai_assistant_answer(query, medicines):
    """Optional LLM assistant over already-retrieved user-owned medicine data.
    The model is not allowed to invent records or provide diagnosis/treatment advice.
    """
    if not query:
        return None

    safe_records = []
    for m in medicines[:30]:
        safe_records.append({
            "medicine_name": m.get("medicine_name"),
            "composition": m.get("composition"),
            "manufacturer": m.get("manufacturer"),
            "strength": m.get("strength"),
            "batch_number": m.get("batch_number"),
            "manufacturing_date": m.get("manufacturing_date"),
            "expiry_date": m.get("expiry_date"),
            "expiry_status": m.get("expiry_status"),
        })

    system = """You are MediScan AI's medicine-record assistant.
Answer only from the supplied saved medicine records.
Do not invent medicines, dates, doses, diagnoses, or treatment instructions.
You may explain expiry status and help locate records.
For medical safety questions, say that a pharmacist/doctor should verify the information.
Keep the answer concise and clear.
Return JSON only:
{"answer":"...", "highlights":["...","..."]}
"""
    content = _call_llm([
        {"role": "system", "content": system},
        {"role": "user", "content": json.dumps({
            "query": query,
            "saved_medicines": safe_records,
        }, ensure_ascii=False)},
    ], temperature=0.1)
    return _json_from_content(content)
