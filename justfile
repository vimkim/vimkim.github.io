host := env_var_or_default("HOST", "0.0.0.0")
dev2_host := "192.168.4.2"
port := env_var_or_default("PORT", "8775")
archify := env_var_or_default("ARCHIFY", "/home/vimkim/.agents/skills/archify")

[private]
default:
    @just --list

# Serve the static site on all interfaces.
serve:
    python3 -m http.server --bind {{host}} {{port}}

# Serve the static site on the dev2 interface.
serve-dev2:
    python3 -m http.server --bind {{dev2_host}} {{port}}

# Build bilingual HTML pages and Typst one-page PDFs from data/cv.yaml.
build:
    uv run cv-build

# Build only index.html and ko/index.html from data/cv.yaml.
web:
    uv run cv-build --web-only

# Compile all English and Korean A4/Letter Typst PDFs.
pdf:
    uv run cv-build --pdf-only

# Verify site, bilingual switch, theme toggle, PDFs, /architecture, and README assets.
check:
    uv run python utils/check-site.py

# Build the Archify /architecture explainer.
docs:
    ARCHIFY="{{archify}}" utils/build-docs.sh

# Regenerate README Archify light/dark SVGs.
readme-diagrams:
    ARCHIFY="{{archify}}" utils/build-readme-diagrams.sh

# Trigger manual GitHub Pages deployment from origin/main.
publish:
    utils/publish.sh
