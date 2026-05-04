<!-- ABOUTME: LinkedIn section character limits and formatting constraints. -->
<!-- ABOUTME: Source of truth for what fits and what renders in each profile field. -->

# LinkedIn Section Limits and Formatting

## Character limits

| Section | Limit | Notes |
|---|---|---|
| Headline | 220 chars | Hard limit. Text only. Counts emoji as 1 each. |
| About (Summary) | 2,600 chars | Hard limit. Plain text; markdown is not rendered. |
| Experience (per role description) | 2,000 chars | Hard limit per role. Bullets supported via Unicode. |
| Experience title | 100 chars | |
| Experience company | 100 chars | Must match a recognized company entity for logo. |
| Skills | 50 max | Order matters — top 3 are pinned and shown first. |
| Featured | 5 items recommended (no hard cap) | Each can be a link, post, document, or media. |
| Open to (looking for work) | Title field 100 chars | Free-text but search-indexed. |

## Formatting rules

LinkedIn does **not** render markdown. Plain text only. Constraints:

- **No `**bold**` or `*italic*` markdown** — characters render literally.
- **No headers (`#`)** — render literally.
- **No links via `[text](url)`** — render literally. Bare URLs are auto-linkified.
- **Line breaks** are supported. Paragraph breaks supported in About and Experience.
- **Bullets** must be Unicode characters: `•`, `–`, `▪`, `→`. There is no native bullet UI.
- **@mentions** are auto-linkified for valid LinkedIn usernames.
- **#hashtags** are auto-linkified and clickable.
- **Emoji** are supported and count as 1 character each.
- **URLs** auto-linkify. Use bare URLs, not Markdown link syntax.

## Bold/italic workarounds (use sparingly)

LinkedIn does not support inline formatting, but Unicode mathematical alphanumeric symbols can fake it:
- `𝗯𝗼𝗹𝗱` (Mathematical Sans-Serif Bold)
- `𝘪𝘵𝘢𝘭𝘪𝘤` (Mathematical Sans-Serif Italic)

**Avoid these** unless the user explicitly asks. They harm screen-reader accessibility (most assistive tech reads them character-by-character) and look gimmicky in many contexts. The skill's default is plain text.

## Character-counting gotchas

- Newlines count as 1 character each.
- Tabs are not supported in About/Experience; they collapse to a single space.
- Smart quotes (`"` `'`) count as 1 character each but the input may contain straight quotes which LinkedIn auto-converts.
- URLs count by their full string length; consider link shorteners only if the URL itself exceeds ~100 chars.

## Section-by-section guidance

### Headline (220)
- Lead with role + signal (industry, specialty, or differentiator).
- Use `|` or `—` to separate clauses.
- Avoid filler like "Helping companies achieve...".

### About (2,600)
- Treat as a 4-act narrative: beginning, middle, now, next (per Story arc rubric dimension).
- Open with a concrete sentence about what you do, not a welcome.
- End with what you're looking for.

### Experience (2,000 per role)
- Lead each role with a one-line scope statement (team size, charter).
- Use Unicode bullets for accomplishments.
- Each bullet should pass the Specificity rule.

### Skills (50)
- Order by JD relevance. Top 3 are pinned.
- Skills LinkedIn recognizes (from its taxonomy) get an icon and search weight.

### Featured
- 3-5 items max. Pin work that supports the role you're targeting.
- Each Featured item should have a 1-line caption.
