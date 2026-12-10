#let data-path = sys.inputs.at("data")
#let paper-size = sys.inputs.at("paper", default: "a4")
#let doc = json(data-path)

#let accent = rgb("#1E3A5F")
#let ink = rgb("#0F172A")
#let body-ink = rgb("#273449")
#let muted = rgb("#586679")
#let rule-line = rgb("#CBD5E1")
#let chip-bg = rgb("#F1F5F9")
#let chip-border = rgb("#DCE3EC")

#let is-ko = doc.lang == "ko"
#let is-letter = paper-size == "us-letter"

#let page-margin = if is-letter {
  (top: 0.48in, bottom: 0.46in, left: 0.56in, right: 0.56in)
} else {
  (top: 13mm, bottom: 12.5mm, left: 14mm, right: 14mm)
}

#let body-size = if is-ko { 9.2pt } else { 9.4pt }
#let body-leading = if is-ko { 0.64em } else { 0.58em }
#let font-stack = if is-ko {
  ("Noto Sans CJK KR",)
} else {
  ("PT Sans", "Liberation Sans", "Noto Sans CJK KR")
}

#set document(
  title: doc.page_title,
  author: "Daehyun Kim",
)

#set page(
  paper: paper-size,
  margin: page-margin,
)

#set text(
  font: font-stack,
  size: body-size,
  fill: body-ink,
  lang: doc.lang,
  cjk-latin-spacing: auto,
)

#set par(
  leading: body-leading,
  spacing: 0.62em,
  justify: false,
)

#let cvcode(label) = box(
  fill: chip-bg,
  stroke: 0.4pt + chip-border,
  radius: 2pt,
  inset: (x: 3pt, y: 1.1pt),
  outset: (y: 0.5pt),
  text(font: "Source Code Pro", size: body-size * 0.85, fill: ink, label),
)

#let bullet-mark = box(
  baseline: -0.23em,
  rect(width: 2.7pt, height: 2.7pt, fill: accent, radius: 0.5pt),
)

#let render-rich(segments) = {
  for seg in segments {
    if seg.kind == "text" {
      seg.value
    } else if seg.kind == "link" {
      link(seg.url)[#text(fill: accent, underline(offset: 1.6pt, stroke: 0.45pt + rgb("#93A8C4"), seg.value))]
    } else if seg.kind == "code" {
      cvcode(seg.value)
    } else if seg.kind == "emph" {
      emph(seg.value)
    }
  }
}

#let section-heading(title) = {
  v(1.05em, weak: true)
  block(breakable: false, below: 0.45em)[
    #stack(
      dir: ttb,
      spacing: 3.5pt,
      text(
        size: if is-ko { 9.5pt } else { 9.2pt },
        weight: "bold",
        fill: accent,
        tracking: if is-ko { 0.02em } else { 0.06em },
        if is-ko { title } else { upper(title) },
      ),
      line(length: 100%, stroke: 0.7pt + rule-line),
    )
  ]
}

#show regex("\p{Hangul}+"): it => if is-ko { box(it) } else { it }

// Top Swiss Technical Monograph accent bar
#rect(width: 100%, height: 2.4pt, fill: accent)
#v(6pt)

// Editorial Header
#block(below: 0.85em)[
  #grid(
    columns: (1fr, auto),
    align: (bottom + left, bottom + right),
    [
      #text(size: 20pt, weight: "bold", fill: ink, doc.name)
      #h(6pt)
      #text(size: 10.5pt, weight: "regular", fill: muted, doc.secondary_name)
    ],
    [
      #text(font: "Source Code Pro", size: 8.2pt, fill: muted, doc.site_host)
    ],
  )
  #v(3pt)
  #text(size: 9.4pt, weight: "medium", fill: accent, doc.pdf_tagline)
  #v(5pt)
  #text(size: 8.4pt, fill: muted)[
    #let first = true
    #for item in doc.links {
      if not first {
        h(6pt)
        text(fill: rule-line, "|")
        h(6pt)
      }
      first = false
      link(item.url)[#text(fill: ink, item.label)]
    }
  ]
]

#section-heading(doc.ui.section_summary)
#render-rich(doc.summary_lead)

#section-heading(doc.ui.section_education)
#for edu in doc.education {
  block(breakable: false, below: 0.65em)[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: (left + bottom, right + bottom),
      [#text(weight: "bold", fill: ink, edu.institution) #text(fill: muted, "·") #text(fill: body-ink, edu.credential)],
      [#text(font: "Source Code Pro", size: 8.1pt, fill: muted, edu.period)],
    )
    #if edu.bullets.len() > 0 {
      v(3pt)
      for bullet in edu.bullets {
        pad(left: 0.65em, bottom: 2.2pt)[
          #grid(
            columns: (0.85em, 1fr),
            [#bullet-mark],
            [#render-rich(bullet)],
          )
        ]
      }
    }
  ]
}

#section-heading(doc.ui.section_work)
#for item in doc.work {
  block(breakable: false, below: 0.72em)[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: (left + bottom, right + bottom),
      [
        #if item.title_url != none {
          link(item.title_url)[#text(weight: "bold", fill: ink, item.title)]
        } else {
          text(weight: "bold", fill: ink, item.title)
        }
      ],
      [#text(font: "Source Code Pro", size: 7.9pt, fill: muted, item.meta_text)],
    )
    #v(3pt)
    #for bullet in item.bullets {
      pad(left: 0.65em, bottom: 2.2pt)[
        #grid(
          columns: (0.85em, 1fr),
          [#bullet-mark],
          [#render-rich(bullet)],
        )
      ]
    }
  ]
}

#section-heading(doc.ui.section_skills)
#grid(
  columns: (auto, 1fr),
  column-gutter: 12pt,
  row-gutter: 4.5pt,
  ..for row in doc.skills {
    (
      text(weight: "bold", fill: ink, row.category),
      render-rich(row.items),
    )
  }
)

#section-heading(doc.ui.section_interests)
#render-rich(doc.interests)
