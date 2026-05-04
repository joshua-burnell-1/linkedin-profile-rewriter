<!-- ABOUTME: Known issues and v1.1 candidates discovered after the v1 scaffold shipped. -->
<!-- ABOUTME: Each issue includes severity, where it bites, and a candidate fix. -->

# Known Issues

Issues found in real use of the skill. File numbered against future v1.1 work.

---

## ISS-001 — Scorer false-positive on topic words (HIGH)

**Where it bites:** `scripts/score_profile.py` `score_keyword_match` stuffing detector.

**Behavior:** Any keyword appearing >3 times in a profile triggers a -3 stuffing penalty. For a profile literally about AI work, the keyword "AI" naturally recurs 4-6 times in honest, contextually-appropriate use, triggering a false-positive penalty.

**Symptom in the wild:** First real-use run scored a strong AI-PM profile at 2/20 on Keyword match because "AI" appeared 6 times. The text was not stuffed; the term was load-bearing.

**Workaround (current):** Rewrite to limit single-word topic terms to ≤3 occurrences. Substitute synonyms (`models`, `the platform`, `the work`). Cost: prose becomes slightly less clear in service of a scorer artifact.

**Candidate fixes for v1.1:**
- Raise the stuffing threshold to >5 for single-word common terms (configurable by the JD-keyword extractor based on whether the term is a topic word).
- OR: detect repetition density per sentence rather than per document. Three appearances in three different sentences ≠ stuffing; three in one sentence is.
- OR: require keyword extractor to mark topic words; scorer applies the looser threshold to those.

**Estimated effort:** 1-2 hrs (regex change + 3 new test cases).

---

## ISS-002 — No fabrication-detection step in Phase 4 (HIGH)

**Where it bites:** Phase 4 (Rewrite). The skill produces text from {resume facts + JD targeting + tone + competitor patterns}. There is no explicit cross-check that adjectives, identity claims, or credentials in the generated text are supported by the resume.

**Symptom in the wild:** First real-use rewrite generated a headline containing "Engineer by training." The user's resume lists Finance major + IT minor + MBA. There is no Software Engineer role in the work history. The claim was caught manually before publish, but the deterministic scorer cannot detect it (it's not buzzword, it's not keyword stuffing, it's a factual claim against the resume).

**Why this is not just "the model should know better":** Even with the skill's "no fabrication" constraint, the rewrite step is creative generation under multiple inputs and the model can drift. The v1 has no automated check.

**Candidate fixes for v1.1:**
- After Phase 4 produces a rewrite, run a Phase 4.5 verification step: extract every identity claim, credential, employer, role title, and named accomplishment from the rewrite; cross-reference against the resume; surface any unsupported claim to the user with the line of text and the missing source.
- Could be deterministic (regex for years/credentials/titles) or LLM-graded (extract claims, ask "is this supported by the resume?" against the structured resume from Phase 1).
- Failures block the loop until resolved (must be acknowledged or removed by the user).

**Estimated effort:** 4-6 hrs (new Phase 4.5, prompt design, integration with the loop, fixture tests).

**Severity:** HIGH because a fabricated credential going to a recruiter is the worst possible failure mode of this skill. A buzzword-y profile is annoying; a profile claiming an engineering background you don't have is disqualifying or worse.

---

## ISS-003 — Skill not yet trigger-tested in a fresh session (MEDIUM)

**Where it bites:** `tests/triggers.test.md` is a manual spec; not yet run.

**Action:** Open a fresh Claude Code session with the skill installed (symlinked into `~/.claude/skills/linkedin-profile-rewriter`). Try each "must trigger" phrasing as the first message and confirm activation. Try each "must NOT trigger" phrasing and confirm non-activation. Record results and tune the SKILL.md `description` field if needed.

**Severity:** MEDIUM because the trigger description was crafted carefully but has not been validated empirically.
