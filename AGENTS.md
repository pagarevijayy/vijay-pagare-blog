# AGENTS.md

Guidelines for writing, illustrating, optimizing, and publishing content in `vijay-pagare-blog` (Hugo + Bearblog theme).

## Growth Goal

Every published article should serve **reader growth across Substack, SEO, and AEO (Answer Engine Optimization)**—without sacrificing technical depth or honesty.

## Blog Writing Voice, Tone & Style

Match the voice of:
- `content/blog/critical-rendering-path-foundations.md`
- `content/blog/web-and-mobile-security-foundations.md`

Core style rules:
- **Architecture- and mental-model-first:** Lead with the core mental model or misconception before diving into mechanics or code.
- **Direct, peer-to-peer engineering tone:** Write like a senior engineer explaining concepts clearly to another engineer during an architecture review or PR—no fluff, hype, or corporate jargon.
- **Short, scannable paragraphs:** Aim for 1–3 sentences per paragraph. Use crisp bullets and comparison tables where they clarify tradeoffs.
- **Honest about tradeoffs:** Explicitly call out costs, limitations, edge cases, and *when not to use* a pattern—never present an architectural choice as universally mandatory.
- **Consistent structure:**
  - Open directly with a strong hook + framing paragraph + `### The Central Mental Model` (with a memorable blockquote rule/question)—no "Co-written with AI" or "Handcrafted article" opening disclaimer.
  - Numbered `### 1. ...`, `### 2. ...` major sections separated by `---`.
  - **Bold subheadings** inside sections instead of `####`.
  - Clean illustrative code snippets and ASCII diagrams inside fenced code blocks (Mermaid is not configured in `custom_head.html`).
  - **Visuals & diagrams:** Always include diagrams or illustrations wherever they clarify flows, boundaries, or comparisons—and include at least one **hero image** per post (set `featured_image` in front matter and render it early in the article). Store post-specific assets under `static/images/<topic>/` and match the clean technical-diagram aesthetic of `static/images/security/`.
  - Close with `### Mental Model` (plus a concise design-review/interview framing blockquote), `### Wrapping Up` (ending warmly with `Until then, ... 🚀`), and `### Further Reading` with verified URLs.
- **No fabricated anecdotes:** Use generic hypothetical walkthroughs instead of inventing personal events, company names, or interviews.

## SEO, AEO & Distribution Rules

- **SEO metadata:** Keep `title` clear and search-friendly, and `description` crisp (~145–160 characters) with natural primary keywords.
- **AEO-friendly formatting:** Phrase major section headings as natural engineer questions when it fits, put a **direct 1–2 sentence answer right below the heading**, and use clean comparison tables, numbered steps, and concise recap quotes so search/answer engines can quote accurately.
- **Bidirectional internal linking:** Cross-link series posts using `/blog/<slug>/`—and when a new part goes live, add a forward link from the earlier part(s) too.
- **Always produce a Substack companion article as an AGY artifact (NOT in the repo):** Do **not** save duplicate Substack copies inside `notes/` or `content/`. For every published blog post, output a Substack-ready artifact in the AGY conversation panel (no TOML front matter, Substack-friendly title/subtitle, upload markers for each image in `static/images/`, canonical URL pointing to `https://www.vijaypagare.in/blog/<slug>/`, links to prior Substack posts when known, and a concise subscribe/discussion CTA) so it can be copied and pasted cleanly.
- **Post-publish GSC checklist:** After pushing live to `main`, verify `https://www.vijaypagare.in/sitemap.xml` and `robots.txt` list the production domain (not `localhost:1313`) and new URL, then confirm the active Google Search Console account owns `vijaypagare.in` (switching accounts first if needed) before inspecting & requesting indexing for the new URL (via the browser subagent in AGY).

## Hugo & Repo Conventions

- **Front matter:** TOML (`+++`) with `title`, `date` (`YYYY-MM-DD`), `description`, `tags` (up to 3 concise lowercase tags), `slug`, `featured_image`, and `draft = true` until ready to publish.
- **Publish date rule:** Whenever flipping a post from `draft = true` to `draft = false`, update `date` to the **actual date it is published on**.
- **DSA diary posts:** Follow `notes/dsa-diary-instructions.md` strictly (raw, concise notes—different tone from blog posts).
- **Content backlog:** Track upcoming blog ideas, draft paths, and published dates in `notes/content-list.md`.
- **Commit drafts with `draft = true`:** Always commit work-in-progress draft articles (and their images) with `draft = true` so drafts stay synced across devices without publishing to production.
- **Verification:** Run `hugo --gc --cleanDestinationDir --minify` (and `hugo -D --cleanDestinationDir --destination /tmp/hugo-draft-check` when checking drafts) so `public/` always reflects production URLs (`https://www.vijaypagare.in/`), never `localhost:1313`. Do not touch `themes/hugo-bearblog/`.

## Site Freshness & Positioning Sync Workflow

Keep positioning, project progress, and proof honest without manual duplication:

- **Single source of truth (`data/profile.toml`):** Store hero copy, `career_start_year`/`career_start_month` (years of experience are computed dynamically by `layouts/partials/years-exp.html`), availability, verified impact metrics, and proof-linked `[[capabilities]]` here — never hardcode copies in `layouts/index.html` or `content/work.md`.
- **Structured project records (`content/projects/*.md`):** Every project requires `status` (`Active` | `In Progress` | `Shipped` | `Paused` | `Archived`), `stage`, `last_synced` (`YYYY-MM-DD`), `visibility` (`public` | `private`), and `proof` (plus `milestone` when `Active`/`In Progress`, and `case_study` or `live_url` when `private`).
- **Derived views:** Homepage (`layouts/index.html`) and `content/work.md` shortcodes (`years_exp`, `latest_writing`, `featured_projects`, `profile_reviewed`) automatically pull active projects, latest writing, and positioning metadata at build time.
- **Milestone sync trigger (per project repo):** When a project ships a major milestone, changes live URL, hits a new benchmark, or pauses, inspect that repo's `git log`, README, and manifest and open a small `chore/sync-project-metadata` PR updating `content/projects/<slug>.md` (and proposing any new capability/metric for `data/profile.toml`). Avoid blindly auto-committing raw changelogs to `main`.
- **Automated drift guard:** Run `python3 scripts/check_drift.py --check-links` after building locally (and `--check-urls` when auditing external links). `.github/workflows/drift-check.yml` enforces this on PRs and weekly on schedule.
- **Monthly 15-minute review:** Once a month, review `data/profile.toml` (`last_reviewed`), top 4 `featured` projects, and any `Active` project flagged stale (>60 days since `last_synced`).
