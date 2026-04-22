from googletrans import Translator
import re

translator = Translator()

def detect_hindi(text: str) -> bool:
    """Detect if input text contains Hindi characters."""
    hindi_pattern = re.compile(r'[\u0900-\u097F]')
    return bool(hindi_pattern.search(text))

def translate_input(text: str, lang: str = "auto") -> str:
    """
    Translate input to English if it's in Hindi or another Indian language.

    Args:
        text: Input text to translate
        lang: Source language code (default: "auto" for auto-detection)

    Returns:
        Translated text in English
    """
    if lang == "en" or not text.strip():
        return text

    # Auto-detect Hindi
    if lang == "auto" and not detect_hindi(text):
        return text

    try:
        # Translate to English
        result = translator.translate(text, dest="en")
        return result.text
    except Exception as e:
        # Fallback: return original text if translation fails
        print(f"Translation error: {e}")
        return text

def translate_output(text: str, target_lang: str) -> str:
    """
    Translate output from English to target language.

    Args:
        text: English text to translate
        target_lang: Target language code (e.g., "hi" for Hindi)

    Returns:
        Translated text in target language
    """
    if target_lang == "en" or not text.strip():
        return text

    try:
        result = translator.translate(text, dest=target_lang)
        return result.text
    except Exception as e:
        print(f"Translation error: {e}")
        return text
