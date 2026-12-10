<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/hero-light.svg">
    <img src="./assets/readme/hero-light.svg" width="100%" alt="vimkim.dev static CV site and one-page PDF pipeline">
  </picture>
</p>

<p align="center"><strong>English</strong> · <a href="./README.ko.md">한국어</a></p>

`vimkim.dev` is a static personal CV site hosted on GitHub Pages. It publishes the web CV from `index.html` and `style.css`, and builds one-page A4 and Letter PDF resumes from `Daehyun-Kim-CV.md` via Pandoc and XeLaTeX.

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/how-it-works-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/how-it-works-light.svg">
    <img src="./assets/readme/how-it-works-light.svg" width="100%" alt="vimkim.dev build and serving workflow diagram">
  </picture>
</p>

`index.html` and `style.css` render the web CV directly with a light default palette and an opt-in dark toggle stored in `localStorage`. `just pdf` compiles `Daehyun-Kim-CV.md` and `cv-pdf.tex` into downloadable A4, Letter, and default PDF files. For a detailed architecture walkthrough, see the live [`/architecture`](https://vimkim.dev/architecture/) explainer.

## Quickstart

```sh
just --choose
just serve
just pdf
```

## Usage and layout

Run `just` to list all public recipes, or `just --choose` to pick one interactively.

| Recipe | Purpose | Output or binding |
|---|---|---|
| `just serve` | Serve the static site on all interfaces | `0.0.0.0:8775` (override with `HOST` or `PORT`) |
| `just serve-dev2` | Serve the static site on the dev2 host IP | `192.168.4.2:8775` |
| `just pdf` | Build all one-page PDF CVs | `Daehyun-Kim-CV-a4.pdf`, `Daehyun-Kim-CV-letter.pdf`, `Daehyun-Kim-CV.pdf` |
| `just docs` | Build the Archify site explainer | `docs/architecture.html` and `architecture/index.html` |
| `just readme-diagrams` | Export light and dark README SVGs | `assets/readme/how-it-works-{light,dark}.svg` |
| `just check` | Run Playwright theme, layout, and asset checks | Exits non-zero on failure |
| `just publish` | Trigger manual GitHub Pages deployment from `origin/master` | Runs `pages.yml` (`workflow_dispatch`) |

Key repository files:

- `index.html` and `style.css`: web CV page, print rules, and `:root[data-theme="dark"]` tokens.
- `Daehyun-Kim-CV.md` and `cv-pdf.tex`: Markdown CV source and XeLaTeX layout preamble.
- `docs/architecture.archify.md` and `architecture/index.html`: Archify explainer source and light-default output.
- `utils/`: helper scripts invoked by `justfile` recipes (`build-docs.sh`, `build-readme-diagrams.sh`, `check-site.py`).

## Development and verification

Run the full Playwright check suite and regenerate derived artifacts locally before pushing:

```sh
just check
just docs
just readme-diagrams
```

`just check` verifies that `/` and `/architecture/` open in light theme even when the browser prefers dark mode, confirms the dark toggle persists across reloads, checks `390px` mobile width for horizontal overflow, and validates README asset parity.
