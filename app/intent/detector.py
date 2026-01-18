def detect_intent(text: str) -> str:
    text = text.lower()

    # -------------------------------
    # Demo / Trial Booking (TOP PRIORITY)
    # -------------------------------
    if any(k in text for k in [
        # English
        "demo", "book", "booking", "schedule",
        "meeting", "call", "appointment",
        "trial", "free demo", "free trial",
        # Hindi / Hinglish
        "डेमो", "बुक", "बुकिंग", "ट्रायल", "फ्री"
    ]):
        return "BOOK_DEMO"

    # -------------------------------
    # Pricing & Plans
    # -------------------------------
    if any(k in text for k in [
        # English
       "plan", "price", "pricing", "cost", "₹", "rupees",
        "plan", "plans", "subscription", "billing",
        "starter", "partner", "ultimate", "enterprise",
        "monthly", "yearly", "annual","differnt pricing"
        # Hindi / Hinglish
        "कीमत", "दाम", "प्लान", "प्राइस", "रुपये"
    ]):
        return "PRICING"

    # -------------------------------
    # Features & Capabilities
    # -------------------------------
    if any(k in text for k in [
        # English
        "feature", "features", "capability", "capabilities",
        "what can", "what does", "how does",
        "automation", "ai", "chatbot", "whatsapp",
        "email", "voice", "backup", "security",
        # Hindi / Hinglish
        "फीचर", "सुविधा", "किया करता", "क्या कर",
        "बैकअप", "सिक्योरिटी", "कैसे काम"
    ]):
        return "FEATURES"

    # -------------------------------
    # Product / Platform
    # -------------------------------
    if any(k in text for k in [
        # English
        "product", "products", "solution", "solutions",
        "platform", "tool", "software",
        # Hindi / Hinglish
        "प्रोडक्ट", "सिस्टम", "प्लेटफॉर्म"
    ]):
        return "PRODUCTS"

    # -------------------------------
    # FAQ / Support (LOW PRIORITY)
    # -------------------------------
    if any(k in text for k in [
        "support", "help", "documentation", "faq",
        "contact", "issue", "problem",
        "सपोर्ट", "मदद"
    ]):
        return "FAQ"

    return "GENERAL"
