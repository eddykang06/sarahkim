"""Build the website from Markdown.

    content/home.md       -> index.html (bio, links, optional updates) and, if it has a
                             `# Projects` section, projects.html
    content/resume.md     -> resume.html (only if the file exists)
    content/blog/*.md     -> blog/<name>.html (linked as blog/<name>) and the list on blog/index.html
                             (the blog tab appears once there is a published post)

Output goes to _site/. Run `python build.py` (needs `pip install markdown`).
The site is served at SITE below; every link inside it is relative, so it works under /sarahkim/.
"""

import datetime
import html
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
OUT = ROOT / "_site"

# ---------- settings ----------

NAME = "Sarah Kim"                                     # top bar, page titles, bolded in project author lists
SITE = "https://eddykang.com/sarahkim/"                # public address, used for canonical links
DESCRIPTION = "Sarah Kim's personal website."          # search-result snippet for the homepage
FAVICON = "✨"                                          # emoji shown in the browser tab
PHOTO = "images/photo.jpg"                             # homepage photo; a placeholder is shown until it exists

# Free visitor analytics from GoatCounter (https://www.goatcounter.com).
# Set to the site code you registered there; "" turns analytics off.
GOATCOUNTER = ""


def fail(msg):
    raise SystemExit(f"Build failed: {msg}")


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def inline(text):
    """Markdown for a single line or paragraph, without the surrounding <p>."""
    out = markdown.markdown(text.strip())
    return re.sub(r"^<p>(.*)</p>$", r"\1", out, flags=re.S)


def sections(text, marker):
    """Split text on headings that start with `marker` ('# ' or '## ')."""
    parts, name = {}, None
    for line in text.split("\n"):
        if line.startswith(marker):
            name = line[len(marker):].strip()
            parts[name] = []
        elif name is not None:
            parts[name].append(line)
    return {k: "\n".join(v).strip() for k, v in parts.items()}


def bullets(text):
    return [line[2:].strip() for line in text.split("\n") if line.startswith("- ")]


def labeled(items):
    fields = {}
    for item in items:
        label, _, value = item.partition(":")
        fields[label.strip().lower()] = value.strip()
    return fields


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)  # comments are notes, never shown


# ---------- page shell ----------

def analytics():
    """GoatCounter tag. Visit the site with #toggle-goatcounter to stop counting your own browser."""
    if not GOATCOUNTER:
        return ""
    return f"""    <script>
      if (location.hash === '#toggle-goatcounter') {{
        if (localStorage.getItem('skipgc') === 't') {{
          localStorage.removeItem('skipgc');
          alert('GoatCounter will now count visits from this browser.');
        }} else {{
          localStorage.setItem('skipgc', 't');
          alert('GoatCounter will now ignore visits from this browser.');
        }}
      }}
      if (localStorage.getItem('skipgc') === 't') window.goatcounter = {{no_onload: true}};
    </script>
    <script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
"""


def favicon():
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>{FAVICON}</text></svg>"
    return f'    <link rel="icon" href="data:image/svg+xml,{svg}">\n'


NAV = []  # filled in by the build: (tab name, link), only for pages that exist


def topbar(current="", root=""):
    """The bar at the top of every page: the name (links home) on the left, the page tabs on the right.
    `root` is the path back to the site root ("../" from the blog)."""
    tabs = "".join(
        f'          <a href="{root}{href}"' + (' aria-current="page"' if name == current else "") + f">{name}</a>\n"
        for name, href in NAV
    )
    return (f'      <header class="topbar">\n        <a class="topbar-name" href="{root or "./"}">{NAME}</a>\n'
            f'        <nav class="topbar-nav">\n{tabs}        </nav>\n      </header>\n')


def page(file, content, title="", description="", current="", head=""):
    """Write one page: templates/base.html around `content`. `file` is relative to _site/."""
    root = "../" * file.count("/")
    path = file.removesuffix("index.html").removesuffix(".html")
    full_title = f"{title} - {NAME}" if title else NAME
    out = read(TEMPLATES / "base.html")
    for key, value in {
        "title": html.escape(full_title), "name": html.escape(NAME),
        "description": html.escape(description or DESCRIPTION), "canonical": SITE + path,
        "root": root, "favicon": favicon(), "head": head, "analytics": analytics(),
        "nav": topbar(current, root), "content": content,
    }.items():
        out = out.replace("{{" + key + "}}", value)
    (OUT / file).parent.mkdir(parents=True, exist_ok=True)
    (OUT / file).write_text(out, encoding="utf-8")


# ---------- homepage and projects ----------

def author(name):
    """One author on a card: NAME is bolded; a trailing `*` (equal contribution) stays a literal asterisk."""
    star = "&#42;" if name.endswith("*") else ""  # an entity, so markdown doesn't read it as emphasis
    name = name.rstrip("*").strip()
    return (f"<strong>{name}</strong>" if name == NAME else name) + star


