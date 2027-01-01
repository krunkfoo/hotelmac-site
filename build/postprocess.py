#!/usr/bin/env python3
"""Environment-specific post-processing of the generated static site.

The generator (build/build.py) always writes a PREVIEW-SAFE site into site/
(noindex on every page, robots.txt Disallow: /). This script never edits
templates. It reads site/ and writes an environment-specific copy.

Safe default: anything that is not explicitly SITE_ENV=production is preview.

  python3 build/postprocess.py                 # preview (default): normalises site/ in place, idempotent
  SITE_ENV=production python3 build/postprocess.py   # writes dist-production/ (site/ untouched)
  python3 build/postprocess.py --env production --out /tmp/x
  python3 build/postprocess.py render-routes   # print render.yaml routes snippet from docs/migration/redirects.csv
"""
import argparse, csv, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'site')
PROD_DIR = os.path.join(ROOT, 'dist-production')
REDIRECTS_CSV = os.path.join(ROOT, 'docs', 'migration', 'redirects.csv')

PROD_ORIGIN = 'https://www.thehotelmac.com'
NOINDEX_META = '<meta name="robots" content="noindex, nofollow">'
ROBOTS_RE = re.compile(r'[ \t]*<meta\s+name="robots"[^>]*>[ \t]*\n?', re.I)
CANON_RE = re.compile(r'[ \t]*<link\s+rel="canonical"[^>]*>[ \t]*\n?', re.I)
PREVIEW_ROBOTS = 'User-agent: *\nDisallow: /\n'
PROD_ROBOTS = f'User-agent: *\nAllow: /\n\nSitemap: {PROD_ORIGIN}/sitemap.xml\n'
# HTML comments (VERIFY notes etc.) are stripped from production output. Conditional
# comments (<!--[if ...]> / <![endif]-->) are kept; <script>/<style> bodies (JSON-LD, JS) are untouched.
COMMENT_RE = re.compile(r'<!--(?!\[if|<!)(?!\s*\[endif).*?-->[ \t]*\n?', re.S)
PROTECTED_RE = re.compile(r'(<(script|style)\b[^>]*>.*?</\2\s*>)', re.S | re.I)


def strip_comments(html):
    out, pos = [], 0
    for m in PROTECTED_RE.finditer(html):
        out.append(COMMENT_RE.sub('', html[pos:m.start()])); out.append(m.group(0)); pos = m.end()
    out.append(COMMENT_RE.sub('', html[pos:]))
    return ''.join(out)


# Hosts that must never appear in production output.
STAGING_HOST_RE = re.compile(r'[A-Za-z0-9.-]*onrender\.com', re.I)


def resolve_env(cli_env=None):
    env = (cli_env or os.environ.get('SITE_ENV') or 'preview').strip().lower()
    return 'production' if env == 'production' else 'preview'


def page_url_path(rel):
    """site-relative file path -> public URL path."""
    rel = rel.replace(os.sep, '/')
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


def is_404(rel):
    return rel == '404.html'


def to_preview_html(html):
    html = ROBOTS_RE.sub('', html)
    return _insert_robots(html)


def _insert_robots(html):
    # insert directly before the canonical link when present, else before </head>
    if CANON_RE.search(html):
        return CANON_RE.sub(lambda m: NOINDEX_META + '\n' + m.group(0), html, count=1)
    return html.replace('</head>', NOINDEX_META + '\n</head>', 1)


def to_production_html(html, rel):
    html = strip_comments(html)
    html = ROBOTS_RE.sub('', html)
    html = STAGING_HOST_RE.sub(lambda m: PROD_ORIGIN.split('//')[1], html)
    if is_404(rel):
        # error page: noindex, and no canonical (it is not a real URL)
        html = CANON_RE.sub('', html)
        html = html.replace('</head>', '<meta name="robots" content="noindex, follow">\n</head>', 1)
        return html
    canon = f'<link rel="canonical" href="{PROD_ORIGIN}{page_url_path(rel)}">'
    if CANON_RE.search(html):
        html = CANON_RE.sub(canon + '\n', html, count=1)
    else:
        html = html.replace('</head>', canon + '\n</head>', 1)
    return html


def sitemap_for(out, origin):
    """Sitemap of every indexable page present in out/, keeping lastmod from the source sitemap."""
    lastmod = {}
    sm = os.path.join(SRC, 'sitemap.xml')
    if os.path.exists(sm):
        for loc, lm in re.findall(r'<loc>([^<]*)</loc>(?:<lastmod>([^<]*)</lastmod>)?', open(sm).read()):
            lastmod[re.sub(r'^https?://[^/]+', '', loc)] = lm
    urls = []
    for r, _, fs in os.walk(out):
        for f in fs:
            if f.endswith('.html'):
                rel = os.path.relpath(os.path.join(r, f), out)
                if is_404(rel):
                    continue
                urls.append(page_url_path(rel))
    body = ''
    for u in sorted(urls):
        lm = lastmod.get(u)
        body += f'  <url><loc>{origin}{u}</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + '</url>\n'
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')


def process(env, out):
    in_place = os.path.abspath(out) == os.path.abspath(SRC)
    if not in_place:
        if os.path.exists(out):
            shutil.rmtree(out)
        shutil.copytree(SRC, out)
    count = 0
    for r, _, fs in os.walk(out):
        for f in fs:
            if not f.endswith('.html'):
                continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, out)
            with open(p, encoding='utf-8') as fh: s = fh.read()
            new = to_production_html(s, rel) if env == 'production' else to_preview_html(s)
            if new != s:
                with open(p, 'w', encoding='utf-8') as fh: fh.write(new)
            count += 1
    with open(os.path.join(out, 'robots.txt'), 'w') as fh: fh.write(PROD_ROBOTS if env == 'production' else PREVIEW_ROBOTS)
    if env == 'production':
        with open(os.path.join(out, 'sitemap.xml'), 'w') as fh: fh.write(sitemap_for(out, PROD_ORIGIN))
    return count


def render_routes(csv_path=REDIRECTS_CSV):
    lines = ['# Paste under the service in render.yaml (or enter as Redirect rules in the Render dashboard).',
             '# Render applies a rule only where no static file exists at the source path.',
             'routes:']
    for row in load_rules(csv_path):
        if row['type'] != 'path':
            continue
        entry = [f'  - type: redirect', f'    source: {row["source"]}', f'    destination: {row["destination"]}']
        if row['enabled'] == 'yes':
            lines += entry
        else:
            lines += ['  # NOT ENABLED (' + row['enabled'] + '): ' + row['notes']] + ['  # ' + e[2:] if e.startswith('  -') else '  #   ' + e.strip() for e in entry]
    return '\n'.join(lines) + '\n'


def load_rules(csv_path=REDIRECTS_CSV):
    with open(csv_path, newline='') as f:
        return [r for r in csv.DictReader(f) if r.get('source') and not r['source'].startswith('#')]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', nargs='?', default='build', choices=['build', 'render-routes'])
    ap.add_argument('--env', choices=['preview', 'production'])
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    if a.cmd == 'render-routes':
        sys.stdout.write(render_routes()); return 0
    env = resolve_env(a.env)
    out = a.out or (PROD_DIR if env == 'production' else SRC)
    if env == 'production' and os.path.abspath(out) == os.path.abspath(SRC):
        sys.exit('refusing to write a production build over site/ (committed preview)')
    n = process(env, out)
    print(f'{env}: processed {n} html files -> {os.path.relpath(out, ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
