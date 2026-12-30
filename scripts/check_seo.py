"""Check the public search and sharing metadata in a VitePress build offline."""

from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'docs/.vitepress/dist'
ORIGIN = 'https://rpi-docs.bigfisharc.cn'


class Head(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.file = path
        self.values = {}
        self.capture = None
        self.feed(path.read_text(encoding='utf-8').split('</head>', 1)[0])

    def add(self, key, value):
        if key in self.values:
            raise ValueError(f'{self.file}: duplicate {key}')
        self.values[key] = value

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title' or (tag == 'script' and attrs.get('type') == 'application/ld+json'):
            self.capture = tag
        elif tag == 'meta':
            key = attrs.get('property') or attrs.get('name')
            if key in ('robots', 'description', 'og:url', 'og:image', 'og:description', 'twitter:card'):
                self.add(key, attrs['content'])
        elif tag == 'link' and attrs.get('rel') in ('alternate', 'canonical'):
            self.add(attrs.get('hreflang', attrs['rel']), attrs['href'])

    def handle_data(self, data):
        if self.capture:
            self.add(self.capture, data)

    def handle_endtag(self, tag):
        if tag == self.capture:
            self.capture = None


def check():
    pages = {}
    for file in ROOT.rglob('*.html'):
        path = '/' + file.relative_to(ROOT).as_posix()
        assert not path.endswith('.draft.html'), path
        meta = Head(file).values
        if path == '/404.html' or '/blog/materials/' in path or path.endswith('/rpi/remote.html'):
            assert 'noindex' in meta.get('robots', ''), path
        if 'noindex' in meta.get('robots', ''):
            assert 'canonical' not in meta, path
            continue
        url = ORIGIN + re.sub(r'/index\.html$', '/', path)
        assert meta['canonical'] == meta['og:url'] == url, path
        assert meta['title'] and meta['description'] == meta['og:description'] and meta['description'], path
        assert meta['twitter:card'] == 'summary_large_image', path
        assert meta['og:image'].startswith(ORIGIN + '/images/'), path
        assert (ROOT / meta['og:image'][len(ORIGIN) + 1:]).is_file(), path
        graph = json.loads(meta['script'])['@graph']
        assert graph[1]['url'] == url and graph[1]['description'] == meta['description'], path
        assert graph[1]['inLanguage'] == ('en-US' if path.startswith('/en/') else 'zh-CN'), path
        if '/blog/posts/' in path:
            assert graph[1]['@type'] == 'BlogPosting', path
            date.fromisoformat(graph[1]['datePublished'])
        if path not in ('/index.html', '/en/index.html'):
            assert graph[-1]['itemListElement'][-1]['item'] == url, path
        pages[url] = meta

    sitemap = ET.parse(ROOT / 'sitemap.xml').getroot()
    urls = [entry.findtext('{*}loc') for entry in sitemap]
    assert len(urls) == len(pages) and set(urls) == pages.keys(), 'Sitemap and HTML disagree'
    for entry, url in zip(sitemap, urls):
        zh = ORIGIN + re.sub('^/en/', '/', url[len(ORIGIN):])
        en = ORIGIN + '/en' + zh[len(ORIGIN):]
        expected = {'zh-CN': zh, 'en-US': en, 'x-default': zh} if zh in pages and en in pages else {}
        alternates = {link.get('hreflang'): link.get('href') for link in entry.findall('{*}link')}
        assert alternates == expected, url
        assert {k: v for k, v in pages[url].items() if k in ('zh-CN', 'en-US', 'x-default')} == expected, url
    for field in ('title', 'description'):
        seen = {}
        for url, meta in pages.items():
            value = meta[field]
            assert value not in seen, f'Duplicate {field} on {seen.get(value)} and {url}'
            seen[value] = url
    assert f'Sitemap: {ORIGIN}/sitemap.xml' in (ROOT / 'robots.txt').read_text()
    guides = re.findall(r'^- \[.+?\]\(([^)]+)\)', (ROOT / 'llms.txt').read_text(), re.M)
    assert {ORIGIN + '/', ORIGIN + '/en/'} <= set(guides) <= pages.keys(), 'Invalid llms.txt links'
    print(f'SEO checks passed for {len(pages)} canonical URLs and {len(guides)} guide links')


if __name__ == '__main__':
    check()
