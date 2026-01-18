from pathlib import Path
from difflib import SequenceMatcher
import re

# -------------------------------
# Directories
# -------------------------------
RAW_DIR = Path("data/raw_html")
CLEAN_DIR = Path("data/cleaned_text")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------
# Configuration
# -------------------------------

# Keywords that should NEVER be removed
PROTECTED_KEYWORDS = [
    "₹", "$",
    "starter", "partner", "ultimate", "enterprise",
    "contacts", "funnels", "crm",
    "email", "whatsapp", "voice",
    "support", "trial", "pricing",
    "demo", "book", "free"
]

# Patterns for short but important lines
IMPORTANT_PATTERNS = [
    r"₹\s?\d+",                    # prices
    r"/month",                     # billing unit
    r"starter|partner|ultimate|enterprise",
    r"free trial",
    r"most popular",
    r"contact sales"
]

SIMILARITY_THRESHOLD = 0.80


# -------------------------------
# Helper Functions
# -------------------------------

def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def is_protected(text: str) -> bool:
    t = text.lower()
    if "?" in text:  # FAQs
        return True
    return any(k in t for k in PROTECTED_KEYWORDS)


def is_important_short_line(text: str) -> bool:
    t = text.lower()
    for pattern in IMPORTANT_PATTERNS:
        if re.search(pattern, t):
            return True
    return False


# -------------------------------
# Core Cleaning Logic
# -------------------------------

def clean_lines(lines):
    seen_exact = set()
    cleaned = []

    for line in lines:
        # Normalize whitespace
        line = re.sub(r"\s+", " ", line).strip()

        # Skip empty lines
        if not line:
            continue

        # Allow short lines ONLY if important
        if len(line) < 20 and not is_important_short_line(line):
            continue

        # Exact deduplication
        if line in seen_exact:
            continue

        # Always keep protected content
        if is_protected(line):
            cleaned.append(line)
            seen_exact.add(line)
            continue

        # Controlled near-duplicate removal (only for long blocks)
        is_duplicate = False
        for existing in cleaned:
            if (
                not is_protected(existing)
                and len(existing) > 300
                and similarity(line, existing) > SIMILARITY_THRESHOLD
            ):
                is_duplicate = True
                break

        if not is_duplicate:
            cleaned.append(line)
            seen_exact.add(line)

    return cleaned


# -------------------------------
# Main Runner
# -------------------------------

def main():
    for file in RAW_DIR.glob("*.txt"):
        print(f"[+] Cleaning {file.name}")

        with open(file, "r", encoding="utf-8") as f:
            raw_lines = f.read().split("\n")

        cleaned_lines = clean_lines(raw_lines)

        out_file = CLEAN_DIR / file.name
        with open(out_file, "w", encoding="utf-8") as f:
            f.write("\n\n".join(cleaned_lines))

        print(f"[✓] Saved cleaned file: {out_file}")


if __name__ == "__main__":
    main()
