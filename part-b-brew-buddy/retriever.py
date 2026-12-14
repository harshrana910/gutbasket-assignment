"""Lightweight TF-IDF knowledge base retriever for Brew Buddy (Part B).

Uses pure-Python TF-IDF (word unigrams, word bigrams, and down-weighted
character 4-grams) with lightweight Hinglish-to-English query normalization
so both English and Hinglish customer queries retrieve relevant KB entries
without making an extra LLM call.
"""

from collections import Counter
from dataclasses import dataclass
import math
from pathlib import Path
import re

try:
    from .config import KB_DIR
except ImportError:
    from config import KB_DIR

# Lightweight Hinglish -> English term expansion (no external API/LLM needed)
HINGLISH_SYNONYMS: dict[str, tuple[str, ...]] = {
    "paani": ("water",),
    "pani": ("water",),
    "ghante": ("hours", "steep"),
    "ghanta": ("hour", "hours"),
    "din": ("days", "day"),
    "hafte": ("weeks", "week"),
    "mahine": ("months",),
    "fridge": ("refrigerate", "refrigerated", "cold"),
    "thanda": ("cold", "chilled"),
    "thande": ("cold", "chilled"),
    "doodh": ("milk",),
    "dhoop": ("sunlight",),
    "kholne": ("opening", "opened"),
    "khulne": ("opening", "opened"),
    "banaye": ("brew", "make"),
    "banana": ("brew", "make"),
    "bana": ("brew", "make"),
    "rakhna": ("store", "refrigerate"),
    "rakhein": ("store", "refrigerate"),
    "rakh": ("store", "refrigerate"),
    "karun": ("store",),
    "kaise": ("how",),
    "kitne": ("how", "many"),
    "kitna": ("how", "much"),
    "chammach": ("teaspoon", "part"),
    "chhan": ("strain",),
    "chhanna": ("strain",),
    "ghar": ("home",),
    "khatam": ("finish",),
    "kab": ("when", "delivery"),
    "aayega": ("delivery", "arrive"),
    "aaya": ("arrived", "delivery"),
    "dawai": ("medicine", "medication"),
    "tabiyat": ("health",),
}

# Stopwords include common English/Hinglish function words plus generic
# brand/meta-request terms that do not distinguish KB topics.
_STOPWORDS = frozenset(
    {
        "a",
        "about",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "could",
        "does",
        "do",
        "for",
        "from",
        "give",
        "gutbasket",
        "has",
        "have",
        "help",
        "how",
        "i",
        "in",
        "is",
        "it",
        "know",
        "me",
        "my",
        "need",
        "of",
        "on",
        "or",
        "please",
        "product",
        "products",
        "recommend",
        "recommended",
        "recommends",
        "should",
        "tell",
        "that",
        "the",
        "this",
        "to",
        "want",
        "was",
        "what",
        "when",
        "where",
        "why",
        "will",
        "with",
        "would",
        "you",
        "your",
        "aur",
        "bhi",
        "hai",
        "hain",
        "ho",
        "ka",
        "ke",
        "ki",
        "ko",
        "kya",
        "mein",
        "se",
        "toh",
    }
)

_FEATURE_WEIGHTS = {
    "w": 1.0,   # Exact word unigram
    "b": 1.3,   # Word bigram (rewards exact multi-word concepts like coarse_ground)
    "c": 0.25,  # Down-weighted char 4-gram (bridges inflections without dominating)
}


@dataclass(frozen=True)
class KBDocument:
    """Represents a single knowledge base Markdown entry."""

    name: str
    content: str


@dataclass(frozen=True)
class RetrievedDocument:
    """Represents a retrieved KB document with its cosine similarity score."""

    name: str
    score: float
    content: str


