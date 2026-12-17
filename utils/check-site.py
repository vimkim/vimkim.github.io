#!/usr/bin/env python3
"""Verify vimkim.dev bilingual site, themes, buttons, PDFs, /architecture, and README assets."""

from __future__ import annotations

import argparse
import functools
import http.server
import pathlib
import re
import socketserver
import threading
import urllib.request
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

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
    assert (REPO_ROOT / "index.html").is_file(), "Missing index.html"
    assert (REPO_ROOT / "ko" / "index.html").is_file(), "Missing ko/index.html"
    assert (REPO_ROOT / "images" / "favicon.svg").is_file(), "Missing images/favicon.svg"

    forbidden_public_tokens = ("192.168.", "jira.cubrid.com", "dev2", "baboon-rudd", "my-cubrid-skills")
    for rel_path in ("data/cv.yaml", "index.html", "ko/index.html"):
        body = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        for token in forbidden_public_tokens:
            assert token not in body, f"Forbidden non-public token {token!r} found in {rel_path}"
        if rel_path in ("index.html", "ko/index.html"):
            assert 'hreflang="x-default"' in body, f"Missing hreflang=\"x-default\" in {rel_path}"

    raw_arch = REPO_ROOT / "docs" / "architecture.html"
    served_arch = REPO_ROOT / "architecture" / "index.html"
    assert raw_arch.is_file(), f"Missing {raw_arch}"
    assert served_arch.is_file(), f"Missing {served_arch}"

    raw_text = raw_arch.read_text(encoding="utf-8")
    served_text = served_arch.read_text(encoding="utf-8")
    assert "let theme = 'auto';" in raw_text, "Expected `let theme = 'auto';` in docs/architecture.html"
    assert "let theme = 'light';" in served_text, "Expected `let theme = 'light';` in architecture/index.html"

    pdf_checks = (
        ("Daehyun-Kim-CV-letter.pdf", 1, "Daehyun Kim"),
        ("Daehyun-Kim-CV.pdf", 1, "Daehyun Kim"),
        ("Daehyun-Kim-CV-ko-a4.pdf", 2, "김대현"),
        ("Daehyun-Kim-CV-ko.pdf", 2, "김대현"),
    )
    for obsolete_pdf in ("Daehyun-Kim-CV-a4.pdf", "Daehyun-Kim-CV-ko-letter.pdf"):
        assert not (REPO_ROOT / obsolete_pdf).exists(), f"Obsolete PDF still present: {obsolete_pdf}"
    for pdf_name, expected_pages, expected_token in pdf_checks:
        pdf_path = REPO_ROOT / pdf_name
        assert pdf_path.is_file() and pdf_path.stat().st_size > 5000, f"Invalid PDF: {pdf_path}"
        reader = PdfReader(str(pdf_path))
        assert len(reader.pages) == expected_pages, (
            f"{pdf_name} must be {expected_pages} page(s), got {len(reader.pages)}"
        )
        extracted = "\n".join((page.extract_text() or "") for page in reader.pages)
        assert expected_token in extracted, f"{pdf_name} missing expected text {expected_token!r}"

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


def _verify_download_links(page: object, route_label: str) -> None:
    urls: list[str] = page.evaluate(
        "Array.from(document.querySelectorAll('a[download]')).map(a => a.href)"
    )
    assert len(urls) == 4, f"Expected 4 PDF download links (2 masthead + 2 closing) on {route_label}, got {len(urls)}"
    basenames = {url.rsplit("/", 1)[-1] for url in urls}
    assert basenames == {"Daehyun-Kim-CV-letter.pdf", "Daehyun-Kim-CV-ko-a4.pdf"}, (
        f"Unexpected PDF download targets on {route_label}: {basenames}"
    )
    for url in urls:
        with urllib.request.urlopen(url) as resp:
            assert resp.status == 200, f"Download URL {url} returned HTTP {resp.status}"


def _verify_button_affordance(page: object, route_label: str) -> None:
    styles = page.evaluate(
        """() => {
            const pick = (sel) => {
                const el = document.querySelector(sel);
                if (!el) return null;
                const s = getComputedStyle(el);
                return {
                    borderWidth: parseFloat(s.borderTopWidth) || 0,
                    bg: s.backgroundColor,
                    radius: parseFloat(s.borderTopLeftRadius) || 0,
                };
            };
            const topBar = document.querySelector('.top-bar');
            const copyBtn = document.querySelector('.btn-copy');
            return {
                primary: pick('.cv-actions .btn-primary'),
                secondary: pick('.cv-actions .btn-secondary'),
                theme: pick('#theme-toggle'),
                lang: pick('.lang-switch'),
                copyPresent: Boolean(copyBtn),
                topBarPosition: topBar ? getComputedStyle(topBar).position : null,
            };
        }"""
    )
    assert styles.pop("copyPresent") is True, f"Missing .btn-copy on {route_label}"
    assert styles.pop("topBarPosition") == "sticky", f"Expected .top-bar position: sticky on {route_label}"
    for key, val in styles.items():
        assert val is not None, f"Missing button control {key!r} on {route_label}"
        assert val["borderWidth"] >= 1.0, f"{key} missing visible border on {route_label}"
        assert val["bg"] not in ("rgba(0, 0, 0, 0)", "transparent"), (
            f"{key} has transparent background on {route_label}"
        )


