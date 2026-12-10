# How vimkim.dev is built and served {#vimkim-dev-arch}

`vimkim.dev` is a static personal CV site built from plain HTML, CSS, and Pandoc PDF outputs with zero runtime backend.

- `index.html` and `style.css` render the web CV and open in light theme regardless of OS preference.
- `Daehyun-Kim-CV.md` and `cv-pdf.tex` compile through `just pdf` into one-page A4 and Letter PDFs.
- `docs/architecture.archify.md` builds this explainer and writes a light-default copy to `architecture/index.html`.
- `justfile` exposes zero-argument recipes for remote preview, PDF builds, docs generation, and Playwright checks.

@answer scope="vimkim.dev · static site · PDF CV pipeline"
@meta locale=en
@source web-entry title="Site entry (index.html)" path=index.html
@source web-style title="Theme tokens and layout (style.css)" path=style.css
@source cv-source title="PDF CV Markdown source" path=Daehyun-Kim-CV.md
@source just-menu title="Task runner recipes (justfile)" path=justfile
@source site-check title="Playwright verification script" path=utils/check-site.py

## How are the site and PDFs built? {#build-and-delivery}

@architecture id=site-topology title="vimkim.dev build and delivery"
| role frontend | Static web assets |
| role backend | Build scripts and tools |
| role database | Source files |
| role cloud | Public hosting |
| cvsrc | Daehyun-Kim-CV.md + cv-pdf.tex | database | source:cv-source |
| websrc | index.html + style.css | frontend | source:web-entry |
| archsrc | docs/architecture.archify.md | database |
| justrunner | justfile + utils/ | backend | source:just-menu |
| pandoc | Pandoc + XeLaTeX | backend |
| archifycli | Archify CLI | backend |
| pdfout | A4 and Letter PDFs | frontend |
| archout | architecture/index.html | frontend |
| pages | GitHub Pages (vimkim.dev) | cloud |
| cvsrc > pandoc | compiles |
| justrunner > pandoc | runs just pdf |
| pandoc > pdfout | writes one-page PDFs | emphasis |
| justrunner > archifycli | runs just docs |
| archsrc > archifycli | input draft |
| archifycli > archout | patches light default | emphasis |
| websrc > pages | serves root CV | emphasis |
| pdfout > pages | download links |
| archout > pages | /architecture link |

@steps id=build-steps
| cvsrc | Daehyun-Kim-CV.md + cv-pdf.tex | Edit the Markdown resume and LaTeX preamble when CV content changes. | site-topology | cvsrc |
| justrunner | justfile + utils/ | Run zero-argument recipes from `just --choose` or the shell. | site-topology | justrunner |
| pandoc | Pandoc + XeLaTeX | Compile `Daehyun-Kim-CV-a4.pdf`, `Daehyun-Kim-CV-letter.pdf`, and `Daehyun-Kim-CV.pdf`. | site-topology | pandoc |
| archifycli | Archify CLI | Validate `docs/architecture.archify.md` and patch `let theme = 'auto';` to `'light'`. | site-topology | archifycli |
| pages | GitHub Pages (vimkim.dev) | Serve static HTML, CSS, images, and PDFs under the `vimkim.dev` custom domain. | site-topology | pages |

## How does the light-default theme work? {#theme-design}

Every page opens in light theme first so system dark mode never overrides the paper palette unless the visitor toggles it.

@sequence id=theme-lifecycle title="Initial load and theme toggle"
| actor browser | Visitor browser | external |
| actor headscript | Inline head script | frontend |
| actor storage | localStorage | database |
| actor toggle | Toggle button | frontend |
| browser | headscript | Load index.html |
| headscript | storage | Read localStorage theme key |
| storage | headscript | null or "dark" | return |
| headscript | browser | Apply data-theme="dark" before CSS | emphasis |
| browser | toggle | Click Dark or Light button |
| toggle | storage | Save chosen theme in try/catch |
| toggle | browser | Flip data-theme attribute | return |

@facts id=theme-tokens
| Default tokens | `:root` defines light paper tokens (`#f7f5f0` background, `#0f766e` accent) in `style.css`. |
| Dark opt-in | `:root[data-theme="dark"]` overrides surface and border tokens (`#0d1117` background, `#2dd4bf` accent). |
| Print reset | `@media print` resets both `:root` and `:root[data-theme="dark"]` to white paper. |
| Explainer patch | `utils/build-docs.sh` asserts `let theme = 'auto';` in `docs/architecture.html` and writes `'light'` to `architecture/index.html`. |

## Which recipes maintain and verify the site? {#recipes-and-checks}

The `justfile` keeps every recipe under three lines and delegates multi-step checks and builds to `utils/`.

| Recipe | Command target | Output or check |
| --- | --- | --- |
| `serve` / `serve-dev2` | `python3 -m http.server` | Serves on `0.0.0.0:8775` or `192.168.4.2:8775` |
| `pdf` | `pandoc` + `xelatex` | Builds A4, Letter, and default one-page PDFs |
| `docs` | `utils/build-docs.sh` | Builds `docs/architecture.html` and `architecture/index.html` |
| `readme-diagrams` | `utils/build-readme-diagrams.sh` | Exports light/dark `how-it-works` SVGs |
| `check` | `utils/check-site.py` | Verifies Playwright themes, 390px layout, `/architecture`, and README SVGs |

@callout id=scope-boundary level=note title="Static site scope"
| `vimkim.dev` serves static HTML and PDF files on GitHub Pages without HTTP APIs or a dev2 systemd daemon, so `/api-docs` and `just-daemonize` are omitted. |
