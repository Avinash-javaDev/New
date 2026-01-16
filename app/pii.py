import re

PATTERNS = {
    "EMAIL": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "PHONE": r"\b(\+?\d{1,3}[- ]?)?\d{10}\b",
    "CREDIT_CARD": r"\b(?:\d[ -]*?){13,16}\b",
    "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"
}

def mask_pii(text):
    masked = text
    for label, pattern in PATTERNS.items():
        masked = re.sub(pattern, f"[{label}_REDACTED]", masked)
    return masked
