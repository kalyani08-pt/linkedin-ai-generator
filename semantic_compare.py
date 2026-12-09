"""Local embedding-based comparison with chunk-level pooling."""
from functools import lru_cache
import math
import re

@lru_cache(maxsize=1)
def get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")

def cosine_similarity(a, b):
    if len(a) != len(b) or not len(a):
        raise ValueError("Vectors must have equal, nonzero dimensions.")
    denom = math.sqrt(sum(float(x)**2 for x in a) * sum(float(y)**2 for y in b))
    if not denom:
        raise ValueError("Zero vector.")
    return max(-1.0, min(1.0, sum(float(x)*float(y) for x,y in zip(a,b)) / denom))

def chunks(text):
    words = text.split()
    return [" ".join(words[i:i+80]) for i in range(0,len(words),80)]

def semantic_similarity(original, revised, model=None):
    left, right = chunks(original), chunks(revised)
    if not left or not right:
        raise ValueError("Both texts must be nonempty.")
    model = model if model is not None else get_model()
    vectors = model.encode(left + right, normalize_embeddings=True)
    def pool(rows):
        return [sum(float(row[i]) for row in rows)/len(rows) for i in range(len(rows[0]))]
    return cosine_similarity(pool(vectors[:len(left)]), pool(vectors[len(left):]))

def numeric_changes(original, revised):
    pattern = r"\b\d+(?:[.,]\d+)*%?"
    old, new = set(re.findall(pattern, original)), set(re.findall(pattern, revised))
    return sorted(old-new), sorted(new-old)
