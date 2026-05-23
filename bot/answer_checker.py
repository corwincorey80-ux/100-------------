import re

# Ответы, которые считаются «ничего не сделано»
NEGATIVE_PATTERNS = [
    r"^ничего$",
    r"^ничего\s*не\s*сдел",
    r"^не\s*сдел",
    r"^ничего\s*не",
    r"^ноль$",
    r"^0$",
    r"^нет$",
    r"^неа$",
    r"^никак$",
    r"^пропуст",
    r"^без\s*дел",
    r"^отдыхал",
    r"^ленил",
    r"^забыл",
    r"^не\s*успел",
    r"^не\s*получ",
    r"^пусто$",
    r"^—$",
    r"^-$",
    r"^\.+$",
]

_negative_re = [re.compile(p, re.IGNORECASE) for p in NEGATIVE_PATTERNS]


def is_negative_answer(text: str) -> bool:
    """True, если ответ похож на «ничего не сделано»."""
    cleaned = text.strip()
    if not cleaned:
        return True
    if len(cleaned) < 3:
        return True
    for pattern in _negative_re:
        if pattern.search(cleaned):
            return True
    return False
