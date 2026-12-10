#!/usr/bin/env python3
"""Verify vimkim.dev static site, themes, /architecture, PDFs, and README assets."""

from __future__ import annotations

import argparse
import functools
import http.server
import pathlib
import re
import socketserver
import threading
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def find_chromium() -> str:
    candidates = sorted(
        pathlib.Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome")
    )
    for path in candidates:
        if path.is_file():
            return str(path)
    raise RuntimeError("Cached Playwright Chromium not found under ~/.cache/ms-playwright/")


def strip_comments(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def check_static_artifacts() -> None:
    raw_arch = REPO_ROOT / "docs" / "architecture.html"
    served_arch = REPO_ROOT / "architecture" / "index.html"
    assert raw_arch.is_file(), f"Missing {raw_arch}"
    assert served_arch.is_file(), f"Missing {served_arch}"

    raw_text = raw_arch.read_text(encoding="utf-8")
    served_text = served_arch.read_text(encoding="utf-8")
    assert "let theme = 'auto';" in raw_text, "Expected `let theme = 'auto';` in docs/architecture.html"
    assert "let theme = 'light';" in served_text, "Expected `let theme = 'light';` in architecture/index.html"

    for pdf_name in ("Daehyun-Kim-CV-a4.pdf", "Daehyun-Kim-CV-letter.pdf", "Daehyun-Kim-CV.pdf"):
        pdf_path = REPO_ROOT / pdf_name
        assert pdf_path.is_file() and pdf_path.stat().st_size > 1000, f"Invalid PDF: {pdf_path}"

    svg_names = (
        "assets/readme/hero-light.svg",
        "assets/readme/hero-dark.svg",
        "assets/readme/how-it-works-light.svg",
        "assets/readme/how-it-works-dark.svg",
    )
    for rel in svg_names:
        svg_path = REPO_ROOT / rel
        assert svg_path.is_file(), f"Missing SVG: {svg_path}"
        content = svg_path.read_text(encoding="utf-8")
        root = ET.fromstring(content)
        assert "viewBox" in root.attrib, f"Missing viewBox in {rel}"
        assert "<title" in content and "<desc" in content, f"Missing <title> or <desc> in {rel}"
        cleaned = strip_comments(content)
        lowered = cleaned.lower()
        for forbidden in ("<script", "<foreignobject", "<?xml-stylesheet", "<link", "@import"):
            assert forbidden not in lowered, f"Forbidden `{forbidden}` found in {rel}"
        assert not re.search(r"<image\b[^>]*https?://", lowered), f"Remote <image> URL found in {rel}"
        assert not re.search(r"""url\(\s*['"]?https?://""", lowered), f"Remote CSS url() found in {rel}"


def extract_headings_and_blocks(md_text: str) -> tuple[list[str], list[str]]:
    headings: list[str] = []
    blocks: list[str] = []
    in_fence = False
    fence_lines: list[str] = []
    for line in md_text.splitlines():
        if line.startswith("```"):
            if in_fence:
                blocks.append("\n".join(fence_lines))
                fence_lines = []
                in_fence = False
            else:
                in_fence = True
                fence_lines = [line]
            continue
        if in_fence:
            fence_lines.append(line)
        elif line.startswith("## "):
            headings.append(line)
    return headings, blocks


def check_readme_parity() -> None:
    en_path = REPO_ROOT / "README.md"
    ko_path = REPO_ROOT / "README.ko.md"
    assert en_path.is_file() and ko_path.is_file(), "Missing README.md or README.ko.md"

    en_text = en_path.read_text(encoding="utf-8")
    ko_text = ko_path.read_text(encoding="utf-8")

    assert "./README.ko.md" in en_text, "README.md must link to ./README.ko.md"
    assert "./README.md" in ko_text, "README.ko.md must link to ./README.md"

    en_h, en_blocks = extract_headings_and_blocks(en_text)
    ko_h, ko_blocks = extract_headings_and_blocks(ko_text)
    assert len(en_h) == len(ko_h), f"Heading count mismatch: {len(en_h)} vs {len(ko_h)}"
    assert en_blocks == ko_blocks, "Code blocks differ between README.md and README.ko.md"

    for text, name in ((en_text, "README.md"), (ko_text, "README.ko.md")):
        for rel in re.findall(r"assets/readme/[A-Za-z0-9._/-]+\.svg", text):
            assert (REPO_ROOT / rel).is_file(), f"{name} references missing asset {rel}"


def check_browser(screenshots_dir: pathlib.Path | None) -> None:
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    server = ThreadedHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{port}"

    if screenshots_dir:
        screenshots_dir.mkdir(parents=True, exist_ok=True)

    chrome_path = find_chromium()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=chrome_path, headless=True)

            # Desktop with OS dark preference: must open in light theme.
            ctx = browser.new_context(
                viewport={"width": 1280, "height": 900},
                color_scheme="dark",
            )
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

            page.goto(f"{base_url}/", wait_until="networkidle")
            initial_theme = page.evaluate("document.documentElement.dataset.theme || 'light'")
            assert initial_theme == "light", f"Expected initial light theme, got {initial_theme}"
            overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
            assert not overflow, "Desktop / has horizontal overflow"

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-light.png"), full_page=True)

            # Toggle to dark and verify reload persistence.
            page.click("#theme-toggle")
            toggled_theme = page.evaluate("document.documentElement.dataset.theme || 'light'")
            assert toggled_theme == "dark", f"Expected dark after toggle, got {toggled_theme}"
            page.reload(wait_until="networkidle")
            reloaded_theme = page.evaluate("document.documentElement.dataset.theme || 'light'")
            assert reloaded_theme == "dark", f"Expected dark after reload, got {reloaded_theme}"

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-dark.png"), full_page=True)
                page.emulate_media(media="print")
                page.screenshot(path=str(screenshots_dir / "site-print.png"), full_page=True)
                page.emulate_media(media="screen")

            # Verify /architecture opens in light theme despite OS dark preference.
            page.goto(f"{base_url}/architecture/", wait_until="networkidle")
            arch_theme = page.evaluate(
                "document.documentElement.getAttribute('data-theme') || document.body.getAttribute('data-theme') || ''"
            )
            assert arch_theme == "light", f"Expected /architecture/ data-theme='light', got {arch_theme!r}"
            arch_overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
            assert not arch_overflow, "/architecture/ has horizontal overflow"

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "architecture-light.png"))

            assert not errors, f"Desktop browser errors: {errors}"
            ctx.close()

            # Mobile 390px check
            m_ctx = browser.new_context(
                viewport={"width": 390, "height": 844},
                color_scheme="dark",
            )
            m_page = m_ctx.new_page()
            m_errors: list[str] = []
            m_page.on("pageerror", lambda e: m_errors.append(f"pageerror: {e}"))
            m_page.on("console", lambda m: m_errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

            m_page.goto(f"{base_url}/", wait_until="networkidle")
            m_overflow = m_page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
            assert not m_overflow, "Mobile 390px / has horizontal overflow"
            assert not m_errors, f"Mobile browser errors: {m_errors}"

            if screenshots_dir:
                m_page.screenshot(path=str(screenshots_dir / "site-mobile.png"), full_page=True)

                # Render README SVGs at 900px and 360px on GitHub light (#ffffff) / dark (#0d1117).
                svg_specs = [
                    ("readme-hero-light", "assets/readme/hero-light.svg", "#ffffff"),
                    ("readme-hero-dark", "assets/readme/hero-dark.svg", "#0d1117"),
                    ("readme-diagram-light", "assets/readme/how-it-works-light.svg", "#ffffff"),
                    ("readme-diagram-dark", "assets/readme/how-it-works-dark.svg", "#0d1117"),
                ]
                for prefix, rel_svg, bg in svg_specs:
                    for width in (900, 360):
                        s_ctx = browser.new_context(viewport={"width": width, "height": 600})
                        s_page = s_ctx.new_page()
                        s_page.set_content(
                            f"""<!DOCTYPE html><html><body style="margin:0;padding:16px;background:{bg};">
                            <img id="svgimg" src="{base_url}/{rel_svg}" style="display:block;width:100%;height:auto;" />
                            </body></html>"""
                        )
                        s_page.wait_for_function(
                            "document.getElementById('svgimg').complete && document.getElementById('svgimg').naturalWidth > 0"
                        )
                        box = s_page.locator("body").bounding_box()
                        height = max(160, int(box["height"]) + 16) if box else 400
                        s_page.set_viewport_size({"width": width, "height": height})
                        s_page.screenshot(path=str(screenshots_dir / f"{prefix}-{width}.png"))
                        s_ctx.close()

            m_ctx.close()
            browser.close()
    finally:
        server.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify vimkim.dev site and README assets.")
    parser.add_argument("--screenshots", type=pathlib.Path, default=None, help="Output directory for PNG screenshots.")
    args = parser.parse_args()

    check_static_artifacts()
    check_readme_parity()
    check_browser(args.screenshots)
    print("All site, theme, /architecture, PDF, and README asset checks passed.")


if __name__ == "__main__":
    main()
