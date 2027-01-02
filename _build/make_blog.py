# -*- coding: utf-8 -*-
"""Blog renderer: index + article pages. Article data lives in blog_*.py modules."""
import sys, os, re, glob, importlib
sys.path.insert(0, '/downloads/sc_tree/_build')
from build import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SVC_LABEL = {
 'seo-services': 'خدمات SEO',
 'web-development': 'تصميم وتطوير المواقع',
 'digital-marketing': 'التسويق الإلكتروني',
 'app-development': 'تطوير التطبيقات',
 'backlinks': 'الروابط الخلفية',
 'marketing-consulting': 'الاستشارات التسويقية',
 'social-media-management': 'إدارة وسائل التواصل',
}
WA = 'https://wa.link/e0v3om'


def load_articles():
    arts = []
    for f in sorted(glob.glob('/downloads/sc_tree/_build/blog_*.py')):
        mod = importlib.import_module(os.path.basename(f)[:-3])
        arts.extend(mod.ART)
    return arts


def words(art):
    n = 0
    for kind, val in art['body']:
        if kind == 'ul':
            n += sum(len(x.split()) for x in val)
        else:
            n += len(val.split())
    return n + len(art['lead'].split()) + len(art['h1'].split())


def render_body(body):
    out = []
    for kind, val in body:
        if kind == 'h2':
            out.append('<h2>%s</h2>' % val)
        elif kind == 'h3':
            out.append('<h3>%s</h3>' % val)
        elif kind == 'p':
            out.append('<p>%s</p>' % val)
        elif kind == 'ul':
            out.append('<ul class="tick">%s</ul>' % ''.join('<li>%s</li>' % x for x in val))
        elif kind == 'note':
            out.append('<div class="card" style="margin:24px 0"><p style="margin:0">%s</p></div>' % val)
        else:
            raise ValueError(kind)
    return ''.join(out)


def related_block(art, by_slug):
    items = [( '/blog/' + s, by_slug[s]['title']) for s in art.get('related', []) if s in by_slug]
    svc = art['svc']
    inner = ''.join(pic_card(h, by_slug[h[6:]]['h1'], SVC_LABEL[by_slug[h[6:]]['svc']], h[6:]) for h, t in items)
    return ('<section style="margin-top:40px"><h2>مقالات ذات صلة</h2>'
            '<ul class="svc pics">%s</ul>'
            '<p><a href="/%s">الصفحة التي تشرح خدمة %s كاملة</a></p></section>' % (inner, svc, SVC_LABEL[svc]))


CTAS = [
 ('تريد أن نراجع موقعك؟', 'أرسل رابط موقعك على واتساب، ونرد بتصور أولي عن الحالة والخطوة التالية.'),
 ('تريد رأيًا في موقعك قبل أن تنفذ؟', 'أرسل الرابط على واتساب، ونقول لك أول ثلاثة أعمال تستحق التنفيذ.'),
 ('تسأل نفسك من أين تبدأ؟', 'أرسل لنا وضعك الحالي على واتساب، ونرد بترتيب واضح للأولويات.'),
 ('تريد أن نحوّل هذا إلى خطة لموقعك؟', 'راسلنا على واتساب برابط الموقع وما تريد الوصول إليه.'),
 ('هل تريد فحصًا سريعًا لحالتك؟', 'أرسل الرابط على واتساب، ونرد بما يستحق أن يُصلح أولًا.'),
 ('جاهز لخطوة عملية؟', 'اكتب لنا على واتساب: رابط موقعك، وما يمنعك الآن.'),
]


