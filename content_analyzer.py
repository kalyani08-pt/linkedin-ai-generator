"""Local, English-language NLP metrics; no generative API calls."""
import re
from collections import Counter
import emoji
from emoji_policy import EMOJI_RANGES
import textstat
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from functools import lru_cache

WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*|\d+(?:\.\d+)?", re.UNICODE)
HASHTAG = re.compile(r"(?<!\w)#\w+", re.UNICODE)
STOP = set("a an the and or but to of in on for with at by from as is are was were be been being it its this that these those i me my we our you your they their he she his her them us has have had do does did can could will would should not so if then than very also about into through all more some just out up over".split())
RANGES = {"Short": (50, 90), "Medium": (100, 180), "Long": (200, 300)}

@lru_cache(maxsize=1)
def sentiment_analyzer():
    return SentimentIntensityAnalyzer()

def analyze_content(text):
    tags = HASHTAG.findall(text)
    body = HASHTAG.sub("", text)
    body = re.sub(r"https?://\S+", "", body)
    words = WORD.findall(body)
    normalized = [w.casefold() for w in words]
    n = len(words)
    sentences = [s for s in re.split(r"[.!?]+|\n+", body) if WORD.search(s)]
    score = sentiment_analyzer().polarity_scores(body)
    compound = score["compound"]
    return {
        "words": n, "sentences": len(sentences), "characters": len(text),
        "readability": round(textstat.flesch_reading_ease(body), 1) if n else None,
        "diversity": round(100 * len(set(normalized)) / n, 1) if n else 0.0,
        "hashtags": tags, "emoji_count": emoji.emoji_count(text),
        "keywords": Counter(w for w in normalized if w not in STOP and w.isalpha() and len(w)>2).most_common(8),
        "sentiment": score,
        "sentiment_label": "Positive" if compound >= .05 else "Negative" if compound <= -.05 else "Neutral"
    }

def validate_content(metrics, length, hashtag_count, emojis):
    low, high = RANGES[length]
    checks = {
        f"Word count within {low}-{high} words": low <= metrics["words"] <= high,
        f"Exactly {hashtag_count} hashtags": len(metrics["hashtags"]) == hashtag_count
    }
    if emojis == "None":
        checks["No emojis"] = metrics["emoji_count"] == 0
    else:
        minimum, maximum = EMOJI_RANGES[emojis]
        checks[f"Emoji count within {minimum}-{maximum}"] = minimum <= metrics["emoji_count"] <= maximum
    return checks
