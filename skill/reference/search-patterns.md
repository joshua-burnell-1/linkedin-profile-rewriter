<!-- ABOUTME: Web search query templates for Phase 2 profile discovery. -->
<!-- ABOUTME: Used to surface candidate profiles for the user to review and paste in full. -->

# Search Patterns

These query templates run in Phase 2 (profile discovery) to surface candidate competitor profiles. They are an **aid** to the user's selection, not a competitive set on their own. Web search snippets are too thin for narrative analysis — the actual benchmark comes from the user pasting full profile text in Phase 2.

## Query templates

Substitute the variables in `<angle brackets>` based on JD parsing:

| Template | When to use |
|---|---|
| `site:linkedin.com/in "<target title>" "<target company>"` | When the JD names a specific company; finds people currently in or recently at that company. |
| `site:linkedin.com/in "<target title>" <key skill>` | Finds people in the target role at any company who name a JD-critical skill. |
| `site:linkedin.com/in "<adjacent title>" <domain keyword>` | When the exact title is rare; broadens to adjacent titles in the same domain. |
| `site:linkedin.com/in "previously <target title>" <key skill>` | Finds people who have held the target role and moved on; useful for the "next" arc. |

## Variable extraction (from the JD)

- **`<target title>`** — Exact job title from the JD. If the JD lists multiple titles ("PM or Senior PM"), run the search for each.
- **`<target company>`** — The hiring company.
- **`<key skill>`** — One of the top 3 required skills from the JD.
- **`<adjacent title>`** — Common variants. Examples:
  - "Product Manager" ↔ "Product Lead", "PM"
  - "Engineering Manager" ↔ "Tech Lead Manager", "EM"
  - "Data Scientist" ↔ "ML Engineer", "Research Scientist"
- **`<domain keyword>`** — The industry or technology area (e.g., `agents`, `fintech`, `developer tools`).

## Ranking criteria

After web_search returns candidates, rank by (in order):
1. Title match (exact > adjacent > unrelated)
2. Seniority match (within ±1 level of target)
3. Domain/industry match
4. Recency (current role aligned vs. historical only)

Surface the top 5-8 to the user with a one-line rationale each:

```
1. Jane Doe — Staff PM at OpenAI, 6yr at Anthropic prior. Exact title + domain match.
2. Karim L. — Senior PM at Cohere, ML background. Adjacent title, strong domain.
3. ...
```

## What to surface, what to skip

**Surface:**
- Headline + first 1-2 sentences of About visible in the snippet
- Current employer and role
- Years in the target domain (if inferable)

**Skip:**
- Profiles where only the name is visible (no signal)
- Profiles in non-English
- Profiles with clear ToS-violating content (purchased connections, etc.)
- Recruiters or executive search profiles (different genre)

## Honest framing for the user

When presenting the discovery list, tell the user explicitly:
> These are candidates surfaced by web search. The snippets are thin — they show a headline and maybe one line. The actual benchmark comes from you pasting the full text of 2-3 profiles you respect (from this list or anywhere else). Pick whichever profiles feel like the bar you want to clear.
