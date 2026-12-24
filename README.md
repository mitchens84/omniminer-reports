# OmniMiner Reports

A searchable library of source distillations and sourced evidence guides.
Published site: https://mitchens84.github.io/omniminer-reports/

- Source for Pages: **GitHub Actions** (`.github/workflows/build.yml` builds `docs/` from `source/` and deploys)
- Publish model: publish-all by default; per-report `EXCLUDE_FROM_PUBLIC` kill switch + `exclude.txt`
- Report bodies are the distillation only (no raw transcript, no private notes/metadata)

Purpose-led reports (`report_schema: 3`) may select an existing display category
through `topic_category`, independently of their PKM `lbs` beneficiary. They use
ordinary Markdown paragraph wrapping. Both publication legs also remove article
`Full Source` and `Extracted PDF Text` sections, alongside transcript sections.

A publication commit containing `[pages-only]` deploys without the workflow’s
Telegram success or failure messages. Its operator must inspect the Actions result
and deployed page. Other pushes retain their existing notification behaviour.

## Private PKM search

`omq` searches the public mirror and verified private OmniMiner reports in place.
Private reports must match their local checkpoint's report hash and verified
archive flag. They are never copied into `source/` or the publishing bridge.
The search database and its SQLite journal files are local, permission-restricted
and excluded from Git. Run `omq 'your topic' --limit 5` to retrieve source paths.
An explicit `OMQ_SOURCE_DIR` isolates a custom corpus; `OMQ_PRIVATE_RUNS` can
explicitly select a private checkpoint directory. Search results are evidence
pointers, not automatic confirmation that source claims are true.

Use `omq 'your topic' --json` when an existing PKM consumer needs structured
matches. Source-bound `knowledge-note` Markdown artifacts can also be searched
when explicitly registered in the same run's `derived-artifacts.json`. The
manifest must match work/source identity, and the note must be a regular file
inside that run with the recorded hash. Changed notes are withdrawn from search
until reviewed and rebound. This reuses the current index; registration itself
does not publish, route a learning goal or establish user consumption.

## Build

```bash
python3 build_site.py            # reads _SYNC/OMNIMINER, rebuilds ./docs
python3 build_site.py --limit 20 # quick test on the 20 newest reports
python3 build_site.py --source /path/to/reports
```

`build_site.py`:
- reads OmniMiner reports from the `_SYNC/OMNIMINER` GDrive folder (both the legacy
  `*_complete.md` and the V7 `*-REPORT-OMNIMINER.md` YAML-frontmatter formats);
- **strips everything from `## Full Transcript` onward** so only the distillation is published;
- classifies each report into an LBS-aligned topic bucket (AI & Technology, Health &
  Nutrition, Money & Economics, Mind & Philosophy, Productivity & Knowledge, Society &
  Culture, General) by keyword score, falling back to the report's `lbs` frontmatter;
- dedupes GDrive ` (N)` copies (keeps the largest);
- emits `docs/index.html` (search + topic filter), one `docs/reports/<slug>.html` per
  report, `docs/assets/om.css`, and `docs/manifest.json`.

Idempotent — re-run to rebuild from scratch.

## Privacy & quality gates

1. Transcript truncation at `## Full Transcript` (automatic).
2. `EXCLUDE_FROM_PUBLIC` marker anywhere in a report's source `.md`.
3. `exclude.txt` — one report slug per line.
4. **Quality gate** — a report is skipped if its distillation is a failed generation:
   raw unexecuted tool-call output (`<function_calls>…`), an "unprocessable/unparseable
   transcript", or an effectively empty body (<350 chars of prose). Such source files
   should be quarantined and re-fired via the Airtable `TRANSCRIBE` button.

Categories shown to readers are general-audience plain English (AI & Technology,
Health & Nutrition, Mind & Philosophy, Money & Business, Society & Culture,
Productivity & Learning, General) — **not** the internal LBS codes. Each report's
LBS code is still emitted in `manifest.json` for downstream use (e.g. the website).

**This repo is public.** Publishing is a deliberate act: rebuild, review, then
`git push`. See `99-ARCHIVE/261119-00-MASTER/00-KERNEL/PROC-OMNIMINER_TRIGGER.md` §9.

## Publish (automated, 260610)

Publishing is now a CI pipeline — no manual rebuild, and the Telegram link is only
sent **after** the page is live (fixing the old premature-URL race):

```
report processed (n8n)
  -> archive .md uploaded to GDrive _SYNC/OMNIMINER
  -> rebuild_and_push.sh (launchd bridge): strip transcript -> source/<name>.md -> git push
  -> GitHub Actions (.github/workflows/build.yml):
       build_site.py --source source -> deploy Pages -> ONE Telegram message per new report
```

- `source/` holds the **transcript-free** distillation `.md` corpus (the only thing the
  public repo ever contains — transcripts stay in the private GDrive archive).
- `.github/scripts/notify.py` posts the live report link to the HENSPHAM OmniMiner
  thread (157) using the `TELEGRAM_BOT_TOKEN` Actions secret, diffing the push for new
  `source/` files.

Manual rebuild still works for testing: `python3 build_site.py --source source`.

**Interim note:** the `rebuild_and_push.sh` bridge runs on the Mac (launchd
`com.mitchens.omniminer-reports-rebuild`). The durable end-state is n8n committing
`source/` directly (no Mac in the loop) — blocked on a Contents:write GitHub PAT
(the current bws token is read-only). See OmniMiner `CHANGELOG.md` 260610.

## Visual reference guides

Schema-3 reports may opt into `content_kind: reference guide` and
`presentation: visual-reference`. Their authored HTML remains in the existing
`source/` corpus; `web/visual-reference.css` adds responsive charts, native
disclosures and reduced-motion support. Ordinary distillations are unchanged.
Guides must identify methods, source dates, limitations and relevant interests.

See [Visual reference design](web/REFERENCE-DESIGN.md) for the researched approach,
existing skill routes, reusable components and verification contract. The optional
JavaScript is source-fed and progressively enhances readable static content.
