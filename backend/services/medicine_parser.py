import re

DATE_TOKEN = r"(?:(?:0?[1-9]|[12]\d|3[01])\s*[/.-]\s*(?:0?[1-9]|1[0-2])\s*[/.-]\s*(?:\d{4}|\d{2})|(?:0?[1-9]|1[0-2])\s*[/.-]\s*(?:\d{4}|\d{2}))\b"

def clean_value(value):
    if not value:
        return None
    value = re.sub(r"\s+", " ", str(value)).strip(" :-")
    return value or None

def _text(text):
    # Common OCR substitutions around labels only; do not globally replace O/0
    # because medicine names and batch numbers may legitimately contain them.
    text = (text or "").replace("\r", "\n")
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())

def _label_value(text, labels, stop_labels=()):
    label = "|".join(labels)
    stop = "|".join(stop_labels) or r"$^"
    pattern = rf"(?:{label})\s*(?:date|no\.?|number)?\s*[:#=\-]?\s*(.+?)(?=\s+(?:{stop})\s*[:#=\-]|\n|$)"
    m = re.search(pattern, text, re.I)
    return clean_value(m.group(1)) if m else None

def extract_medicine_name(text):
    v = _label_value(text, [r"medicine\s*name", r"medic(?:ine)?\s*name", r"drug\s*name", r"product\s*name"])
    if v: return v
    # Fallback for real medicine packs where the brand name has no explicit label.
    blocked = re.compile(r"^(?:mfg|mfd|exp|expiry|batch|b\.?no|composition|contains|manufactured|marketed|lot)\b", re.I)
    for line in (text or "").splitlines():
        line=clean_value(line)
        if not line or blocked.search(line): continue
        if re.search(r"[A-Za-z]", line) and not re.search(DATE_TOKEN, line, re.I):
            strength_match=re.search(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|µg|g|ml|iu|%)\b", line, re.I)
            if strength_match:
                candidate=clean_value(line[:strength_match.start()])
                if candidate and len(candidate)<=80:
                    return candidate
            elif len(line)<=80 and not re.search(r"\b(?:mg|mcg|ml|g|iu)\b", line, re.I):
                return line
    return None

def extract_composition(text):
    return _label_value(text, [r"composition", r"contains", r"ingredients?", r"each\s+tablet\s+contains"])

def extract_manufacturer(text):
    return _label_value(text, [r"manufacturer", r"manufactured\s+by", r"mfg\s+by", r"marketed\s+by"])

def extract_strength(text):
    m = re.search(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|µg|g|ml|iu|%)\b", text or "", re.I)
    return clean_value(m.group(0)) if m else None

def extract_batch_number(text):
    patterns = [
        r"\bbatch\s*(?:no\.?|number)?\s*[:#=\-]?\s*([A-Za-z0-9][A-Za-z0-9./_-]{1,40})\b",
        r"\bb\s*\.?\s*no\.?\s*[:#=\-]?\s*([A-Za-z0-9][A-Za-z0-9./_-]{1,40})\b",
        r"\blot\s*[:#=\-]?\s*([A-Za-z0-9][A-Za-z0-9./_-]{1,40})\b",
    ]
    for p in patterns:
        m=re.search(p,text or "",re.I)
        if m:
            value=clean_value(m.group(1))
            if value and value.lower() not in {"no","number"}:
                return value
    return None

def _extract_labeled_date(text, labels):
    label = "|".join(labels)
    # Supports: MFG 08/2025, MFD: 08-2025, EXP 10/2026, EXP DATE: 10/2026,
    # and full DD/MM/YYYY forms. The returned value is the captured display value.
    patterns = [
        rf"(?:{label})\s*(?:date)?\s*[:#=\-]?\s*({DATE_TOKEN})",
        rf"(?:{label})\s*(?:date)?\s*[:#=\-]?\s*[A-Z]{{0,3}}\s*({DATE_TOKEN})",
    ]
    for p in patterns:
        m = re.search(p, text or "", re.I)
        if m:
            return clean_value(m.group(1))
    return None

def extract_manufacturing_date(text):
    return _extract_labeled_date(text, [r"mfg", r"mfd", r"manufacturing", r"manufactured", r"manufacture"])

def extract_expiry_date(text):
    return _extract_labeled_date(text, [r"exp", r"expiry", r"expires", r"expiry\s*date"])

def parse_medicine(text):
    text = _text(text)
    return {
        "medicine_name": extract_medicine_name(text),
        "composition": extract_composition(text),
        "manufacturer": extract_manufacturer(text),
        "strength": extract_strength(text),
        "batch_number": extract_batch_number(text),
        "manufacturing_date": extract_manufacturing_date(text),
        "expiry_date": extract_expiry_date(text),
    }
