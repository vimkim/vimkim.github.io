"""Build static bilingual HTML pages and Typst one-page PDFs from data/cv.yaml."""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import tempfile
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pypdf import PdfReader

from cv_builder.schema import CVDocument, LocaleCV, parse_inline_segments, render_inline_html

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def load_cv(data_path: pathlib.Path) -> CVDocument:
    raw = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    return CVDocument.model_validate(raw)


def build_web(doc: CVDocument, repo_root: pathlib.Path) -> list[pathlib.Path]:
    env = Environment(
        loader=FileSystemLoader(repo_root / "templates"),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["inline_html"] = render_inline_html
    template = env.get_template("index.html.j2")

    outputs: list[pathlib.Path] = []
    targets = (
        (doc.en, repo_root / "index.html", ""),
        (doc.ko, repo_root / "ko" / "index.html", "../"),
    )
    for locale, out_path, root_prefix in targets:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        rendered = template.render(
            site_url=doc.site_url,
            locale=locale,
            root_prefix=root_prefix,
        )
        out_path.write_text(rendered + "\n", encoding="utf-8")
        outputs.append(out_path)
    return outputs


def _pdf_payload(doc: CVDocument, locale: LocaleCV) -> dict[str, Any]:
    site_host = doc.site_url.removeprefix("https://").removeprefix("http://").rstrip("/")
    is_multipage = locale.pdf_expected_pages > 1
    links = [
        {"label": item.pdf_label or item.label, "url": item.url}
        for item in locale.links
        if item.show_in_pdf
    ]
    experience = []
    for role in locale.experience:
        tracks = []
        for track in role.tracks:
            if not track.include_in_pdf:
                continue
            bullets = track.pdf_bullets if track.pdf_bullets is not None else track.bullets
            if not bullets:
                bullets = [track.summary]
            tracks.append(
                {
                    "title": track.title,
                    "meta_text": f"{track.meta_code} · {track.meta_sub}",
                    "summary": parse_inline_segments(track.summary) if is_multipage else None,
                    "bullets": [parse_inline_segments(b) for b in bullets],
                }
            )
        experience.append(
            {
                "company": role.company,
                "role": role.role,
                "period": role.period,
                "summary": parse_inline_segments(role.pdf_summary or role.summary) if not tracks else None,
                "tracks": tracks,
            }
        )

    projects = [
        {
            "title": proj.title,
            "title_url": proj.title_url or proj.live_url,
            "meta_text": proj.meta_sub,
            "summary": parse_inline_segments(proj.pdf_summary or proj.summary),
            "bullets": [
                parse_inline_segments(b)
                for b in (proj.pdf_bullets if proj.pdf_bullets is not None else (proj.bullets if is_multipage else []))
            ],
        }
        for proj in locale.projects
        if proj.include_in_pdf
    ]

    talks = [
        {
            "date": talk.date,
            "venue": talk.venue,
            "title": talk.title,
            "title_url": talk.title_url,
            "summary": parse_inline_segments(talk.pdf_summary or talk.summary),
            "bullets": [
                parse_inline_segments(b)
                for b in (talk.pdf_bullets if talk.pdf_bullets is not None else (talk.bullets if is_multipage else []))
            ],
        }
        for talk in locale.talks
        if talk.include_in_pdf
    ]

    education = [
        {
            "period": edu.period,
            "institution": edu.institution,
            "credential": edu.credential,
            "bullets": [parse_inline_segments(b) for b in (edu.pdf_bullets if edu.pdf_bullets is not None else edu.bullets)],
        }
        for edu in locale.education
        if edu.include_in_pdf
    ]

    skills = [
        {
            "category": row.category,
            "items": parse_inline_segments(row.items),
        }
        for row in locale.skills
    ]
    return {
        "lang": locale.lang,
        "page_title": locale.page_title,
        "site_host": site_host,
        "pdf_expected_pages": locale.pdf_expected_pages,
        "name": locale.name,
        "secondary_name": locale.secondary_name,
        "pdf_tagline": locale.pdf_tagline,
        "links": links,
        "ui": {
            "section_summary": locale.ui.section_summary,
            "section_experience": locale.ui.section_experience,
            "section_projects": locale.ui.section_projects,
            "section_talks": locale.ui.section_talks,
            "section_education": locale.ui.section_education,
            "section_skills": locale.ui.section_skills,
        },
        "summary_lead": parse_inline_segments(locale.summary_lead),
        "experience": experience,
        "projects": projects,
        "talks": talks,
        "education": education,
        "skills": skills,
    }


def _assert_page_count(pdf_path: pathlib.Path, expected_pages: int) -> None:
    reader = PdfReader(str(pdf_path))
    count = len(reader.pages)
    if count != expected_pages:
        raise RuntimeError(f"Expected {expected_pages} page(s) for {pdf_path.name}, got {count} pages")


def build_pdfs(doc: CVDocument, repo_root: pathlib.Path) -> list[pathlib.Path]:
    template_path = repo_root / "templates" / "cv.typ"
    outputs: list[pathlib.Path] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        local_tpl = tmp_dir / "cv.typ"
        shutil.copy2(template_path, local_tpl)

        for locale in (doc.en, doc.ko):
            payload_path = tmp_dir / f"cv-{locale.lang}.json"
            payload_path.write_text(
                json.dumps(_pdf_payload(doc, locale), ensure_ascii=False),
                encoding="utf-8",
            )
            rel_payload = payload_path.name

            variants = (
                ("a4", repo_root / locale.pdf_a4_file),
                ("us-letter", repo_root / locale.pdf_letter_file),
            )
            for paper, out_pdf in variants:
                cmd = [
                    "typst",
                    "compile",
                    "--root",
                    str(tmp_dir),
                    "--input",
                    f"data={rel_payload}",
                    "--input",
                    f"paper={paper}",
                    str(local_tpl),
                    str(out_pdf),
                ]
                subprocess.run(cmd, check=True)
                _assert_page_count(out_pdf, locale.pdf_expected_pages)
                outputs.append(out_pdf)

            default_pdf = repo_root / locale.pdf_default_file
            shutil.copy2(repo_root / locale.pdf_a4_file, default_pdf)
            _assert_page_count(default_pdf, locale.pdf_expected_pages)
            outputs.append(default_pdf)

    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Build bilingual web CV and Typst PDFs.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--web-only", action="store_true", help="Only build HTML pages.")
    group.add_argument("--pdf-only", action="store_true", help="Only build Typst PDFs.")
    args = parser.parse_args()

    doc = load_cv(REPO_ROOT / "data" / "cv.yaml")
    built: list[pathlib.Path] = []
    if not args.pdf_only:
        built.extend(build_web(doc, REPO_ROOT))
    if not args.web_only:
        built.extend(build_pdfs(doc, REPO_ROOT))

    for path in built:
        print(f"Built {path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
