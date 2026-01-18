import re

def extract_date(text: str) -> str | None:
    """
    Extracts a date-like string from English or Hindi input.
    Example:
      - "25 January 2026"
      - "25 जनवरी 2026"
    """
    date_pattern = r"\b(\d{1,2}\s+[A-Za-z\u0900-\u097F]+\s+\d{4})\b"
    match = re.search(date_pattern, text)
    return match.group(1) if match else None
