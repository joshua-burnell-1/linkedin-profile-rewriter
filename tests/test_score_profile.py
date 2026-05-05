"""
Tests for the Anti-buzzword dimension of score_profile.py.

The scoring math is specified in skill/reference/style-guardrails.md:

    score = 20
    score -= 2 * (banned phrase hits)
    score -= 3 * (AI pattern hits)
    score = max(0, score)

These tests are the source of truth for that contract. If you change the
scoring math, change the tests first, then make them pass.

Run with:
    pytest tests/ -v
"""

import sys
from pathlib import Path

import pytest

# Add the skill scripts dir to path so we can import score_profile
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skill" / "scripts"))

from score_profile import score_anti_buzzword  # noqa: E402


# =============================================================================
# Baseline: clean profiles score 20
# =============================================================================

class TestBaseline:
    def test_clean_profile_scores_full_points(self):
        clean = (
            "I led the migration of the ConvoIVR platform across Verizon, "
            "AT&T, and Cricket, scaling to 12,000 daily calls with a 38% "
            "reduction in average handle time."
        )
        assert score_anti_buzzword(clean) == 20

    def test_empty_string_scores_full_points(self):
        # No content means no violations; intentional, not a bug.
        assert score_anti_buzzword("") == 20

    def test_short_neutral_text_scores_full_points(self):
        assert score_anti_buzzword("I ship product.") == 20


# =============================================================================
# Banned phrase hits: -2 each
# =============================================================================

class TestBannedPhrases:
    def test_single_banned_phrase_deducts_two(self):
        text = "I drive synergy across teams."
        assert score_anti_buzzword(text) == 18

    def test_two_banned_phrases_deducts_four(self):
        text = "Results-driven thought leader who delivers outcomes."
        assert score_anti_buzzword(text) == 16

    def test_banned_phrase_match_is_case_insensitive(self):
        assert score_anti_buzzword("I drive SYNERGY.") == 18
        assert score_anti_buzzword("I drive Synergy.") == 18
        assert score_anti_buzzword("I drive synergy.") == 18

    @pytest.mark.parametrize(
        "phrase",
        [
            "results-driven",
            "synergy",
            "passionate about",
            "thought leader",
            "ninja",
            "rockstar",
            "guru",
            "best-in-class",
            "world-class",
            "game-changer",
            "move the needle",
            "at the end of the day",
        ],
    )
    def test_each_default_banned_phrase_is_detected(self, phrase):
        text = f"I am a {phrase} contributor."
        assert score_anti_buzzword(text) == 18, (
            f"Expected '{phrase}' to be detected as a banned phrase"
        )

    def test_leverage_verb_forms_all_detected(self):
        # The spec calls out leverage / leveraged / leverages / leveraging.
        for form in ["leverage", "leveraged", "leverages", "leveraging"]:
            text = f"I {form} cross-functional partnerships."
            assert score_anti_buzzword(text) == 18, (
                f"Expected verb form '{form}' to be detected"
            )


# =============================================================================
# AI-pattern hits: -3 each
# =============================================================================

class TestAIPatterns:
    def test_passionate_opener_deducts_three(self):
        text = "Passionate technologist building things that matter."
        assert score_anti_buzzword(text) == 17

    def test_driven_by_opener_deducts_three(self):
        text = "Driven by curiosity and a hunger to ship."
        assert score_anti_buzzword(text) == 17

    def test_tricolon_of_abstract_nouns_deducts_three(self):
        # -tion, -ment, -ence, -ance, -ity endings, three in a row
        text = "I focus on innovation, collaboration, and excellence."
        assert score_anti_buzzword(text) == 17

    def test_two_word_list_does_not_trigger_tricolon(self):
        # Two-item list is not a tricolon.
        text = "I focus on innovation and collaboration."
        assert score_anti_buzzword(text) == 20

    def test_with_a_passion_for_construction_deducts_three(self):
        text = "An engineer with a passion for distributed systems."
        assert score_anti_buzzword(text) == 17

    def test_not_just_about_construction_deducts_three(self):
        text = "It's not just about shipping, it's about shipping right."
        assert score_anti_buzzword(text) == 17


# =============================================================================
# Combined hits and floor
# =============================================================================

class TestCombinedAndFloor:
    def test_banned_phrase_plus_ai_pattern_stacks(self):
        # "Passionate" opener (-3) + "synergy" (-2) = 15
        text = "Passionate leader driving synergy across the org."
        assert score_anti_buzzword(text) == 15

    def test_score_never_goes_negative(self):
        # Pile on enough violations to overshoot zero, confirm floor.
        text = (
            "Passionate results-driven thought leader and rockstar ninja "
            "guru with a passion for synergy who leverages best-in-class, "
            "world-class, game-changing solutions to move the needle on "
            "innovation, collaboration, and excellence at the end of the day."
        )
        assert score_anti_buzzword(text) == 0

    def test_score_returns_integer(self):
        assert isinstance(score_anti_buzzword("clean text"), int)
        assert isinstance(score_anti_buzzword("synergy"), int)


# =============================================================================
# Spec compliance: false positives the spec explicitly calls out
# =============================================================================

class TestKnownEdgeCases:
    def test_leverage_as_noun_documented_behavior(self):
        # The spec acknowledges this is a known false positive that users
        # override per run. This test pins current behavior so a future
        # change is intentional.
        text = "We had competitive leverage in the negotiation."
        result = score_anti_buzzword(text)
        # Document whichever behavior the implementation chooses.
        # If treated as a hit: 18. If word-boundary excludes noun usage: 20.
        assert result in (18, 20), (
            "Leverage-as-noun handling is undefined in spec; "
            "pick one and update this test"
        )
