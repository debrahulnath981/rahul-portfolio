"""Check generated routes, internal links and private/public discovery settings."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist' / 'client'
PROJECTS = json.loads((ROOT / 'content' / 'portfolio.json').read_text(encoding='utf-8'))['projects']
ROUTES = ['/', '/projects/', '/about/', '/contact/', '/credentials/', '/resume/'] + [f'/projects/{p["slug"]}/' for p in PROJECTS]
SITEMAP = DIST / 'sitemap.xml'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.headings = []
        self.meta = {}
        self.canonical = None
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'body':
            self.site_root = attrs['data-site-root']
        if 'id' in attrs:
            assert attrs['id'] not in self.ids, f"Duplicate id {attrs['id']}"
            self.ids.add(attrs['id'])
        if tag in ('h1', 'h2', 'h3'):
            self.headings.append(tag)
        if tag == 'meta':
            self.meta[attrs.get('name') or attrs.get('property')] = attrs.get('content')
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical = attrs['href']
        if tag in ('a', 'link', 'img', 'iframe') or (tag == 'script' and 'src' in attrs):
            if tag == 'img':
                assert 'alt' in attrs, 'Missing image text alternative'
            self.urls.append(attrs.get('src') or attrs['href'])


pages = {route: Page(DIST / route.lstrip('/') / 'index.html') for route in ROUTES}
pages['/404.html'] = Page(DIST / '404.html')
robots = (DIST / 'robots.txt').read_text(encoding='utf-8').splitlines()
sitemap_urls = []
if SITEMAP.is_file():
    sitemap_namespace = {'sitemap': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    sitemap = ElementTree.parse(SITEMAP)
    sitemap_urls = [element.text for element in sitemap.findall('sitemap:url/sitemap:loc', sitemap_namespace)]
    assert len(sitemap_urls) == len(ROUTES)
    assert 'Disallow: /' not in robots
else:
    assert 'Disallow: /' in robots

site_root = pages['/'].site_root
for route, page in pages.items():
    assert page.headings.count('h1') == 1 and page.headings[0] == 'h1', route
    assert page.meta.get('description'), route
    assert page.meta.get('og:title'), route
    if sitemap_urls and route in ROUTES:
        assert page.meta['robots'].startswith('index, follow'), route
        assert page.canonical in sitemap_urls, route
        assert urlsplit(page.canonical).path == site_root + route.lstrip('/'), route
    else:
        assert page.meta['robots'] == 'noindex, nofollow', route
        assert page.canonical is None, route
    for url in page.urls:
        target = urlsplit(url)
        if target.scheme or target.netloc:
            continue
        path = route
        if target.path:
            assert target.path.startswith(site_root), (route, url)
            path = '/' + target.path.removeprefix(site_root)
        if path in pages:
            assert not target.fragment or target.fragment in pages[path].ids, (route, url)
        else:
            assert (DIST / path.lstrip('/')).is_file(), (route, url)

print(f'Validated {len(ROUTES)} pages, a 404 page, internal links, assets and {"public" if sitemap_urls else "private"} metadata.')
