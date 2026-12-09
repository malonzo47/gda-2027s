# GDA course site (Spring 2027)

Public lecture pages for Geospatial Data Analysis. This folder is its own git
repository, separate from the private course-planning folder around it. Only
student-facing material belongs here: no answer keys, grades, or student work.

## Layout

| Path | What it is |
|---|---|
| `_quarto.yml` | Site settings (navbar, theme, output folder) |
| `index.qmd` + `sessions.ejs` | Home page: the auto-built list of sessions |
| `sessions/NN_topic/index.qmd` | One page per class session: summary, learning objectives, links to its reading, slides and practice files |
| `sessions/NN_topic/practice*.qmd` | Practice files posted as downloads (not rendered; see `render:` in `_quarto.yml`). Copied here by the planning folder's `make_student_qmd.R`, which strips the answers. **Never copy a practice master here.** |
| `lectures.qmd` + `lectures.ejs` | "All lectures" page: every reading and deck, including ones not yet tied to a session |
| `lectures/NN_topic/index.qmd` | One folder per lecture, with any data it needs |
| `gda.scss`, `gda.theme` | Course theme ("Survey Sheet", on Bootswatch flatly) and its syntax-highlight colors |
| `_partials/title-block.html`, `_filters/motif.lua` | Title block: collar line ("Sheet 5 of 28"), session motif, metadata rail |
| `_motifs/` | Session SVG motifs (`build_motifs.py` regenerates them). A session page picks one with `motif:` in its front matter |
| `motifs.css`, `landing.css` | Motif colors; the rail / body / aside grid for home and session pages (capped at 1400px on wide screens) |
| `styles.css` | Widget boxes and phone layout rules |
| `docs/` | The rendered site. GitHub Pages serves this folder. Don't edit by hand |
| `_freeze/` | Saved R results, so pages aren't re-run unless their source changes |

## Workflow

1. Edit a `.qmd` in RStudio.
2. Render: **Build > Render Website**, or from this folder run
   `quarto render`. (RStudio's bundled Quarto works.)
3. Commit everything, including `docs/` and `_freeze/`, then push. The site
   updates a minute or two later.

## Lecture format

Each lecture is a scrolling page meant to be presented in class and revisited
later. The pattern is: short concept text → **Predict** prompt → interactive
figure (Observable JS, built into Quarto) → real R code with real output →
"In your code" takeaways → collapsible self-check questions.

- R code follows the course's plain-over-clever standard
  (`course_planning/decisions_and_rationale.md` #5 in the planning folder).
- Interactive figures use `{ojs}` cells with `echo: false`. They run in the
  browser, so the site needs no server.
- Map data for the widgets is a local copy of `countries-110m.json` from the
  `world-atlas` npm package (ISC license; Natural Earth data, public domain).
