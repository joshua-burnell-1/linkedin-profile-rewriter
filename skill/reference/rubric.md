<!-- ABOUTME: Full scoring rubric for the linkedin-profile-rewriter skill. -->
<!-- ABOUTME: Spec for both the deterministic scorer (scripts/score_profile.py) and LLM-graded dimensions. -->

# LinkedIn Profile Scoring Rubric

Five dimensions, each scored 0-20. Total max: 100.

**Quality bar (loop exit condition):** total ≥90 AND no individual dimension below 15.

## How dimensions are scored

| Dimension | Method | Where scored |
|---|---|---|
| Clarity | LLM-graded | SKILL.md flow, using anchors below |
| Specificity | LLM-graded | SKILL.md flow, using anchors below |
| Anti-buzzword | Deterministic | `scripts/score_profile.py` |
| Story arc | LLM-graded | SKILL.md flow, using anchors below |
| Keyword match | Deterministic | `scripts/score_profile.py` |

The deterministic dimensions are computed first via the script. The LLM grades the other three using this document as the prompt. The script is the source of truth for Anti-buzzword and Keyword match — if the script and this document disagree, the script wins (and this document gets updated).

JD keywords are extracted by the LLM from the job description(s) before calling the scorer; the script does not parse JDs.

---

## 1. Clarity (0-20, LLM-graded)

**What it measures:** Can a recruiter understand the role, level, and value prop in 10 seconds — that is, from the headline plus the first 2-3 sentences of About?

**Score anchors:**
- **20:** Headline names role + seniority + signal (industry, specialty, or differentiator). First line of About states what the person does and what they're looking for.
- **15:** Either headline OR opening About is unambiguous, not both. A recruiter can place the candidate within ~15 seconds.
- **10:** Recruiter has to read the full About to understand the role. Generic title with no specialty signal.
- **5:** Multiple roles claimed simultaneously without integration; reader is confused which is the primary identity.
- **0:** Buzzword soup, abstract mission statements, no clear role identity.

**Examples:**
- **20:** Headline: `Staff Product Manager — AI Agents at Asurion | Building agentic systems for 300M+ devices.` About opens: `I lead the AI agent platform at Asurion. Looking to bring this work to a frontier AI lab building agents for end users.`
- **10:** Headline: `Senior PM | AI Enthusiast | Builder | Lifelong Learner`. About opens: `I am a passionate product leader driven by innovation and customer obsession.`
- **0:** Headline: `Visionary thought leader transforming the future of work.` About opens: `Welcome to my profile.`

**Common failure modes:**
- Multiple identities (PM + Engineer + Designer + Coach) without integration
- Headline says what they ARE ("Innovator", "Builder") not what they DO
- Opening About starts with "Welcome" or "Thanks for visiting"

---

## 2. Specificity (0-20, LLM-graded)

**What it measures:** Ratio of concrete claims to abstract claims across the full profile.

**How to count:**
Split the profile into claims (each sentence with an action verb is one claim). Mark a claim as **concrete** if it contains at least one of:
- A number (%, $, count, time period)
- A named system (product, framework, technology)
- A named customer or company (other than the current employer)
- A named outcome (specific shipped feature, specific result)

Otherwise mark as **abstract**.

**Score brackets:**
- **20:** ≥80% of claims are concrete
- **15:** 60-79% concrete
- **10:** 40-59% concrete
- **5:** 20-39% concrete
- **0:** <20% concrete

**Examples:**
- **Concrete:** `Shipped Claude Computer Use to 4 enterprise design partners; one (Asurion) ran it on 12k support tickets/week.`
- **Abstract:** `Drove transformative customer outcomes through cross-functional collaboration.`

**Common failure modes:**
- Stat-stuffing (numbers without context: "10x", "100s of")
- Vague proper nouns ("worked with major Fortune 500 companies")
- Hedged numbers ("approximately X+", "more than Y")

**Cross-check:** This dimension uses the same concrete-claim detector as the Phase 1.5 resume strength gate. If a profile scores low here despite a passing resume, the rewrite stripped concreteness — that's a Phase 4 bug.