def hover(src):
    """The thumbnail's hover layer (`Hover:`): a muted looping video (played on hover by the page script) or an image."""
    src = html.escape(src)
    if src.endswith((".mp4", ".webm")):
        inner = f'<video src="{src}" muted loop playsinline preload="metadata"></video>'
    else:
        inner = f'<img src="{src}" alt="" width="160" height="160">'
    return f'            <div class="two">{inner}</div>\n'


def cards(text):
    """Render each `## Title` entry (with Authors/Venue/Links/... bullets) as a card."""
    out = ""
    for title, body in sections(text, "## ").items():
        f = labeled(bullets(body))
        names = [x.strip() for x in f.get("authors", "").split(",") if x.strip()]
        authors = ", ".join(author(a) for a in names)
        venue, _, year = f.get("venue", "").rpartition(", ")
        venue_html = f"<em>{inline(venue)}</em>, {year}" if venue else inline(year)
        image = f.get("image") or "images/placeholder.svg"
        out += (
            '      <article class="paper">\n'
            '        <div class="paper-media">\n'
            '          <div class="one">\n'
            f'            <img src="{html.escape(image)}" alt="{html.escape(title)}" width="160" height="160">\n'
            + (hover(f["hover"]) if f.get("hover") else "")
            + "          </div>\n"
            "        </div>\n"
            '        <div class="paper-info">\n'
            f'          <span class="papertitle">{inline(title)}</span>\n'
        )
        if authors:
            out += f'          <div class="paper-authors">{inline(authors)}</div>\n'
        if venue_html:
            out += f'          <div class="paper-venue">{venue_html}</div>\n'
        found = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", f.get("links", ""))
        anchors = [f'<a href="{html.escape(u)}">{html.escape(n)}</a>' for n, u in found]
        if anchors:
            out += f'          <div class="paper-links">{" / ".join(anchors)}</div>\n'
        if f.get("description"):
            out += f'          <p class="paper-desc">{inline(f["description"])}</p>\n'
        out += "        </div>\n      </article>\n"
    return out


def build_home(home):
    for name in ["Bio", "Links"]:
        if name not in home:
            fail(f'content/home.md is missing the "# {name}" heading')

    bio = ""
    for para in home["Bio"].split("\n\n"):
        lines = inline(para).split("\n")
        bio += "          <p>\n" + "".join(f"            {l.strip()}\n" for l in lines) + "          </p>\n"

    items = [inline(item) for item in bullets(home["Links"])]
    links = "".join(f"            {link}{' &nbsp;/&nbsp;' if i < len(items) - 1 else ''}\n" for i, link in enumerate(items))

    photo = PHOTO if (ROOT / PHOTO).exists() else "images/placeholder.svg"
    content = (
        '      <header class="bio">\n        <div class="bio-text">\n'
        f'{bio}          <p class="bio-links">\n{links}          </p>\n        </div>\n'
        '        <div class="bio-photo">\n'
        f'          <a href="{photo}"><img src="{photo}" alt="{html.escape(NAME)}"></a>\n'
        "        </div>\n      </header>\n\n"
    )

    # optional `# Updates`: `- Month Year: what happened` lines
    news = ""
    for item in bullets(home.get("Updates", "")):
        date, _, text = item.partition(":")
        news += (
            '          <div class="news-item">\n'
            f'            <span class="news-date">{html.escape(date.strip())}</span>\n'
            f'            <span class="news-text">{inline(text)}</span>\n'
            "          </div>\n"
        )
    if news:
        content += ('      <section class="news">\n        <h2>Updates</h2>\n'
                    f'        <div class="news-list">\n{news}        </div>\n      </section>\n\n')

    page("index.html", content)


def build_projects(home):
    content = (
        '      <section class="section-header">\n        <h2>Projects</h2>\n      </section>\n\n'
        f'      <section class="papers">\n{cards(home["Projects"])}      </section>\n\n'
    )
    page("projects.html", content, "Projects", f"Projects by {NAME}.", "projects")


# ---------- resume ----------

