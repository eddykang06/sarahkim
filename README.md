# sarahkim

Sarah Kim's personal website: https://eddykang.com/sarahkim/

The text lives in `content/` as Markdown: `home.md` (bio, links, updates, projects), `resume.md`, and `blog/` posts.
`python build.py` turns it into the site in `_site/` (needs `pip install markdown`), and every push to `main`
rebuilds and deploys it with GitHub Actions. Settings such as the name, address and tab emoji are at the top of `build.py`.
