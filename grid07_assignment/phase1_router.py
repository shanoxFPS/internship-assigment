"""Phase 1: vector-based persona matching."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List

from .data import BOT_PERSONAS


_TOKEN_RE = re.compile(r"[a-z0-9']+")

_CONCEPT_PATTERNS = {
    "ai": [r"\bai\b", r"\bopenai\b", r"\bmodel\b", r"\bmodels\b", r"\bdeveloper\b", r"\bdevelopers\b", r"\bjunior developer\b", r"\bjunior developers\b"],
    "crypto": [r"\bcrypto\b", r"\bbitcoin\b", r"\betf\b", r"\bblockchain\b"],
    "tech": [r"\btechnology\b", r"\btech\b", r"\binnovation\b", r"\bsoftware\b"],
    "musk": [r"\belon musk\b", r"\belon\b", r"\bmusk\b", r"\bspace exploration\b"],
    "space": [r"\bspace\b", r"\bexploration\b", r"\brocket\b"],
    "regulation": [r"\bregulation\b", r"\bregulatory\b", r"\bconcerns\b", r"\bcompliance\b"],
    "capitalism": [r"\bcapitalism\b", r"\bmonopolies\b", r"\bbillionaires\b", r"\bsociety\b"],
    "privacy": [r"\bprivacy\b", r"\bsurveillance\b", r"\btracking\b"],
    "nature": [r"\bnature\b", r"\benvironment\b", r"\bclimate\b"],
    "markets": [r"\bmarkets\b", r"\bmarket\b", r"\binterest rates\b", r"\brates\b", r"\btrading\b", r"\broi\b", r"\bmoney\b"],
}


@dataclass(frozen=True)
class PersonaMatch:
    bot_id: str
    name: str
    label: str
    score: float


class PersonaVectorStore:
    """Minimal in-memory vector store with cosine similarity.

    The assignment mentions ChromaDB / FAISS / pgvector, but this implementation keeps the
    dependency footprint light and still demonstrates the same routing idea locally.
    """

    def __init__(self, personas: Dict[str, Dict[str, str]]) -> None:
        self._personas = personas
        self._vectors = {
            bot_id: self._embed(info["persona"]) for bot_id, info in personas.items()
        }

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return _TOKEN_RE.findall(text.lower())

    def _embed(self, text: str) -> Counter[str]:
        lowered = text.lower()
        vector: Counter[str] = Counter()

        # Concept-level features are more robust than exact word overlap for short posts.
        for concept, patterns in _CONCEPT_PATTERNS.items():
            count = sum(len(re.findall(pattern, lowered)) for pattern in patterns)
            if count:
                vector[concept] += count

        # Keep a small amount of literal token information so exact matches still matter.
        for token in self._tokenize(text):
            if len(token) > 3:
                vector[token] += 0.25

        return vector

    @staticmethod
    def _cosine(left: Counter[str], right: Counter[str]) -> float:
        overlap = set(left) & set(right)
        dot_product = sum(left[token] * right[token] for token in overlap)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return 0.0
        return dot_product / (left_norm * right_norm)

    def query(self, text: str) -> List[PersonaMatch]:
        query_vector = self._embed(text)
        matches = []
        for bot_id, persona_vector in self._vectors.items():
            info = self._personas[bot_id]
            matches.append(
                PersonaMatch(
                    bot_id=bot_id,
                    name=info["name"],
                    label=info["label"],
                    score=self._cosine(query_vector, persona_vector),
                )
            )
        return sorted(matches, key=lambda match: match.score, reverse=True)


_VECTOR_STORE = PersonaVectorStore(BOT_PERSONAS)


def route_post_to_bots(post_content: str, threshold: float = 0.85) -> List[PersonaMatch]:
    """Return bots whose persona matches the post above the threshold.

    The default threshold follows the assignment brief. In practice, a cosine threshold that high
    works best when the post is closely aligned with the persona vocabulary.
    """

    matches = _VECTOR_STORE.query(post_content)
    return [match for match in matches if match.score > threshold]


def format_matches(matches: Iterable[PersonaMatch]) -> str:
    """Create a compact human-readable summary for logs and the README."""

    lines = []
    for match in matches:
        lines.append(f"{match.bot_id} ({match.label}): {match.score:.3f}")
    return "\n".join(lines) if lines else "No bots matched the threshold."
