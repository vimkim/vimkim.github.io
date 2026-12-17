# How vimkim.dev is built and served {#vimkim-dev-arch}

`vimkim.dev` is a static bilingual (English and Korean) CV site built from a single validated YAML source into static HTML pages and Typst PDFs (1-page English US Letter and 2-page Korean A4).

- `data/cv.yaml` holds both English and Korean CV content validated by Pydantic in `src/cv_builder/schema.py`.
- `uv run cv-build` renders `index.html` and `ko/index.html` with Jinja2 and compiles 1-page English US Letter and 2-page Korean A4 PDFs (plus default copies) with Typst.
- `docs/architecture.archify.md` builds this explainer and writes a light-default copy to `architecture/index.html`.
- `justfile` exposes zero-argument recipes for remote preview, full builds, PDF compilation, docs generation, and Playwright verification.

@answer scope="vimkim.dev · uv single-source · bilingual web & Typst PDFs"
@meta locale=en
@source cv-data title="Single-source bilingual YAML (data/cv.yaml)" path=data/cv.yaml
@source cv-builder title="Build CLI and schema (src/cv_builder/build.py)" path=src/cv_builder/build.py
@source web-template title="HTML template (templates/index.html.j2)" path=templates/index.html.j2
@source typst-template title="Typst PDF template (templates/cv.typ)" path=templates/cv.typ
@source web-style title="Precision Technical Monograph CSS (style.css)" path=style.css
@source just-menu title="Task runner recipes (justfile)" path=justfile
@source site-check title="Playwright & PDF check script (utils/check-site.py)" path=utils/check-site.py

## How are the site and PDFs built? {#build-and-delivery}

@architecture id=site-topology title="vimkim.dev single-source build and delivery"
| role frontend | Static web assets |
| role backend | Build scripts and tools |
| role database | Source files |
| role cloud | Public hosting |
| cvyaml | data/cv.yaml | database | source:cv-data |
| webtpl | templates/index.html.j2 + style.css | database | source:web-template |
| typtpl | templates/cv.typ | database | source:typst-template |
| archsrc | docs/architecture.archify.md | database |
| cvbuild | uv run cv-build | backend | source:cv-builder |
| typst | Typst 0.14+ | backend |
| archifycli | Archify CLI | backend |
| webout | index.html + ko/index.html | frontend |
| pdfout | EN Letter & KO A4 PDFs | frontend |
| archout | architecture/index.html | frontend |
| pages | GitHub Pages (vimkim.dev) | cloud |
| cvyaml > cvbuild | Pydantic validates |
| webtpl > cvbuild | Jinja2 renders |
| cvbuild > webout | writes / and /ko/ | emphasis |
| typtpl > typst | page layout |
| cvbuild > typst | feeds JSON AST |
| typst > pdfout | compiles 4 PDFs | emphasis |
| archsrc > archifycli | input draft |
| archifycli > archout | patches light default | emphasis |
| webout > pages | EN and KO pages | emphasis |
| pdfout > pages | download buttons |
| archout > pages | /architecture link |

@steps id=build-steps
| cvyaml | data/cv.yaml | Edit English and Korean CV fields in one validated YAML file. | site-topology | cvyaml |
| cvbuild | uv run cv-build | Validate schema, render `index.html` and `ko/index.html`, and invoke Typst with structured JSON AST. | site-topology | cvbuild |
| typst | Typst 0.14+ | Compile `Daehyun-Kim-CV*.pdf` and verify page counts (1p EN Letter, 2p KO A4) via `pypdf`. | site-topology | typst |
| archifycli | Archify CLI | Build `docs/architecture.html` and patch `let theme = 'auto';` to `'light'` in `architecture/index.html`. | site-topology | archifycli |
| pages | GitHub Pages (vimkim.dev) | Serve static HTML, CSS, SVG favicon, and four PDF files under `vimkim.dev`. | site-topology | pages |

## How do bilingual switching and light-default theming work? {#theme-design}

Both `/` and `/ko/` open in light theme regardless of browser color-scheme preference, and preserve a dark opt-in across reloads and language switches.

@sequence id=theme-lifecycle title="Initial load, language switch, and theme toggle"
| actor browser | Visitor browser | external |
| actor headscript | Inline head script | frontend |
| actor storage | localStorage | database |
| actor controls | Nav controls | frontend |
| browser | headscript | Load / or /ko/ |
| headscript | storage | Read localStorage theme key |
| storage | headscript | null or "dark" | return |
| headscript | browser | Apply data-theme="dark" before CSS | emphasis |
| browser | controls | Click Dark/Light toggle button |
| controls | storage | Save theme key in try/catch |
| controls | browser | Update button text and icon | return |
| browser | controls | Click EN / 한국어 segment |
| controls | browser | Navigate / <-> /ko/ preserving storage | return |

@facts id=theme-tokens
| Default tokens | `:root` defines light Precision Technical Monograph open-canvas tokens (`#ffffff` bg, `#f4f6f9` surface, `#1b3b6f` Deep Navy accent, `Pretendard Variable` + `IBM Plex Mono`). |
| Dark opt-in | `:root[data-theme="dark"]` overrides canvas, surface, and accent tokens with Atom One Dark values (`#282c34` canvas, `#21252b` surface, `#abb2bf` text, `#61afef` accent). |
| Print reset | `@media print` resets both light and dark tokens to pure white paper and hides navigation controls. |
| Explainer patch | `utils/build-docs.sh` asserts `let theme = 'auto';` in `docs/architecture.html` and writes `'light'` to `architecture/index.html`. |

## Which recipes maintain and verify the site? {#recipes-and-checks}

The `justfile` keeps every recipe under three lines and delegates multi-step checks and builds to `uv` and `utils/`.

| Recipe | Command target | Output or check |
| --- | --- | --- |
| `serve` / `serve-dev2` | `python3 -m http.server` | Serves on `0.0.0.0:8775` or `192.168.4.2:8775` |
| `build` | `uv run cv-build` | Builds `index.html`, `ko/index.html`, and 4 PDFs (EN Letter, KO A4, defaults) |
| `web` / `pdf` | `uv run cv-build --web-only` / `--pdf-only` | Builds only HTML routes or only Typst PDFs |
| `docs` | `utils/build-docs.sh` | Builds `docs/architecture.html` and `architecture/index.html` |
| `readme-diagrams` | `utils/build-readme-diagrams.sh` | Exports light/dark `how-it-works` SVGs |
| `check` | `utils/check-site.py` | Verifies Playwright themes, EN/KO routes, buttons, 390px layout, 1p EN / 2p KO PDFs, and README SVGs |

@callout id=scope-boundary level=note title="Static site scope"
| `vimkim.dev` serves static HTML and PDF files on GitHub Pages without HTTP APIs or a dev2 systemd daemon, so `/api-docs` and `just-daemonize` are omitted. |
