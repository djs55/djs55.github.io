# Dave Scott's website

This is a static site. GitHub Pages serves the checked-in HTML and RSS.
Rebuild locally with Python 3.11 or later and commit the generated files
alongside the source changes. No third-party packages are required.

```sh
python3 -B _build.py
python3 -B _build.py --check
python3 -B _test_build.py
```

To preview, run `python3 -m http.server 8080 --bind 127.0.0.1` from the
repository root and visit [localhost](http://127.0.0.1:8080/).

## Write an article

Create a file such as `_src/posts/example.html`.

```html
date = "2026-12-12"
title = "Example"
summary = "A short description for the archive and RSS."
---
<p>Opening paragraph.</p>
<h2 id="details">Details</h2>
<p>More text.</p>
```

The header is TOML. Use a quoted ISO date and plain text title. The summary
can contain inline HTML. Write the body in HTML. The build adds the title,
date and contents list from the h2 headings. Explicit IDs keep section links
stable when headings move.

The example generates `blog/example/index.html`. Put images beside that
file and reference them relative to the public page. Set `url` to preserve
an older public path. This URL is also the RSS identifier.

Every post appears in the archive and feed, including future-dated posts.
Keep drafts on a separate branch. The three newest entries appear on the
homepage. The build never deletes files. When removing or renaming an article,
remove its previous output separately.

Existing posts use optional `heading`, `display_date`, `rss_title` and
`rss_description` fields where the original article, listing and feed differ.
Use a multiline `head` field for page-specific styles, scripts or image metadata.

## Other edits

- Edit the homepage, research, software and navigation HTML in `_src/`.
- Edit `_src/links.json` for external articles and standalone experiments.
- Edit `style.css` directly for shared styles.
- Edit `timeline/timeline-source.html` for the systems timeline. The main
  build includes the timeline. Running `make -C timeline` also builds it alone.
- The historical demos and other standalone pages are maintained separately.