def _open_locale_page(
    browser: object,
    locale: str,
    init_script: str | None = None,
) -> tuple[object, object, list[str]]:
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, locale=locale)
    if init_script:
        ctx.add_init_script(init_script)
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
    return ctx, page, errors


def _visit_and_wait(page: object, url: str, expected_url: str) -> None:
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_url(expected_url)
    page.wait_for_load_state("networkidle")


def _check_locale_redirect(browser: object, base_url: str) -> None:
    # 1. ko-KR first visit to /#experience -> redirects to /ko/#experience
    ctx, page, errors = _open_locale_page(browser, "ko-KR")
    try:
        _visit_and_wait(page, f"{base_url}/#experience", f"{base_url}/ko/#experience")
        assert page.url == f"{base_url}/ko/#experience", f"Expected {base_url}/ko/#experience, got {page.url}"
        assert page.evaluate("document.documentElement.lang") == "ko"
        assert page.evaluate("location.hash") == "#experience"

        # 2. ko-KR manual override to EN -> stored in localStorage, subsequent / stays on /
        page.click('a.lang-option[lang="en"]')
        page.wait_for_url(f"{base_url}/")
        page.wait_for_load_state("networkidle")
        assert page.evaluate("document.documentElement.lang") == "en"
        assert page.evaluate("localStorage.getItem('lang')") == "en"

        _visit_and_wait(page, f"{base_url}/", f"{base_url}/")
        assert page.evaluate("document.documentElement.lang") == "en"
        assert not errors, f"ko-KR redirect/override errors: {errors}"
    finally:
        ctx.close()

    # 3. en-US primary + ko-KR secondary -> stays on /
    ctx, page, errors = _open_locale_page(
        browser,
        "en-US",
        init_script=(
            "Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'ko-KR'] });"
            "Object.defineProperty(navigator, 'language', { get: () => 'en-US' });"
        ),
    )
    try:
        _visit_and_wait(page, f"{base_url}/", f"{base_url}/")
        assert page.evaluate("document.documentElement.lang") == "en"
        assert not errors, f"en-US primary + ko-KR secondary errors: {errors}"
    finally:
        ctx.close()

    # 4. en-US manual switch to 한국어 remembered on /
    ctx, page, errors = _open_locale_page(browser, "en-US")
    try:
        _visit_and_wait(page, f"{base_url}/", f"{base_url}/")
        page.click('a.lang-option[lang="ko"]')
        page.wait_for_url(f"{base_url}/ko/")
        page.wait_for_load_state("networkidle")
        assert page.evaluate("document.documentElement.lang") == "ko"
        assert page.evaluate("localStorage.getItem('lang')") == "ko"

        _visit_and_wait(page, f"{base_url}/", f"{base_url}/ko/")
        assert page.evaluate("document.documentElement.lang") == "ko"
        assert not errors, f"en-US manual switch errors: {errors}"
    finally:
        ctx.close()

    # 5. ?lang= query overrides across fresh contexts
    override_cases = (
        ("ko-KR", f"{base_url}/?lang=en", f"{base_url}/?lang=en", "en", ""),
        ("en-US", f"{base_url}/?lang=ko#projects", f"{base_url}/ko/?lang=ko#projects", "ko", "#projects"),
        ("en-US", f"{base_url}/?lang=kr", f"{base_url}/ko/?lang=kr", "ko", ""),
        ("ko-KR", f"{base_url}/ko/?lang=en#talks", f"{base_url}/?lang=en#talks", "en", "#talks"),
    )
    for loc, start_url, expected_url, expected_lang, expected_hash in override_cases:
        ctx, page, errors = _open_locale_page(browser, loc)
        try:
            _visit_and_wait(page, start_url, expected_url)
            assert page.url == expected_url, f"Expected {expected_url}, got {page.url}"
            assert page.evaluate("document.documentElement.lang") == expected_lang
            assert page.evaluate("location.hash") == expected_hash
            assert not errors, f"Query override ({start_url}) errors: {errors}"
        finally:
            ctx.close()

    # 6. en-US direct /ko/ visit -> stays on /ko/
    ctx, page, errors = _open_locale_page(browser, "en-US")
    try:
        _visit_and_wait(page, f"{base_url}/ko/", f"{base_url}/ko/")
        assert page.evaluate("document.documentElement.lang") == "ko"
        assert not errors, f"en-US direct /ko/ visit errors: {errors}"
    finally:
        ctx.close()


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
            browser = p.chromium.launch(
                executable_path=chrome_path,
                headless=True,
                args=["--disable-gpu", "--disable-dev-shm-usage"],
            )

            # Desktop with OS dark preference: both / and /ko/ must open in light theme.
            ctx = browser.new_context(
                viewport={"width": 1280, "height": 900},
                color_scheme="dark",
            )
            page = ctx.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)

            page.goto(f"{base_url}/", wait_until="networkidle")
            assert page.evaluate("document.documentElement.lang") == "en"
            assert page.locator("#experience").count() == 1, "Missing #experience section on /"
            assert page.locator("#projects").count() == 1, "Missing #projects section on /"
            assert page.locator("#talks").count() == 1, "Missing #talks section on /"
            assert (page.evaluate("document.documentElement.dataset.theme || 'light'")) == "light"
            assert not page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
            _verify_download_links(page, "/")
            _verify_button_affordance(page, "/")

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-en-light.png"), full_page=True)

            # Switch to /ko/ in light mode first to capture Korean light view.
            page.click('a.lang-option[lang="ko"]')
            page.wait_for_load_state("networkidle")
            assert page.evaluate("document.documentElement.lang") == "ko"
            assert page.locator("#experience").count() == 1, "Missing #experience section on /ko/"
            assert page.locator("#projects").count() == 1, "Missing #projects section on /ko/"
            assert page.locator("#talks").count() == 1, "Missing #talks section on /ko/"
            assert (page.evaluate("document.documentElement.dataset.theme || 'light'")) == "light"
            assert not page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
            _verify_download_links(page, "/ko/")
            _verify_button_affordance(page, "/ko/")

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-ko-light.png"), full_page=True)

            # Toggle dark on /ko/, verify reload persistence, then switch back to / and verify persistence.
            page.click("#theme-toggle")
            assert page.evaluate("document.documentElement.dataset.theme || 'light'") == "dark"
            page.reload(wait_until="networkidle")
            assert page.evaluate("document.documentElement.dataset.theme || 'light'") == "dark"
            dark_canvas = page.evaluate("getComputedStyle(document.body).backgroundColor")
            assert dark_canvas == "rgb(40, 44, 52)", f"Expected One Dark canvas #282c34, got {dark_canvas!r}"

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-ko-dark.png"), full_page=True)

            page.click('a.lang-option[lang="en"]')
            page.wait_for_load_state("networkidle")
            assert page.evaluate("document.documentElement.lang") == "en"
            assert page.evaluate("document.documentElement.dataset.theme || 'light'") == "dark"

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "site-en-dark.png"), full_page=True)
                page.emulate_media(media="print")
                page.screenshot(path=str(screenshots_dir / "site-print.png"), full_page=True)
                page.emulate_media(media="screen")

            # Verify /architecture opens in light theme despite OS dark preference.
            page.goto(f"{base_url}/architecture/", wait_until="networkidle")
            # The Archify reader applies data-theme after networkidle; wait for it.
            page.wait_for_function("document.documentElement.hasAttribute('data-theme')", timeout=15000)
            arch_theme = page.evaluate(
                "document.documentElement.getAttribute('data-theme') || document.body.getAttribute('data-theme') || ''"
            )
            assert arch_theme == "light", f"Expected /architecture/ data-theme='light', got {arch_theme!r}"
            assert not page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")

            if screenshots_dir:
                page.screenshot(path=str(screenshots_dir / "architecture-light.png"))

            assert not errors, f"Desktop browser errors: {errors}"
            ctx.close()

            # Mobile 390px check for both / and /ko/
            for route, shot_name in (("/", "site-en-mobile.png"), ("/ko/", "site-ko-mobile.png")):
                m_ctx = browser.new_context(
                    viewport={"width": 390, "height": 844},
                    color_scheme="dark",
                )
                m_page = m_ctx.new_page()
                m_errors: list[str] = []
                m_page.on("pageerror", lambda e: m_errors.append(f"pageerror: {e}"))
                m_page.on(
                    "console",
                    lambda m: m_errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None,
                )
                m_page.goto(f"{base_url}{route}", wait_until="networkidle")
                assert (m_page.evaluate("document.documentElement.dataset.theme || 'light'")) == "light"
                assert not m_page.evaluate(
                    "document.documentElement.scrollWidth > document.documentElement.clientWidth"
                ), f"Mobile 390px {route} has horizontal overflow"
                assert not m_errors, f"Mobile browser errors on {route}: {m_errors}"
                if screenshots_dir:
                    m_page.screenshot(path=str(screenshots_dir / shot_name), full_page=True)
                m_ctx.close()

            if screenshots_dir:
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

            _check_locale_redirect(browser, base_url)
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
    print("All site, bilingual, button, /architecture, PDF, and README asset checks passed.")


if __name__ == "__main__":
    main()
