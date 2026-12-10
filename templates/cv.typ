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
  (top: 0.42in, bottom: 0.40in, left: 0.52in, right: 0.52in)
} else {
  (top: 11mm, bottom: 10.5mm, left: 13mm, right: 13mm)
}

#let body-size = if is-ko { 8.65pt } else { 8.85pt }
#let body-leading = if is-ko { 0.54em } else { 0.50em }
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
  spacing: 0.48em,
  justify: false,
)

#let cvcode(label) = box(
  fill: chip-bg,
  stroke: 0.4pt + chip-border,
  radius: 2pt,
  inset: (x: 2.6pt, y: 0.8pt),
  outset: (y: 0.4pt),
  text(font: "Source Code Pro", size: body-size * 0.84, fill: ink, label),
)

#let bullet-mark = box(
  baseline: -0.22em,
  rect(width: 2.5pt, height: 2.5pt, fill: accent, radius: 0.4pt),
)

#let render-rich(segments) = {
  for seg in segments {
    if seg.kind == "text" {
      seg.value
    } else if seg.kind == "link" {
      link(seg.url)[#text(fill: accent, underline(offset: 1.5pt, stroke: 0.45pt + rgb("#93A8C4"), seg.value))]
    } else if seg.kind == "code" {
      cvcode(seg.value)
    } else if seg.kind == "emph" {
      emph(seg.value)
    }
  }
}

#let section-heading(title) = {
  v(0.76em, weak: true)
  block(breakable: false, below: 0.36em)[
    #stack(
      dir: ttb,
      spacing: 3pt,
      text(
        size: if is-ko { 9.1pt } else { 8.9pt },
        weight: "bold",
        fill: accent,
        tracking: if is-ko { 0.02em } else { 0.06em },
        if is-ko { title } else { upper(title) },
      ),
      line(length: 100%, stroke: 0.65pt + rule-line),
    )
  ]
}

#show regex("\p{Hangul}+"): it => if is-ko { box(it) } else { it }

// Top Swiss Technical Monograph accent bar
#rect(width: 100%, height: 2.2pt, fill: accent)
#v(4.5pt)

// Editorial Header
#block(below: 0.62em)[
  #grid(
    columns: (1fr, auto),
    align: (bottom + left, bottom + right),
    [
      #text(size: 19pt, weight: "bold", fill: ink, doc.name)
      #h(6pt)
      #text(size: 10pt, weight: "regular", fill: muted, doc.secondary_name)
    ],
    [
      #text(font: "Source Code Pro", size: 8pt, fill: muted, doc.site_host)
    ],
  )
  #v(2pt)
  #text(size: 9pt, weight: "medium", fill: accent, doc.pdf_tagline)
  #v(3.5pt)
  #text(size: 8.1pt, fill: muted)[
    #let first = true
    #for item in doc.links {
      if not first {
        h(5pt)
        text(fill: rule-line, "|")
        h(5pt)
      }
      first = false
      link(item.url)[#text(fill: ink, item.label)]
    }
  ]
]

#section-heading(doc.ui.section_summary)
#render-rich(doc.summary_lead)

#section-heading(doc.ui.section_experience)
#for role in doc.experience {
  block(breakable: false, below: if role.tracks.len() == 0 { 0.42em } else { 0.35em })[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: (left + bottom, right + bottom),
      [#text(weight: "bold", size: body-size * 1.05, fill: ink, role.company) #text(fill: muted, "·") #text(weight: "medium", fill: body-ink, role.role)],
      [#text(font: "Source Code Pro", size: 7.9pt, weight: "bold", fill: accent, role.period)],
    )
    #if role.tracks.len() == 0 and role.summary != none {
      v(2pt)
      render-rich(role.summary)
    }
  ]
  for track in role.tracks {
    block(breakable: false, below: 0.45em)[
      #grid(
        columns: (1fr, auto),
        column-gutter: 8pt,
        align: (left + bottom, right + bottom),
        [#text(weight: "bold", fill: ink, track.title)],
        [#text(font: "Source Code Pro", size: 7.6pt, fill: muted, track.meta_text)],
      )
      #v(1.8pt)
      #for bullet in track.bullets {
        pad(left: 0.55em, bottom: 1.5pt)[
          #grid(
            columns: (0.78em, 1fr),
            [#bullet-mark],
            [#render-rich(bullet)],
          )
        ]
      }
    ]
  }
}

#section-heading(doc.ui.section_projects)
#for proj in doc.projects {
  block(breakable: false, below: 0.36em)[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: (left + bottom, right + bottom),
      [
        #if proj.title_url != none {
          link(proj.title_url)[#text(weight: "bold", fill: ink, proj.title)]
        } else {
          text(weight: "bold", fill: ink, proj.title)
        }
        #text(fill: muted, " · ")
        #render-rich(proj.summary)
      ],
      [#text(font: "Source Code Pro", size: 7.6pt, fill: muted, proj.meta_text)],
    )
  ]
}

#if doc.talks.len() > 0 {
  section-heading(doc.ui.section_talks)
  for talk in doc.talks {
    block(breakable: false, below: 0.40em)[
      #grid(
        columns: (1fr, auto),
        column-gutter: 8pt,
        align: (left + bottom, right + bottom),
        [
          #if talk.title_url != none {
            link(talk.title_url)[#text(weight: "bold", fill: ink, talk.title)]
          } else {
            text(weight: "bold", fill: ink, talk.title)
          }
          #text(fill: muted, " · ")
          #text(fill: body-ink, talk.venue)
        ],
        [#text(font: "Source Code Pro", size: 7.9pt, fill: muted, talk.date)],
      )
      #v(1.6pt)
      #render-rich(talk.summary)
    ]
  }
}

#section-heading(doc.ui.section_education)
#for edu in doc.education {
  block(breakable: false, below: 0.42em)[
    #grid(
      columns: (1fr, auto),
      column-gutter: 8pt,
      align: (left + bottom, right + bottom),
      [#text(weight: "bold", fill: ink, edu.institution) #text(fill: muted, "·") #text(fill: body-ink, edu.credential)],
      [#text(font: "Source Code Pro", size: 7.9pt, fill: muted, edu.period)],
    )
    #if edu.bullets.len() > 0 {
      v(1.8pt)
      for bullet in edu.bullets {
        pad(left: 0.55em, bottom: 1.3pt)[
          #grid(
            columns: (0.78em, 1fr),
            [#bullet-mark],
            [#render-rich(bullet)],
          )
        ]
      }
    }
  ]
}

#section-heading(doc.ui.section_skills)
#grid(
  columns: (auto, 1fr),
  column-gutter: 10pt,
  row-gutter: 3.4pt,
  ..for row in doc.skills {
    (
      text(weight: "bold", fill: ink, row.category),
      render-rich(row.items),
    )
  }
)
