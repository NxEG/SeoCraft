# -*- coding: utf-8 -*-
"""Blog renderer: index + article pages. Article data lives in blog_*.py modules."""
import sys, os, re, glob, importlib
sys.path.insert(0, '/downloads/sc_tree/_build')
from build import *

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
    inner = ''.join(
        '<li><a href="%s"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg>'
        '<span>%s</span><small>%s</small></a></li>' % (h, t, SVC_LABEL[by_slug[h[6:]]['svc']]) for h, t in items)
    inner += ('<li><a href="/%s"><svg aria-hidden="true" class="ic"><use href="#i-srv"></use></svg>'
              '<span>%s</span><small>الصفحة التي تشرح الخدمة كاملة.</small></a></li>' % (svc, SVC_LABEL[svc]))
    return ('<section style="margin-top:40px"><h2>مقالات ذات صلة</h2>'
            '<ul class="svc">%s</ul></section>' % inner)


CTAS = [
 ('تريد أن نراجع موقعك؟', 'أرسل رابط موقعك على واتساب، ونرد بتصور أولي عن الحالة والخطوة التالية.'),
 ('تريد رأيًا في موقعك قبل أن تنفذ؟', 'أرسل الرابط على واتساب، ونقول لك أول ثلاثة أعمال تستحق التنفيذ.'),
 ('تسأل نفسك من أين تبدأ؟', 'أرسل لنا وضعك الحالي على واتساب، ونرد بترتيب واضح للأولويات.'),
 ('تريد أن نحوّل هذا إلى خطة لموقعك؟', 'راسلنا على واتساب برابط الموقع وما تريد الوصول إليه.'),
 ('هل تريد فحصًا سريعًا لحالتك؟', 'أرسل الرابط على واتساب، ونرد بما يستحق أن يُصلح أولًا.'),
 ('جاهز لخطوة عملية؟', 'اكتب لنا على واتساب: رابط موقعك، وما يمنعك الآن.'),
]


def page_title(art):
    t = art['title']
    suffix = ' | سيو كرافت'
    if len(t) > 60 and t.endswith(suffix):
        t = t[:-len(suffix)]
    return t


def article_page(art, by_slug):
    url = BASE + '/blog/' + art['slug']
    n = sorted(by_slug).index(art['slug'])
    cta_h, cta_p = CTAS[n % len(CTAS)]
    main = (crumbs([('الرئيسية', '/'), ('المدونة', '/blog'), (art['h1'], None)]) +
            '<article><h1>%s</h1>'
            '<p class="lead">%s</p>'
            '<p style="color:var(--muted);font-size:14px">%s · قراءة في %d دقائق</p>'
            % (art['h1'], art['lead'], SVC_LABEL[art['svc']], max(4, round(words(art) / 200))) +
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
                "headline": art['title'][:110], "description": art['desc'],
                "inLanguage": "ar", "datePublished": art.get('date', '2026-12-01'),
                "dateModified": art.get('date', '2026-12-01'),
                "mainEntityOfPage": {"@type": "WebPage", "@id": url},
                "image": BASE + "/assets/og-default.png",
                "articleSection": SVC_LABEL[art['svc']],
                "author": {"@id": BASE + "/#org"},
                "publisher": {"@id": BASE + "/#org"}}]
    page('blog/%s.html' % art['slug'], page_title(art), art['desc'], url, schemas, main)


def index_page(arts):
    groups = {}
    for a in arts:
        groups.setdefault(a['svc'], []).append(a)
    blocks = []
    for svc in SVC_LABEL:
        if svc not in groups:
            continue
        items = ''.join(
            '<li><a href="/blog/%s"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg>'
            '<span>%s</span><small>%s</small></a></li>' % (a['slug'], a['h1'], a['desc'][:95] + '…')
            for a in groups[svc])
        blocks.append('<section><h2>%s</h2><ul class="svc">%s</ul></section>'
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
                "publisher": {"@id": BASE + "/#org"}}]
    page('blog.html', 'المدونة: مقالات في SEO والتسويق الإلكتروني | سيو كرافت',
         'مقالات تفصيلية عن تحسين محركات البحث والتسويق الإلكتروني وبناء المواقع، موجهة لصاحب العمل في السعودية: التكلفة، والخطة، والقياس، والأخطاء الشائعة.',
         url, schemas, main, '/blog')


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
