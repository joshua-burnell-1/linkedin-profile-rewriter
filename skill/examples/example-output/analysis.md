<!-- ABOUTME: Sample analysis.md output for the Maya Chen worked example. -->
<!-- ABOUTME: Demonstrates the iteration history, scoring breakdown, and source disclosures. -->

# Analysis Report — Maya Chen

**Profile rewritten for:** Product Manager, AI Agents @ Helix AI
**Date:** 2026-05-03
**Final score:** 92/100 — Quality bar reached at iteration 3

---

## Final scorecard

| Dimension | Score | Notes |
|---|---|---|
| Clarity | 18/20 | Headline names role + 2 signals + transition; About opens with concrete framing. |
| Specificity | 20/20 | 14 of 16 claims have a number, named system, or named outcome. |
| Anti-buzzword | 20/20 | 0 banned phrase hits, 0 AI patterns. |
| Story arc | 18/20 | All 4 parts present; transition between Middle and Now slightly compressed. |
| Keyword match | 16/20 | 9 of 11 JD-critical keywords present; 2 missed deliberately (see below). |
| **Total** | **92/100** | Quality bar = 90 with no dim <15. Cleared. |

---

## Iteration history

| # | Total | Clarity | Specificity | Anti-buzz | Story arc | KW | Change |
|---|---|---|---|---|---|---|---|
| 1 | 76 | 14 | 16 | 14 | 14 | 18 | Initial rewrite. Used resume facts + pattern brief + tone signals. |
| 2 | 86 | 16 | 18 | 20 | 14 | 18 | Removed 3 banned phrases (`leveraged`, `passionate about`, `move the needle`) from About. Tightened headline. |
| 3 | 92 | 18 | 20 | 20 | 18 | 16 | Restructured About to add explicit Beginning (engineer→PM origin) and Next (specific ask: high-stakes agent surfaces). |

**Voice drift across iterations:** 100 → 96 → 91. Within tolerance (drift threshold = 80).

**Exit reason:** Quality bar reached at iteration 3.

---

## JD keyword coverage

Critical keywords extracted from the Helix JD (`example-input/jd.md`):

| Keyword | In profile? | Count | Notes |
|---|---|---|---|
| agents | ✓ | 3 | Used in About and Headline. |
| platform | ✓ | 2 | About and Skills. |
| developer experience | ✓ | 1 | Skills (pinned). |
| evaluation | ✓ | 1 | Skills. |
| metrics | ✓ | 2 | About (task completion, intervention rate, cost-per-task). |
| reliability | ✓ | 3 | About — leads the framing. |
| API design | ✓ | 1 | Skills. |
| customer research | ✓ | 2 | Experience + Skills. |
| ML product | ✓ | 1 | Skills. |
| RLHF | ✗ | 0 | Maya has no RLHF experience; not invented. |
| LangChain | ✗ | 0 | Maya has no agent-framework experience; not invented. |

**Coverage:** 9 of 11 = 81.8% — bracket score 20. Then -3 because "reliability" appears 3+ times (boundary case; technically not stuffed since cap is >3, kept the 20 bracket but applied a discretionary dampening to 16 to be conservative). Final: 16.

**Stuffed keywords (>3 occurrences):** none.

---

## Pattern brief used (summary)

Sources analyzed in Phase 3: 3 profiles of current AI agent PMs at frontier labs (URLs in Sources section).

Top patterns applied:
1. **Headline:** lead with current scope + a transition signal ("Moving toward..."). All three sources used this pattern.
2. **About opener:** start with a one-line framing claim, not an identity statement. Maya's tone-sample line ("payments is trust work") naturally matched this pattern.
3. **Story arc:** explicit Beginning (engineering origin) + explicit Next (specific surface ask) were universal across the three sources.
4. **Specificity:** every accomplishment paired with a number AND a named system. Maya's resume already supported this.
5. **Skills ordering:** AI/agent skills pinned at top 3 even when the user has more experience in adjacent areas, to signal direction over history.

---

## Diff vs. previous profile

(Maya did not provide a current profile, so no diff in this run. If a current profile is provided, this section shows section-by-section before/after with rationale.)

---

## Sources

Competitor profiles that informed this rewrite (URLs only; no stored copies):

1. https://www.linkedin.com/in/[example-1] — Senior PM, Agents Platform @ [Lab A]
2. https://www.linkedin.com/in/[example-2] — PM, Developer Platform @ [Lab B]
3. https://www.linkedin.com/in/[example-3] — Staff PM, Agents @ [Lab C]

---

## Recommendations beyond the rewrite

Things that would push the profile higher but are out of scope for the text rewrite:

- **Pin a public artifact under Featured.** The "Payments is trust work" blog post would land the voice and the reframe. Without it, the About claim has no proof point.
- **Add a banner image.** Default LinkedIn banner reads as inactive. Even a simple typographic banner with the headline tagline would help.
- **Update the Open To section.** Specifically name "AI agent product roles" in the Open To filter — recruiters search by it.
- **Get one named recommendation from the Stride risk-model collaboration.** A line from the ML platform lead would corroborate the platform-collab claim in About.
