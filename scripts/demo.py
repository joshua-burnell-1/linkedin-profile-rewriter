"""
Demo CLI for the linkedin-profile-rewriter scoring engine.

Runs the deterministic dimensions (Anti-buzzword, Keyword match) without
requiring Claude or any LLM. Useful for:

  - Showing reviewers the scoring math actually works
  - Comparing a before/after rewrite to see the score delta
  - Iterating on a draft without burning model calls

Usage:

    # Score a single profile
    python scripts/demo.py --profile examples/before.md

    # Score with a job description's keywords
    python scripts/demo.py --profile examples/after.md --jd examples/jd.md

    # Compare before and after
    python scripts/demo.py --compare examples/before.md examples/after.md

LLM-graded dimensions (Clarity, Specificity, Story arc) are stubbed with
"requires LLM" placeholders. The full skill runs them via Claude; this
demo intentionally only shows the deterministic math.
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

# Add the skill scripts dir so we can import the real scorer
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skill" / "scripts"))

from score_profile import (  # noqa: E402
    find_banned_phrases,
    find_ai_patterns,
    score_anti_buzzword,
    score_keyword_match,
)


# ANSI color codes. No external dependency; falls back gracefully if piped.
class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    CYAN = "\033[36m"


def colorize(text: str, color: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"{color}{text}{Color.RESET}"


@dataclass
class ProfileScore:
    path: Path
    anti_buzzword: int
    keyword_match: int
    banned_hits: list[tuple[str, int]]   # (phrase, line_number)
    ai_pattern_hits: list[tuple[str, int]]

    @property
    def deterministic_total(self) -> int:
        return self.anti_buzzword + self.keyword_match

    @property
    def deterministic_max(self) -> int:
        # Two dimensions, 20 each.
        return 40


def score_profile(profile_path: Path, keywords: list[str]) -> ProfileScore:
    text = profile_path.read_text()
    return ProfileScore(
        path=profile_path,
        anti_buzzword=score_anti_buzzword(text),
        keyword_match=score_keyword_match(text, keywords),
        banned_hits=find_banned_phrases(text),
        ai_pattern_hits=find_ai_patterns(text),
    )


def color_for_score(score: int, max_score: int) -> str:
    pct = score / max_score
    if pct >= 0.85:
        return Color.GREEN
    if pct >= 0.6:
        return Color.YELLOW
    return Color.RED


def render_score_line(label: str, score: int, max_score: int) -> str:
    bar_width = 20
    filled = int(bar_width * score / max_score)
    bar = "█" * filled + "░" * (bar_width - filled)
    color = color_for_score(score, max_score)
    return (
        f"  {label:<18} "
        f"{colorize(bar, color)} "
        f"{colorize(f'{score}/{max_score}', color + Color.BOLD)}"
    )


def print_single_report(result: ProfileScore) -> None:
    print()
    print(colorize(f"=== {result.path.name} ===", Color.BOLD + Color.CYAN))
    print()
    print(colorize("Deterministic dimensions:", Color.BOLD))
    print(render_score_line("Anti-buzzword", result.anti_buzzword, 20))
    print(render_score_line("Keyword match", result.keyword_match, 20))
    print()
    print(colorize("LLM-graded dimensions (run full skill for these):", Color.DIM))
    print(colorize("  Clarity            requires LLM", Color.DIM))
    print(colorize("  Specificity        requires LLM", Color.DIM))
    print(colorize("  Story arc          requires LLM", Color.DIM))
    print()

    if result.banned_hits:
        print(colorize("Banned phrases found:", Color.BOLD + Color.YELLOW))
        for phrase, line in result.banned_hits:
            print(f"  L{line}: {colorize(phrase, Color.RED)}")
        print()

    if result.ai_pattern_hits:
        print(colorize("AI-pattern hits:", Color.BOLD + Color.YELLOW))
        for pattern, line in result.ai_pattern_hits:
            print(f"  L{line}: {colorize(pattern, Color.RED)}")
        print()

    if not result.banned_hits and not result.ai_pattern_hits:
        print(colorize("No buzzword or AI-pattern violations found.", Color.GREEN))
        print()


def print_compare_report(before: ProfileScore, after: ProfileScore) -> None:
    print()
    print(colorize("=== before vs. after ===", Color.BOLD + Color.CYAN))
    print()

    def delta_str(b: int, a: int) -> str:
        d = a - b
        if d > 0:
            return colorize(f"(+{d})", Color.GREEN + Color.BOLD)
        if d < 0:
            return colorize(f"({d})", Color.RED + Color.BOLD)
        return colorize("(no change)", Color.DIM)

    print(f"  {'':18} {'before':>10}   {'after':>10}   delta")
    print(
        f"  {'Anti-buzzword':<18} "
        f"{before.anti_buzzword:>7}/20   "
        f"{after.anti_buzzword:>7}/20   "
        f"{delta_str(before.anti_buzzword, after.anti_buzzword)}"
    )
    print(
        f"  {'Keyword match':<18} "
        f"{before.keyword_match:>7}/20   "
        f"{after.keyword_match:>7}/20   "
        f"{delta_str(before.keyword_match, after.keyword_match)}"
    )
    print(
        f"  {'Total (det.)':<18} "
        f"{before.deterministic_total:>7}/40   "
        f"{after.deterministic_total:>7}/40   "
        f"{delta_str(before.deterministic_total, after.deterministic_total)}"
    )
    print()

    fixed_phrases = {p for p, _ in before.banned_hits} - {p for p, _ in after.banned_hits}
    new_phrases = {p for p, _ in after.banned_hits} - {p for p, _ in before.banned_hits}

    if fixed_phrases:
        print(colorize("Buzzwords removed:", Color.GREEN))
        for p in sorted(fixed_phrases):
            print(f"  - {p}")
        print()
    if new_phrases:
        print(colorize("Buzzwords introduced:", Color.RED))
        for p in sorted(new_phrases):
            print(f"  + {p}")
        print()


def extract_keywords_from_jd(jd_path: Path) -> list[str]:
    """Naive keyword extraction. Real skill does this with an LLM; this
    demo just splits on whitespace and filters short/stopword tokens so
    the keyword-match score is non-trivial."""
    stopwords = {
        "the", "and", "for", "with", "you", "your", "our", "are", "from",
        "this", "that", "will", "have", "has", "but", "not", "all", "any",
    }
    words = jd_path.read_text().lower().split()
    return [
        w.strip(".,;:()[]\"'")
        for w in words
        if len(w) > 4 and w not in stopwords
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Score a LinkedIn profile against the deterministic rubric.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--profile",
        type=Path,
        help="Path to a profile.md to score",
    )
    group.add_argument(
        "--compare",
        nargs=2,
        type=Path,
        metavar=("BEFORE", "AFTER"),
        help="Compare two profiles and show the delta",
    )
    parser.add_argument(
        "--jd",
        type=Path,
        default=None,
        help="Optional job description for keyword-match scoring",
    )
    args = parser.parse_args()

    keywords = extract_keywords_from_jd(args.jd) if args.jd else []

    if args.profile:
        result = score_profile(args.profile, keywords)
        print_single_report(result)
        return 0

    if args.compare:
        before_path, after_path = args.compare
        before = score_profile(before_path, keywords)
        after = score_profile(after_path, keywords)
        print_single_report(before)
        print_single_report(after)
        print_compare_report(before, after)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
