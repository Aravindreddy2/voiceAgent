from playwright.sync_api import sync_playwright
from pathlib import Path

OUTPUT_DIR = Path("data/raw_html")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PAGES = {
    "home.txt": "https://quantixone.com/",
    "products.txt": "https://quantixone.com/products",
    "features.txt": "https://quantixone.com/features",
    "pricing.txt": "https://quantixone.com/pricing",
    "aboutus.txt": "https://quantixone.com/aboutus",
    "free_demo.txt": "https://quantixone.com/free-demo",
}

def extract_visible_text(page):
    # JavaScript executed inside browser
    js_code = """
    () => {
        const elements = Array.from(document.body.querySelectorAll("*"));
        return elements
            .filter(el => {
                const style = window.getComputedStyle(el);
                return (
                    style &&
                    style.display !== "none" &&
                    style.visibility !== "hidden" &&
                    el.innerText &&
                    el.innerText.trim().length > 20
                );
            })
            .map(el => el.innerText.trim());
    }
    """
    return page.evaluate(js_code)


def clean_and_deduplicate(lines):
    seen = set()
    cleaned = []

    for line in lines:
        line = line.replace("\\n", " ").strip()

        if (
            len(line) < 30
            or "cookie" in line.lower()
            or "privacy policy" in line.lower()
            or "©" in line
        ):
            continue

        if line not in seen:
            seen.add(line)
            cleaned.append(line)

    return cleaned


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for filename, url in PAGES.items():
            print(f"[+] Scraping {url}")
            page.goto(url, timeout=60000)
            page.wait_for_timeout(6000)

            raw_text = extract_visible_text(page)
            final_text = clean_and_deduplicate(raw_text)

            file_path = OUTPUT_DIR / filename
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n\n".join(final_text))

            print(f"[✓] Saved full content: {file_path}")

        browser.close()


if __name__ == "__main__":
    main()
