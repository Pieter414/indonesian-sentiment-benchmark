"""Nuansa v1: scripts/train_public.py at 6ea17ea5935d9797d522a0f7654173e982f82b1a."""

import re

_EMOJI = {
    symbol: word
    for word, symbols in {
        "cinta": "❤🩷💗💖💕🥰😍😘🫶🫰♥",
        "keren": "🔥👍🤩✨💯🙌👌🥳🎉",
        "tepuk": "👏",
        "enak": "😋🤤",
        "nangis": "😭",
        "ketawa": "😂🤣😹",
        "mohon": "🥺🙏🙇",
        "kesal": "🙄😬😒🤦",
        "sarkas": "🙃🗿😐",
        "marah": "😡🤬😤👎😠🤮🤢",
        "kecewa": "💔",
        "sedih": "😢😔😞😩😓🥲🤕",
        "senyum": "😊😁😄😅☺🤗😌",
    }.items()
    for symbol in symbols
}
_TAGS = {
    tag: f" emoji {word} "
    for word, tags in {
        "nangis": ("menangis", "cry", "weep"),
        "ketawa": ("laughwithtears",),
        "senyum": ("happy", "smile"),
        "cinta": ("loveface",),
        "enak": ("yummy",),
        "keren": ("cool",),
        "marah": ("angry", "rage"),
        "kesal": ("sulk", "disdain"),
        "sedih": ("wronged",),
        "sarkas": ("speechless",),
        "kaget": ("shock", "surprised", "scream"),
    }.items()
    for tag in tags
}


def expand(text: str) -> tuple[str, bool]:
    text = re.sub(
        r"\[([a-z]+)\]", lambda m: _TAGS.get(m[1].lower(), m[0]), text, flags=re.IGNORECASE
    )
    parts = []
    previous = None
    for char in text.replace("\ufe0f", ""):
        word = _EMOJI.get(char)
        if word is None:
            parts.append(char)
        elif word != previous:
            parts.append(f" emoji {word} ")
        if not char.isspace():
            previous = word
    normalized = " ".join("".join(parts).split())
    if len(normalized) > 360:
        return f"{normalized[:230].rstrip()} ... {normalized[-120:].lstrip()}", True
    return normalized, False
