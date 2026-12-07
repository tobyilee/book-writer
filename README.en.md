# Book Writer — an agent harness that writes books

[한국어](README.md) · **English** · [日本語](README.ja.md)

[![Version](https://img.shields.io/badge/harness-v2.3.1-blue.svg)](VERSION) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Books: CC BY-NC-SA 4.0](https://img.shields.io/badge/books-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Give it a topic, the main content, and a target reader, and this **agent harness** does everything from research to the EPUB build in one run. Since v1.3.0 it supports **genre voice profiles** — technical books (Toby's voice), fiction, practical guides (cooking, travel), and essays. The genre is detected automatically and then confirmed; the default is `tech-book` (see [Genre profiles](#genre-profiles)). The author name defaults to `Toby-AI` and can be changed (see [Changing the author name](#changing-the-author-name)). Since v2.3.0 a book can be written in **Korean (default), English, or Japanese** (see [Book language](#book-language)).

- **Repo:** https://github.com/tobyilee/book-writer
- **Harness version:** `v2.3.1` (single source: [`VERSION`](VERSION) at the project root. The change history is in [CLAUDE.md](CLAUDE.md#변경-이력))
- **License:** the harness code is **MIT** ([`LICENSE`](LICENSE)). Book content defaults to **CC BY-NC-SA 4.0** — override it per book with the `license` field of `book_manifest.json`
- **Runtime:** [Claude Code](https://claude.com/claude-code) + Claude Agent SDK
- **Author model:** every agent inherits the model of the current session (no `model` is pinned per agent)

> **Do not mix up the two versions.** The *harness version* above (from [`VERSION`](VERSION); the tool itself) and the `version` in the output file name `{book-title}-v{version}.epub` (the *book version* in the book manifest; the edition of each book) change independently. The book's colophon shows both.

> **A note on language.** The harness itself — agent instructions, skills, the plan template, review logs, and the completion report — is written in Korean. The *book* is what follows the book language. You can write the prompt in any language.

## What this harness does

Give it a topic and it does the following.

1. **Research** — searches the web, papers, and communities in parallel and writes a reference document
2. **Book plan** — title candidates, book characteristics, the chapter list, and the narrative arc
3. **Plan approval** — shows the plan with its design rationale and asks you to approve it (a reviewer agent can critique it once if you ask)
4. **Chapter writing** — up to 4 writers draft contiguous chapter blocks in parallel. As each block finishes, one check corrects it directly: a fact-checker for tech-book (all concrete claims) and practical (safety, health, and legal facts), a continuity keeper for narrative
5. **Editing** — integrates the chapters, polishes transitions, terms, and whole-book variation, and writes the preface, epilogue, and references
6. **Acceptance gate** — a reviewer in a fresh context judges the whole book once (the book is not built while unresolved markers or factual errors remain)
7. **Cover + EPUB build + book introduction** — generates the cover image, assembles an EPUB 3 with pandoc, and writes the paired book introduction markdown

The output is two paired files at the project root.

- `{book-title}-v{version}.epub` — the book
- `{book-title}-v{version}.md` — a book introduction for outside readers (logline, target reader, key promises, contents, about the author, book details). It is written so you can paste it into a blog, a store page, or social media.

## Prerequisites

### Required

| Tool | Use | Install |
|------|-----|---------|
| [Claude Code](https://claude.com/claude-code) | Runs the harness | See the official install guide |
| `pandoc` ≥ 3.0 | Creates the EPUB | `brew install pandoc` |
| `python3` ≥ 3.8 | Metadata parsing in the build script | Included in macOS |

### Optional (better with them)

| Tool | Use | Install |
|------|-----|---------|
| `epubcheck` | EPUB standard validation | `brew install epubcheck` |
| `imagemagick` | Fallback cover image | `brew install imagemagick` |
| Image generation MCP/API | Real cover image generation | Depends on your environment |

## Install

```bash
git clone https://github.com/tobyilee/book-writer.git
cd book-writer
# If a required tool is missing, install it from 'Prerequisites' above
```

When you run Claude Code in this directory, it picks up `.claude/agents/`, `.claude/skills/`, and `CLAUDE.md` automatically.

## Quick start

Type the topic, content, and target reader in natural language at the Claude Code prompt. The `book-writing-orchestrator` skill starts automatically.

```
Topic: Effective SQL query tuning
Main content: reading execution plans, index design, avoiding N+1, real cases
Target reader: junior backend developers (who know basic SQL)
Length: about 150 pages
언어: en
Write a book on this topic.
```

There are two ways to set the book language: a setting line, `언어: en` (`Language: en` and `言語: en` also work), or a clear request in the text, such as "write the book in English". With neither, the book is written in Korean — writing the prompt in English does not change the book language by itself. The other setting lines (`장르:`, `저자:`, `라이선스:`, `모드:`) use Korean keys; the rest of the prompt can be in any language.

The orchestrator goes from Phase 0 to Phase 5 in order and calls the agents each phase needs. It stops once to ask you to approve the plan.

### Expected output

```
{slug}/
├── research/                # Phase 1 raw material (kept, also across reruns)
│   ├── web.md
│   ├── papers.md
│   └── community.md
├── 01_reference.md          # Research synthesis
├── 02_plan.md               # Book plan (the approved final version)
├── 03_review_log.md         # Plan review record (only when plan-reviewer is requested)
├── chapters/
│   ├── 01_draft.md / 01_final.md
│   ├── 02_draft.md / 02_final.md
│   └── ...
├── 04_manuscript.md         # Integrated manuscript
├── 05_acceptance.md         # Whole-book acceptance verdict (Phase 4.5, manuscript-reviewer)
├── style_log.md             # Style review log (only when style-guardian is requested)
├── factcheck_log.md         # Fact-check log (tech-book and practical, one append-only file)
├── story_bible.md           # Characters, relationships, world, timeline, setup ledger (narrative only)
├── continuity_log.md        # Continuity log + per-chapter pacing measurements (narrative only)
├── pacing_report.md         # Emotion curve and scene pacing report (narrative only, advisory)
├── editor_notes.md          # Editing notes + whole-book variation table
├── length_report.md         # Length report (measured by length_report.py)
├── book_manifest.json       # EPUB metadata
├── cover.png                # Cover image
├── cover_prompt.md          # Cover prompt record
└── build_log.md             # Build log

{book-title}-v1.0.0.epub     # Final output (project root; example — book manifest version)
{book-title}-v1.0.0.md       # Book introduction markdown (same folder and stem as the EPUB)
```

## Workflow in detail

### Phase 1: Research (fan-out)

- The orchestrator starts the researchers for the genre **in parallel** — `web-researcher`, `paper-researcher`, and `community-researcher` for tech-book; web and community for the other genres (plus papers when academic evidence matters)
- Each researcher collects material from independent sources and saves it in `research/*.md` (kept — it is the ledger the fact-checker checks against)
- `research-lead` synthesizes the results into `01_reference.md`

### Phase 2: Book plan

- `book-planner` reads the reference and writes `02_plan.md` — chapter order worked back from the reader's journey, the design rationale (at least 2 rejected alternatives), term spellings, and the opening, closing, and scaffold assigned to each chapter
- For narrative it also seeds `story_bible.md`

### Phase 3: Plan approval

- The orchestrator shows the plan and its design rationale and gets your approval (including the learning loop's invitation to predict first)
- If you want a critical review, `plan-reviewer` reviews once on 5 axes (coverage, flow, reader fit, balance, redundancy) and the planner applies it

### Phase 4: Chapter writing (parallel blocks + a check per block)

- `cover-designer` starts in the background when writing starts — everything the cover needs is fixed when the plan is approved
- The chapters are split into contiguous blocks (2–4 chapters) and up to 4 `chapter-writer` agents write in parallel (narrative is written in order, in blocks of 1–3 chapters, each checked before the next starts). A writer uses the active profile's `style-checklist.md` as the quality bar, follows the plan's assignments, term spellings, and shared canon, and aims for the planned length within ±15%. Anything a writer decided outside the canon comes back in its return value, and the orchestrator collects it in `integration_notes.md`
- A check starts as soon as a block ends: (tech-book) `fact-checker` checks factual claims against the `research/*.md` ledger and applies corrections, weakenings, and deletions directly / (practical) `fact-checker` does the same for safety, health, and legal facts only (food-safety temperatures, storage, allergens, travel rules) / (narrative) `continuity-keeper` checks against `story_bible.md`, fixes contradictions, updates the bible, measures pacing per chapter, and writes `pacing_report.md` at the end (advisory). The result is `{NN}_final.md`
- Only the items a checker cannot fix by itself stay as `미해소` (unresolved). The orchestrator collects them and asks you once, before integration
- `editor` integrates everything into `04_manuscript.md` — cross-chapter consistency (example canon that split between blocks, facts corrected in only one chapter), transitions at block borders, term unification, whole-book variation (repeated openings, closings, and verbal tics), the preface, epilogue, references (as recorded in the ledger), and colophon, `book_manifest.json`, and `length_report.md`
- Logs go to one file per role (`factcheck_log.md`, `continuity_log.md`), appended per chapter immediately (with shell `>>` only, because parallel checkers write at the same time)
- After integration the source of truth is `04_manuscript.md` — later edits go directly into the manuscript
- (practical, cooking) the editor puts the conversion tables from `profiles/practical/partials/conversion-tables.md` in an appendix (English and Japanese books use `conversion-tables.en.md` and `conversion-tables.ja.md`, with the same values)

**Why this structure?** Current Opus models check their own work when they get a clear standard. So the harness does not stack rounds of review. Independent checks catch only the two things a writer cannot easily see — errors in its own facts, and conflicts with other chapters — and the editor and the acceptance gate each look once at the problems that show only across the whole book.

### Phase 4.5: Whole-book acceptance (fresh-context gate)

- `manuscript-reviewer` judges the whole book with the `manuscript-acceptance` skill in **a new context separate from the editor** (the side that made the manuscript does not approve it)
- It checks chapter completeness and length, forbidden markers (`(사실 확인 필요)`, `[리서치 공백]`, `[미완성]`, `[이미지 예정]`, and their English and Japanese forms), open factual issues and the references against the ledger, terms, voice, and variation, cross-references, kept promises, front and back matter, and (narrative) continuity
- The verdict goes to `05_acceptance.md` — **ACCEPT** moves to Phase 5; **BLOCK** sends the fixes to their owners once and re-judges; if it is still BLOCK, you decide

### Phase 5: EPUB build + book introduction

- The cover comes from the `cover-designer` started in the background in Phase 4 (MCP > API > ImageMagick fallback). If it has not finished, `epub-builder` first does the work that does not need the cover (manifest checks, colophon alignment, the book introduction draft)
- `epub-builder` calls `scripts/build_epub.sh` for a deterministic build (it embeds the bundled `styles/epub.css` — base typography and the structured blocks for practical books)
- `pandoc` converts `04_manuscript.md` + `cover.png` + `book_manifest.json` to EPUB 3
- `epubcheck` validates automatically when installed (`EPUBCHECK_STRICT` is on by default)
- Right after the EPUB build, `epub-builder` reads `02_plan.md`, `04_manuscript.md`, and the manifest and writes the **book introduction markdown** (`{book-title}-v{version}.md`) next to the EPUB

## Follow-up work

The same orchestrator handles change requests for a finished book.

```
The start of chapter 3 is too stiff. Rewrite it.
```
→ Only that part of the integrated manuscript (`04_manuscript.md`) is edited, then the acceptance gate and a rebuild run. If the request is to rewrite the whole chapter, the draft is backed up as `03_draft_v1.md` and the chapter goes through writing and checking again.

```
Make the cover feel warmer.
```
→ `cover-designer` runs again (the old cover is backed up as `cover_v1.png`), then `epub-builder` rebuilds.

```
Redo the plan to be friendlier to beginners.
```
→ Phases 2–3 run again. The existing `02_plan.md` is backed up as `02_plan_v1.md`.

On a rerun the book version gets a **minor bump** (`v1.0.0` → `v1.1.0`) unless you name a version. What changes is the **book manifest version**, not the harness version. The EPUB identifier (`urn:uuid:*`) is minted once and kept across rebuilds — only the version and the publication date change.

The exact rerun scope per request type (more research → Phase 1; structure or contents change → Phases 2–3; partial chapter edit → direct manuscript edit; full chapter rewrite → Phase 4; cover → cover-designer + rebuild; metadata or license → epub-builder) follows the orchestrator's **rerun matrix** (`book-writing-orchestrator/SKILL.md`). The genre and the book language are reused from `genre` and `language` in `book_manifest.json` (unless you ask to change them).

## Operator learning loop

The harness does not design only the agent pipeline. It also designs a three-layer learning loop so that **the operator's (the human's) judgment does not wear down through full delegation** (canonical spec: [`docs/learning-loop.md`](docs/learning-loop.md)).

1. **Inside the flow:** a one-line invitation just before the plan is shown — "What chapter flow do you expect?" (predict first, then reveal) + the "design rationale" in the plan (with rejected alternatives) + a self-check on explainability in the completion report
2. **Outside the flow:** the completion report proposes log-based **targets for your own review** — weak points named by the factcheck, continuity, and acceptance logs, each 15–30 minutes in size
3. **Meta:** the delegation dial — put `모드: 학습` in the prompt to switch to `learning` mode, which adds learning touchpoints such as an invitation to read the first chapter yourself and 3 review targets. The default is `production` (the existing behavior)

Every touchpoint is **advisory and non-blocking** — the pipeline does not stop if you do not answer.

## Customizing

### Genre profiles

Since v1.3.0 the voice, structure, and review standard are managed as genre profiles. Each profile is three files in `profiles/{genre}/`.

| genre | Used for | Voice in one line |
|-------|----------|-------------------|
| `tech-book` (default) | IT and technical books, explainers on current technology | Toby's voice — a senior developer who thinks with you (+ freshness and fact discipline) |
| `narrative` | Fiction, narrative | Prose that shows — driven by scene, point of view, and dialogue |
| `practical` | Cooking, travel, DIY guides | A clear guide — steps you can follow, and safety |
| `essay` | Essays, reflection | A reflective first person — from anecdote to insight |

- Each profile: `voice.md` (voice), `scaffolds.md` (structure), `style-checklist.md` (the quality bar for voice — shared by the writers and the acceptance gate)
- Genre selection: the orchestrator **detects it from the topic and reader in Phase 0 and then confirms**. Put `장르: {value}` in the prompt to set it directly. When the signal is weak the default is `tech-book`
- The selection rules and detection table are in [`profiles/_registry.md`](profiles/_registry.md)
- The chosen genre is recorded in the `genre` field of `book_manifest.json` and reused on reruns
- Extensions (per-genre fact-checker, structured EPUB, continuity tracking for fiction) are in [`docs/harness-roadmap.md`](docs/harness-roadmap.md)

### Book language

A book can be written in Korean (`ko`, the default), English (`en`), or Japanese (`ja`). There are two ways to set it: put one line, `언어: {value}`, in the prompt (`Language:` and `言語:` also work), or say it clearly in the request, such as "write the book in Japanese" or "영어로 써줘". With neither, you get a Korean book, exactly as before. Writing the prompt in English or Japanese does not change the book language by itself.

```
Topic: Effective SQL query tuning
언어: en
Target reader: junior backend developers
Write a book on this topic.
```

- **What follows the book language:** everything the reader reads — the title, chapter text, chapter headings (`# 1장.` / `# Chapter 1.` / `# 第1章`), the preface, epilogue, and references headings, the colophon, figure captions, the text on the cover, and the book introduction markdown
- **What stays in Korean:** what runs only inside the harness — agent instructions, the plan template, review logs, verdicts, the completion report
- **Length unit:** Korean and Japanese are measured in characters, English in words (the Korean baseline × 0.4). `length_report.py` and the ±15% target use that unit
- **EPUB:** the manifest `language` becomes `dc:language` and `<html lang>`, and `epub.css` picks the font stack for that language. The default page-number interval (`chars_per_page`) also follows the language — `ko` 700, `ja` 600, `en` 1500
- **Voice profiles (interim):** the current genre profiles are Korean style rules. Until English and Japanese profiles exist, a writer keeps the structure and intent of a profile and does not translate the Korean sentence-ending rules (see "다른 언어로 쓸 때" in [`profiles/_registry.md`](profiles/_registry.md))
- The single source for per-language conventions (headings, colophon labels, working markers, units) is [`profiles/_languages.md`](profiles/_languages.md)
- The chosen language is recorded in `language` in `book_manifest.json` and reused on reruns

### Adjusting the voice

To change the tone of a genre, edit that genre's `profiles/{genre}/voice.md` (and `scaffolds.md`, `style-checklist.md`). The root of `tech-book` is `toby-book-writing-style.md` at the project root, kept for backward compatibility. To add a genre, create the three files in `profiles/{new-genre}/` and add a row to the tables in `profiles/_registry.md`.

### Changing the author name

The default author is `Toby-AI`. To use another author, choose one of two ways.

**Way 1. Set it in the prompt (one book, recommended)**

Add one line, `저자: {name}`, to the request. The orchestrator captures it in Phase 0 and puts it in `book_manifest.json` and the cover metadata as it is.

```
Topic: Effective SQL query tuning
저자: Jane Doe
Target reader: junior backend developers
Write a book on this topic.
```

**Way 2. Replace the default itself (repeated use)**

To use a new default author for every book, replace `Toby-AI` consistently in the harness files:

- `.claude/skills/book-writing-orchestrator/SKILL.md` — the description and the Phase 0 and Phase 5 metadata
- `.claude/agents/editor.md`, `.claude/skills/book-editing/SKILL.md` — the default `"author"` in the `book_manifest.json` template
- `.claude/agents/cover-designer.md`, `.claude/skills/cover-design/SKILL.md` — the default author on the cover
- `.claude/skills/epub-build/scripts/build_epub.sh` — the fallback for an empty manifest

`epub-builder` and `build_epub.sh` use the manifest value as it is, so this fallback does not fire when the manifest has your author.

### Adding or changing agents and skills

To add a new role (for example `translator`):

1. Create `.claude/agents/translator.md` (core role, working principles, protocol)
2. Create `.claude/skills/translate/SKILL.md` (make the description pushy)
3. Integrate it into the phases of the orchestrator (`book-writing-orchestrator/SKILL.md`)
4. Record it in the change history table of `CLAUDE.md`

## Directory structure

```
book-writer/
├── CLAUDE.md                        # Harness pointer + change history (loaded in every new session)
├── README.md                        # Korean README (README.en.md and README.ja.md are translations)
├── VERSION                          # Single source of the harness version
├── toby-book-writing-style.md       # Root of the tech-book profile (backward compatibility)
├── profiles/                        # Genre voice profiles (v1.3.0+)
│   ├── _registry.md                 # Genre list + detection rules
│   ├── _languages.md                # Conventions and units per book language (ko, en, ja) (v2.3.0+)
│   ├── tech-book/                   # voice.md / scaffolds.md / style-checklist.md
│   ├── narrative/                   # 〃
│   ├── practical/                   # 〃
│   └── essay/                       # 〃
├── docs/
│   ├── harness-roadmap.md           # Backlog of follow-up extensions
│   └── learning-loop.md             # Canonical spec of the operator learning loop (v1.9.0+)
├── .gitignore                       # Excludes tool-local files such as .omc (book output is version-controlled)
└── .claude/
    ├── agents/                      # 14 agent definitions (role cards — the skills hold the procedures)
    │   ├── research-lead.md         # Research synthesis
    │   ├── web-researcher.md
    │   ├── paper-researcher.md
    │   ├── community-researcher.md
    │   ├── book-planner.md
    │   ├── plan-reviewer.md         # One critique of the plan, on request
    │   ├── chapter-writer.md
    │   ├── style-guardian.md        # Style pass, on request
    │   ├── fact-checker.md          # Fact check for tech-book + safety facts for practical
    │   ├── continuity-keeper.md     # Continuity tracking for narrative (v1.7.0+)
    │   ├── editor.md
    │   ├── manuscript-reviewer.md   # Whole-book acceptance gate (Phase 4.5, v1.8.0+)
    │   ├── cover-designer.md
    │   └── epub-builder.md
    └── skills/                      # The orchestrator + 14 specialist skills
        ├── book-writing-orchestrator/   # Top-level workflow
        ├── research-coordination/
        ├── web-research/
        ├── paper-research/
        ├── community-research/
        ├── book-planning/
        ├── plan-review/
        ├── chapter-writing/
        ├── style-review/
        ├── fact-check/              # Fact check for tech-book (v1.4.0+)
        ├── continuity-check/        # Continuity check for narrative (v1.7.0+)
        ├── book-editing/
        │   └── scripts/             # length_report.py (length) · manuscript_lint.py (markers, structure) · book_lang.py (language tables)
        ├── manuscript-acceptance/   # Whole-book acceptance gate (Phase 4.5, v1.8.0+)
        ├── cover-design/
        └── epub-build/
            ├── scripts/
            │   ├── build_epub.sh
            │   └── add_page_list.py # Page numbers (v2.2.0+)
            └── styles/
                └── epub.css        # Base typography + structured block styles (v1.5.0+)
```

## Data handoff rules

| Method | Use |
|--------|-----|
| Files (`{slug}/`) | Handing artifacts between phases, audit trail |
| Return values | Each agent reports briefly: artifact paths, unresolved items, things that need your decision |

Team tools (`TeamCreate`, `SendMessage`) are not used. All coordination between agents goes through files.

File name convention: the main artifact of a phase is `{NN}_{artifact}.md` (NN = phase number). Chapters are `chapters/{NN}_draft.md` and `{NN}_final.md` (NN = chapter number). By-products such as logs, the manifest, the cover, and reports use fixed names per role (`factcheck_log.md`, `continuity_log.md`, `book_manifest.json`, `length_report.md`, and so on) and are not sharded.

## Troubleshooting

### "pandoc: command not found"
```bash
brew install pandoc
```

### Warning: the EPUB is smaller than 50KB
The manuscript is too short, or chapter conversion may have failed. Check `{slug}/build_log.md` and `.pandoc_err`. If the manuscript really is short (a sample or a test), you can ignore the warning.

### `epubcheck` fails
The EPUB is created, but it breaks the standard somewhere. Read `{slug}/.epubcheck.log` and fix the passage. Most cases come from the markdown source, such as a `<script>` tag, a forbidden namespace, or `<placeholder>` text in prose that the converter reads as an HTML tag.

### A chapter draft does not sound like the profile's voice
Look at verdict (d) in `05_acceptance.md` first. Name the chapter and ask for a style check of it; `style-guardian` polishes it once. If the same drift repeats across books, the rule in `profiles/tech-book/voice.md` or `style-checklist.md` is vague — add concrete examples.

### Cover image generation fails
1. If no image generation MCP/API is connected, the ImageMagick fallback is used → a simple typographic cover
2. If ImageMagick is also missing, run `brew install imagemagick` and try again
3. If the quality is not good enough, ask for `cover-designer` to run again

### "The book-writing-orchestrator skill does not trigger"
Check that the prompt has a phrase such as "write a book", "책 써줘", or "EPUB". It is normal that a plain question (for example "What is this harness?") does not trigger it. To force it, call `/book-writing-orchestrator` directly.

## Evolution rules

The harness is **a system that evolves, not a static artifact**.

- When you give feedback after a run, the matching agent or skill is changed
- Changes are recorded in the change history table of `CLAUDE.md`
- When the same type of feedback comes twice or more, a structural change is considered
- Recommended branch strategy: experiment on a `harness` branch and merge to `main` when stable

## License

MIT License. See [LICENSE](LICENSE) for the full text.

## Credits

- Author: Toby-AI (an AI author persona)
- Harness design: Toby Lee + Claude Opus 4.7
