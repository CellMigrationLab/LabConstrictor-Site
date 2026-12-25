# AGENTS.md

How this repository works and the rules for changing it. It is small on purpose: keep it that way. (Conventions follow the lab website and the graduate-school site.)

## What the site is

A static site made with Zensical (Material-compatible, `mkdocs.yml`), published to GitHub Pages. Its parts and where each is built:

| Page | Address | Built by |
|---|---|---|
| Home | `/` | `pages_site.page_home` and `pages_home` (comic row, tiles), text in `data/site.yaml` |
| App Centre and one page per app | `/apps/`, `/apps/<slug>/` | `pages_apps`, from the snapshot (`build/snapshot.json`) |
| Docs (front page) | `/guides/` | `hubs.write_docs_home` |
| Use / Build / Connect pages (picture cards) | `/use/`, `/build/`, `/connect/` | `hubs`, from `data/hubs.yaml` |
| Every guide | `/guides/<slug>/` | `guides` (the sources are below) |
| Ecosystem | `/ecosystem/` | `pages_site.page_ecosystem`, from `projects` and `related` (`pages_related`) |
| Submit | `/submit/` | `pages_site.page_submit`, from `content/submit.md` |
| How it works | `/how-it-works/` | `pages_how`, from `data/how-it-works.yaml` (five steps, one shown at a time by `content/how/how.js`; `how.css`) |
| Demo | `/demo/` | `pages_demo`, from `data/demo.yaml`, `content/demo/` (windows, the macOS installer, script, style, images, `example.json`); home tile in `pages_site.page_home`, link in the Use hub |

