#let data-path = sys.inputs.at("data")
#let paper-size = sys.inputs.at("paper", default: "a4")
#let doc = json(data-path)

#let accent = rgb("#1B3B6F")
#let ink = rgb("#111827")
#let body-ink = rgb("#1F2937")
#let muted = rgb("#526071")
#let rule-line = rgb("#CBD5E1")
#let link-underline = rgb("#9BB0CE")

#let is-ko = doc.lang == "ko"
#let is-letter = paper-size == "us-letter"
#let is-multipage = doc.at("pdf_expected_pages", default: 1) > 1

#let page-margin = if is-multipage {
  if is-letter {
    (top: 0.50in, bottom: 0.54in, left: 0.58in, right: 0.58in)
  } else {
    (top: 15.5mm, bottom: 16mm, left: 15mm, right: 15mm)
  }
} else {
  if is-letter {
    (top: 0.44in, bottom: 0.42in, left: 0.55in, right: 0.55in)
  } else {
    (top: 14mm, bottom: 13mm, left: 14.5mm, right: 14.5mm)
  }
}

#let body-size = 9.4pt
#let body-leading = if is-ko {
  if is-letter { 0.80em } else { 0.84em }
} else {
  if is-letter { 0.66em } else { 0.72em }
}
#let par-spacing = if is-ko {
  if is-letter { 0.78em } else { 0.82em }
} else {
  if is-letter { 0.62em } else { 0.68em }
}
#let bullet-gap = if is-ko {
  if is-letter { 0.36em } else { 0.40em }
} else {
  if is-letter { 0.28em } else { 0.35em }
}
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
  footer-descent: 30%,
  footer: if is-multipage {
    context align(right)[
      #text(size: 8pt, fill: muted)[
        #doc.name #h(4pt) · #h(4pt) #counter(page).display("1 / 1", both: true)
      ]
    ]
  } else {
    none
  },
)

#set text(
  font: font-stack,
  size: body-size,
  fill: body-ink,
  lang: doc.lang,
  ligatures: false,
  cjk-latin-spacing: auto,
)

#set par(
  leading: body-leading,
  spacing: par-spacing,
  justify: false,
)

#let render-rich(segments) = {
  for seg in segments {
    if seg.kind == "text" {
      seg.value
    } else if seg.kind == "link" {
      link(seg.url)[#text(fill: accent, underline(offset: 1.5pt, stroke: 0.35pt + link-underline, seg.value))]
    } else if seg.kind == "code" {
      text(font: "Source Code Pro", size: body-size * 0.88, fill: ink, seg.value)
    } else if seg.kind == "strong" {
      text(weight: "bold", fill: ink, seg.value)
    } else if seg.kind == "emph" {
      emph(seg.value)
    }
  }
}

#let bullet-mark = text(fill: accent, weight: "bold", "•")

#let render-bullet(segments) = {
  pad(left: 0.45em, bottom: bullet-gap)[
    #grid(
      columns: (0.85em, 1fr),
      align: (left + top, left + top),
      [#bullet-mark],
      [#render-rich(segments)],
    )
  ]
}

#let section-above = if is-multipage {
  if is-letter { 1.25em } else { 1.42em }
} else if is-letter {
  0.96em
} else {
  1.32em
}

#let section-below = if is-multipage {
  if is-letter { 0.58em } else { 0.64em }
} else if is-letter {
  0.50em
} else {
  0.56em
}

#let section-heading(title) = {
  v(section-above, weak: true)
  block(sticky: true, breakable: false, below: section-below)[
    #stack(
      dir: ttb,
      spacing: 3.5pt,
      text(
        size: 10.2pt,
        weight: "bold",
        fill: accent,
        tracking: if is-ko { 0.01em } else { 0.06em },
        if is-ko { title } else { upper(title) },
      ),
      line(length: 100%, stroke: 0.6pt + accent.lighten(62%)),
    )
  ]
}

#show regex("\p{Hangul}+"): it => if is-ko { box(it) } else { it }

// Editorial Header (RenderCV classic inspired)
#block(below: if is-multipage { 0.85em } else { 0.72em })[
  #text(size: 21pt, weight: "bold", fill: accent, doc.name)
  #h(7pt)
  #text(size: 10.5pt, weight: "regular", fill: muted, doc.secondary_name)
  #v(3pt)
  #text(size: 9.4pt, weight: "regular", fill: muted, doc.pdf_tagline)
  #v(4.5pt)
  #text(size: 8.6pt, fill: body-ink)[
    #let first = true
    #for item in doc.links {
      if not first {
        h(5.5pt)
        text(fill: rule-line, "·")
        h(5.5pt)
      }
      first = false
      link(item.url)[#text(fill: body-ink, item.label)]
    }
  ]
]

