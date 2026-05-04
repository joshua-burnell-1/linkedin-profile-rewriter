# ABOUTME: Unit tests for score_profile.py covering rubric dimensions and edge cases.
# ABOUTME: Pure deterministic tests, no LLM calls. Run via: python -m unittest test_scorer.py

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from score_profile import (  # noqa: E402
    score,
    score_anti_buzzword,
    score_keyword_match,
)


class TestAntiBuzzword(unittest.TestCase):
    def test_zero_hits_keeps_perfect_score(self):
        text = (
            "I shipped Claude Computer Use to 4 enterprise design partners. "
            "One ran it on 12,000 support tickets per week."
        )
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 20)
        self.assertEqual(result.findings, [])

    def test_three_banned_phrases_deducts_six(self):
        text = "As a results-driven leader, I leveraged synergy across teams."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 14)
        self.assertEqual(len(result.findings), 3)
        kinds = {f.kind for f in result.findings}
        self.assertEqual(kinds, {"banned_phrase"})

    def test_ten_banned_phrases_floors_at_zero(self):
        text = (
            "results-driven, synergy, passionate about, thought leader, ninja, "
            "rockstar, guru, best-in-class, world-class, game-changer."
        )
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 0)

    def test_ai_pattern_passionate_at_start(self):
        text = "Passionate technologist building things that matter."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 17)
        self.assertTrue(any(f.kind == "ai_pattern" for f in result.findings))

    def test_ai_pattern_tricolon(self):
        text = "I value innovation, collaboration, and excellence."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 17)
        self.assertTrue(any(f.kind == "ai_pattern" for f in result.findings))

    def test_ai_pattern_with_a_passion_for(self):
        text = "An engineer with a passion for distributed systems."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 17)

    def test_ai_pattern_its_not_just_about(self):
        text = "It's not just about shipping code, it's about shipping outcomes."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 17)

    def test_combined_banned_and_ai_pattern(self):
        text = "I'm passionate about innovation, collaboration, and excellence."
        result = score_anti_buzzword(text)
        # passionate about (-2) + tricolon (-3) = -5
        self.assertEqual(result.score, 15)

    def test_word_boundary_does_not_match_substring(self):
        # "gurus" should NOT match "guru" — literal word match only.
        text = "We work with several gurus in the industry."
        result = score_anti_buzzword(text)
        self.assertEqual(result.score, 20)

    def test_custom_banned_list_overrides_default(self):
        text = "We are passionate about innovation."
        result = score_anti_buzzword(text, banned_phrases=["innovation"])
        # Default phrases not applied; only "innovation" counted.
        self.assertEqual(result.score, 18)
        self.assertEqual(len(result.findings), 1)


class TestKeywordMatch(unittest.TestCase):
    def test_full_coverage_no_stuffing(self):
        text = "I work on machine learning, agents, and evaluation systems for production AI."
        keywords = ["machine learning", "agents", "evaluation"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.score, 20)
        self.assertEqual(result.coverage_pct, 100.0)
        self.assertEqual(result.stuffed, [])
        self.assertEqual(set(result.matched), set(keywords))

    def test_partial_coverage_50_percent(self):
        text = "I work on machine learning and evaluation."
        keywords = ["machine learning", "agents", "evaluation", "fine-tuning"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.coverage_pct, 50.0)
        self.assertEqual(result.score, 10)
        self.assertEqual(set(result.missed), {"agents", "fine-tuning"})

    def test_coverage_80_percent_brackets_to_20(self):
        text = "I work on machine learning, agents, evaluation, and fine-tuning."
        keywords = ["machine learning", "agents", "evaluation", "fine-tuning", "RLHF"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.coverage_pct, 80.0)
        self.assertEqual(result.score, 20)

    def test_low_coverage_under_20_pct(self):
        text = "I worked on backend systems."
        keywords = ["machine learning", "agents", "evaluation", "fine-tuning", "RLHF"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.score, 0)

    def test_stuffing_penalty_single_keyword(self):
        text = "agents agents agents agents and machine learning."
        keywords = ["agents", "machine learning"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.stuffed, ["agents"])
        # Coverage 100% → 20, stuffing of "agents" → -3 = 17
        self.assertEqual(result.score, 17)

    def test_stuffing_threshold_at_three_does_not_trigger(self):
        text = "agents are useful. We build agents. The agents work."
        keywords = ["agents"]
        result = score_keyword_match(text, keywords)
        # Exactly 3 occurrences — at threshold, no penalty
        self.assertEqual(result.stuffed, [])
        self.assertEqual(result.score, 20)

    def test_empty_keywords_returns_zero(self):
        result = score_keyword_match("any text", [])
        self.assertEqual(result.score, 0)
        self.assertEqual(result.coverage_pct, 0.0)

    def test_case_insensitive_match(self):
        text = "I work on Machine Learning systems."
        keywords = ["machine learning"]
        result = score_keyword_match(text, keywords)
        self.assertEqual(result.score, 20)


class TestScoreOrchestrator(unittest.TestCase):
    def test_empty_profile_warns(self):
        result = score("", ["machine learning"])
        self.assertIn("warning", result)
        self.assertEqual(result["anti_buzzword"]["score"], 20)
        self.assertEqual(result["keyword_match"]["score"], 0)

    def test_whitespace_only_profile_warns(self):
        result = score("   \n  \t  ", ["agents"])
        self.assertIn("warning", result)

    def test_headline_only_scored_normally(self):
        text = "Staff Product Manager — AI Agents at Asurion"
        result = score(text, ["agents"])
        self.assertEqual(result["anti_buzzword"]["score"], 20)
        self.assertEqual(result["keyword_match"]["score"], 20)
        self.assertEqual(result["deterministic_subtotal"], 40)

    def test_non_english_does_not_crash(self):
        text = "私はプロダクトマネージャーです。"
        result = score(text, ["product"])
        self.assertIn("anti_buzzword", result)
        self.assertIn("keyword_match", result)
        self.assertEqual(result["keyword_match"]["score"], 0)

    def test_subtotal_sums_subscores(self):
        text = "I shipped agents to production."
        result = score(text, ["agents"])
        expected = result["anti_buzzword"]["score"] + result["keyword_match"]["score"]
        self.assertEqual(result["deterministic_subtotal"], expected)


if __name__ == "__main__":
    unittest.main()
