# PRD: `linkedin-profile-rewriter` Claude Skill

**Author:** Josh
**Status:** Draft for Claude Code implementation
**Target:** Public GitHub contribution as a Claude skill
**Last updated:** May 3, 2026

---

## 1. Problem

Job seekers rewriting their LinkedIn profile for a specific target role face three real problems:

1. They don't know what "good" looks like for the roles they're targeting (what top candidates already in those roles actually write).
2. AI-assisted rewrites trend toward generic, buzzword-heavy copy that reads like every other profile.
3. There is no closed-loop way to know if a rewrite is actually competitive or just feels better.

Existing tools either generate templated copy, optimize for ATS keywords only, or require manual competitor research. None combine target-job grounding, real competitor signal, and a structured quality bar that iterates to a target score.

There is currently no Claude skill for this. The `resume-tailor` skill in Josh's environment handles resumes and cover letters but does not address LinkedIn or competitor benchmarking.

## 2. Goal

Ship a Claude skill that rewrites a user's full LinkedIn profile against a target job description, grounded in real competitor profile patterns, scored against a transparent rubric, and refined iteratively until it meets a quality bar without sanding off the user's voice, all without producing buzzword sludge.

## 3. Non-goals

- Posting to LinkedIn directly or automating any LinkedIn account action.
- Scraping LinkedIn at scale or via third-party data brokers (ToS risk; not shippable as a public skill).
- Replacing the `resume-tailor` skill. This skill is LinkedIn-specific. Resume tailoring stays separate.
- Generating profile photos, banner images, or media assets.
- Multi-language support in v1 (English only).

## 4. Users

Primary user: a mid-to-senior IC or manager actively job searching, who has a resume, a tone they want to preserve, and 1-3 specific target roles in mind.

Secondary user: someone not actively searching but wanting their LinkedIn to read well for inbound recruiters in a specific space (e.g., "AI-native PM").

## 5. User inputs

The skill requires three inputs and accepts one optional input:

| Input | Required | Format | Notes |
|---|---|---|---|
| Resume | Yes | `.pdf`, `.docx`, or `.md` | Source of truth for facts, dates, employers, accomplishments. |
| Target job description(s) | Yes | Text, URL, or file. 1-3 JDs. | Multiple JDs are merged into a target-role profile. |
| Tone / voice sample | Yes | Text snippet (50-500 words) of the user's own writing | Used to anchor voice. Can be a past About section, a blog post, a Slack message, etc. |
| Current LinkedIn profile | Optional | Markdown export or pasted sections | If provided, skill diffs old vs. new and flags what changed and why. |

The skill does **not** require the user to supply competitor profiles. It finds them.

## 6. How the skill works (end-to-end flow)

### Phase 1: Intake and normalization
1. Read resume, parse into structured sections (roles, dates, accomplishments, skills).
2. Read target JD(s), extract: role title, seniority, required skills, preferred skills, domain language, mission statements, company values.
3. Read tone sample, extract voice signals: sentence length, formality, use of "I" vs "we", presence of stories vs. claims, hedge words, signature phrases.

### Phase 1.5: Resume strength gate
4. Score the resume's concrete-claim density: count claims with a number, named system, named customer, or named outcome vs. abstract claims.
5. If density is below 30%, halt before any rewriting. Surface to the user with three options:
   - (a) Add 5-10 concrete accomplishments per role and re-run.
   - (b) Proceed knowing the rubric ceiling will be roughly 70/100.
   - (c) Defer to a guided accomplishment-extraction interview (v1.1).
6. If density is at or above 30%, proceed.

### Phase 2: Profile discovery (user-driven, web-search-assisted)
7. Ask the user to paste the **full text of 2-3 profiles** from people in or near the target role whom they admire. The user's taste matters; this is the primary benchmark input. Explain why: snippets aren't enough to study narrative arc, and the user's own selection beats algorithmic ranking.
8. As an optional aid, run `web_search` to surface candidate profiles the user can review:
   - `site:linkedin.com/in "<target title>" "<target company>"`
   - `site:linkedin.com/in "<target title>" <key skill>`
   - `site:linkedin.com/in "<adjacent title>" <domain keyword>`
   Return a discovery list of 5-8 candidates with one-line rationale each. The user decides which (if any) to paste in full. This is a discovery list, not a competitive set.

### Phase 3: Pattern analysis
9. Analyze the pasted profiles for: opening hook patterns, story arc structure, specificity vs. abstraction ratio, signature phrases, how they handle scope/scale claims, what they leave out.
10. Produce a "best-of-breed pattern brief" the user reviews before any rewriting starts. This is a checkpoint.

