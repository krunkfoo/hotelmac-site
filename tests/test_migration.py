#!/usr/bin/env python3
"""No-network checks for the preview/production crawler setup and redirects.
Run:  python3 tests/test_migration.py   (or python3 -m unittest discover tests)
"""
import csv, os, re, sys, tempfile, unittest, shutil
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import postprocess as pp

ORIGIN = pp.PROD_ORIGIN


class Meta(HTMLParser):
    def __init__(s):
        super().__init__(); s.robots = []; s.canon = []; s.links = []; s.srcs = []; s.ids = set()
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'meta' and (a.get('name') or '').lower() == 'robots': s.robots.append(a.get('content', ''))
        if t == 'link' and a.get('rel') == 'canonical': s.canon.append(a.get('href'))
        if t == 'a' and a.get('href'): s.links.append(a['href'])
        if t in ('img', 'script', 'link') and (a.get('src') or a.get('href')): s.srcs.append(a.get('src') or a.get('href'))
        if 'id' in a: s.ids.add(a['id'])


def pages(root):
    out = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            if f.endswith('.html'):
                p = os.path.join(r, f); rel = os.path.relpath(p, root)
                m = Meta()
                with open(p, encoding='utf-8') as fh: m.feed(fh.read())
                out[rel] = (p, m)
    return out


def url_to_file(root, path):
    path = path.split('#')[0].split('?')[0]
    cands = [path.lstrip('/')] if not path.endswith('/') else [path.lstrip('/') + 'index.html']
    if not path.endswith('/'): cands.append(path.lstrip('/') + '/index.html')
    for c in cands:
        if os.path.isfile(os.path.join(root, c)): return c
    return None


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.prod = os.path.join(cls.tmp, 'prod')
        pp.process('production', cls.prod)
        cls.prev = os.path.join(cls.tmp, 'prev')
        shutil.copytree(pp.SRC, cls.prev)
        pp.process('preview', cls.prev)
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)


class TestProduction(Base):
    def test_no_noindex_except_404(self):
        for rel, (p, m) in pages(self.prod).items():
            if rel == '404.html':
                self.assertTrue(any('noindex' in r for r in m.robots), '404 must be noindex')
            else:
                self.assertEqual(m.robots, [], f'{rel} has robots meta in production')
        self.assertNotIn('noindex', open(os.path.join(self.prod, 'sitemap.xml')).read())

    def test_no_html_comments_or_verify_in_production(self):
        for rel, (p, _) in pages(self.prod).items():
            t = open(p, encoding='utf-8').read()
            self.assertNotIn('<!--', t, rel)
            self.assertNotIn('VERIFY', t, rel)

    def test_preview_keeps_verify_comments(self):
        allt = ''.join(open(p, encoding='utf-8').read() for p, _ in pages(self.prev).values())
        self.assertIn('<!-- VERIFY:', allt)

    def test_robots_txt_permissive(self):
        t = open(os.path.join(self.prod, 'robots.txt')).read()
        self.assertIn('Allow: /', t); self.assertNotRegex(t, r'(?m)^Disallow:\s*/\s*$')
        self.assertIn(f'Sitemap: {ORIGIN}/sitemap.xml', t)

    def test_canonicals_self_reference_www_https(self):
        for rel, (p, m) in pages(self.prod).items():
            if rel == '404.html':
                self.assertEqual(m.canon, []); continue
            self.assertEqual(m.canon, [ORIGIN + pp.page_url_path(rel)], rel)

    def test_sitemap_urls_exist_and_complete(self):
        locs = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(self.prod, 'sitemap.xml')).read())
        self.assertGreaterEqual(len(locs), 30)
        self.assertEqual(len(locs), len(set(locs)))
        for l in locs:
            self.assertTrue(l.startswith(ORIGIN + '/'), l)
            self.assertIsNotNone(url_to_file(self.prod, l[len(ORIGIN):]), f'missing file for {l}')
        indexable = {ORIGIN + pp.page_url_path(r) for r in pages(self.prod) if r != '404.html'}
        self.assertEqual(indexable, set(locs))

    def test_internal_links_resolve(self):
        bad = []
        for rel, (p, m) in pages(self.prod).items():
            for h in m.links + m.srcs:
                if re.match(r'^(https?:|mailto:|tel:|sms:|#|data:|javascript:|//)', h) or not h.startswith('/'): continue
                if not url_to_file(self.prod, h): bad.append((rel, h))
        self.assertEqual(bad, [])

    def test_no_staging_hosts(self):
        for r, _, fs in os.walk(self.prod):
            for f in fs:
                if f.endswith(('.html', '.xml', '.txt', '.js', '.css', '.json')):
                    t = open(os.path.join(r, f), encoding='utf-8', errors='ignore').read()
                    self.assertNotRegex(t, r'onrender\.com', os.path.join(r, f))

    def test_production_does_not_touch_site_dir(self):
        self.assertIn('noindex, nofollow', open(os.path.join(pp.SRC, 'index.html')).read())


