# Maintaining the site

How the pages are built and where their parts come from. For the rules, see [AGENTS.md](AGENTS.md); for which file to edit, see [README.md](README.md); for how things look, see [DESIGN.md](DESIGN.md). This page is not in `docs/`, because Markdown there is published.

## What builds each page

The modules are in `scripts/lcsite/`.

| Page | Address | Built by |
|---|---|---|
| Home | `/` | `pages_site.page_home` and `pages_home` (comic row, tiles), text in `data/site.yaml` |
| App Centre and one page per app | `/apps/`, `/apps/<slug>/` | `pages_apps`, from the snapshot (`build/snapshot.json`) |
| Docs (front page) | `/guides/` | `hubs.write_docs_home` |
| Use / Build / Connect pages (picture cards) | `/use/`, `/build/`, `/connect/` | `hubs`, from `data/hubs.yaml` |
| Every guide | `/guides/<slug>/` | `guides` (the sources are below) |
| Ecosystem | `/ecosystem/` | `pages_site.page_ecosystem`, from `projects` |
| Related projects | `/related-projects/` | `pages_related`, from `data/related-projects.yaml`, checked by `related` |
| Submit | `/submit/` | `pages_site.page_submit`, from `content/submit.md`; the form is in `submit_form` |
| How it works | `/how-it-works/` | `pages_how`, from `data/how-it-works.yaml` (five steps, one shown at a time by `content/how/how.js`; `how.css`) |
| Demo | `/demo/` | `pages_demo`, from `data/demo.yaml` and `content/demo/` (windows, the macOS installer, script, style, images, `example.json`); also the home tiles (`pages_demo.home_tiles`) and a link in the Use page |

The top menu is `nav` in `mkdocs.yml`; the footer is in `overrides/main.html`.

Every guide page and the Use, Build and Connect pages show the **same docs sidebar** (all three tracks, collapsible, the current section open; on phones it folds into a "Docs menu" drawer) and highlight *Docs* in the menu. A guide belongs to a track: **use** (people who use apps), **build** (people who turn notebooks into apps) or **connect** (people who make an app's tools run in napari, Fiji and QuPath, and the reference those plugins follow); its crumb and pager stay inside the track.

## Two stages

1. `scripts/fetch_catalogue.py` and `scripts/fetch_guides.py` use the network. They write `build/snapshot.json`, `build/problems.md`, `build/media/` (icons and screenshots) and `build/sources/`. When the layout of the snapshot changes, raise `SNAPSHOT_FORMAT` in `config.py`.
2. `scripts/build_site.py` reads those and writes pages. It never goes online, so a build is repeatable. Then come `zensical build --strict`, `write_sitemap.py`, `finish_site.py` (outside links in a new tab, lazy images), `check_site.py` and `check_design.py`.

A timeout, broken connection or server error is tried again a few times (`PAUSES` in `github.py`). After that, `fetch_catalogue.py` and `fetch_guides.py` stop with exit status 4. Actions are pinned to commit SHAs; Dependabot proposes updates monthly.

To preview a change before it is merged in another repository:

- `fetch_guides.py --ref BRANCH` reads that branch from every repository, so it must exist in all of them.
- `fetch_catalogue.py --manifest-dir DIR` reads each app's manifest from `DIR/<repo name>.yaml`.

## Guides

- **Guides to build an app (track build)**: the template repository, `.tools/docs` (order and groups: its README), imported at build time. A template page that belongs in another track is placed there with `template: <file>` in `data/guides.yaml` (now `install.md`, `notebook_usage.md` and `troubleshooting_installed_app.md` in track use, and `tools_bridge.md` in track connect); the build stops if the template drops it. Template pages that its README does not list are reported as a WARNING on every build.
- **Guides kept next to the code they describe** are listed in `data/guides.yaml` as `{slug, repo, path}`; to add one, add one line. `scripts/fetch_guides.py` downloads them. GitHub alerts (`> [!WARNING]`) become admonitions. Relative links and pictures are resolved against the file's place in its repository (`sources.resolve_relative`): a link to a file that is also imported becomes that page, any other becomes the file on GitHub, a picture its raw address. A link to a page of LabConstrictor-Tools' own docs site (cellmigrationlab.github.io/LabConstrictor-Tools/) becomes the page here when that page is imported.
- **Menu titles** of template and repository guides are the page's own first heading (without a leading emoji for the template's), so a page and its menu entry never disagree.
- **Install guide**: the template's `.tools/docs/install.md` is generic, for every app. App pages show its steps for each system (`guides.install_sections`) and link to it, so it needs a `##` heading that names Windows, macOS and Linux. The short hint lines on a system's tile are in `pages_get` (`HINTS`).

