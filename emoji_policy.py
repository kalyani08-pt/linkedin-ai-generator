"""Shared emoji preferences and deterministic formatting fallback."""
import emoji

EMOJI_RANGES = {"None": (0, 0), "Minimal": (1, 2), "Moderate": (3, 5)}
EMOJI_INSTRUCTIONS = {
    "None": "Use zero emojis anywhere.",
    "Minimal": "Use 1-2 actual Unicode emojis relevant to the topic, placed naturally in the hook or body (for example 💡 or ✨).",
    "Moderate": "Use 3-5 actual Unicode emojis, distributed naturally across the hook and body. Avoid emoji clusters and keep the tone professional."
}
CATEGORY_ICONS = {
    "Internship": ("💼", "📚", "✨"),
    "Achievement": ("🎯", "🌟", "✨"),
    "Project showcase": ("💡", "🛠️", "✨"),
    "Educational": ("📚", "💡", "📝"),
    "Announcement": ("📢", "✨", "📌"),
    "Career update": ("💼", "🎯", "✨")
}

def enforce_emoji_preference(text, preference, category="General"):
    """Adjust emoji count only; preserve wording and hashtag lines."""
    minimum, maximum = EMOJI_RANGES[preference]
    spans = emoji.emoji_list(text)
    for item in reversed(spans[maximum:]):
        text = text[:item["match_start"]] + text[item["match_end"]:]
    missing = max(0, minimum - emoji.emoji_count(text))
    if not missing:
        return text
    icons = CATEGORY_ICONS.get(category, ("💡", "✨", "📌"))
    lines = text.splitlines()
    candidates = [i for i, line in enumerate(lines) if line.strip() and not line.lstrip().startswith("#")]
    if not candidates:
        return text
    for i in range(missing):
        pos = candidates[i % len(candidates)]
        lines[pos] = icons[i % len(icons)] + " " + lines[pos]
    return "\n".join(lines)
