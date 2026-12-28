# leonardocastaneda.com

Leo Castañeda's website. GitHub Pages serves the `docs/` folder at
https://leonardocastaneda.com

## Editing
- `content.json`: every page (headings, text, images, videos, backgrounds)
- `cv.txt`: the CV, one line per entry; a blank line adds space;
  links are written as [label](https://...) or [label](page.html)
- `style.css`: the shared look (menu bar, spacing, phone layout)
- `knarfart.woff2` / `knarfart.ttf`: Knarf Art Font for the web
- `docs/images/`: every image the site uses

After editing, run `python build.py`. It rewrites the pages in `docs/`,
then commit and push. Page names match the old Muse site, so old links
like about.html keep working.

## Search engines
`seo.json` holds each page's title and description, plus the text for images. A new page needs an entry there or the build stops. `sitemap.xml`, `robots.txt` and `404.html` are written by the build.
