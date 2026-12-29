# Sarah Kim

Sarah Kim’s pre-PA portfolio introduces her at the University of Oklahoma and separates club leadership from clinical and pharmacy experience.

```text
Markdown + images + page template → build.py → static site → GitHub Pages
```

## Layout

| Directory | Purpose |
| --- | --- |
| `content/` | Homepage and activity pages in Markdown; optional posts in `blog/`. |
| `images/` | Portrait, monogram and other public assets. |
| `templates/` | Shared HTML page layout. |
| `.github/workflows/` | Builds and deploys the site when `main` changes. |
| `_site/` | Generated pages and assets; do not edit these directly. |

## Quick start

With Python 3.13 installed, clone the repository and build the site:

```sh
git clone https://github.com/eddykang06/sarahkim.git
cd sarahkim
python3.13 -m venv .venv
.venv/bin/python -m pip install markdown==3.11.3
.venv/bin/python build.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open `http://127.0.0.1:8000`. Run the build command again after editing the source.

## Edit the portfolio

- `home.md`: the first bio paragraph is the introduction. Add Sarah’s own story below it and confirmed links under `# Links`. Add a genuine résumé PDF as a secondary link, not a tab. A portrait at `images/photo.jpg` replaces the initials illustration.
- `leadership.md` and `experience.md`: start with a page title and a short description. Use `# Section` and `## Role | Dates`; put the club or setting on the next line, followed by a blank line and Sarah’s contribution or reflection. Keep direct care, shadowing and pharmacy work separate.
- `blog/`: posts with filenames starting with `_` stay unpublished.

For optional homepage updates, add `# Updates` with `- Month Year: news` lines. For a projects tab, add `# Projects` with a `## Title` for each project. Its optional bullet fields are `Image`, `Hover`, `Authors`, `Venue`, `Links` and `Description` (for example, `- Image: images/project.jpg`). Use Markdown for links and emphasis. Site settings are at the top of `build.py`.

The builder omits `<!-- commented drafts -->` in the home and activity files. Publish only confirmed details; do not include identifying patient information.
