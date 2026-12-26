# -*- coding: utf-8 -*-
import json, os, re, sys, html

BASE = '/tmp/sites/seocraft/blog/seo-tools-prices.html'
SITE = 'https://seocraft.net'
import datetime
TODAY = datetime.date.today().isoformat()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRICE_CHECK = os.path.join(ROOT, "scripts", "price_source_check.py")

def li(slug, alt, title, cat='خدمات SEO'):
    return ('<li><a href="/blog/%s"><img alt="%s" decoding="async" height="315" '
            'src="/assets/img/%s-sm.jpg" width="600" loading="lazy"/><span>%s</span><small>%s</small></a></li>'
            % (slug, alt, slug, title, cat))

def build(spec):
    h = open(BASE, encoding='utf-8').read()
    # price articles must pass the pre-publish price check first
    # the price check runs AFTER the page is written: checking first means checking the
    # previous build, so a table that just gained a row fails against its own old copy
    if spec.get('price_table') and not spec.get('price_check'):
        raise SystemExit("REFUSING to build %s: price_table needs a price_check file" % spec['slug'])
    body = open(spec['body_file'], encoding='utf-8').read()
    url = '%s/blog/%s' % (SITE, spec['slug'])
    img = '%s/assets/img/%s.jpg' % (SITE, spec['slug'])
    old_url = '%s/blog/seo-tools-prices' % SITE

    # title + meta
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % spec['title'], h, count=1, flags=re.S)
    h = re.sub(r'<meta content="[^"]*" name="description"/>',
               '<meta content="%s" name="description"/>' % spec['desc'], h, count=1)
    h = re.sub(r'<link href="[^"]*" rel="canonical"/>',
               '<link href="%s" rel="canonical"/>' % url, h, count=1)

    for prop in ('og:title', 'twitter:title'):
        attr = 'property' if prop.startswith('og:') else 'name'
        h = re.sub(r'<meta content="[^"]*" %s="%s"/>' % (attr, prop),
                   '<meta content="%s" %s="%s"/>' % (spec['title'], attr, prop), h, count=1)
    for prop in ('og:description', 'twitter:description'):
        attr = 'property' if prop.startswith('og:') else 'name'
        h = re.sub(r'<meta content="[^"]*" %s="%s"/>' % (attr, prop),
                   '<meta content="%s" %s="%s"/>' % (spec['desc'], attr, prop), h, count=1)
    h = re.sub(r'<meta content="[^"]*" property="og:url"/>',
               '<meta content="%s" property="og:url"/>' % url, h, count=1)
    for prop, attr in (('og:image', 'property'), ('twitter:image', 'name')):
        h = re.sub(r'<meta content="[^"]*" %s="%s"/>' % (attr, prop),
                   '<meta content="%s" %s="%s"/>' % (img, attr, prop), h, count=1)

    # JSON-LD: Article + Breadcrumb
    def repl_ld(m):
        obj = json.loads(m.group(1))
        if obj.get('@type') == 'Article':
            obj.update({'@id': url + '#article', 'headline': spec['title'],
                        'mainEntityOfPage': url, 'image': img,
                        'datePublished': spec.get('published', TODAY) if isinstance(spec, dict) else TODAY, 'dateModified': TODAY,
                        'description': spec['desc']})
        elif obj.get('@type') == 'BreadcrumbList':
            obj['@id'] = url + '#breadcrumb'
            obj['itemListElement'][2]['name'] = spec['crumb']
            obj['itemListElement'][2]['item'] = url
        return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False)

    h = re.sub(r'<script type="application/ld\+json">(\{"@context".*?)</script>', repl_ld, h, flags=re.S)
    # keep the visible breadcrumb in step with the crumb in the structured data
    h = re.sub(r'(<span aria-current="page" class="cur">)[^<]*(</span>)', lambda m: m.group(1)+spec['crumb']+m.group(2), h, count=1)

    # article body
    h = re.sub(r'<article>.*?</article>', lambda m: body, h, count=1, flags=re.S)

    # related list
    h = re.sub(r'(مقالات ذات صلة</h2><ul class="svc pics">).*?(</ul>)',
               lambda m: m.group(1) + ''.join(li(*r) for r in spec['related']) + m.group(2),
               h, count=1, flags=re.S)

    # dateModified follows the content, not the build clock. Restamping on every rebuild
    # tells Google and the reader the page changed when nothing did - and the review gate
    # excludes the date from its hash, so nothing else would catch it.
    out_path = '/tmp/sites/seocraft/blog/%s.html' % spec['slug']
    if os.path.isfile(out_path):
        prev = open(out_path, encoding='utf-8').read()
        def _undated(x):
            x = re.sub(r'("dateModified"\s*:\s*)"[^"]*"', r'\1""', x)
            return re.sub(r'("datePublished"\s*:\s*)"[^"]*"', r'\1""', x)
        if _undated(prev) == _undated(h):
            m = re.search(r'"dateModified"\s*:\s*"([^"]*)"', prev)
            if m:
                h = re.sub(r'("dateModified"\s*:\s*)"[^"]*"', r'\1"%s"' % m.group(1), h, count=1)
    open(out_path, 'w', encoding='utf-8').write(h)
    if spec.get('price_check'):
        import subprocess
        rc = subprocess.run([sys.executable, PRICE_CHECK, spec['price_check']]).returncode
        if rc != 0:
            os.remove(out_path)
            raise SystemExit("REFUSING to build %s: price check failed (%s); the page was removed"
                             % (spec['slug'], spec['price_check']))
    return spec['slug']


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1], encoding='utf-8'))
    for s in specs:
        print(build(s))
