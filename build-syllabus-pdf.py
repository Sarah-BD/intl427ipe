#!/usr/bin/env python3
"""Build the shareable syllabus PDF, a Canvas-ready HTML syllabus, and a .docx for line edits
from the site source.

The PDF is syllabus.qmd followed by schedule.qmd, styled with _print/print.css to
match the course site and the earlier 103/522 print syllabi. The PDF is also copied
to files/, which the site publishes and links from the syllabus and home pages.
The Canvas version (_print/..._canvas.html) uses inline styles only, because Canvas
strips <head>, <script>, and class-based CSS; paste it into the Canvas Syllabus
editor's HTML view. The .docx goes to _edit/ for track-changes line editing; save
your edited copy under a NEW name (re-running this script overwrites the original),
fold edits back into the .qmd files, then re-run this script.

Usage (from this folder):  python3 build-syllabus-pdf.py
Requires: pandoc, and python3 with playwright (chromium) for the PDF step.
"""
import pathlib, re, subprocess, sys, tempfile, html

HERE = pathlib.Path(__file__).resolve().parent
SITE_URL = "https://www.sarahbauerledanzman.com/intl427ipe/"
CFG = {
    "code": "INTL-I 427/503",
    "title": "International Political Economy",
    "term": "Spring 2027",
    "slug": "INTL-I427-503_Spring2027_Syllabus",
}
# The site's "Course at a glance" box is rebuilt as the PDF title-block table.
GLANCE = [
    ("Instructor", "Prof. Sarah Bauerle Danzman (Prof. BD) · sbauerle@iu.edu · GISB 1013"),
    ("Credit hours", "3"),
    ("Meeting time", "Mondays & Wednesdays, 12:45–2:00 pm"),
    ("Location", "Ernie Pyle 256"),
    ("Term", "Classes Jan 11 – Apr 28, 2027; final exam during finals week (May 3–7)"),
    ("Office hours", "M/W 8–9:30 am and 2:15–3:15 pm; Tuesdays 2–3:15 pm; and by appointment"),
    ("Course site", "Public course website; readings, announcements, and grades on Canvas"),
]


def body_of(qmd: str) -> str:
    src = (HERE / qmd).read_text()
    m = re.match(r"^---\n.*?\n---\n", src, re.S)
    body = src[m.end():] if m else src
    body = re.sub(r"\{\{< fa [^>]*>\}\}\s*", "", body)                 # icons
    body = re.sub(r"\[([^\]]+)\]\((?!https?:|mailto:)[^)]+\)", r"\1", body)  # site links -> text
    return body


def build_markdown() -> str:
    syl = body_of("syllabus.qmd")
    # drop the at-a-glance box (it becomes the title-block table) and the living-document line
    syl = re.sub(r"::: \{\.info-box\}\n### Course at a glance.*?\n:::\n", "", syl, count=1, flags=re.S)
    syl = re.sub(r"^\*This syllabus is a living document.*\n", "", syl, count=1, flags=re.M)
    syl = re.sub(r"^.*Download the full syllabus \(PDF\).*\n", "", syl, count=1, flags=re.M)  # PDF button + home-page pointer
    sched = body_of("schedule.qmd")
    sched = re.sub(r"^## ", "### ", sched, flags=re.M)  # demote: units under one H2
    sched = re.sub(r"^#### ", "##### ", sched, flags=re.M)
    sched = re.sub(r"^### (\d+ ·|Finals week|Spring break|Before spring break)", r"#### \1", sched, flags=re.M)
    asg = body_of("assignments.qmd")
    asg = re.sub(r"## Grade distribution.*?\n---\n", "", asg, count=1, flags=re.S)  # already in syllabus
    asg = re.sub(r"^(#{2,4}) ", lambda m: "#" * (len(m.group(1)) + 1) + " ", asg, flags=re.M)
    asg = re.sub(r"^---\n", "", asg, flags=re.M)
    return (syl + "\n\n---\n\n## Assignment details\n\n" + asg
            + "\n\n---\n\n## Schedule & reading list\n\n" + sched)