# Each article keeps the closing call to action it was published with. Before this, the CTA
# was CTAS[sorted(slug) % 6], so inserting one article shifted every slug after it and
# rewrote the closing paragraph of pages nobody touched: a rebuild changed what a reader
# saw. The order of the article list is not an input to the page's words.
# A slug missing here stops the build instead of falling back to position.
CTA_BY_SLUG = {
    'ads-vs-seo': 0, 'google-ads-management': 0, 'real-estate-seo': 0, 'seo-packages-included': 0,
    'ai-search': 1, 'how-to-choose-seo-company': 1, 'reputation-management': 1, 'service-page-copy': 1,
    'app-vs-pwa': 2, 'keyword-research-saudi': 2, 'restaurant-seo': 2, 'social-media-strategy': 2,
    'backlinks-guide': 3, 'local-seo-saudi': 3, 'school-seo': 3, 'technical-seo-basics': 3,
    'clinic-seo': 4, 'marketing-plan-90-days': 4, 'seo-audit-guide': 4, 'web-development-seo': 4,
    'ecommerce-seo': 5, 'measurement-reports': 5, 'seo-cost-saudi': 5, 'what-is-seo': 5,
}


def cta_for(art):
    slug = art['slug']
    if slug not in CTA_BY_SLUG:
        raise SystemExit('no CTA pinned for %r: add it to CTA_BY_SLUG in _build/make_blog.py' % slug)
    return CTAS[CTA_BY_SLUG[slug]]


def page_title(art):
    import imgdata
    t = imgdata.TITLES[art['slug']]
    suffix = ' | سيو كرافت'
    if len(t + suffix) <= 60:
        t += suffix
    return t


def article_page(art, by_slug):
    url = BASE + '/blog/' + art['slug']
    cta_h, cta_p = cta_for(art)
    main = (crumbs([('الرئيسية', '/'), ('المدونة', '/blog'), (art['h1'], None)]) +
            '<article><h1>%s</h1>'
            '<p class="lead">%s</p>'
            '<p style="color:var(--muted);font-size:14px">%s · قراءة في %d دقائق</p>'
            % (art['h1'], art['lead'], SVC_LABEL[art['svc']], max(4, round(words(art) / 200))) +
            '<figure style="margin:24px 0"><img alt="%s" class="hero" decoding="async" fetchpriority="high" height="630" src="/assets/img/%s.jpg" width="1200"/></figure>' % (img_alt(art['slug']), art['slug']) +
            render_body(art['body']) + '</article>' +
            '<section class="card" style="margin-top:40px;text-align:center">'
            '<h2 style="margin-top:0">%s</h2>'
            '<p>%s</p>' % (cta_h, cta_p) +
            '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank">'
            '<svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> تواصل معنا على واتساب</a></p></section>' +
            related_block(art, by_slug))
    schemas = [ORG,
               breadcrumb_schema([('الرئيسية', '/'), ('المدونة', '/blog'), (art['h1'], None)], url),
               {"@context": "https://schema.org", "@type": "Article", "@id": url + '#article',
                "headline": page_title(art), "description": art['desc'],
                "inLanguage": "ar", "datePublished": art.get('date', '2026-12-01'),
                # the day the reader last saw a change, which is not always the publish day:
                # a page edited after publication carries that later day, and a rebuild must
                # reproduce it rather than pull the date back to the publish day.
                "dateModified": art.get('modified') or art.get('date', '2026-12-01'),
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "image": IMGURL(art['slug']),
                "articleSection": SVC_LABEL[art['svc']],
                "author": {"@id": BASE + "/#org"},
                "publisher": {"@id": BASE + "/#org"}}]
    page('blog/%s.html' % art['slug'], page_title(art), art['desc'], url, schemas, main)


def short(d, n=88):
    if len(d) <= n:
        return d
    c = d[:n].rsplit(' ', 1)[0].rstrip('،,:؛ ')
    return c + '…'


