cv := "Daehyun-Kim-CV"
pdf_flags := "--pdf-engine=xelatex -H cv-pdf.tex"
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

# Verify site, theme toggle, /architecture, and README assets.
check:
    uv run --with playwright utils/check-site.py

# Trigger manual GitHub Pages deployment from origin/master.
publish:
    utils/publish.sh

# Build the Archify /architecture explainer.
docs:
    ARCHIFY="{{archify}}" utils/build-docs.sh

# Regenerate README Archify light/dark SVGs.
readme-diagrams:
    ARCHIFY="{{archify}}" utils/build-readme-diagrams.sh

# Regenerate all downloadable one-page PDF CVs.
pdf:
    just pdf-letter
    just pdf-a4
    cp {{cv}}-letter.pdf {{cv}}.pdf

# Regenerate the US Letter PDF CV.
pdf-letter:
    pandoc {{cv}}.md -o {{cv}}-letter.pdf {{pdf_flags}} -V papersize=letter -V geometry:margin=0.52in

# Regenerate the A4 PDF CV.
pdf-a4:
    pandoc {{cv}}.md -o {{cv}}-a4.pdf {{pdf_flags}} -V papersize=a4 -V geometry:margin=13mm
