# BXP baseline and audit (27 December 2026)

## Architecture

Two repositories.

- `bxp-spec` is the source of truth: `SPEC.md`, the reference node (`reference-server/`, FastAPI + SQLite), Python and TypeScript SDKs (`sdk/`), CLI shim (`cli/`), golden vectors (`conformance/`), MQTT and OpenAQ integrations, scheduled bots (`.bxp/`) and build scripts (`scripts/`).
- `bxpprotocol.github.io` is a static site: hand-written pages (`index`, `validator`, `breathe`, `exposure`, `404`, `css/`, `js/`) plus generated and copied files.

Flow: sensor or app -> `.bxp` / `.bxp.json` -> SDK validation -> node REST API. The Exposure Passport web app keeps its ledger in the browser and does not need the node.

Generated into the site (`make pages feed data-page site-artifacts`): `spec`, `api`, `agents`, `versions`, `data` pages, `feed.xml`, `llms-full.txt`, `openapi.*`, `dataset.json`, the sample dataset and the Postman file. Duplicates between the repositories are mostly this publishing step, so they are kept.

## Verification status

| Check | Result |
|---|---|
| Python conformance (17 vectors, 24 exposure checks) | pass |
| TypeScript conformance (17 vectors) | pass |
| TypeScript tests and typecheck (tsc 6.0.3, global Node types) | pass |
| Docs, workflow, packaging and dataset scripts | pass |
| Python unit and server tests (pytest) | **not run**: no network to install dependencies |
| `ruff`, `pip-audit`, `npm audit`, Docker build, browser testing | **not run** |

`package.json` pins TypeScript `^5.4.0`; confirm with `npm ci && npm run typecheck`.

## Fixed

- TypeScript SDK did not compile: the client class was missing its closing brace.
- TypeScript ledger functions could not work in Node ES modules (`require` is undefined). They now need Node 20.16+ or 22.3+; the rest of the SDK is unaffected.
- TypeScript entry hashes did not follow SPEC 10.5 (no `sha256:` prefix, wrong input), so its own entries failed validation. Entries created by the old code still fail.
- Published `spec.html` and `llms-full.txt` were missing SPEC section 10.5.
- `audit_site.py` had a hard-coded personal Windows path.
- `requests` and `pydantic` were declared as SDK dependencies but never imported by it.
- Removed: `kilo.json` and `.kilo/` (personal AI tool config granting push and delete), a duplicate requirements file, and an `npm run lint` script with no ESLint installed.
- Added: `.dockerignore`, ledger regression tests.
- Site: web manifest pointed to missing icons and a missing `/docs` page; `robots.txt` pointed to the wrong sitemap; the app told users to open a clinician viewer that no longer exists; site CI mishandled root-relative links.

## Open issues (need a decision)

1. **Cross-language hashes differ** for whole-number floats (Python writes `12.0`, JavaScript `12`) and non-ASCII text (Python escapes `µ`). SPEC 10.5.2 should define canonical JSON (RFC 8785 is the usual choice), with shared test vectors. This changes hashes of some existing ledgers.
2. Three separate ledger implementations (Python, TypeScript, `js/shared.js`) can drift.
3. `.bxp/` bots run on a schedule and commit to the repository; ingestion also runs on every push and pull request. Decide whether they are still wanted.
4. `breathe.html` and `exposure.html` overlap. `breather.html` and `clinician.html` are redirects, kept so old links work.
5. Large single files (`index.html`, `bxp_sdk.py`, `server.py`, `pages.py`) should be split, but only once pytest runs.
6. `paho-mqtt`, used by the MQTT bridge, is not in a requirements file.
7. Package metadata links to `/bxp-spec/` on the site domain; confirm that page exists.