def index_page(arts):
    # The index carries every article the site has ever published, and only some of them
    # are in this generator's registries. Rebuilding it from `arts` alone dropped 45 cards
    # and the postCount element, which blocked every deploy from a5863b3 to 58ee724.
    # Refuse to shrink the index: leave the existing file alone and say so.
    _existing = os.path.join(ROOT, 'blog.html')
    if os.path.exists(_existing):
        _n = len(re.findall(r'<li><a href="/blog/[^"]*"', open(_existing, encoding='utf-8').read()))
        if _n > len(arts):
            print('blog.html kept: it carries %d cards, this generator knows %d articles' % (_n, len(arts)))
            return
    groups = {}
    for a in arts:
        groups.setdefault(a['svc'], []).append(a)
    blocks = []
    for svc in SVC_LABEL:
        if svc not in groups:
            continue
        items = ''.join(
            pic_card('/blog/' + x['slug'], x['h1'], __import__('imgdata').CARD[x['slug']], x['slug'], first=(x['slug'] == arts[0]['slug']))
            for x in groups[svc])
        blocks.append('<section><h2>%s</h2><ul class="svc pics">%s</ul></section>'
                      % (SVC_LABEL[svc], items))
    main = (crumbs([('الرئيسية', '/'), ('المدونة', None)]) +
            '<h1>المدونة</h1>'
            '<p class="lead">مقالات طويلة تشرح تحسين محركات البحث والتسويق الإلكتروني لصاحب العمل السعودي، '
            'مكتوبة بلغة تنفيذية لا بلغة مصطلحات: ما يُنفَّذ، ولماذا، وكيف تقيسه.</p>'
            '<p style="color:var(--muted);font-size:14px">%d مقالًا · تُحدَّث الصفحة مع كل مقال جديد</p>' % len(arts) +
            ''.join(blocks) +
            '<section class="card" style="margin-top:32px;text-align:center">'
            '<h2 style="margin-top:0">لم تجد ما تبحث عنه؟</h2>'
            '<p>أرسل سؤالك على واتساب، وإن تكرر سنكتب عنه مقالًا كاملًا.</p>'
            '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank">'
            '<svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> اسأل الآن</a></p></section>')
    url = BASE + '/blog'
    schemas = [ORG, breadcrumb_schema([('الرئيسية', '/'), ('المدونة', None)], url),
               {"@context": "https://schema.org", "@type": "Blog", "@id": url + '#blog',
                "url": url, "name": "مدونة سيو كرافت", "inLanguage": "ar",
                "dateModified": max((a.get('modified') or a.get('date', '2026-12-01')) for a in arts),
                "publisher": {"@id": BASE + "/#org"}}]
    page('blog.html', 'المدونة: مقالات في SEO والتسويق الإلكتروني | سيو كرافت',
         'مقالات تفصيلية عن تحسين محركات البحث والتسويق الإلكتروني وبناء المواقع، موجهة لصاحب العمل في السعودية: التكلفة، والخطة، والقياس، والأخطاء الشائعة.',
         url, schemas, main, '/blog')
    # The index states a post count and carries a card per article; a script on the page
    # compares the two and says so in the console when they drift (sync_post_count.py fixes it).
    DRIFT = ('<script>(function(){var cards=document.querySelectorAll("main ul.svc.pics > li").length;'
             'var el=document.getElementById("postCount");if(!el||!cards)return;'
             'var shown=parseInt(el.textContent,10);if(shown!==cards){console.warn("[blog] article count drift: '
             'the page says "+shown+", it carries "+cards+" cards. Fix with: python3 scripts/sync_post_count.py");'
             'el.textContent=cards;}})();</script>')
    _p = os.path.join(ROOT, 'blog.html')
    _s = open(_p, encoding='utf-8').read()
    if 'article count drift' not in _s:
        _s = _s.replace('</body>', DRIFT + '</body>', 1)
        open(_p, 'w', encoding='utf-8').write(_s)


if __name__ == '__main__':
    arts = load_articles()
    by_slug = {a['slug']: a for a in arts}
    for a in arts:
        w = words(a)
        if w < 1500:
            print('SHORT:', a['slug'], w)
        article_page(a, by_slug)
    index_page(arts)
    print('blog: %d articles written' % len(arts))
    print('word counts:', ', '.join('%s=%d' % (a['slug'], words(a)) for a in arts))
