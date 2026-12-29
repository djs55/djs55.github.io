"""Build the static site from _src with Python 3.11+."""
import argparse
import json
import re
import tomllib
from timeline import build as timeline
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape, unescape
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent
SRC = ROOT / '_src'
SITE = 'https://dave.recoil.org/'


def plain(html):
    return ' '.join(unescape(re.sub(r'<[^>]+>', '', html)).split())


def navigation(current):
    links = (SRC / 'nav.html').read_text().strip()
    if current:
        links = links.replace(f'>{current}</a>', f' aria-current="page">{current}</a>')
    return links


def page(title, body, url, current='', head=''):
    canonical = escape(urljoin(SITE, url))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="Dave Scott">
<link rel="icon" href="/favicon.ico">
<link rel="canonical" href="{canonical}">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:type" content="{'article' if current == 'Writing' and url != '/blog.html' else 'website'}">
<title>{escape(title)}</title>
<link rel="alternate" type="application/rss+xml" href="/feed.xml" title="Dave Scott's Blog">
<link rel="stylesheet" href="/style.css">
<script src="/theme.js"></script>
{head}
</head>
<body>
<a class="skip-link" href="#content">Skip to content</a>
<header>
{navigation(current)}
</header>
{body}
<footer><a href="/">Dave Scott</a><a href="/feed.xml">RSS</a><a href="#">Back to top ↑</a></footer>
</body>
</html>
'''


def article(post, body):
    if 'data-copy=' in body:
        body += '\n<script src="/copy.js" defer></script>'
    contents = []
    ids = set()

    def heading(match):
        attrs, text = match.groups()
        anchor = re.search(r'\bid=["\x27]([^"\x27]+)["\x27]', attrs)
        key = anchor[1] if anchor else f's{len(contents)}'
        if key in ids:
            raise ValueError(f'Duplicate heading id {key} in {post["url"]}')
        ids.add(key)
        contents.append(f'<a href="#{key}">{escape(plain(text))}</a>')
        if not anchor:
            attrs += f' id="{key}"'
        return f'<h2{attrs}>{text}</h2>'

    body = re.sub(r'<h2\b([^>]*)>(.*?)</h2>', heading, body, flags=re.S)
    aside = '<aside><small>On this page</small>' + ''.join(contents) + '</aside>' if contents else ''
    title = post.get('heading', post['title'])
    date = post.get('display_date', post['when'].strftime('%d %B %Y'))
    main = f'''<main id="content" tabindex="-1" class="layout">
{aside}
<article>
<time>{escape(date)} · Dave Scott</time>
<h1>{escape(title)}</h1>
{body}
</article>
</main>'''
    summary = escape(plain(post['summary']))
    head = f'<meta name="description" content="{summary}">\n<meta property="og:description" content="{summary}">\n'
    return page(title + ' · Dave Scott', main, post['url'], 'Writing', head + post.get('head', ''))


def archive(posts):
    years = {}
    for p in posts:
        year = p['when'].year
        years.setdefault(year, []).append(f'''<div class="entry">
<time datetime="{p['date']}">{p['when']:%d %b}</time>
<div><h3><a href="{escape(p['url'])}">{escape(p['title'])}</a>{p.get('suffix','')}</h3>
<p>{p['summary']}</p></div></div>''')
    nav = ''.join(f'<a href="#y{y}">{y}</a>' for y in years)
    sections = []
    for year, entries in years.items():
        rows = '\n'.join(entries)
        sections.append(f'<section id="y{year}"><h2>{year}</h2>\n{rows}\n</section>')
    return f'''<main id="content" tabindex="-1" class="layout archive writing">
<aside><small>By year</small>{nav}</aside>
<div><h1>Writing</h1><a class="subscribe" href="/feed.xml">Subscribe via RSS ↗</a>
{''.join(sections)}
</div></main>'''


def feed(posts):
    # Keep published permalinks as GUIDs.
    items = []
    for p in posts:
        url = escape(urljoin(SITE, p['url']), quote=False)
        title = escape(p.get('rss_title', p['title']), quote=False)
        description = escape(p.get('rss_description', plain(p['summary'])), quote=False)
        items.append(f'''    <item>
      <title>{title}</title>
      <link>{url}</link>
      <guid>{url}</guid>
      <pubDate>{format_datetime(p['when'])}</pubDate>
      <description>{description}</description>
    </item>
''')
    return (SRC / 'feed.xml').read_text().replace('{{items}}', '\n'.join(items))


def output_path(url):
    if not re.fullmatch(r'/(?:[a-zA-Z0-9_-]+/)*(?:[a-zA-Z0-9_-]+/|[a-zA-Z0-9_-]+\.html)', url):
        raise ValueError(f'Invalid local article path: {url}')
    return url[1:] + ('index.html' if url.endswith('/') else '')


def build():
    posts = json.loads((SRC / 'links.json').read_text())
    for path in sorted((SRC / 'posts').glob('*.html')):
        metadata, body = path.read_text().split('\n---\n', 1)
        post = tomllib.loads(metadata)
        post.setdefault('url', f'/blog/{path.stem}/')
        posts.append(dict(post, body=body))
    for p in posts:
        p['when'] = datetime.strptime(p['date'], '%Y-%m-%d').replace(tzinfo=timezone.utc)
    if len({urljoin(SITE, p['url']) for p in posts}) != len(posts):
        raise ValueError('Duplicate post URL')
    posts.sort(key=lambda p: p['when'], reverse=True)
    recent = '\n'.join(
        f'<a class="row" href="{escape(p["url"])}"><time>{p["date"]}</time><span>{escape(p["title"])}</span></a>'
        for p in posts[:5])
    description = 'Dave Scott works on Docker, bringing the benefits of containers to developers everywhere.'
    home_head = (f'<meta name="description" content="{description}">\n'
                 f'<meta property="og:description" content="{description}">')
    home = (SRC / 'index.html').read_text().replace('{{recent}}', recent)
    files = {
        'index.html': page('Dave Scott', home, '/', head=home_head),
        'software.html': page('Software · Dave Scott', (SRC / 'software.html').read_text(), '/software.html', 'Software'),
        'research.html': page('Research · Dave Scott', (SRC / 'research.html').read_text(), '/research.html', 'Research'),
        'blog.html': page('Writing · Dave Scott', archive(posts), '/blog.html', 'Writing'),
        'feed.xml': feed(posts),
        'timeline/index.html': timeline.render_a(timeline.load(), boot=True, title='Dave Scott: Systems timeline'),
    }
    for p in posts:
        if 'body' in p:
            name = output_path(p['url'])
            if name in files:
                raise ValueError(f'Reserved filename {p["url"]}')
            files[name] = article(p, p['body'])
    return files


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='report stale output without writing')
    args = parser.parse_args()
    stale = []
    for name, text in build().items():
        dest = ROOT / name
        if not dest.exists() or dest.read_text() != text:
            if args.check:
                stale.append(name)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(text)
                print(name)
    if stale:
        raise SystemExit('Out of date: ' + ', '.join(stale))