#section-heading(doc.ui.section_summary)
#render-rich(doc.summary_lead)

#section-heading(doc.ui.section_experience)
#for (role-idx, role) in doc.experience.enumerate() {
  if role-idx > 0 {
    v(if is-multipage { 0.95em } else { 0.78em }, weak: true)
  }
  block(sticky: role.tracks.len() > 0, breakable: false, below: if role.tracks.len() == 0 { 0.45em } else { 0.42em })[
    #grid(
      columns: (1fr, auto),
      column-gutter: 10pt,
      align: (left + top, right + top),
      [#text(weight: "bold", size: body-size * 1.06, fill: ink, role.company) #text(fill: muted, " · ") #text(weight: "medium", fill: body-ink, role.role)],
      [#text(size: 8.4pt, weight: "medium", fill: muted, role.period)],
    )
    #if role.tracks.len() == 0 and role.summary != none {
      v(2.5pt)
      render-rich(role.summary)
    }
  ]
  for track in role.tracks {
    block(breakable: is-multipage, below: if is-multipage { if is-letter { 0.68em } else { 0.78em } } else { if is-letter { 0.52em } else { 0.64em } })[
      #block(sticky: true, breakable: false, below: 0.24em)[
        #grid(
          columns: (1fr, auto),
          column-gutter: 10pt,
          align: (left + top, right + top),
          [#text(weight: "bold", fill: ink, track.title)],
          [#text(size: 8.1pt, fill: muted, track.meta_text)],
        )
        #if track.summary != none {
          v(2pt)
          text(fill: body-ink)[#render-rich(track.summary)]
        }
      ]
      #for bullet in track.bullets {
        render-bullet(bullet)
      }
    ]
  }
}

#section-heading(doc.ui.section_projects)
#for proj in doc.projects {
  block(breakable: false, below: if is-multipage { 0.62em } else { 0.46em })[
    #grid(
      columns: (1fr, auto),
      column-gutter: 10pt,
      align: (left + top, right + top),
      [
        #if proj.title_url != none {
          link(proj.title_url)[#text(weight: "bold", fill: ink, proj.title)]
        } else {
          text(weight: "bold", fill: ink, proj.title)
        }
        #text(fill: muted, " · ")
        #render-rich(proj.summary)
      ],
      [#text(size: 8.1pt, fill: muted, proj.meta_text)],
    )
    #if proj.bullets.len() > 0 {
      v(2.5pt)
      for bullet in proj.bullets {
        render-bullet(bullet)
      }
    }
  ]
}

#if doc.talks.len() > 0 {
  section-heading(doc.ui.section_talks)
  for talk in doc.talks {
    block(breakable: false, below: if is-multipage { 0.60em } else { 0.45em })[
      #grid(
        columns: (1fr, auto),
        column-gutter: 10pt,
        align: (left + top, right + top),
        [
          #if talk.title_url != none {
            link(talk.title_url)[#text(weight: "bold", fill: ink, talk.title)]
          } else {
            text(weight: "bold", fill: ink, talk.title)
          }
          #text(fill: muted, " · ")
          #text(fill: body-ink, talk.venue)
        ],
        [#text(size: 8.4pt, fill: muted, talk.date)],
      )
      #v(2pt)
      #render-rich(talk.summary)
      #if talk.bullets.len() > 0 {
        v(2.5pt)
        for bullet in talk.bullets {
          render-bullet(bullet)
        }
      }
    ]
  }
}

#section-heading(doc.ui.section_education)
#for edu in doc.education {
  block(breakable: false, below: if is-multipage { 0.56em } else { 0.45em })[
    #grid(
      columns: (1fr, auto),
      column-gutter: 10pt,
      align: (left + top, right + top),
      [#text(weight: "bold", fill: ink, edu.institution) #text(fill: muted, " · ") #text(fill: body-ink, edu.credential)],
      [#text(size: 8.4pt, fill: muted, edu.period)],
    )
    #if edu.bullets.len() > 0 {
      v(2.5pt)
      for bullet in edu.bullets {
        render-bullet(bullet)
      }
    }
  ]
}

#section-heading(doc.ui.section_skills)
#grid(
  columns: (auto, 1fr),
  column-gutter: 12pt,
  row-gutter: if is-ko { 5.5pt } else { 4.6pt },
  align: (left + top, left + top),
  ..for row in doc.skills {
    (
      text(weight: "bold", fill: ink, row.category),
      render-rich(row.items),
    )
  }
)
