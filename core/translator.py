"""Optional translation helper with caching and safe fallback."""
from functools import lru_cache


@lru_cache(maxsize=512)
def _translate_cached(text: str, target_lang: str) -> str:
    try:
        from deep_translator import GoogleTranslator

        translated = GoogleTranslator(source="auto", target=target_lang).translate(text)
        return translated or text
    except Exception:
        return text


def translate(text: str, target_lang: str) -> str:
    if not text:
        return text
    return _translate_cached(str(text), str(target_lang or "en"))