def normalize_and_tokenize(text: str, expand_hinglish: bool = True) -> list[str]:
    """Normalize text into weighted word, bigram, and char 4-gram features.

    - Strips HTML comments and KB-XXX header prefixes.
    - Lowercases and removes English/Hinglish/meta stopwords.
    - Expands common Hinglish tokens into English equivalents for queries.
    - Emits word unigrams ('w:'), word bigrams ('b:'), and char 4-grams ('c:').
    """
    cleaned = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    cleaned = re.sub(r"#\s*KB-(?:EXTRA-)?\d+\s*:", " ", cleaned, flags=re.IGNORECASE)
    raw_words = re.findall(r"[a-z0-9]+", cleaned.lower())

    words: list[str] = []
    for word in raw_words:
        if word in _STOPWORDS:
            continue
        words.append(word)
        if expand_hinglish and word in HINGLISH_SYNONYMS:
            words.extend(HINGLISH_SYNONYMS[word])

    features: list[str] = [f"w:{w}" for w in words]

    # Word bigrams capture multi-word domain phrases (e.g., coarse_ground, cold_brew)
    for i in range(len(words) - 1):
        if words[i] != words[i + 1]:
            features.append(f"b:{words[i]}_{words[i + 1]}")

    # Light character 4-grams bridge inflections (e.g., refrigerate/refrigerated)
    for word in words:
        if len(word) >= 4:
            padded = f"<{word}>"
            for i in range(len(padded) - 3):
                features.append(f"c:{padded[i : i + 4]}")

    return features


class TFIDFRetriever:
    """TF-IDF index and cosine-similarity retriever over KB Markdown files."""

    def __init__(self, documents: list[KBDocument]) -> None:
        self.documents = documents
        self._idf: dict[str, float] = {}
        self._doc_vectors: list[dict[str, float]] = []
        self._build_index()

    @classmethod
    def from_directory(cls, kb_dir: Path = KB_DIR) -> "TFIDFRetriever":
        """Load all non-hidden Markdown files from kb_dir in sorted order."""
        if not kb_dir.exists():
            return cls([])

        docs: list[KBDocument] = []
        for path in sorted(kb_dir.iterdir()):
            if (
                path.is_file()
                and not path.name.startswith(".")
                and path.suffix.lower() == ".md"
            ):
                content = path.read_text(encoding="utf-8").strip()
                if content:
                    docs.append(KBDocument(name=path.name, content=content))
        return cls(docs)

    def _build_index(self) -> None:
        """Compute smooth IDF weights and L2-normalized TF-IDF document vectors."""
        num_docs = len(self.documents)
        if num_docs == 0:
            return

        doc_tokens: list[list[str]] = []
        df: Counter[str] = Counter()

        for doc in self.documents:
            tokens = normalize_and_tokenize(doc.content, expand_hinglish=False)
            doc_tokens.append(tokens)
            for term in set(tokens):
                df[term] += 1

        self._idf = {
            term: math.log((num_docs + 1) / (freq + 1)) + 1.0
            for term, freq in df.items()
        }

        for tokens in doc_tokens:
            self._doc_vectors.append(self._vectorize(tokens))

    def _vectorize(self, tokens: list[str]) -> dict[str, float]:
        """Convert token list into an L2-normalized, feature-weighted TF-IDF vector."""
        if not tokens:
            return {}

        counts = Counter(tokens)
        weights: dict[str, float] = {}
        for term, count in counts.items():
            idf = self._idf.get(term)
            if idf is None:
                continue
            tf = 1.0 + math.log(count)
            feature_scale = _FEATURE_WEIGHTS.get(term[0], 1.0)
            weights[term] = tf * idf * feature_scale

        norm = math.sqrt(sum(w * w for w in weights.values()))
        if norm == 0.0:
            return {}
        return {term: w / norm for term, w in weights.items()}

    def retrieve(
        self, query: str, top_k: int = 3, min_score: float = 0.15
    ) -> list[RetrievedDocument]:
        """Return up to top_k documents with cosine similarity >= min_score."""
        if not query or not query.strip() or not self.documents or top_k <= 0:
            return []

        query_tokens = normalize_and_tokenize(query, expand_hinglish=True)
        query_vec = self._vectorize(query_tokens)
        if not query_vec:
            return []

        scored: list[RetrievedDocument] = []
        for doc, doc_vec in zip(self.documents, self._doc_vectors):
            score = sum(
                q_weight * doc_vec.get(term, 0.0)
                for term, q_weight in query_vec.items()
            )
            if score >= min_score:
                scored.append(
                    RetrievedDocument(
                        name=doc.name,
                        score=round(score, 4),
                        content=doc.content,
                    )
                )

        scored.sort(key=lambda item: (-item.score, item.name))
        return scored[:top_k]
