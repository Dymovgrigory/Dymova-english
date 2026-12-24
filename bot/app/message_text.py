"""Plain-text chunking shared by MAX and Telegram."""

def split_plain_text(text: str, limit: int) -> list[str]:
    """Режет длинный текст на части по границам абзацев/строк/слов."""
    text = text or ""
    if len(text) <= limit:
        return [text] if text else []
    parts: list[str] = []
    rest = text
    while len(rest) > limit:
        window = rest[:limit]
        # Ищем ближайшую «красивую» границу с конца окна.
        for separator in ("\n\n", "\n", ". ", " "):
            cut = window.rfind(separator)
            if cut > limit // 2:
                window = rest[: cut + len(separator)]
                break
        parts.append(window.rstrip())
        rest = rest[len(window):].lstrip()
    if rest:
        parts.append(rest)
    return parts

