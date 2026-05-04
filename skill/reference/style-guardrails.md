<!-- ABOUTME: Authoritative style guardrails for the linkedin-profile-rewriter skill. -->
<!-- ABOUTME: Default banned phrases, AI-pattern detectors, and per-run override syntax. -->

# Style Guardrails

These guardrails are enforced both at rewrite time (Phase 4) and at scoring time (Phase 5, Anti-buzzword dimension). The deterministic enforcement lives in `scripts/score_profile.py`.

## Default banned phrases

Literal substring match, case-insensitive, with word boundaries. Plurals are not auto-detected; add them to your override list if needed.

| Phrase | Why it's banned |
|---|---|
| `results-driven` | Says nothing; every profile claims it. |
| `synergy` | Consultant-speak. |
| `passionate about` | Tells, doesn't show. |
| `thought leader` | Self-anointing. |
| `ninja`, `rockstar`, `guru` | 2010s tech-cringe. |
| `leverage` (and `leveraged`, `leverages`, `leveraging`) | Verb form is filler. False positives on noun usage ("competitive leverage") — override per run if relevant. |
| `best-in-class` | Unfalsifiable. |
| `world-class` | Unfalsifiable. |
| `game-changer` | Unfalsifiable. |
| `move the needle` | Says nothing about which needle or by how much. |
| `at the end of the day` | Filler. |

## AI-pattern detectors

Sentences matching these patterns deduct 3 points each from the Anti-buzzword dimension. They flag generic, model-sounding prose.

1. **Sentence opens with `Passionate` or `Driven by`.** Example: `Passionate technologist building things that matter.`
2. **Tricolon of abstract nouns** ending in `-tion`, `-ment`, `-ence`, `-ance`, `-ity`. Example: `innovation, collaboration, and excellence`.
3. **`with a passion for X`** construction. Example: `An engineer with a passion for distributed systems.`
4. **`it's not just about X, it's about Y`** construction.

## Other style rules (applied at rewrite time, not scored)

- **No em-dashes.** Josh's standing preference. User can override per run.
- **First-person preferred** over third-person.
- **Specificity rule:** every claim either has a number, a named system, a named customer, a named outcome, or gets cut. This is enforced via the Specificity rubric dimension.

## Per-run override syntax

Users override defaults via a `style_config` block in the request, e.g.:

```yaml
style_config:
  banned_phrases:
    add: ["impactful", "stakeholders"]
    remove: ["leverage", "leveraged", "leverages", "leveraging"]
  allow_em_dash: true
  voice: third_person
```

When using the CLI scorer with a custom list, pass a file with one phrase per line:

```bash
python scripts/score_profile.py --profile profile.md --keywords kw.txt --banned my_banned_list.txt
```

The `--banned` flag **replaces** the default list, it does not augment it. To augment, copy the defaults above into your file and add to it.

## Scoring math (Anti-buzzword dimension)

```
score = 20
score -= 2 × (banned phrase hits)
score -= 3 × (AI pattern hits)
score = max(0, score)
```

This logic is the source of truth in `scripts/score_profile.py`. If this document and the script disagree, the script wins and this document gets updated to match.