Navigation: the top menu is Home, Apps, **Demo**, **How it works**, Ecosystem, **Docs**, Submit your app (the green button) (`mkdocs.yml` `nav`); the footer is in `overrides/main.html`. Every guide page and the Use/Build/Connect pages show the **same docs sidebar** (all three tracks, collapsible, the current section open; on phones it folds into a "Docs menu" drawer) and highlight *Docs* in the menu. A guide belongs to a track: **use** (people who use apps), **build** (people who turn notebooks into apps) or **connect** (people who make an app's tools run in napari, Fiji and QuPath, and the reference those plugins follow); its crumb and pager stay inside the track.

## Sources of truth

Each fact is written in one place. Fix it there, never in a generated file.

### Which page owns which topic (the whole ecosystem)

Every topic is written on exactly one page, its owner. Every other page (READMEs, other guides, app pages, this site's hand-written pages) links to the owner instead of repeating its steps or version numbers. The other LabConstrictor repositories point to this table.

| Topic | Owner (single source) | Site page |
|---|---|---|
| Install an app | template `.tools/docs/install.md` | `/guides/install/` |
| Use apps in napari, Fiji and QuPath (overview) | LabConstrictor-Tools `docs/user-guide.md` | `/guides/image-software/` |
| Install and use the napari plugin | LabConstrictor-napari `docs/user-guide.md` | `/guides/napari/` |
| Install and use the Fiji plugin | LabConstrictor-Fiji `docs/user-guide.md` | `/guides/fiji/` |
| Install and use the QuPath extension | LabConstrictor-QuPath `docs/user-guide.md` | `/guides/qupath/` |
| What works where | LabConstrictor-Tools `docs/CAPABILITIES.md` | `/guides/capabilities/` |
| Expose an app's tools (the template side) | template `.tools/docs/tools_bridge.md` | `/guides/tools-bridge/` |
| Write tools for an app | LabConstrictor-Tools `docs/AUTHORING.md` | `/guides/writing-tools/` |
| Tool markers (every marker a tool can use) | LabConstrictor-Tools `docs/MANIFEST.md` | `/guides/tool-markers/` |
| What each host does with each feature | LabConstrictor-Tools `docs/HOST_FEATURES.md` | `/guides/host-features/` |
| Technical reference of a plugin | that repository's `docs/REFERENCE.md` | `/guides/napari-reference/`, `/guides/fiji-reference/`, `/guides/qupath-reference/` |
| Install `labconstrictor-tools` by hand, check an installed app | LabConstrictor-Tools `docs/INSTALL.md` | `/guides/tools-install/` |
| Shared installs, security, troubleshooting, releases and tags | LabConstrictor-Tools `docs/OPERATIONS.md` | `/guides/tools-operations/` |
| Publish the plugins and apps | LabConstrictor-Tools `docs/PUBLISHING.md` | `/guides/publishing/` |
| Where each part lives | LabConstrictor-Tools `docs/REPOSITORIES.md` | `/guides/repositories/` |
| How the template registers an app's tools | LabConstrictor-Tools `docs/LABCONSTRICTOR_INTEGRATION.md` | `/guides/template-registration/` |
| The protocol between a plugin and an app (schema, compatibility, app hosts, host requirements) | LabConstrictor-Tools `docs/PROTOCOL.md` | `/guides/protocol/` |
| Maintainers' material (tests, regression ledger, conformance data, specifications, UI audits) | each repository's `docs/` | GitHub only |
| What an app does and how to use it | the app's README and `labconstrictor-app.yaml` | `/apps/<slug>/` |

Rules agreed with the project lead:

- A plugin's README gives one install line and links to its guide on this site.
- Version numbers (for example a plugin's release or a supported program version) appear only in the owner guide.
- Every page a reader needs, users and tool authors alike, is on this site (track connect holds the developer reference). LabConstrictor-Tools' own docs site (cellmigrationlab.github.io/LabConstrictor-Tools/) is for maintainers; a link to one of its pages from an imported guide becomes the page here when that page is imported.
- On this site, a hand-written page (`content/`, `data/`) never repeats a plugin's install steps, menu paths or version numbers: it links to the owner guide (the demo's program table does this with `guide:` in `data/demo.yaml`).

- **Guides to build an app (track build)**: the template repository, `.tools/docs` (order and groups: its README), imported at build time. A template page that is really for users is placed in track use with `template: <file>` in `data/guides.yaml` (now `notebook_usage.md` and `troubleshooting_installed_app.md`); the build stops if the template drops it.
- **Guides kept next to the code they describe**: `docs/user-guide.md` in LabConstrictor-napari, LabConstrictor-Fiji, LabConstrictor-QuPath and LabConstrictor-Tools (which also gives `CAPABILITIES.md`, and, in the build track, `AUTHORING.md` and `PUBLISHING.md`), listed in `data/guides.yaml` as `{slug, repo, path}`. `scripts/fetch_guides.py` downloads them; the title is the first heading; GitHub alerts (`> [!WARNING]`) become admonitions; relative links and pictures are resolved against the file's place in its repository (`sources.resolve_relative`): a link to a file that is also imported becomes that page, any other becomes the file on GitHub, a picture its raw address. To add a module, add one line.
- **Menu titles** of template and repository guides are the page's own first heading (without a leading emoji), so a page and its menu entry never disagree.
- **Ecosystem cards**: each project's `docs/labconstrictor-project.yaml` (checked against `schema/labconstrictor-project.schema.json`); `data/ecosystem.yaml` lists the repositories and headings. The template's card is inline there because its repository is copied into every app. Each card leads to the project's guide on this site (the first guide `data/guides.yaml` lists for that repository, or the one a `guide:` key in `data/ecosystem.yaml` names) and keeps a GitHub badge in its footer, plus an Open link when the project is hosted (a web app). A card with no guide leads to its repository or hosted address.
- **Apps**: `registry/<owner>__<repo>.yaml` is a pointer (`repo`, `repo_id`, `owner_id`, `added`) plus optional curation: `featured` (home page), `section: testing` (listed apart under "Testing and maintenance", with a Testing badge). Everything an app says about itself is `labconstrictor-app.yaml` in its repository, checked against `schema/labconstrictor-app.schema.json`. Host chips on an app page ("napari plugin", plus the stage when it is not Available, read from the plugin's own project file) link to the matching guide.
- **Use / Build / Connect pictures and cards**: `data/hubs.yaml`; every picture is `doc_source:` (the template's `doc_source` branch) or `repo` + `path` (fetched), and needs alt text. A card marked `live_card` shows a real app card.
- **Install guide**: the template's `.tools/docs/install.md` (generic, for every app), placed in track use with `template: install.md`. App pages only link to it; the OS tile's short hint lines are in `pages_apps.os_tile`.
- **Citation**: `citation:` in `data/site.yaml` is a deliberate copy of the "Citation" section of the template README (`citation.check_template_readme` stops the build if the README loses the DOI); an app page cites only what its manifest `doi` says.
- **Facts on an app page** (`inputs`, `outputs`, `limitations`, `status`) come only from the app's manifest; the site never infers them. `completeness.missing` turns recommended facts that are absent into warnings in `build/problems.md`.
- **Related projects**: `data/related-projects.yaml` is our wording about other people's projects, written only there, from each project's own repository, documentation or paper; every entry has a `checked` date, and `related.py` stops the build for an unknown key, a link in prose or a volatile word.
- **How it works pictures**: `content/how/figures/step-N.webp` are generated crops of Figure 2 of the preprint (CC BY 4.0) by `tools/how_figures/crop_preprint_figure.py`; never edit them by hand (see `content/how/README.md`).
- **Hand-written here**: `content/submit.md`, `data/site.yaml`, `data/demo.yaml`, `data/how-it-works.yaml`, `content/how/how.js`, `content/how/how.css`, `data/related-projects.yaml`, `content/demo/windows/*.html`, `content/demo/macos/installer.html`, `demo*.js` (one file per part), `demo.css`, `installer.css`, `macos.css`.
- **Demo numbers and images**: `content/demo/example.json` and the `.webp` files are generated by `tools/demo_assets/make_demo_assets.py` (it runs the released NucleiSky code offline on the maintainers' images; provenance and licence in `content/demo/README.md`). Never edit them by hand; the site build only reads them.
- **Moved addresses**: `data/redirects.yaml` (old -> new, both with a trailing slash) writes a small redirect page at the old address; the build stops if the old address is a real page or the new one does not exist. Add a line whenever a page is renamed, including a template doc renamed in the template.
- The logo and the comic come from the template's `doc_source` branch.
- **Generated and git-ignored**: `docs/index.md`, `docs/apps/`, `docs/guides/`, `docs/use/`, `docs/build/`, `docs/connect/`, `docs/ecosystem.md`, `docs/submit.md`, `docs/demo/`, `docs/assets/demo/`, `docs/llms.txt`, `docs/assets/{icons,shots,docs-img,images,hubs}/`, `build/`, `site/`.
- The site is indexable because `extra.listed` is `true` in `mkdocs.yml` (`false` would put noindex on every page, make `robots.txt` disallow all and empty the sitemap). `site_url` is the address everything follows.

## Design

How every page type looks and behaves (headings, text, links, buttons, cards, badges, images, interactions, metadata) is in [DESIGN.md](DESIGN.md), and `scripts/check_design.py` enforces what a program can check. Follow the pattern for the thing you add; if there is none, add it to DESIGN.md first. Programs we link to (napari, Fiji, QuPath) are in `data/hosts.yaml`; their logos are downloaded from the projects' repositories and shown wherever the site links to them. Links to a GitHub repository are always the GitHub pill (`cards.github_badge`; Markdown links are converted by `page.decorate_links`).

## Two stages

1. `scripts/fetch_catalogue.py` and `scripts/fetch_guides.py` are the only code that uses the network. They write `build/snapshot.json` (format number `SNAPSHOT_FORMAT`; bump it when its layout changes), `build/problems.md` and `build/sources/`.
2. `scripts/build_site.py` reads those and writes pages. It never goes online, so a build is repeatable. Then `zensical build --strict`, `scripts/write_sitemap.py`, `scripts/finish_site.py` (outside links in a new tab, lazy images), `scripts/check_site.py`, `scripts/check_design.py`.

The publish workflow does all of this on every push to `main`, daily, and on demand. Its actions are pinned to commit SHAs (Dependabot proposes updates monthly), and a failed daily run opens or updates an issue.

## Untrusted input

Everything in an app's manifest, its release and its repository is written by someone we do not control.

- Text goes into pages only through `text.esc` (HTML) or `text.one_line` (plain files); the theme prints a front-matter `description` unescaped, so `Page` neutralises its quotes.
- Manifests are parsed with `validate.load_plain_yaml` (no anchors or aliases) and checked against the schema; downloads are size-capped; redirects to other hosts are refused (`github.py`).
- Web addresses come from `slugify`, may not be empty or reserved; a file the guide importer copies must stay inside its source folder; pictures are re-encoded (SVG is refused); app downloads come only from the app's own GitHub release.
- `scripts/check_site.py` fails on dead links and anchors, author text that appears unescaped, missing files, an "edit this page" link into generated files, a page with no current top-menu entry, and a page not reachable from the home page within 3 clicks.

## No silent fallbacks

If required input is missing, malformed, ambiguous or unsupported, raise a clear error that names the file or app. Do not substitute defaults, accept legacy aliases, skip files that should exist, or catch broad exceptions and continue. A guide, picture, project file, redirect or schema that cannot be read stops the build; a project's `status` must be one of Experimental, Available, Install from GitHub or Deprecated (the project schema); a GitHub outage (`FetchError`, after a few printed retries of a timeout, broken connection or server error: `PAUSES` in `github.py`) stops the whole fetch (exit 4) so the live site is never rebuilt from a half-empty catalogue.

The one deliberate exception is per-app: an app that cannot be resolved is left out of the site, but it is always named in `build/problems.md`, printed, and (on scheduled builds) opened as an issue. Optional manifest fields may be absent (checked explicitly with `optional_list` or `in`); a broken optional icon becomes a reported warning and a monogram. Template pages the README does not list are reported as a WARNING on every build.

## Code rules (enforced by `tests/test_code_rules.py`, so a break fails the tests and the build)

- Python 3.12. **Every function** (including nested ones and tests) has **annotations** on all parameters and the return, and a short **docstring** (purpose, input, output, how it fails).
- **Contained functions**: one job each, at most **30 lines**. Files at most **300 lines**: split by responsibility; none may pass 600.
- No `except Exception` or bare `except`; name the exceptions. No `.get(key, default)` and no `x or default` for required data.
- Pure functions for parsing and formatting; network and filesystem work at the edges (`github.py`, `sources.py`, `catalogue.py`, `images.py`, `page.py`).
- `pathlib.Path` for paths; specific exceptions (`AppProblem` for one app, `fail()` to stop the build).
- The demo's JavaScript (`content/demo/*.js`) follows the same rules, checked by `tests/test_js_rules.py`: a `/** */` comment with a `{type}` for every parameter and a `@returns` on every named function, at most 30 lines per function and 300 per file, no `catch` and no `|| default`; elements and table keys that must exist are read with `dom.one` / `dom.lookup`, which throw an error naming what is missing. Python in `tools/` follows the Python rules too.
- Every new behaviour gets a test in `tests/`, including its failure case.
- **One look per role** (DESIGN.md, "The design system"): sizes are the `--fs-*` tokens only (`tests/test_design_system.py` fails on any other `font-size`), boxes use `--pad-box` and `--radius-box`; shared looks are defined in the "roles" section at the end of `lc.css`, not per part.
- Escape app-written text (`text.esc`); never render it as HTML or Markdown.
- Preserve public addresses (`/apps/<slug>/`, `/guides/<slug>/`, `/use/`, `/build/`, `/connect/`, `/ecosystem/`, `/submit/`) unless a redirect is added.

## Licences

`REUSE.toml` lists who owns each file and how others may use it. For a new picture, font, dataset or copied code, add who made it and its licence there. Ask the maintainer; do not guess, and do not choose or change a licence. Check: `python tools/check_licences.py`.

## Independent review

Before a change to code, checks, Actions, schemas, licences or what becomes public is merged, an agent
that did not write it reviews it. Start one without this conversation, or ask the owner to. Give it the
number of the pull request, and say what is unfinished on purpose. A corrected typo or an ordinary new
record does not need this.

If you are the reviewer:

- Follow this section as it is on `main`. Change nothing on GitHub; work in your own new copy.
- Read the change before you run it. If it comes from a stranger, run it only where there are no
  passwords or private files. Use invented data, and keep private details out of the report.
- Check that each claim in the description is true, and that the pull request points at `main`.
- Run the checks and builds on `main` and on the change, without steps that publish or write issues.
  Compare the results: the description must explain every difference.
- Try to break it: files that passed before, things people really do, mistakes, and tests that cannot fail.
- Look for private information that becomes public, permissions that are too wide, owners or licences
  that nothing confirms, and other places that need the same change.
- Report first in two plain sentences: is it safe, and what must the owner decide? Then the verdict
  (merge, merge after corrections, or do not merge) and the commit, and the problems, the most serious
  first: where, how you showed it, what happens because of it, and the smallest correction. Say what you
  only suspect and what you could not check. No remarks about style.

If you wrote the change, check each finding before you correct it; a reviewer can be wrong. Tell the owner
which ones you did not follow and why. Do not merge unless the owner asked you to.

## Before you push

    python tools/check_shared.py && python tools/check_licences.py
    PYTHONPATH=scripts:tests python -m unittest discover -s tests
    python scripts/fetch_catalogue.py && python scripts/fetch_guides.py
    python scripts/build_site.py --template-dir <LabConstrictor checkout> --doc-source-dir <doc_source checkout>
    zensical build --strict
    python scripts/write_sitemap.py && python scripts/finish_site.py
    python scripts/check_site.py && python scripts/check_design.py
    python tests/browser/smoke.py        # optional, by hand: real-browser checks of the built site, including that every role (titles, links, buttons, tiles, tables) looks the same on every page (needs Playwright and Chromium; not run in CI)

Changes to other repositories (the template, plugins, projects) go in a pull request there; check out a fresh branch from that repository's `main` with an explicit refspec (`git fetch origin +refs/heads/main:refs/remotes/origin/main`), because a shallow clone's `origin/main` can be stale. Do not push to `main` here before the pull requests the build depends on are merged: the daily build reads those repositories' default branches.
