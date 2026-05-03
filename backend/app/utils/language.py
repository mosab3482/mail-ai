try:
    from langdetect import detect
except ImportError:
    detect = None

def detect_language(text: str) -> str:
    """
    Detect if text is Arabic or English.
    Falls back to English if detection fails.
    """
    # Quick Arabic character check (most reliable for short texts)
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    if arabic_chars > len(text) * 0.2:
        return "ar"

    # Use langdetect as fallback for longer texts
    if detect and len(text) > 20:
        try:
            lang = detect(text)
            return "ar" if lang == "ar" else "en"
        except Exception:
            pass

    return "en"