## Apps

- `registry/<owner>__<repo>.yaml` is a pointer (`repo`, `repo_id`, `owner_id`, `added`) plus optional curation: `featured` (home page) and `section: testing` (listed apart under "Testing and maintenance", with a Testing badge).
- Host chips on an app page ("napari plugin", plus the stage when it is not Available, read from the plugin's own project file) link to the matching guide.
- `completeness.missing` turns recommended facts that are absent into warnings in `build/problems.md`.
- Web addresses come from `slugify` and may not be empty, reserved or already used; the app registered first keeps a contested name.
- The theme prints a front-matter `description` unescaped, so `Page` neutralises its quotes.

## Ecosystem, hub pages and citation

- **Ecosystem cards**: each project's `docs/labconstrictor-project.yaml` (checked against `schema/labconstrictor-project.schema.json`; `status` is one of Experimental, Available, Install from GitHub or Deprecated); `data/ecosystem.yaml` lists the repositories and headings. The template's card is inline there because its repository is copied into every app. Each card leads to the project's guide on this site (the first guide `data/guides.yaml` lists for that repository, or the one a `guide:` key in `data/ecosystem.yaml` names) and keeps a GitHub badge in its footer, plus an Open link when the project is hosted (a web app). A card with no guide leads to its repository or hosted address.
- **Use / Build / Connect pictures and cards**: `data/hubs.yaml`; every picture is `doc_source:` (the template's `doc_source` branch) or `repo` + `path` (fetched), and needs alt text. A card marked `live_card` shows a real app card.
- **Programs we link to** (napari, Fiji, QuPath) are in `data/hosts.yaml`; their logos are downloaded from the projects' repositories. In a page written here, the demo's program table links to the owner guide with `guide:` in `data/demo.yaml`.
- **Links to a GitHub repository** are always the GitHub pill (`cards.github_badge`; Markdown links are converted by `page.decorate_links`).
- The **logo and the comic** come from the template's `doc_source` branch.
- **Citation**: `citation:` in `data/site.yaml` is a deliberate copy of the "Citation" section of the template README (`citation.check_template_readme` stops the build if the README loses the DOI); an app page cites only what its manifest `doi` says.
- **Related projects**: `data/related-projects.yaml` is our wording about other people's projects; `related.py` stops the build for an unknown key, a link in prose or a volatile word.

## Demo and How it works

- `content/demo/example.json` and the pictures of the registration are generated by `tools/demo_assets/make_demo_assets.py` (it runs the released NucleiSky code offline on the maintainers' images; provenance and licence in [content/demo/README.md](content/demo/README.md)). The site build only reads them. `installer.json` and `matcher_config.json` are written by `installer_record.py` and `matcher_config.py` in the same folder.
- `content/how/figures/pipeline.webp` is a crop of Figure 2 of the preprint (CC BY 4.0), made by `tools/how_figures/crop_preprint_figure.py`; see [content/how/README.md](content/how/README.md).
- In the demo's scripts, elements and table keys that must exist are read with `dom.one` / `dom.lookup`, which throw an error naming what is missing.

## Code structure

- Pure functions for parsing and formatting; network and filesystem work at the edges (`github.py`, `sources.py`, `catalogue.py`, `images.py`, `page.py`).
- Font sizes are the `--fs-*` tokens only (`tests/test_design_system.py`); boxes use `--pad-box` and `--radius-box`. Shared looks are defined in the "roles" section at the end of `lc.css`, not per part.

## Search engines and address

`site_url` in `mkdocs.yml` is the address everything follows. The README says what `extra.listed` does.

## Changes in other repositories

They go in a pull request there. Start from a fresh branch of that repository's `main`, fetched with an explicit refspec (`git fetch origin +refs/heads/main:refs/remotes/origin/main`), because a shallow clone's `origin/main` can be stale.