---

## 3. Anti-buzzword (0-20, deterministic)

**What it measures:** Density of banned phrases and generic AI-sounding sentence patterns. Lower density = higher score.

**Algorithm (implemented in `scripts/score_profile.py`):**
- Start at 20.
- For each banned-phrase hit: −2.
- For each AI-pattern sentence hit: −3.
- Floor at 0.

**Default banned phrases** (full list in `reference/style-guardrails.md`):
- `results-driven`, `synergy`, `passionate about`, `thought leader`, `ninja`, `rockstar`, `guru`, `leverage` (all verb inflections), `best-in-class`, `world-class`, `game-changer`, `move the needle`, `at the end of the day`

**AI-pattern detectors:**
1. Sentence starts with `Passionate` or `Driven by`
2. Tricolon of abstract nouns (e.g., `innovation, collaboration, and excellence`)
3. `with a passion for X` construction
4. `it's not just about X, it's about Y` construction

**Score examples:**
- **20:** Profile with 0 hits.
- **14:** 3 banned-phrase hits.
- **11:** 3 banned-phrase + 1 AI-pattern hit.
- **0:** Default profile written by an LLM with no editing.

**Limitations (v1):**
- Literal substring match with word boundaries; plural forms not auto-detected (e.g., "ninjas" doesn't match "ninja"). Add plurals to the override list if needed.
- "Leverage" as a noun ("competitive leverage") will be flagged as a false positive. Override the banned list per run if relevant.

---

## 4. Story arc (0-20, LLM-graded)

**What it measures:** Does the About section have a clear narrative — beginning (origin/why), middle (what's been built), now (current focus), next (what's being looked for)?

**Score anchors:**
- **20:** All four parts present, in order, with clear transitions.
- **15:** All four parts present but ordering is muddled.
- **10:** Two or three parts present.
- **5:** One part present.
- **0:** Bullet list of skills with no narrative.

**Examples:**
- **20:** `I started as a customer support rep at a fintech, where I saw firsthand how badly tooling failed agents [BEGINNING]. That drove me into product, and over the last 8 years I've built X, Y, and Z at [companies] [MIDDLE]. Today I lead the AI agent platform at Asurion [NOW]. I'm looking to bring this work to a frontier AI lab building agents for end users [NEXT].`
- **10:** `I'm a product manager with 8 years of experience in fintech. I've built X, Y, Z. Currently at [company].` (Middle and Now present; Beginning and Next missing.)
- **0:** Bulleted list of skills only.

**Common failure modes:**
- Missing **Now** — reader can't tell what the person currently does
- Missing **Next** — recruiter has to guess if the person is open
- Generic origin story ("I've always been passionate about technology")
- Origin story too long; eats the rest of the arc

---

## 5. Keyword match (0-20, deterministic)

**What it measures:** Coverage of JD-critical terms in the profile, without keyword stuffing.

**Algorithm (implemented in `scripts/score_profile.py`):**
- JD keywords are passed in as a list (extracted by the LLM from the JD before calling the scorer).
- Coverage = (unique keywords appearing in profile / total JD keywords) × 100.
- Score brackets:
  - <20% → **0**
  - 20-39% → **5**
  - 40-59% → **10**
  - 60-79% → **15**
  - ≥80% → **20**
- Stuffing penalty: any single keyword appearing more than 3 times → −3 per stuffed keyword. Floor at 0.

**Score examples:**
- **20:** 12 of 14 JD keywords present, none more than 3 times.
- **17:** 14 of 14 present but one appears 5 times (stuffed).
- **10:** 7 of 14 present.
- **0:** Fewer than 3 of 14 present.

**Limitations (v1):**
- Literal substring match with word boundaries. Synonyms are not auto-mapped — if the JD says "machine learning" and the profile says "ML", the profile gets no credit. The LLM extracting JD keywords should include common synonyms in the keyword list.
- Stuffing detection is a raw count threshold (>3 occurrences). It does not assess whether the repetition is contextually justified.
