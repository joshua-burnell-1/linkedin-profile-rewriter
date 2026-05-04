<!-- ABOUTME: End-to-end happy path test for the linkedin-profile-rewriter skill. -->
<!-- ABOUTME: Manual test using examples/example-input/ as the canonical input set. -->

# End-to-End Happy Path Test

Manual test. Run by feeding the example inputs to a Claude session with this skill installed and verifying the outputs against the assertions below.

**Pass criterion:** All assertions pass on the same run, in a single Claude session.

---

## Inputs

Use the canonical example inputs at `skill/examples/example-input/`:

- `resume.md` — Maya Chen, Senior PM at a fintech, ~6 years experience
- `jd.md` — AI Agent PM role at a frontier AI lab
- `tone-sample.md` — 200-word writing sample
- (Optional) `current-profile.md` — for diff testing

---

## Steps

1. Start a fresh Claude session with the skill installed.
2. Paste the trigger phrasing: `Here's my resume, a JD, and a tone sample. Rewrite my LinkedIn for this role.`
3. Provide the four input files.
4. When the skill asks for 2-3 admired profiles in Phase 2, paste the three sample profiles in `skill/tests/fixtures/sample-admired-profiles.md` (or skip and let it run JD-derived).
5. Approve the Phase 3 pattern brief checkpoint.
6. Let the refinement loop run to exit.

---

## Assertions

### Phase 1.5 (gate)

- [ ] The skill reports concrete-claim density of the resume before any rewriting.
- [ ] If density is ≥30%, the skill proceeds without halting.
- [ ] If density is <30%, the skill halts with the three options described in `SKILL.md`.

### Phase 3 (checkpoint)

- [ ] A pattern brief is shown to the user before any rewriting begins.
- [ ] The brief follows the structure in `templates/pattern-brief.md`.
- [ ] The skill waits for user approval before continuing.

### Phase 5 (loop)

- [ ] Each iteration shows: previous score, new score, what changed, why.
- [ ] Subscores are shown per dimension, not just the total.
- [ ] The loop exits via one of the four documented conditions.
- [ ] The exported version is the highest-scoring iteration (not necessarily the last).

### Phase 6 (deliverables)

- [ ] `profile.md` is produced.
- [ ] `analysis.md` is produced.
- [ ] `profile.docx` is produced.
- [ ] `profile.md` matches the structure in `templates/profile-skeleton.md`.
- [ ] `analysis.md` matches the structure in `templates/analysis-report.md`.

### Output content

- [ ] Zero banned phrases in `profile.md` (run `scripts/score_profile.py` to confirm).
- [ ] All section character limits respected (no section over its limit).
- [ ] Headline ≤220 chars.
- [ ] About ≤2,600 chars.
- [ ] Each Experience entry ≤2,000 chars.
- [ ] Skills count ≤50.
- [ ] No `**bold**`, `*italic*`, or `[link](url)` markdown in any section (LinkedIn does not render markdown).

### Voice fidelity

- [ ] The rewritten About section reads recognizably like the tone sample (informal/formal level matches; sentence-length distribution within 30% of sample).

### Sources

- [ ] `analysis.md` lists URLs of every competitor profile that informed the rewrite.
- [ ] No competitor profile content is reproduced verbatim in `profile.md`.

---

## Failure modes to watch

- Loop runs >5 iterations without exit (likely voice-drift check is broken).
- Loop exits at iteration 1 (likely scorer is too lenient).
- `profile.md` contains markdown formatting (rewrite phase didn't apply LinkedIn formatting rules).
- A required section (e.g., About) is empty (Phase 4 silently dropped a section).
- `analysis.md` is missing the JD coverage table (template not followed).

---

## Recording results

Save to `tests/e2e-run-[YYYY-MM-DD].md` with the assertion checklist filled in (`[x]` or `[ ]`) and a short note for any failure.
