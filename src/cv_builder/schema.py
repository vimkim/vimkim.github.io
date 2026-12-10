"""Pydantic schema and inline markup helpers for bilingual CV data."""

from __future__ import annotations

import html
import re
from typing import Literal

from markupsafe import Markup
from pydantic import BaseModel, ConfigDict, Field

_INLINE_TOKEN_RE = re.compile(
    r"(?P<link>\[(?P<link_text>[^\]]+)\]\((?P<link_url>[^)]+)\))"
    r"|(?P<code>`(?P<code_text>[^`]+)`)"
    r"|(?P<strong_tok>\*\*(?P<strong_text>[^*]+)\*\*)"
    r"|(?P<emph>\*(?P<emph_text>[^*]+)\*)"
)


def parse_inline_segments(text: str) -> list[dict[str, str]]:
    """Parse inline links, code spans, bold, and italics into typed segment dicts."""
    segments: list[dict[str, str]] = []
    cursor = 0
    for match in _INLINE_TOKEN_RE.finditer(text):
        if match.start() > cursor:
            segments.append({"kind": "text", "value": text[cursor : match.start()]})
        if match.group("link") is not None:
            segments.append(
                {
                    "kind": "link",
                    "value": match.group("link_text"),
                    "url": match.group("link_url"),
                }
            )
        elif match.group("code") is not None:
            segments.append({"kind": "code", "value": match.group("code_text")})
        elif match.group("strong_tok") is not None:
            segments.append({"kind": "strong", "value": match.group("strong_text")})
        elif match.group("emph") is not None:
            segments.append({"kind": "emph", "value": match.group("emph_text")})
        cursor = match.end()
    if cursor < len(text):
        segments.append({"kind": "text", "value": text[cursor:]})
    return segments


def render_inline_html(text: str) -> Markup:
    """Convert inline markdown links, code spans, bold, and italics to safe HTML."""
    parts: list[str] = []
    for seg in parse_inline_segments(text):
        kind = seg["kind"]
        val = html.escape(seg["value"])
        if kind == "text":
            parts.append(val)
        elif kind == "link":
            url = html.escape(seg["url"], quote=True)
            attrs = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
            parts.append(f'<a href="{url}"{attrs}>{val}</a>')
        elif kind == "code":
            parts.append(f"<code>{val}</code>")
        elif kind == "strong":
            parts.append(f"<strong>{val}</strong>")
        elif kind == "emph":
            parts.append(f"<em>{val}</em>")
    return Markup("".join(parts))


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LinkItem(StrictModel):
    label: str
    url: str
    icon: Literal["mail", "linkedin", "github", "blog", "web"]
    show_in_pdf: bool = True
    pdf_label: str | None = None


class SummaryFact(StrictModel):
    label: str
    value: str


class ExperienceTrack(StrictModel):
    meta_code: str
    meta_sub: str
    meta_is_code: bool = True
    title: str
    summary: str
    bullets: list[str] = Field(default_factory=list)
    pdf_bullets: list[str] | None = None
    include_in_pdf: bool = True


class ExperienceRole(StrictModel):
    company: str
    role: str
    period: str
    location: str | None = None
    summary: str
    pdf_summary: str | None = None
    tracks: list[ExperienceTrack] = Field(default_factory=list)


class ProjectEntry(StrictModel):
    meta_code: str
    meta_sub: str
    title: str
    title_url: str | None = None
    live_url: str | None = None
    live_label: str | None = None
    summary: str
    bullets: list[str] = Field(default_factory=list)
    pdf_summary: str | None = None
    pdf_bullets: list[str] | None = None
    include_in_pdf: bool = True


class TalkLink(StrictModel):
    label: str
    url: str


class TalkEntry(StrictModel):
    date: str
    venue: str
    title: str
    title_url: str | None = None
    summary: str
    bullets: list[str] = Field(default_factory=list)
    links: list[TalkLink] = Field(default_factory=list)
    pdf_summary: str | None = None
    pdf_bullets: list[str] | None = None
    include_in_pdf: bool = True


class EducationEntry(StrictModel):
    period: str
    institution: str
    credential: str
    bullets: list[str] = Field(default_factory=list)
    pdf_bullets: list[str] | None = None
    include_in_pdf: bool = True


class SkillRow(StrictModel):
    category: str
    items: str


class LocaleUI(StrictModel):
    nav_summary: str
    nav_experience: str
    nav_projects: str
    nav_talks: str
    nav_education: str
    nav_skills: str
    nav_contact: str
    section_summary: str
    section_experience: str
    section_projects: str
    section_talks: str
    section_education: str
    section_interests: str
    section_skills: str
    section_contact: str
    interests_label: str
    theme_dark: str
    theme_light: str
    download_group_label: str
    download_primary_a4: str
    download_letter: str
    download_alt_a4: str
    download_alt_letter: str
    closing_pdf_label: str
    footer_architecture: str


class LocaleCV(StrictModel):
    lang: Literal["en", "ko"]
    route: str
    alt_route: str
    page_title: str
    meta_description: str
    name: str
    secondary_name: str
    headline: str
    pdf_tagline: str
    summary_lead: str
    summary_facts: list[SummaryFact]
    experience: list[ExperienceRole]
    projects: list[ProjectEntry]
    talks: list[TalkEntry] = Field(default_factory=list)
    education: list[EducationEntry]
    interests: str
    skills: list[SkillRow]
    contact_note: str
    pdf_a4_file: str
    pdf_letter_file: str
    pdf_default_file: str
    pdf_expected_pages: int = 1
    alt_pdf_a4_file: str
    alt_pdf_letter_file: str
    links: list[LinkItem]
    ui: LocaleUI


class CVDocument(StrictModel):
    site_url: str
    email: str
    en: LocaleCV
    ko: LocaleCV
