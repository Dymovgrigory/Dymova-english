"""Retired public team profiles. Do not mutate private CRM/history."""
import re

_FORMER = re.compile(r"\b(?:кальченко|прокудин[а-яё]*|kalchenko|prokudina)\b", re.I)
_FULL = re.compile(r"\b(?:анастаси[яиюей]+\s+кальченко|кальченко\s+анастаси[яиюей]+|мари[яиюей]+\s+прокудин[а-яё]*|прокудин[а-яё]*\s+мари[яиюей]+)\b", re.I)

def mentions_former(text: str) -> bool:
    return bool(_FORMER.search(text or ""))

def is_former_name(value: str) -> bool:
    return bool(_FULL.fullmatch((value or "").strip()))

def public_teacher(value: str) -> str:
    return "" if mentions_former(value) else value

def public_caption(value: str) -> str:
    if not mentions_former(value):
        return value
    clean = _FORMER.sub("", _FULL.sub("", value or ""))
    return " ".join(clean.split()).strip(" ,;–—-") or "Занятие"
