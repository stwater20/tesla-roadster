"""Check the twelve static pages, generated translations and sitemap offline."""
import json
import re
import runpy
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent
builder = runpy.run_path(str(ROOT / 'build-i18n.py'))
SITE = builder['SITE'] + '/'
LOCALES = {'zh-Hant': '', 'en': 'en/', 'ja': 'ja/', 'x-default': 'en/'}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = {}
        self.ids = set()
        self.feed(source)
        self.graph = json.loads(re.search(
            r'<script type="application/ld\+json">(.*?)</script>', source, re.S
        )[1])['@graph']

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, attrs['id']
            self.ids.add(attrs['id'])
        self.tags.setdefault(tag, []).append(attrs)


def check():
    sitemap = ET.parse(ROOT / 'sitemap.xml').getroot()
    entries = {node.findtext('{*}loc'): node for node in sitemap}
    assert len(entries) == len(sitemap) == 12
    source = (ROOT / 'index.html').read_text(encoding='utf-8')
    pages = {}
    for lang, prefix in LOCALES.items():
        if lang == 'x-default':
            continue
        for suffix in ('', 'guide.html', 'chill.html', 'night.html'):
            url = SITE + prefix + suffix
            html = (ROOT / prefix / (suffix or 'index.html')).read_text(encoding='utf-8')
            if prefix and not suffix:
                assert html == builder['build'](source, lang), f'Rebuild {url} with build-i18n.py'
            if suffix == 'chill.html':
                for preset in ('day', 'sunset', 'night'):
                    assert f'href="/{prefix}#chill-{preset}"' in html, url
                    assert f"'#chill-{preset}'" in source, preset
            if suffix == 'night.html':
                assert html == builder['night']['build'](lang, builder['SITE']), f'Rebuild {url} with build-i18n.py'
                assert all(f'id="ring{i}"' in html for i in range(1,9))
                assert f'href="/{prefix}#night"' in html
            page = pages[url] = Page(html)
            assert page.tags['html'][0]['lang'] == lang, url
            assert len(page.tags['h1']) == len(page.tags['title']) == 1, url
            meta = {m.get('name') or m.get('property'): m.get('content') for m in page.tags['meta']}
            assert meta['description'] and meta['og:url'] == url, url
            assert 'noindex' not in meta['robots'], url
            assert (ROOT / urlsplit(meta['og:image']).path.lstrip('/')).is_file(), url
            links = page.tags['link']
            assert [a['href'] for a in links if a['rel'] == 'canonical'] == [url], url
            expected = {key: SITE + path + suffix for key, path in LOCALES.items()}
            for group in (links, [a.attrib for a in entries[url].findall('{*}link')]):
                assert {a['hreflang']: a['href'] for a in group if a['rel'] == 'alternate'} == expected, url
            entity = page.graph[0]
            assert entity['dateModified'] == entries[url].findtext('{*}lastmod'), url
            if suffix:
                assert entity['about']['@id'] == SITE + prefix + '#game', url
            else:
                assert entity['@id'] == url + '#game' and 'VideoGame' in entity['@type'], url
                articles = {url + name for name in ('guide.html', 'night.html', 'chill.html')}
                assert {a['url'] for a in entity['subjectOf']} == articles, url
                assert articles <= {urljoin(url, a['href']) for a in page.tags['a']}, url
                assert all((ROOT / urlsplit(src).path.lstrip('/')).is_file() for src in entity['screenshot'])
                for script in ('night.js', 'harbor.js', 'pavement.js', 'roadster.js'):
                    assert f"from '{'../' if prefix else './'}{script}'" in html and (ROOT / script).is_file()
                for asset in ('harbor.jpg','harbor-day.jpg','harbor-sunset.jpg','asphalt.jpg'):
                    assert (ROOT / asset).is_file(), asset

    for url, page in pages.items():
        for link in page.tags['a']:
            dest = urljoin(url, link['href'])
            if not dest.startswith(SITE):
                continue
            path, _, fragment = dest.partition('#')
            assert path in pages, (url, dest)
            if fragment in ('chill-day', 'chill-sunset', 'chill-night'):
                fragment = 'chillBtn'
            if fragment in ('sprint', 'chill', 'night') and path.endswith('/'):
                fragment += 'Btn'  # mode selector handled by the game
            assert not fragment or fragment in pages[path].ids, (url, dest)
    print(f'Passed checks for {len(pages)} pages and sitemap.xml')


if __name__ == '__main__':
    check()
