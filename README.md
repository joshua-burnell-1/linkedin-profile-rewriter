<!-- ABOUTME: Public-facing README for the linkedin-profile-rewriter Claude skill. -->
<!-- ABOUTME: Orientation for users and contributors; full spec lives in docs/PRD.md. -->

# linkedin-profile-rewriter

![tests](https://github.com/joshua-burnell-1/linkedin-profile-rewriter/actions/workflows/tests.yml/badge.svg)

A Claude skill that rewrites a LinkedIn profile against a target job description, grounded in real competitor profile patterns and refined against a five-dimension rubric until it hits the quality bar — without sanding off the user's voice.

## Try it

Run the deterministic scorer on the sample profiles, no LLM required:

```bash
pip install pytest
pytest tests/ -v

python scripts/demo.py --profile examples/before.md
python scripts/demo.py --profile examples/after.md
python scripts/demo.py --compare examples/before.md examples/after.md --jd examples/jd.md
```

`before.md` is stuffed with banned phrases on purpose and scores 0/20 on
Anti-buzzword; `after.md` scores 20/20. The compare view shows the delta
and which buzzwords got removed.

## What it does

- Rewrites Headline, About, Experience, Skills, and Featured sections
- Benchmarks against profiles you admire (you paste 2-3) plus optional web search discovery
- Iterates against a transparent rubric: Clarity, Specificity, Anti-buzzword, Story arc, Keyword match (each 0-20)
- Strips buzzwords and AI-sounding sludge
- Halts if the rewrite drifts from your tone sample

## Inputs

- **Resume** (`.pdf`, `.docx`, or `.md`)
- **Target job description(s)** — 1-3 JDs (text, URL, or file)
- **Tone sample** — 50-500 words of your own writing
- **Current LinkedIn profile** (optional) — for diff against prior version

## Outputs

- `profile.md` — rewritten sections, copy-paste ready
- `analysis.md` — score breakdown per iteration, JD coverage, sources used
- `profile.docx` — for offline review

## Quality bar

The refinement loop exits when **any** of these are true:
- Total score ≥90 AND no individual dimension below 15
- Three consecutive iterations with <2 total points of improvement (plateau)
- Voice similarity to your tone sample drops more than 20% (drift)
- You say stop

The highest-scoring version is what gets exported.

## Install

Drop the `skill/` directory into your Claude skills directory. Trigger by asking Claude to rewrite, refresh, or "make less generic" your LinkedIn profile, optionally pasting a job description.

## Documentation

- [docs/PRD.md](docs/PRD.md) — Full product spec, edge cases, success criteria
- [skill/SKILL.md](skill/SKILL.md) — Skill entry point and workflow
- [skill/reference/rubric.md](skill/reference/rubric.md) — Scoring rubric with examples
- [skill/reference/style-guardrails.md](skill/reference/style-guardrails.md) — Banned phrases and overrides

## Constraints

- No LinkedIn scraping. Public web search results only; deep analysis requires user-pasted text.
- No fabricated experience. The skill never invents accomplishments to fill gaps.
- Sensitive resume content (compensation, internal codenames) is flagged before inclusion.

## License

MIT
