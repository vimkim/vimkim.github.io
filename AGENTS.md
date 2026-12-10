# AGENTS.md

Tier 1 solo repository for `https://vimkim.dev/`.

## Branch and deployment

- The default and integration branch is `main`. Edit inside a sibling task worktree and integrate via `git-tier1-land`.
- GitHub Pages deploys manually from `origin/main` via `just publish` (`.github/workflows/pages.yml`, `workflow_dispatch` only), staging only `index.html`, `ko/`, `style.css`, `architecture/`, `images/`, `Daehyun-Kim-CV*.pdf`, `CNAME`, and `.nojekyll`.
- Obtain explicit approval before running `just publish` or deploying.

## Content and build invariants

- Edit CV content only in `data/cv.yaml`, then run `just build` (`uv run cv-build`) to regenerate `index.html`, `ko/index.html`, and all English 1-page and Korean 2-page A4 and Letter Typst PDFs.
- Keep `index.html` and `ko/index.html` light by default with `:root[data-theme="dark"]` opt-in via `localStorage` and no `prefers-color-scheme` switching.
- Rebuild `/architecture` with `just docs`, which verifies `let theme = 'auto';` in `docs/architecture.html` and patches `architecture/index.html` to `'light'`.
- Keep `README.md` and `README.ko.md` matching in structure, code blocks, and `assets/readme/*.svg` links (`just readme-diagrams`).
- Run `just check` before integrating or publishing.

## Intentional scope omissions

- Omit `just-daemonize`, dev2 portal registration, and `/api-docs` because `vimkim.dev` is a static GitHub Pages site with no dev2 daemon or HTTP APIs.