def build_canvas() -> str:
    """Syllabus page only (schedule and assignment details link to the site), inline-styled for Canvas."""
    syl = (HERE / "syllabus.qmd").read_text()
    m = re.match(r"^---\n.*?\n---\n", syl, re.S)
    syl = syl[m.end():] if m else syl
    syl = re.sub(r"\{\{< fa [^>]*>\}\}\s*", "", syl)
    syl = re.sub(r"::: \{\.info-box\}\n### Course at a glance.*?\n:::\n", "", syl, count=1, flags=re.S)
    syl = re.sub(r"^\*This syllabus is a living document.*\n", "", syl, count=1, flags=re.M)
    syl = re.sub(r"^.*Download the full syllabus \(PDF\).*\n", "", syl, count=1, flags=re.M)  # PDF button + home-page pointer
    # site-relative links -> absolute links to the public site
    syl = re.sub(r"\]\((?!https?:|mailto:)([^)#]+)\.qmd(#[^)]*)?\)", lambda m: "](" + SITE_URL + m.group(1) + ".html" + (m.group(2) or "") + ")", syl)
    syl = re.sub(r"\]\((?!https?:|mailto:)(files/[^)]+)\)", lambda m: "](" + SITE_URL + m.group(1) + ")", syl)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "c.md").write_text(syl)
        body = subprocess.run(["pandoc", str(t / "c.md"), "-f", "markdown", "-t", "html5", "--wrap=none"],
                              check=True, capture_output=True, text=True).stdout
    body = re.sub(r"^\s*<hr\s*/?>\s*", "", body)  # the leading rule duplicates the one above the body
    crimson = "#990000"
    box = f"background:#f4f4f4;border-left:4px solid {crimson};padding:14px 18px;margin:1em 0;"
    body = re.sub(r'<(?:div|section)[^>]*class="info-box"[^>]*>', f'<div style="{box}">', body)
    body = re.sub(r'<section[^>]*>', "<div>", body)  # Canvas's editor is safest with plain divs
    body = re.sub(r'<div class="[^"]*"[^>]*>', "<div>", body)
    body = body.replace("</section>", "</div>")
    body = re.sub(r"<h2([^>]*)>", r'<h2\1 style="color:%s;border-bottom:1px solid #ddd;padding-bottom:4px;">' % crimson, body)
    body = re.sub(r"<h3([^>]*)>", r'<h3\1 style="margin-bottom:0.3em;">', body)
    body = body.replace("<table>", '<table style="border-collapse:collapse;width:100%;max-width:720px;margin-bottom:1em;">')
    body = re.sub(r"<t([hd])([^>]*)>", r'<t\1\2 style="padding:6px 10px;border-bottom:1px solid #eee;text-align:left;vertical-align:top;">', body)
    body = re.sub(r"\s(id|class)=\"[^\"]*\"", "", body)
    rows = "".join(f'<tr><td style="padding:6px 10px;border-bottom:1px solid #eee;width:30%;"><strong>{html.escape(k)}</strong></td>'
                   f'<td style="padding:6px 10px;border-bottom:1px solid #eee;">{html.escape(v)}</td></tr>' for k, v in GLANCE)
    pdf = SITE_URL + "files/" + CFG["slug"] + ".pdf"
    return f"""<h1 style="margin-top:0;">{CFG['code']}: {html.escape(CFG['title'])}</h1>
<p style="font-size:1.1em;color:#555;margin-top:-0.5em;"><strong>{CFG['term']}</strong> &middot; Professor Sarah Bauerle Danzman</p>
<table style="border-collapse:collapse;width:100%;max-width:720px;margin-bottom:1em;"><tbody>{rows}</tbody></table>
<p>The full <a href="{SITE_URL}schedule.html">schedule and reading list</a> and <a href="{SITE_URL}assignments.html">assignment details</a> are on the <a href="{SITE_URL}">course website</a>. <a href="{pdf}">Download the full syllabus as a PDF.</a></p>
<hr>
{body}
<hr>
<p style="font-style:italic;color:#666;font-size:0.9em;">This syllabus is a living document. The schedule and assigned readings are subject to change; any changes will be announced in class and on Canvas, and the most current version always lives on the course website.</p>
"""


