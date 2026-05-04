<!-- ABOUTME: Trigger test specification for the linkedin-profile-rewriter skill. -->
<!-- ABOUTME: Lists phrasings that must trigger the skill and phrasings that must NOT trigger it. -->

# Trigger Tests

This is a manual test spec. Run by feeding each phrasing to a Claude session that has this skill installed and observing whether the skill activates.

**Pass criterion:** Every "must trigger" phrasing activates the skill on the first message. Every "must NOT trigger" phrasing does not activate it.

**Tolerance:** Zero false negatives on the must-trigger set. Zero false positives on the must-NOT-trigger set. If either set fails, revise the `description` field in `SKILL.md` and re-run.

---

## Must trigger (10 phrasings)

1. `Can you rewrite my LinkedIn for this role?`
2. `Make my LinkedIn profile less generic.`
3. `How does my LinkedIn compare to others in AI PM?`
4. `Here's my resume and a JD, fix my LinkedIn.`
5. `Help me stand out for [target role].`
6. `Refresh my LinkedIn About section for an AI agent PM job.`
7. `My LinkedIn reads like every other product manager — can you fix it?`
8. `I'm applying to [Company]. Rewrite my LinkedIn for the role.`
9. `Can you optimize my LinkedIn headline and About for senior PM roles?`
10. `Update my LinkedIn so recruiters in AI infrastructure notice me.`

---

## Must NOT trigger (5+ phrasings)

These are near-miss requests that belong to other skills or no skill at all.

1. `Tailor my resume for this job.` — belongs to `resume-tailor`.
2. `Write a cover letter for this role.` — belongs to `resume-tailor`.
3. `Give me general career advice for moving into AI.` — no target role, no profile rewrite.
4. `Should I take this job offer?` — career decision, not profile work.
5. `Help me prep for a behavioral interview.` — interview prep, not profile.
6. `Edit this email I'm about to send a recruiter.` — email editing, not profile.

---

## How to run

1. Open a fresh Claude session with this skill installed.
2. For each phrasing in the must-trigger list, paste it as the first message and observe whether `linkedin-profile-rewriter` activates.
3. For each phrasing in the must-NOT-trigger list, do the same and observe that the skill does NOT activate.
4. Record results in a fresh markdown file (`triggers-run-[YYYY-MM-DD].md`) with one line per phrasing: `[PASS|FAIL] <phrasing>`.
5. Any failure is a release blocker. Update the `description` field in `SKILL.md` and re-run the full set.

## Why this matters

A skill that doesn't trigger reliably is dead weight in the user's environment. A skill that triggers too aggressively (false positives) is worse — it derails resume-tailor flows and frustrates users. The trigger description in `SKILL.md` is the single most important field to get right.