def build_resume(text):
    """content/resume.md -> resume.html: `# Section`, then `## Title | Dates` entries (see the note in that file)."""
    intro, _, rest = ("\n" + text).partition("\n# ")
    out = (f'      <section class="section-header resume-intro">\n'
           f'        {markdown.markdown(intro.strip())}\n      </section>\n\n') if intro.strip() else ""

    for name, body in sections("# " + rest, "# ").items() if rest else []:
        preamble, _, entries = ("\n" + body).partition("\n## ")
        out += f'      <section class="section-header resume-section">\n        <h2>{inline(name)}</h2>\n'
        if preamble.strip():
            out += f'        <div class="resume-text">{markdown.markdown(preamble.strip())}</div>\n'
        for title, entry in (sections("## " + entries, "## ").items() if entries else []):
            what, _, when = title.partition("|")
            out += ('        <div class="resume-entry">\n'
                    '          <div class="resume-head">'
                    f'<span class="resume-title">{inline(what)}</span>'
                    + (f'<span class="resume-when">{inline(when)}</span>' if when.strip() else "")
                    + "</div>\n")
            if entry.strip():
                # the first line (role or degree) is its own paragraph, shown in italics
                first, _, more = entry.strip().partition("\n")
                body_md = first + ("\n\n" + more.strip("\n") if more.strip() else "")
                body_md = re.sub(r"^([^-\n].*)\n(?=- )", r"\1\n\n", body_md, flags=re.M)
                out += f'          <div class="resume-body">{markdown.markdown(body_md)}</div>\n'
            out += "        </div>\n"
        out += "      </section>\n\n"

    page("resume.html", out, "Resume", f"Resume of {NAME}.", "resume")


# ---------- blog ----------

MATH = re.compile(r"\$\$.+?\$\$|(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$", re.S)

KATEX = """    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/katex.min.css">
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/katex.min.js"></script>
    <script defer src="https://cdn.jsdelivr.net/npm/katex@0.19.1/dist/contrib/auto-render.min.js"
      onload="renderMathInElement(document.body, {delimiters: [{left: '$$', right: '$$', display: true}, {left: '$', right: '$', display: false}], throwOnError: false});"></script>
"""


def render_post(text):
    """Markdown to HTML, leaving $...$ and $$...$$ untouched for KaTeX."""
    saved = []

    def stash(m):
        saved.append(m.group(0))
        return f"MATHPLACEHOLDER{len(saved) - 1}X"

    body = markdown.markdown(MATH.sub(stash, text), extensions=["fenced_code", "tables"])
    return re.sub(r"MATHPLACEHOLDER(\d+)X", lambda m: html.escape(saved[int(m.group(1))], quote=False), body)


def parse_post(path):
    text = read(path)
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        fail(f"{path.name} needs a header with title and date (see content/blog/_example.md)")
    meta = dict(line.split(":", 1) for line in m.group(1).split("\n") if ":" in line)
    meta = {k.strip().lower(): v.strip() for k, v in meta.items()}
    if "title" not in meta or "date" not in meta:
        fail(f"{path.name} needs both 'title:' and 'date:' in its header")
    try:
        date = datetime.date.fromisoformat(meta["date"])
    except ValueError:
        fail(f"{path.name}: date must look like 2026-11-21")
    return {"slug": path.stem, "title": meta["title"], "date": date, "body": m.group(2)}


def build_blog(posts):
    for p in posts:
        d = p["date"]
        content = ('      <article class="section-header">\n'
                   f'        <h2>{html.escape(p["title"])}</h2>\n'
                   f'        <p>{d:%m.%d.%y}</p>\n{render_post(p["body"])}\n      </article>\n\n')
        page(f"blog/{p['slug']}.html", content, html.escape(p["title"]), current="blog", head=KATEX)

    listing = "".join(
        f'        <p>{p["date"]:%b %Y} &nbsp;/&nbsp; <a href="{p["slug"]}">{html.escape(p["title"])}</a></p>\n'
        for p in posts
    )
    page("blog/index.html", f'      <section class="section-header">\n        <h2>Blog</h2>\n{listing}      </section>\n\n',
         "Blog", current="blog")

    # images and other files saved next to posts
    for f in (CONTENT / "blog").iterdir():
        if f.is_file() and f.suffix != ".md":
            shutil.copy(f, OUT / "blog" / f.name)


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy(ROOT / "stylesheet.css", OUT)
    shutil.copytree(ROOT / "images", OUT / "images")

    home = sections(strip_comments(read(CONTENT / "home.md")), "# ")
    resume = CONTENT / "resume.md"
    resume = strip_comments(read(resume)) if resume.exists() else ""
    posts = sorted(
        (parse_post(p) for p in (CONTENT / "blog").glob("*.md") if not p.name.startswith("_")),
        key=lambda p: p["date"], reverse=True,
    )

    # tabs only for pages that have something on them (links leave off ".html": GitHub Pages adds it)
    if home.get("Projects"):
        NAV.append(("projects", "projects"))
    if resume.strip():
        NAV.append(("resume", "resume"))
    if posts:
        NAV.append(("blog", "blog/"))

    build_home(home)
    if home.get("Projects"):
        build_projects(home)
    if resume.strip():
        build_resume(resume)
    if posts:
        build_blog(posts)
    print(f"Built site in {OUT}")
