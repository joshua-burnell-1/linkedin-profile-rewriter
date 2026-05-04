# ABOUTME: Deterministic scorer for the linkedin-profile-rewriter rubric.
# ABOUTME: Scores Anti-buzzword and Keyword match dimensions; LLM grades the other three.

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass, field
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

AI_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?:^|[.!?]\s+)(Passionate|Driven by)\b", re.IGNORECASE),
    re.compile(
        r"\b\w+(?:tion|ment|ence|ance|ity)s?\s*,\s*"
        r"\w+(?:tion|ment|ence|ance|ity)s?\s*,?\s*and\s+"
        r"\w+(?:tion|ment|ence|ance|ity)s?\b",
        re.IGNORECASE,
    ),
    re.compile(r"\bwith a passion for\b", re.IGNORECASE),
    re.compile(r"it'?s not just about .+?,?\s*it'?s about", re.IGNORECASE),
]

BANNED_DEDUCTION = 2
AI_PATTERN_DEDUCTION = 3
STUFFING_THRESHOLD = 3
STUFFING_DEDUCTION = 3


@dataclass
class Finding:
    kind: str
    detail: str
    deduction: int


@dataclass
class AntiBuzzwordResult:
    score: int
    findings: list[Finding] = field(default_factory=list)


@dataclass
class KeywordMatchResult:
    score: int
    coverage_pct: float
    matched: list[str]
    missed: list[str]
    stuffed: list[str]


def score_anti_buzzword(
    text: str,
    banned_phrases: list[str] | None = None,
) -> AntiBuzzwordResult:
    if banned_phrases is None:
        banned_phrases = DEFAULT_BANNED_PHRASES

    score = 20
    findings: list[Finding] = []
    text_lower = text.lower()

    for phrase in banned_phrases:
        pattern = re.compile(r"\b" + re.escape(phrase.lower()) + r"\b")
        hits = pattern.findall(text_lower)
        for _ in hits:
            findings.append(Finding(kind="banned_phrase", detail=phrase, deduction=BANNED_DEDUCTION))
            score -= BANNED_DEDUCTION

    for pattern in AI_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(
                Finding(
                    kind="ai_pattern",
                    detail=match.group(0).strip(),
                    deduction=AI_PATTERN_DEDUCTION,
                )
            )
            score -= AI_PATTERN_DEDUCTION

    return AntiBuzzwordResult(score=max(0, score), findings=findings)


def score_keyword_match(text: str, jd_keywords: list[str]) -> KeywordMatchResult:
    if not jd_keywords:
        return KeywordMatchResult(
            score=0, coverage_pct=0.0, matched=[], missed=[], stuffed=[]
        )

    text_lower = text.lower()
    matched: list[str] = []
    missed: list[str] = []
    stuffed: list[str] = []

    for keyword in jd_keywords:
        pattern = re.compile(r"\b" + re.escape(keyword.lower()) + r"\b")
        count = len(pattern.findall(text_lower))
        if count > 0:
            matched.append(keyword)
            if count > STUFFING_THRESHOLD:
                stuffed.append(keyword)
        else:
            missed.append(keyword)

    coverage_pct = (len(matched) / len(jd_keywords)) * 100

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

    score -= STUFFING_DEDUCTION * len(stuffed)
    score = max(0, score)

    return KeywordMatchResult(
        score=score,
        coverage_pct=round(coverage_pct, 1),
        matched=matched,
        missed=missed,
        stuffed=stuffed,
    )


def score(
    profile_text: str,
    jd_keywords: list[str],
    banned_phrases: list[str] | None = None,
) -> dict:
    if not profile_text.strip():
        empty_kw = KeywordMatchResult(
            score=0, coverage_pct=0.0, matched=[], missed=list(jd_keywords), stuffed=[]
        )
        return {
            "warning": "Empty profile",
            "anti_buzzword": asdict(AntiBuzzwordResult(score=20)),
            "keyword_match": asdict(empty_kw),
            "deterministic_subtotal": 20,
        }

    ab = score_anti_buzzword(profile_text, banned_phrases)
    km = score_keyword_match(profile_text, jd_keywords)
    return {
        "anti_buzzword": asdict(ab),
        "keyword_match": asdict(km),
        "deterministic_subtotal": ab.score + km.score,
    }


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

    result = score(profile_text, jd_keywords, banned_phrases)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
