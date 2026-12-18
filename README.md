# INTL-I 427/503 — International Political Economy (Spring 2027)

Quarto source for the Spring 2027 course site and syllabus. Built 2026-10-28 from the 103/522 course-site template (see `503 - IPE/COURSE-BUILD-HANDOFF.md`), using the reading list in *Spring 2027 Course Sketches — IPE and GEG, v3*. Meets M/W, Jan 11 – Apr 28, 2027; finals May 3–7.

## What's here

| File | Purpose |
|------|---------|
| `_quarto.yml` | Site config — navbar, theme, render list |
| `index.qmd` | Home page |
| `syllabus.qmd` | Syllabus: description, outcomes, grading, device and AI policies, IU statements |
| `schedule.qmd` | Session-by-session schedule and full reading list — the authoritative what's-due-when |
| `assignments.qmd` | Assignment details |
| `resources.qmd` | Student-facing resources |
| `theme.scss`, `_extensions/` | IU crimson theme and Font Awesome (copied from 522) |
| `build-syllabus-pdf.py` | Builds the shareable PDF (`_print/INTL-I427-503_Spring2027_Syllabus.pdf` = syllabus + assignments + schedule) and a .docx for line edits (`_edit/`) |
| `_print/` | Print CSS and the syllabus PDF (gitignored) |
| `_edit/` | Tracked-changes .docx drafts (gitignored) — edits get folded back into the .qmd files |
| `content/`, `teaching-notes/`, `_archive/` | Empty for now; same roles as in 522 |

## Building

```bash
quarto render                    # site -> _site/
python3 build-syllabus-pdf.py    # PDF + .docx (needs pandoc and python playwright)
```

## Open items before publishing

- Meeting time, room, office hours, and TA name are "TBA" in `syllabus.qmd`, `index.qmd`, and the `GLANCE` list in `build-syllabus-pdf.py`.
- Readings marked "(on Canvas)" without a named source still need a current piece selected; excerpt page ranges are still to be set.
