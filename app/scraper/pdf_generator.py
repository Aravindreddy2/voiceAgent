from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4

# -------------------------------
# Paths
# -------------------------------
CLEAN_DIR = Path("data/cleaned_text")
PDF_DIR = Path("data/pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PDF = PDF_DIR / "QuantixOne_Knowledge_Base.pdf"

# -------------------------------
# Styles
# -------------------------------
styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "TitleStyle",
    parent=styles["Heading1"],
    fontSize=18,
    spaceAfter=16
)

SECTION_STYLE = ParagraphStyle(
    "SectionStyle",
    parent=styles["Heading2"],
    fontSize=14,
    spaceAfter=12
)

BODY_STYLE = ParagraphStyle(
    "BodyStyle",
    parent=styles["Normal"],
    fontSize=10,
    spaceAfter=8
)

# -------------------------------
# Helper Functions
# -------------------------------

def add_section_title(story, title):
    story.append(Paragraph(title, SECTION_STYLE))
    story.append(Spacer(1, 12))


def add_body_text(story, text):
    for block in text.split("\n\n"):
        story.append(Paragraph(block, BODY_STYLE))
        story.append(Spacer(1, 6))


# -------------------------------
# PDF Builder
# -------------------------------

def build_pdf():
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),  # 🔴 FIX: convert Path → str
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    story = []

    # Main Title
    story.append(Paragraph("QuantixOne – Official Knowledge Base", TITLE_STYLE))
    story.append(Spacer(1, 20))

    # Add each section
    for file in sorted(CLEAN_DIR.glob("*.txt")):
        section_name = file.stem.replace("_", " ").title()

        add_section_title(story, section_name)

        with open(file, "r", encoding="utf-8") as f:
            content = f.read()

        add_body_text(story, content)
        story.append(PageBreak())

    doc.build(story)
    print(f"[✓] PDF created successfully: {OUTPUT_PDF}")


# -------------------------------
# Entry Point
# -------------------------------

if __name__ == "__main__":
    build_pdf()