def main():
    md = build_markdown()
    out_pdf = HERE / "_print" / f"{CFG['slug']}.pdf"
    out_docx = HERE / "_edit" / f"{CFG['slug']}.docx"
    out_canvas = HERE / "_print" / f"{CFG['slug']}_canvas.html"
    out_canvas.parent.mkdir(exist_ok=True)
    # Spell every non-ASCII character (dashes, curly quotes, middle dots, ≥) as an HTML code, and declare UTF-8,
    # so the page shows correctly whatever opens it (a browser opening a local file otherwise guesses the encoding)
    canvas_html = '<meta charset="utf-8">\n' + build_canvas().encode("ascii", "xmlcharrefreplace").decode("ascii")
    out_canvas.write_text(canvas_html)
    out_pdf.parent.mkdir(exist_ok=True); out_docx.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "body.md").write_text(md)
        # .docx for line editing
        glance_md = "\n".join(f"**{k}:** {v}  " for k, v in GLANCE)
        (t / "docx.md").write_text(
            f"---\ntitle: \"{CFG['code']}: {CFG['title']}\"\nsubtitle: \"Course syllabus · {CFG['term']}\"\n---\n\n"
            + glance_md + "\n\n" + md)
        subprocess.run(["pandoc", str(t / "docx.md"), "-f", "markdown", "-o", str(out_docx)], check=True)
        # HTML -> PDF
        subprocess.run(["pandoc", str(t / "body.md"), "-f", "markdown", "-t", "html5",
                        "--wrap=none", "-o", str(t / "body.html")], check=True)
        css = (HERE / "_print" / "print.css").read_text()
        rows = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>" for k, v in GLANCE)
        page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>{CFG['code']} Syllabus {CFG['term']}</title><style>{css}</style></head><body>
<div class="title-block syllabus">
<p class="eyebrow">Course syllabus &middot; {CFG['term']}</p>
<h1>{CFG['code']}: {CFG['title']}</h1>
<p class="byline">Professor Sarah Bauerle Danzman</p>
<p class="subtitle">Hamilton Lugar School of Global and International Studies &middot; Indiana University Bloomington</p>
</div>
<div class="glance"><p class="glance-head">Course at a glance</p><table class="glance-table">{rows}</table></div>
<p class="living"><em>This syllabus is a living document. The schedule and assigned readings are subject to change; the most current version always lives on the course site. This PDF is a snapshot of the syllabus, assignments, and schedule.</em></p>
{(t / 'body.html').read_text()}
</body></html>"""
        (t / "print.html").write_text(page)
        from playwright.sync_api import sync_playwright
        foot = (f"<div style=\"width:100%; font-family:'Open Sans',Arial,sans-serif; font-size:7.5pt; color:#393939;"
                f" padding:0 0.85in; display:flex; justify-content:space-between;\">"
                f"<span>{CFG['code']} &middot; {CFG['term']}</span><span><span class='pageNumber'></span> of <span class='totalPages'></span></span></div>")
        with sync_playwright() as p:
            import os
            exe = os.environ.get("CHROME_PATH")  # optional: use an installed Chrome instead of Playwright's
            b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch(); pg = b.new_page()
            pg.goto((t / "print.html").as_uri(), wait_until="networkidle")
            pg.pdf(path=str(out_pdf), format="Letter", print_background=True,
                   display_header_footer=True, header_template="<div style='display:none'></div>",
                   footer_template=foot,
                   margin={"top": "0.8in", "bottom": "0.75in", "left": "0.85in", "right": "0.85in"})
            b.close()
    import shutil
    (HERE / "files").mkdir(exist_ok=True)
    shutil.copy2(out_pdf, HERE / "files" / out_pdf.name)
    print("wrote", out_pdf.relative_to(HERE), "and files/" + out_pdf.name)
    print("wrote", out_canvas.relative_to(HERE)); print("wrote", out_docx.relative_to(HERE))


if __name__ == "__main__":
    sys.exit(main())