class TestPreview(Base):
    def test_preview_everywhere_noindex(self):
        for rel, (p, m) in pages(self.prev).items():
            self.assertEqual(m.robots, ['noindex, nofollow'], rel)
        self.assertEqual(open(os.path.join(self.prev, 'robots.txt')).read(), 'User-agent: *\nDisallow: /\n')

    def test_committed_site_is_preview_safe(self):
        for rel, (p, m) in pages(pp.SRC).items():
            self.assertEqual(m.robots, ['noindex, nofollow'], f'site/{rel}')
        self.assertEqual(open(os.path.join(pp.SRC, 'robots.txt')).read(), 'User-agent: *\nDisallow: /\n')

    def test_default_env_is_preview(self):
        old = os.environ.pop('SITE_ENV', None)
        try:
            self.assertEqual(pp.resolve_env(), 'preview')
            for bad in ('prod', 'Production ', '', 'live', 'staging'):
                os.environ['SITE_ENV'] = bad
                self.assertEqual(pp.resolve_env(), 'production' if bad.strip().lower() == 'production' else 'preview', bad)
        finally:
            os.environ.pop('SITE_ENV', None)
            if old: os.environ['SITE_ENV'] = old

    def test_preview_processing_idempotent(self):
        before = open(os.path.join(self.prev, 'index.html')).read()
        pp.process('preview', self.prev)
        self.assertEqual(before, open(os.path.join(self.prev, 'index.html')).read())


class TestRedirects(Base):
    def rules(self):
        return [r for r in pp.load_rules() if r['type'] == 'path']

    def test_all_rules_one_hop_to_existing_page(self):
        src = {r['source'] for r in self.rules()}
        for r in self.rules():
            d = r['destination']
            self.assertEqual(r['status'], '301')
            self.assertTrue(d.startswith('/') and '://' not in d, d)
            self.assertIsNotNone(url_to_file(self.prod, d), f'{r["source"]} -> {d} missing in production output')
            self.assertNotIn(d, src, f'chain: {r["source"]} -> {d} is itself a redirect source')
            self.assertNotEqual(d, r['source'], 'self redirect')

    def test_no_loops_no_duplicate_sources_no_blanket(self):
        srcs = [r['source'] for r in self.rules()]
        self.assertEqual(len(srcs), len(set(srcs)), 'duplicate source')
        m = {r['source']: r['destination'] for r in self.rules()}
        for s in m:
            seen, cur = set(), s
            while cur in m:
                self.assertNotIn(cur, seen, f'loop at {s}'); seen.add(cur); cur = m[cur]
            self.assertLessEqual(len(seen), 1, f'chain from {s}')
        home = [s for s, d in m.items() if d == '/' and s.startswith('/page/')]
        nonpage_to_home = [s for s, d in m.items() if d == '/' and not s.startswith('/page/') and s != '/index.html']
        self.assertEqual(nonpage_to_home, [], 'only /page/N/ (proven homepage duplicates) may target /')

    def test_enabled_sources_have_no_static_file(self):
        # Render ignores rules where a file exists at the source path, so such rules must not be "enabled".
        for r in self.rules():
            if r['source'].endswith('/'):
                exists = os.path.isfile(os.path.join(self.prod, r['source'].lstrip('/'), 'index.html'))
            else:
                exists = os.path.isfile(os.path.join(self.prod, r['source'].lstrip('/')))
            if exists:
                self.assertNotEqual(r['enabled'], 'yes', f'{r["source"]} has a static file; cannot be enabled')
            if r['enabled'] == 'yes':
                self.assertFalse(exists)

    def test_host_rules_documented(self):
        hosts = [r for r in pp.load_rules() if r['type'] == 'host']
        self.assertTrue(hosts and all(r['enabled'] == 'handled-by-render' for r in hosts))

    def test_render_routes_snippet_matches_enabled(self):
        snip = pp.render_routes()
        en = [r['source'] for r in self.rules() if r['enabled'] == 'yes']
        got = re.findall(r'(?m)^    source: (.+)$', snip)
        self.assertEqual(en, got)


if __name__ == '__main__':
    unittest.main(verbosity=2)
