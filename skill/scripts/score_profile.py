# ABOUTME: Deterministic scorer for the linkedin-profile-rewriter rubric.
# ABOUTME: Scores Anti-buzzword and Keyword match dimensions; LLM grades the other three.

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


DEFAULT_BANNED_PHRASES: list[str] = [
    "results-driven",
    "synergy",
    "passionate about",
    "thought leader",
    "ninja",
    "rockstar",
    "guru",
    "leverage",
    "leveraged",
    "leverages",
    "leveraging",
    "best-in-class",
    "world-class",
    "game-changer",
    "move the needle",
    "at the end of the day",
]

# Each AI pattern is (name, compiled regex). Name is what surfaces in find_ai_patterns().
AI_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "passionate_or_driven_by_opener",
        re.compile(r"(?:^|[.!?]\s+)(Passionate|Driven by)\b", re.IGNORECASE),
    ),
    (
        "tricolon_of_abstract_nouns",
        re.compile(
            r"\b\w+(?:tion|ment|ence|ance|ity)s?\s*,\s*"
            r"\w+(?:tion|ment|ence|ance|ity)s?\s*,?\s*and\s+"
            r"\w+(?:tion|ment|ence|ance|ity)s?\b",
            re.IGNORECASE,
        ),
    ),
    ("with_a_passion_for", re.compile(r"\bwith a passion for\b", re.IGNORECASE)),
    (
        "not_just_about_its_about",
        re.compile(r"it'?s not just about .+?,?\s*it'?s about", re.IGNORECASE),
    ),
]

BANNED_DEDUCTION = 2
AI_PATTERN_DEDUCTION = 3
STUFFING_THRESHOLD = 3
STUFFING_DEDUCTION = 3


def _line_number_for_offset(text: str, offset: int) -> int:
    # 1-indexed line number containing the character at `offset`.
    return text.count("\n", 0, offset) + 1


def find_banned_phrases(
    text: str,
    banned_phrases: list[str] | None = None,
) -> list[tuple[str, int]]:
    """Return (phrase, line_number) for every banned-phrase hit in `text`.

    Match is case-insensitive with word boundaries. Hits are returned in
    document order. The same phrase appearing N times produces N entries.
    """
    if banned_phrases is None:
        banned_phrases = DEFAULT_BANNED_PHRASES

    hits: list[tuple[str, int]] = []
    for phrase in banned_phrases:
        pattern = re.compile(r"\b" + re.escape(phrase) + r"\b", re.IGNORECASE)
        for match in pattern.finditer(text):
            hits.append((phrase, _line_number_for_offset(text, match.start())))

    hits.sort(key=lambda h: h[1])
    return hits


def find_ai_patterns(text: str) -> list[tuple[str, int]]:
    """Return (pattern_name, line_number) for every AI-pattern hit in `text`.

    Hits are returned in document order.
    """
    hits: list[tuple[str, int]] = []
    for name, pattern in AI_PATTERNS:
        for match in pattern.finditer(text):
            hits.append((name, _line_number_for_offset(text, match.start())))

    hits.sort(key=lambda h: h[1])
    return hits


def score_anti_buzzword(
    text: str,
    banned_phrases: list[str] | None = None,
) -> int:
    """Score the Anti-buzzword rubric dimension.

    Math (per skill/reference/style-guardrails.md):
        score = 20
        score -= 2 * (banned phrase hits)
        score -= 3 * (AI pattern hits)
        score = max(0, score)
    """
    banned_hits = find_banned_phrases(text, banned_phrases)
    ai_hits = find_ai_patterns(text)
    score = 20 - BANNED_DEDUCTION * len(banned_hits) - AI_PATTERN_DEDUCTION * len(ai_hits)
    return max(0, score)


def score_keyword_match(text: str, keywords: list[str]) -> int:
    """Score the Keyword-match rubric dimension.

    Coverage tiers: 80%+ -> 20, 60%+ -> 15, 40%+ -> 10, 20%+ -> 5, else 0.
    Each keyword appearing more than STUFFING_THRESHOLD times costs
    STUFFING_DEDUCTION. Score is floored at 0.
    """
    if not keywords:
        return 0

    matched = 0
    stuffed = 0
    text_lower = text.lower()

    for keyword in keywords:
        pattern = re.compile(r"\b" + re.escape(keyword.lower()) + r"\b")
        count = len(pattern.findall(text_lower))
        if count > 0:
            matched += 1
            if count > STUFFING_THRESHOLD:
                stuffed += 1

    coverage_pct = (matched / len(keywords)) * 100

    if coverage_pct >= 80:
        score = 20
    elif coverage_pct >= 60:
        score = 15
    elif coverage_pct >= 40:
        score = 10
    elif coverage_pct >= 20:
        score = 5
    else:
        score = 0

    score -= STUFFING_DEDUCTION * stuffed
    return max(0, score)


def _read_lines(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Score a LinkedIn profile against the deterministic rubric dimensions (Anti-buzzword and Keyword match)."
    )
    parser.add_argument("--profile", type=Path, required=True, help="Path to profile markdown file.")
    parser.add_argument("--keywords", type=Path, required=True, help="Path to file with JD keywords, one per line.")
    parser.add_argument("--banned", type=Path, help="Optional override for banned phrases (one per line).")
    args = parser.parse_args()

    profile_text = args.profile.read_text(encoding="utf-8")
    jd_keywords = _read_lines(args.keywords)
    banned_phrases = _read_lines(args.banned) if args.banned else None

    anti_buzz = score_anti_buzzword(profile_text, banned_phrases)
    kw_match = score_keyword_match(profile_text, jd_keywords)
    banned_hits = find_banned_phrases(profile_text, banned_phrases)
    ai_hits = find_ai_patterns(profile_text)

    result = {
        "anti_buzzword": anti_buzz,
        "keyword_match": kw_match,
        "deterministic_subtotal": anti_buzz + kw_match,
        "banned_phrase_hits": [{"phrase": p, "line": ln} for p, ln in banned_hits],
        "ai_pattern_hits": [{"pattern": p, "line": ln} for p, ln in ai_hits],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