### Phase 4: Rewrite
11. Rewrite each LinkedIn section using: resume facts + JD targeting + tone signals + competitor pattern brief + style guardrails.
12. Sections rewritten:
    - Headline (220 char limit)
    - About (2,600 char limit)
    - Experience (per-role, 2,000 char limit each)
    - Skills (top 50, ordered by JD relevance)
    - Featured (suggested items the user should pin, with rationale)
13. Style guardrails are configurable per run via a `style_config` block. Defaults:
    - No em-dashes (per Josh's standing preference; user can override).
    - Banned phrase list: "results-driven", "synergy", "passionate about", "thought leader", "ninja/rockstar/guru", "leverage" as a verb, "best-in-class", "world-class", "game-changer", "move the needle", "at the end of the day".
    - User can add to or remove from the banned list per run.
    - First-person preferred over third-person; user can override.
    - Specificity rule: every claim either has a number, a named system/customer/outcome, or gets cut.

### Phase 5: Score and refine loop
14. Score the rewritten profile against a five-dimension rubric (each 0-20, total 100):

    | Dimension | What it measures |
    |---|---|
    | **Clarity** | Can a recruiter understand what this person does and wants in 10 seconds? |
    | **Specificity** | Ratio of concrete claims (numbers, named systems, named outcomes) to abstract claims. |
    | **Anti-buzzword** | Density of banned phrases and generic AI-sounding copy. Lower is better; this dimension penalizes. |
    | **Story arc** | Does the About section have a beginning/middle/now/next structure rather than a feature list? |
    | **Keyword match** | Coverage of JD-critical terms without keyword stuffing. |

15. If score is below the quality bar, the skill identifies the lowest-scoring dimension(s), proposes targeted edits, and re-scores. The loop exits when any one of the following is true:
    - **Quality bar reached:** total ≥90 AND no individual dimension <15.
    - **Plateau:** three consecutive iterations with <2 total points of improvement.
    - **Voice drift:** the rewrite's voice similarity to the tone sample drops more than 20% from iteration 1 (halt and surface to the user).
    - **User stop:** the user calls it.
    On exit, the highest-scoring version is what gets exported.
16. Each loop iteration is shown to the user with: previous score, new score, what changed, why.

### Phase 6: Deliverables
17. Skill produces three artifacts:
    - **`profile.md`** — All rewritten sections in markdown, ready to copy-paste into LinkedIn fields.
    - **`analysis.md`** — Competitor pattern brief, rubric score breakdown per iteration, JD keyword coverage report, and a diff against the user's previous profile if one was provided.
    - **`profile.docx`** — Word doc of the final profile for offline review/sharing.
18. Skill also offers an interactive mode: walk through one section at a time in chat, get user approval per section, then export.

## 7. Skill structure (for Claude Code implementation)

```
linkedin-profile-rewriter/      # repo root
├── README.md                   # Public-facing GitHub README
├── LICENSE                     # MIT
├── docs/
│   └── PRD.md                  # This document
└── skill/                      # Shippable Claude skill artifact
    ├── SKILL.md                # Entry point (description + when to trigger)
    ├── reference/
    │   ├── rubric.md           # Full scoring rubric with examples per dimension
    │   ├── style-guardrails.md # Default banned phrases, override syntax
    │   ├── search-patterns.md  # Web search query templates for profile discovery
    │   └── linkedin-limits.md  # Section character limits and formatting rules
    ├── templates/
    │   ├── pattern-brief.md    # Template for the competitor pattern brief
    │   ├── analysis-report.md  # Template for analysis.md output
    │   └── profile-skeleton.md # Template for profile.md output
    ├── scripts/
    │   ├── score_profile.py    # Rubric scorer (deterministic dimensions)
    │   └── export_docx.py      # Markdown → .docx (drop if `docx` skill provides this)
    ├── tests/                  # See §15
    │   ├── fixtures/
    │   ├── triggers.test.md
    │   ├── test_scorer.py
    │   └── e2e.test.md
    └── examples/
        ├── example-input/      # Sample resume + JD + tone for testing
        └── example-output/     # Sample profile.md, analysis.md, profile.docx
```

### `SKILL.md` description (drives when Claude triggers the skill)

> Use this skill when the user wants to rewrite, optimize, or refresh their LinkedIn profile for a specific target role or set of roles. Triggers include: pasting a job description and asking for LinkedIn help, asking how their profile compares to others in a target field, asking to make their LinkedIn "stand out" or "less generic," or providing a resume plus job descriptions and asking for profile copy. The skill rewrites all major LinkedIn sections (headline, about, experience, skills, featured), benchmarks against real competitor profiles found via web search, and iterates against a five-dimension rubric until reaching a 100 score. Do NOT use for resume tailoring (use `resume-tailor`) or for general cover letters.

## 8. Scoring rubric detail

Each dimension is 0-20. The skill must show subscores, not just the total.

**Clarity (0-20)**
- 20: Headline + first line of About make the role, level, and value prop unambiguous.
- 10: Recruiter has to read the full About to understand.
- 0: Buzzword soup; unclear what the person does.

**Specificity (0-20)**
- Count concrete claims (number, named system, named customer, named outcome) vs. abstract claims.
- 20: ≥80% of claims are concrete.
- 10: 50% concrete.
- 0: <20% concrete.

**Anti-buzzword (0-20)**
- Start at 20, deduct per banned-phrase hit and per generic AI-sounding sentence.
- Generic AI-sounding sentences flagged via pattern matching (e.g., starts with "Passionate", "Driven by", or contains tricolons of abstract nouns like "innovation, collaboration, excellence").

**Story arc (0-20)**
- 20: About has a clear beginning (origin/why), middle (what I've built), now (current focus), next (what I'm looking for).
- 10: Two of four parts present.
- 0: Bullet list of skills with no narrative.

**Keyword match (0-20)**
- 20: All critical JD keywords appear naturally in context.
- 10: 50% coverage.
- 0: <20% coverage.
- Penalty for stuffing: any keyword appearing >3x without context drops this score.

## 9. Edge cases and constraints

- **Resume gaps or job hops:** Skill does not invent connective tissue. It surfaces gaps to the user and asks how they want to frame them.
- **Multiple target JDs that conflict** (e.g., one IC, one manager): Skill flags the conflict and asks the user to pick a primary or accept a hybrid framing.
- **Tone sample too short or off-domain:** Skill warns and asks for more.
- **No competitor profiles found via search:** Skill falls back to JD-derived patterns and tells the user the rewrite is less benchmark-grounded.
- **User's resume contains confidential or sensitive info** (compensation, internal project codenames): Skill flags and asks before including.
- **Score plateaus below the quality bar:** If three consecutive iterations don't improve the score by at least 2 points, skill stops, exports the best version so far, and explains what's blocking further gains (often a tradeoff the user has to make manually).
- **Weak resume (low concrete-claim density):** Detected by the Phase 1.5 gate. Skill halts before rewriting and surfaces three options to the user (add facts, proceed with reduced ceiling, or defer to guided extraction). The skill never invents accomplishments to fill the gap.

## 10. ToS and ethics

- Skill uses only public web search results; no scraping, no third-party LinkedIn data APIs, no automated profile fetching.
- Deep analysis requires the user to paste profile text themselves, which keeps data handling on the user side.
- Skill will not impersonate, fabricate experience, or write claims not supported by the resume.
- Skill discloses in `analysis.md` which competitor profiles informed the rewrite (URLs only, no stored copies).

## 11. Success criteria

The skill ships successfully if:

1. A user can go from resume + JD + tone sample to a finished `profile.md`, `analysis.md`, and `profile.docx` in a single Claude session.
2. The final profile reaches the quality bar (total ≥90 with no dimension below 15) in ≤5 refinement iterations for at least 80% of test cases where the resume passes the Phase 1.5 strength gate.
3. Blind comparison test: 5 reviewers prefer the skill's output over the user's original profile in ≥4/5 cases.
4. Zero banned phrases in default-config output.
5. Skill triggers correctly on natural-language LinkedIn requests without the user naming the skill.

## 12. Open questions for implementation

1. Should the rubric scorer be pure Python (deterministic, fast, testable) or LLM-graded (more nuanced, less reproducible)? Recommendation: hybrid. Anti-buzzword and keyword match are deterministic. Clarity, specificity, and story arc are LLM-graded with a fixed prompt.
2. Should the skill cache competitor pattern briefs across runs for the same target role? Probably yes, with user opt-in, to speed up iteration.
3. Should we ship a `--quick` mode that skips the deep-analysis paste step and runs on web search snippets only? Likely yes for v1.1.

## 13. Out of scope for v1 (candidates for v1.1+)

- Cover letter generation (already covered by `resume-tailor`).
- Recruiter outreach message templates based on the new profile.
- A/B testing two profile variants and tracking inbound recruiter messages.
- Browser extension that pushes copy directly into LinkedIn fields.
- Periodic re-scoring as the JD market shifts.

## 14. Implementation notes for Claude Code

- Build `SKILL.md` first with a tight, trigger-rich description. Test triggering on 5-10 phrasings before building the rest.
- Build `scripts/score_profile.py` with unit tests against fixture profiles before wiring into the loop.
- Build templates before the rewrite logic so outputs have a stable shape.
- Use the `docx` skill (already available at `/mnt/skills/public/docx/SKILL.md`) for the `.docx` export rather than reinventing.
- Use the `pdf-reading` and `docx` skills for resume parsing rather than custom parsers.
- The example folder is part of the contribution. Ship at least one full worked example so reviewers can see the skill end-to-end without running it.
- Phase 1.5 (resume strength gate) must be implemented before Phase 4 (rewrite) to avoid producing low-ceiling output silently.
- See §15 for the full testing plan. Trigger tests, scorer unit tests, and the end-to-end happy path are blockers for v1 release.

## 15. Testing plan

Tests live in `skill/tests/` and run before any release. The skill is not shippable without all of these passing.

### 15.1 Trigger tests
Verify the skill activates on natural-language LinkedIn requests without the user naming it. Maintain a fixture file of 10+ trigger phrasings and 5+ near-miss phrasings that should NOT trigger.

Must trigger:
- "Can you rewrite my LinkedIn for this role?"
- "How does my LinkedIn compare to others in AI PM?"
- "Make my profile less generic."
- "Here's my resume and a JD, fix my LinkedIn."

Must NOT trigger:
- "Tailor my resume." (resume-tailor's job)
- "Write a cover letter."
- "Give me general career advice."

### 15.2 Scorer unit tests (`scripts/score_profile.py`)
Pure deterministic tests, no LLM calls.

- **Anti-buzzword:** fixture profiles seeded with 0, 3, and 10 banned phrases; assert deductions match expected.
- **Keyword match:** profile + JD pairs with known coverage at 20%, 50%, 80%, 100%; assert score brackets.
- **Keyword stuffing penalty:** profile with one keyword repeated 5x triggers the penalty.
- **Edge inputs:** empty profile, profile with only a headline, profile in non-English (warn, do not crash).

### 15.3 Rubric calibration tests
For LLM-graded dimensions (Clarity, Specificity, Story arc), maintain a golden set of 10 hand-scored profiles. Run the scorer against the golden set and assert each dimension's score falls within ±2 of the human score. Re-run on every prompt change to detect regression.

### 15.4 Voice-drift check
Synthetic test: take a profile written in one distinct voice, run 5 refinement iterations, confirm voice-similarity score against the tone sample stays above the 80% threshold OR the loop halts and surfaces.

### 15.5 Resume strength gate
- Resume with <30% concrete-claim density: gate triggers and surfaces options before any rewrite.
- Resume with ≥60% concrete-claim density: gate passes silently.
- Resume with sparse facts but heavy abstract padding: gate triggers correctly (padding does not fool it).

### 15.6 Stop-condition tests
- Profile that hits ≥90 with no dimension <15: loop exits cleanly.
- Profile that plateaus (3 iterations with <2pt improvement): loop exits with diagnosis.
- User-stop signal mid-loop: exits cleanly, exports the best version so far.

### 15.7 End-to-end happy path
Using `examples/example-input/`, run the full skill once. Assert:
- All three deliverables produced (`profile.md`, `analysis.md`, `profile.docx`).
- Zero banned phrases in output (default config).
- Final score breakdown present in `analysis.md`.
- All section character limits respected.

### 15.8 Edge case fixtures
Each §9 edge case has a fixture and an expected behavior:
- Resume gap: surfaced, not invented.
- Conflicting JDs: flagged with chooser.
- No competitor profiles found: fallback to JD-derived patterns, disclosed in `analysis.md`.
- Sensitive resume info (compensation, internal codenames): flagged before inclusion.
- Weak resume: Phase 1.5 gate fires.

### 15.9 Output validation
- `profile.md`: markdown lints clean; section headers match LinkedIn fields exactly.
- `profile.docx`: opens cleanly in Word and Google Docs; preserves bold/italic.
- `analysis.md`: contains pattern brief, score breakdown per iteration, JD coverage report, and a diff against prior profile if one was provided.
