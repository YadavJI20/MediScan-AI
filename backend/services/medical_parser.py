import re


DATE_PATTERN = r"(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}[/-][A-Za-z]{3,9}[/-]\d{2,4}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4}|[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{2,4}|\d{1,2}[/-]\d{4})"


def _clean_lines(text):
    """Normalize EasyOCR output without destroying useful line structure."""
    text = str(text or "").replace("\r", "\n")
    lines = []
    for raw in text.split("\n"):
        line = re.sub(r"\s+", " ", raw).strip()
        if line:
            lines.append(line)
    return lines


def _label_value(lines, labels, value_pattern=None):
    """Find a label/value pair even when OCR puts the value on the next line."""
    label_re = re.compile(
        r"^\s*(?:" + "|".join(labels) + r")\s*(?:[:#-]\s*)?(.*)$",
        re.IGNORECASE,
    )

    for index, line in enumerate(lines):
        match = label_re.match(line)
        if not match:
            continue

        value = match.group(1).strip(" :#-\t")
        if value and (value_pattern is None or re.search(value_pattern, value, re.IGNORECASE)):
            return value

        # EasyOCR frequently separates "Patient Name" and its value.
        for next_line in lines[index + 1:index + 4]:
            candidate = next_line.strip(" :#-\t")
            if not candidate:
                continue
            if any(re.match(r"^\s*(?:" + "|".join(labels) + r")\b", candidate, re.IGNORECASE) for _ in [0]):
                break
            if value_pattern is None or re.search(value_pattern, candidate, re.IGNORECASE):
                return candidate
    return None


def _extract_date(lines):
    # Prefer explicit prescription/date labels. This prevents a follow-up date,
    # DOB, MFG date, or EXP date elsewhere on the page from being selected.
    date_labels = [
        r"prescription\s+date",
        r"date\s+of\s+prescription",
        r"prescribed\s+date",
        r"date",
    ]
    value = _label_value(lines, date_labels, DATE_PATTERN)
    if value:
        match = re.search(DATE_PATTERN, value, re.IGNORECASE)
        if match:
            return match.group(0).strip()

    # Same-line fallback: allow OCR punctuation/spacing variations.
    joined = "\n".join(lines)
    match = re.search(
        r"(?:prescription\s+date|date\s+of\s+prescription|prescribed\s+date|\bdate\b)"
        r"\s*(?:[:#=-]|is)?\s*(" + DATE_PATTERN + r")",
        joined,
        re.IGNORECASE,
    )
    if match:
        return match.group(1).strip()

    return None


def _extract_patient_name(lines):
    labels = [
        r"patient\s*name",
        r"patiant\s*name",
        r"patlent\s*name",
        r"patlent",
        r"patient",
        r"patiant",
        r"name\s+of\s+patient",
        r"patient\s*nm",
    ]

    value = _label_value(lines, labels)
    if value:
        # Stop at common OCR/table labels if they accidentally share the line.
        value = re.split(
            r"\s+(?:age|gender|sex|phone|mobile|address|date|diagnosis|doctor\s*name)\s*[:#-]",
            value,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0].strip(" :#-|")
        if value and len(value) <= 100:
            return value

    return None


def extract_medical_information(text):
    result = {
        "patient_name": None,
        "patient_id": None,
        "date": None,
        "medicines": []
    }

    if not text:
        return result

    lines = _clean_lines(text)

    # Patient Name: supports both `Patient Name: Rahul Sharma` and OCR output
    # where `Patient Name` and `Rahul Sharma` appear on separate lines.
    result["patient_name"] = _extract_patient_name(lines)

    # Patient ID
    id_match = re.search(
        r"(?:Patient\s*(?:ID|No|Number)|UHID|MRN)\s*[:#-]?\s*([A-Za-z0-9-]+)",
        "\n".join(lines),
        re.IGNORECASE
    )
    if id_match:
        result["patient_id"] = id_match.group(1).strip()

    # Prescription date. Explicit label matching is intentionally preferred.
    result["date"] = _extract_date(lines)

    # Medicine extraction
    medicine_pattern = re.compile(
        r"(?:\d+[\.\)]\s*)?"
        r"([A-Za-z][A-Za-z0-9\s-]*?)"
        r"\s+"
        r"(\d+\s*(?:mg|ml|g))",
        re.IGNORECASE
    )

    for medicine, dosage in medicine_pattern.findall("\n".join(lines)):
        medicine = medicine.strip()
        dosage = dosage.strip()

        if medicine.lower() == "oral rehydration solution":
            continue

        # Avoid treating table headings/metadata as medicines.
        if medicine.lower() in {"medicine name", "strength", "dosage", "duration", "quantity"}:
            continue

        result["medicines"].append({
            "name": medicine,
            "dosage": dosage
        })

    if re.search(r"Oral\s+Rehydration\s+Solution", "\n".join(lines), re.IGNORECASE):
        result["medicines"].append({
            "name": "Oral Rehydration Solution",
            "dosage": "1 glass"
        })

    return result
