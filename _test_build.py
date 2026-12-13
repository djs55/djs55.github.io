"""Exercise the site builder without writing to the site."""
import tempfile
import unittest
from pathlib import Path
from shutil import copytree
from unittest.mock import patch
from xml.etree import ElementTree

import _build as build


class SiteTests(unittest.TestCase):
    def test_one_new_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = copytree(build.SRC, Path(tmp) / '_src')
            (src / 'posts/example.html').write_text('''date = "2099-01-01"
title = "A & B"
summary = "A <strong>short</strong> summary."
---
<h2>Setup</h2>
<h2 id="custom">Using <code>example</code></h2>
''')
            with patch.object(build, 'SRC', src):
                output = build.build()
                self.assertEqual(output, build.build())
        for filename in ('index.html', 'blog.html'):
            self.assertIn('href="/blog/example/"', output[filename])
            self.assertIn('A &amp; B', output[filename])
        self.assertIn('href="#s0">Setup</a>', output['blog/example/index.html'])
        self.assertIn('href="#custom">Using example</a>', output['blog/example/index.html'])
        item = ElementTree.fromstring(output['feed.xml']).find('channel/item')
        self.assertEqual(item.findtext('guid'), 'https://dave.recoil.org/blog/example/')
        self.assertEqual(item.findtext('description'), 'A short summary.')
        self.assertEqual(item.findtext('title'), 'A & B')

    def test_archive_and_feed(self):
        pages = build.build()
        items = ElementTree.fromstring(pages['feed.xml']).findall('channel/item')
        self.assertEqual(len(items), pages['blog.html'].count('class="entry"'))
        self.assertEqual(pages['index.html'].split('id="writing"')[1].split('</section>')[0].count('class="row"'), 3)
        self.assertEqual(len(items), len({item.findtext('guid') for item in items}))
        for name, html in pages.items():
            if name.endswith('.html'):
                self.assertEqual(html.count('id="theme"'), 1, name)
                self.assertIn('href="/blog.html"', html, name)


if __name__ == '__main__':
    unittest.main()
