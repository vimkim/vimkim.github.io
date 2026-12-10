<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="vimkim.dev bilingual CV site and Typst PDF pipeline">
  </picture>
</p>

<p align="center"><strong>English</strong> · <a href="./README.ko.md">한국어</a></p>

`vimkim.dev` is a static bilingual (English and Korean) CV site hosted on GitHub Pages. Managed as a `uv` Python project, it compiles a single Pydantic-validated `data/cv.yaml` file into `/` (`index.html`), `/ko/` (`ko/index.html`), and four Typst PDFs (one-page English US Letter resume + default copy, and two-page Korean A4 detailed CV + default copy).

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="vimkim.dev single-source build and serving workflow diagram">
  </picture>
</p>

`src/cv_builder/build.py` validates `data/cv.yaml`, renders both English and Korean HTML pages using `templates/index.html.j2` and `style.css`, and invokes Typst on `templates/cv.typ` to produce English US Letter and Korean A4 PDF files (plus default copies). Both `/` and `/ko/` open in light theme by default with an opt-in dark toggle stored in `localStorage`. For a detailed architecture walkthrough, see the live [`/architecture`](https://vimkim.dev/architecture/) explainer.

## Quickstart

```sh
uv sync
just build
just serve
```

## Usage and layout

Run `just` to list all public recipes, or `just --choose` to pick one interactively.

| Recipe | Purpose | Output or binding |
|---|---|---|
| `just serve` | Serve the static site on all interfaces | `0.0.0.0:8775` (override with `HOST` or `PORT`) |
| `just serve-dev2` | Serve the static site on the dev2 host IP | `192.168.4.2:8775` |
| `just build` | Build bilingual HTML pages and all PDFs | `index.html`, `ko/index.html`, `Daehyun-Kim-CV*.pdf` |
| `just web` | Build only the English and Korean HTML pages | `index.html`, `ko/index.html` |
| `just pdf` | Compile EN Letter and KO A4 PDFs | `Daehyun-Kim-CV-letter.pdf`, `Daehyun-Kim-CV-ko-a4.pdf`, defaults |
| `just docs` | Build the Archify site explainer | `docs/architecture.html` and `architecture/index.html` |
| `just readme-diagrams` | Export light and dark README SVGs | `assets/readme/how-it-works-{light,dark}.svg` |
| `just check` | Run Playwright and pypdf verification checks | Exits non-zero on failure |
| `just publish` | Trigger manual GitHub Pages deployment from `origin/main` | Runs `pages.yml` (`workflow_dispatch`) |

Key repository files:

- `data/cv.yaml`: single source of truth for English and Korean CV content.
- `src/cv_builder/`: Pydantic schema (`schema.py`) and Jinja2/Typst build CLI (`build.py`).
- `templates/index.html.j2` and `style.css`: bilingual Precision Technical Monograph web template and theme tokens.
- `templates/cv.typ`: Typst PDF template supporting one-page English US Letter and two-page Korean A4 layouts.
- `docs/architecture.archify.md` and `architecture/index.html`: Archify explainer source and light-default output.
- `utils/`: helper scripts invoked by `justfile` recipes (`build-docs.sh`, `build-readme-diagrams.sh`, `check-site.py`, `publish.sh`).

## Development and verification

Run the full build, Playwright verification suite, and documentation generators locally before pushing:

```sh
just build
just check
just docs
just readme-diagrams
```

`just check` verifies that `/` and `/ko/` and `/architecture/` open in light theme even when the browser prefers dark mode, confirms the dark toggle persists across reloads and language switches, checks `390px` mobile width for horizontal overflow, verifies English PDFs stay one page and Korean PDFs stay two pages, and validates README asset parity.

Local Typst PDF builds (`just pdf` / `just build`) use locally installed `Pretendard` and `IBM Plex Mono` fonts (falling back to `Noto Sans CJK KR` and `Source Code Pro` when absent).
