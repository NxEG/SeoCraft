# -*- coding: utf-8 -*-
"""Page builder for seocraft.net. Reuses the live site's chrome and head pattern."""
import os, re, json, html

ROOT = '/downloads/sc_tree'
BASE = 'https://seocraft.net'

_src = open(os.path.join(ROOT, 'seo-services.html'), encoding='utf-8').read()
_i = _src.find('<svg aria-hidden="true" height="0"')
SPRITE = _src[_i:_src.find('</svg>', _src.find('</defs>')) + 6]

NAV = [('/','الرئيسية','i-home'),('/seo-services','خدمات SEO','i-srv'),('/blog','المدونة','i-doc'),
       ('/#testimonials','آراء العملاء','i-star'),('/packages','الباقات والأسعار','i-tag'),('/contact','اتصل بنا','i-ph')]

HEADER = ('<header class="top"><div class="w hd"><a class="logo" href="/"><img alt="SeoCraft - سيو كرافت" height="42" '
 'src="/assets/seocraft-lockup.svg" width="180"/></a><input aria-label="القائمة" class="mn-t" id="mn" type="checkbox"/>'
 '<label aria-hidden="true" class="mn-b" for="mn"><span></span></label><nav aria-label="القائمة الرئيسية">'
 + ''.join('<a%s href="%s"><svg aria-hidden="true" class="ic"><use href="#%s"></use></svg><span>%s</span></a>'
           % (' aria-current="page"' if False else '', h, ic, t) for h, t, ic in NAV)
 + '</nav></div></header>')

# The footer is data, not a string. On 28 Dec 2026 the three footer columns were three long
# string literals, and two edits in a row broke them by landing inside the quotes - one left
# build.py unparseable and every page unbuilt. Adding an offer is now one entry in FOOT_COLS.
FOOT_COLS = [
    {"h": 'خدماتنا', "items": [
        {"href": 'https://seocraft.net/seo-services', "icon": 'i-srv', "label": 'خدمات SEO وتحسين محركات البحث'},
        {"href": 'https://seocraft.net/digital-marketing', "icon": 'i-mk', "label": 'التسويق الإلكتروني'},
        {"href": 'https://seocraft.net/web-development', "icon": 'i-web', "label": 'تصميم وتطوير المواقع'},
        {"href": 'https://seocraft.net/app-development', "icon": 'i-app', "label": 'تطوير التطبيقات'},
        {"href": 'https://seocraft.net/marketing-consulting', "icon": 'i-con', "label": 'استشارات تسويقية'},
        {"href": 'https://seocraft.net/social-media-management', "icon": 'i-soc', "label": 'إدارة وسائل التواصل الاجتماعي'},
    ]},
    {"h": 'عروضنا', "items": [
        {"href": 'https://seocraft.net/seoplus', "icon": 'i-tag', "label": 'عرض SEO شامل لموقعك'},
        {"href": 'https://seocraft.net/backlinks', "icon": 'i-link', "label": 'عرض باك لينك شامل'},
        {"href": 'https://seocraft.net/offer-checkseo', "icon": 'i-srv', "label": 'فحص SEO شامل لموقعك'},
        {"href": 'https://seocraft.net/offer-study', "icon": 'i-doc', "label": 'حقيبة دراسات جدوى'},
        {"href": 'https://seocraft.net/offer-news', "icon": 'i-news', "label": 'نشر الأخبار على موقع أخبار سعودي'},
        {"href": 'https://seocraft.net/offer-retweet', "icon": 'i-star', "label": 'ريتويت حسابات مليونية'},
        {"href": 'https://seocraft.net/offer-cv', "icon": 'i-doc', "label": 'سيرة ذاتية إنفوجرافيك'},
        {"href": 'https://seocraft.net/offer-ecomerce', "icon": 'i-tag', "label": 'داتا المتاجر الإلكترونية'},
        {"href": 'https://seocraft.net/offer-factory', "icon": 'i-mk', "label": 'قائمة المصانع السعودية'},
    ]},
    {"h": 'معلومات', "items": [
        {"href": 'https://seocraft.net/about', "icon": 'i-doc', "label": 'من نحن'},
        {"href": 'https://seocraft.net/blog', "icon": 'i-news', "label": 'المدونة'},
        {"href": 'https://seocraft.net/faq', "icon": 'i-con', "label": 'الأسئلة الشائعة'},
        {"href": 'https://seocraft.net/case-studies', "icon": 'i-star', "label": 'دراسات الحالة'},
        {"href": 'https://seocraft.net/packages', "icon": 'i-tag', "label": 'الباقات والأسعار'},
        {"href": 'https://seocraft.net/contact', "icon": 'i-ph', "label": 'اتصل بنا'},
        {"href": 'https://seocraft.net/author', "icon": None, "label": 'الكاتب'},
        {"href": 'https://seocraft.net/privacy-policy', "icon": 'i-shield', "label": 'سياسة الخصوصية'},
        {"href": 'https://seocraft.net/terms-of-use', "icon": 'i-doc', "label": 'شروط الاستخدام'},
    ]},
]


def foot_col(col):
    """One footer column, rendered exactly as the site already has it."""
    out = ['<div class="fc"><h2>' + col["h"] + '</h2>']
    for it in col["items"]:
        if it["icon"]:
            out.append('<a href="' + it["href"] + '"><svg aria-hidden="true" class="ic"><use href="#'
                       + it["icon"] + '"></use></svg><span>' + it["label"] + '</span></a>')
        else:
            out.append('<a href="' + it["href"] + '">' + it["label"] + '</a>')
    out.append('</div>')
    return ''.join(out)


FOOT_COL1, FOOT_COL2, FOOT_COL3 = [foot_col(c) for c in FOOT_COLS]
FOOTER = ('<footer><div class="w"><div class="fg"><div class="fb"><a class="foot-brand" href="/">'
 '<img alt="" height="48" loading="lazy" src="/assets/seocraft-mark.svg" width="48"/><span>سيو كرافت</span></a>'
 '<p>وكالة SEO وتسويق إلكتروني، بخبرة أكثر من 10 سنوات.</p>'
 '<a class="btn" href="https://wa.link/e0v3om" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg>'
 '<span>ابدأ مشروعك عبر واتساب</span></a></div>' + FOOT_COL1 + FOOT_COL2 + FOOT_COL3 +
 '</div><p class="cp">© 2026 SeoCraft. جميع الحقوق محفوظة.</p></div></footer>')

GTAG = ('<!-- Google tag (gtag.js) --><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
 'gtag("js",new Date());gtag("config","G-H1TP1LM0WX");(function(){var d=0;function L(){if(d)return;d=1;var s=document.createElement("script");'
 's.async=true;s.src="https://www.googletagmanager.com/gtag/js?id=G-H1TP1LM0WX";document.head.appendChild(s)}'
 'function I(){["pointerdown","keydown","scroll","touchstart"].forEach(function(e){addEventListener(e,L,{once:true,passive:true})});'
 'if("requestIdleCallback"in window)requestIdleCallback(L,{timeout:2000});setTimeout(L,2000)}'
 'if(document.readyState==="complete")I();else addEventListener("load",I)})();</script>')

ORG = {"@context":"https://schema.org","@type":"Organization","@id":BASE+"/#org","name":"SeoCraft",
       "alternateName":"سيو كرافت","url":BASE+"/","logo":BASE+"/android-chrome-512x512.png"}

def j(o):
    return json.dumps(o, ensure_ascii=False, separators=(',',':'))

def crumbs(items):
    """items: list of (name, url|None). Last is current."""
    out = ['<nav aria-label="مسار التنقل" class="crumbs">']
    for n,(name,url) in enumerate(items):
        if url:
            out.append('<a href="%s">%s</a><span aria-hidden="true" class="sep">‹</span>' % (url, name))
        else:
            out.append('<span aria-current="page" class="cur">%s</span>' % name)
    out.append('</nav>')
    return ''.join(out)

def breadcrumb_schema(items, canon):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","@id":canon+"#breadcrumb",
            "itemListElement":[{"@type":"ListItem","position":n+1,"name":name,
                                "item":(BASE + url if url and url.startswith('/') else (url or canon))}
                               for n,(name,url) in enumerate(items)]}

def head(title, desc, canon, schemas, og_type='website', img='assets/og-default.png'):
    imgurl = 'https://seocraft.net/' + img
    og = ''.join('<script type="application/ld+json">%s</script>' % j(s) for s in schemas)
    return ('<!DOCTYPE html>\n<html dir="rtl" lang="ar">\n<head>\n<meta charset="utf-8"/>\n'
     '<meta content="width=device-width,initial-scale=1" name="viewport"/>\n'
     '<title>%s</title>\n<meta content="%s" name="description"/>\n'
     '<meta content="index,follow,max-image-preview:large" name="robots"/>\n'
     '<link href="%s" rel="canonical"/>\n'
     '<meta content="%s" property="og:type"/><meta content="سيو كرافت SeoCraft" property="og:site_name"/>'
     '<meta content="ar_SA" property="og:locale"/><meta content="%s" property="og:title"/>'
     '<meta content="%s" property="og:description"/><meta content="%s" property="og:url"/>'
     '<meta content="%s" property="og:image"/>'
     '<meta content="1200" property="og:image:width"/><meta content="630" property="og:image:height"/>'
     '<meta content="summary_large_image" name="twitter:card"/>'
     '<meta content="%s" name="twitter:image"/>'
     '<meta content="%s" name="twitter:title"/><meta content="%s" name="twitter:description"/>'
     '<link href="/favicon.ico" rel="icon" sizes="any"/><link href="/favicon.svg" rel="icon" type="image/svg+xml"/>'
     '<link href="/favicon-32x32.png" rel="icon" sizes="32x32" type="image/png"/><link href="/favicon-16x16.png" rel="icon" sizes="16x16" type="image/png"/>'
     '<link href="/android-chrome-192x192.png" rel="icon" sizes="192x192" type="image/png"/><link href="/android-chrome-512x512.png" rel="icon" sizes="512x512" type="image/png"/>'
     '<link href="/apple-touch-icon.png" rel="apple-touch-icon"/>'
     '<link as="font" crossorigin="" href="/assets/noto-ar-regular.woff2" rel="preload" type="font/woff2"/>'
     '<link as="font" crossorigin="" href="/assets/inter-latin.woff2" rel="preload" type="font/woff2"/>'
     '<link href="/assets/min.css" rel="stylesheet"/><link href="/assets/theme.css" rel="stylesheet"/>\n'
     '%s\n'
     '<meta content="N0Q1478cbTUUKU3gwJjjovsoUkan-YmqMZfcYZh0ebk" name="google-site-verification"/>\n%s\n</head>\n'
     % (title, desc, canon, og_type, title, desc, canon, imgurl, imgurl, title, desc, og, GTAG))

def page(path, title, desc, canon, schemas, main_html, current_href=None):
    nav = HEADER
    if current_href:
        nav = nav.replace('<a href="%s">' % current_href, '<a aria-current="page" href="%s">' % current_href, 1)
    k = IMGKEY.get(path)
    doc = (head(title, desc, canon, schemas, img=('assets/img/%s.jpg' % k) if k else 'assets/og-default.png') +
           '<body>' + SPRITE + nav +
           '<main class="w">' + main_html + '</main>' +
           FOOTER + '\n<script defer="" src="/assets/theme.js"></script></body>\n</html>\n')
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True) if os.path.dirname(full) else None
    open(full, 'w', encoding='utf-8').write(doc)
    return full

def related(items):
    """items: list of (href, title)"""
    lis = ''.join('<li><a href="%s">%s</a></li>' % (h, t) for h, t in items)
    return ('<section class="card" style="margin-top:32px"><h2 style="margin-top:0">مقالات ذات صلة</h2>'
            '<ul class="tick">%s</ul></section>' % lis)


# ---- images ----
import imgdata as _d
_ITEM = {i[0]: i for i in _d.ITEMS}
def img_alt(k):
    return _d.ALT.get(k) or _ITEM[k][4]
IMGKEY = {'blog/%s.html' % i[0]: i[0] for i in _d.ITEMS if not i[0].startswith(('sp-', 'case-', 'packages'))}
IMGKEY.update({'seo-services/audit.html': 'sp-audit', 'seo-services/ecommerce.html': 'sp-ecommerce',
  'web-development/landing-pages.html': 'sp-landing', 'digital-marketing/google-ads.html': 'sp-google-ads',
  'backlinks/link-audit.html': 'sp-link-audit', 'app-development/pwa.html': 'sp-pwa',
  'social-media-management/content-production.html': 'sp-content',
  'marketing-consulting/session.html': 'sp-session',
  'case-studies/visibility-growth.html': 'case-visibility', 'packages.html': 'packages'})
IMGURL = lambda k: 'https://seocraft.net/assets/img/%s.jpg' % k

def card_alt(k):
    lab = _ITEM[k][2].replace('<bdi dir="ltr">', '').replace('</bdi>', '').rstrip('؟?')
    kind = 'مقال' if not k.startswith(('sp-', 'case-', 'packages')) else 'صفحة'
    return 'غلاف %s «%s»: %s' % (kind, lab, _d.SUB[k])

def pic_card(href, title, desc, key, first=False):
    return ('<li><a href="%s"><img alt="%s" decoding="async" height="315" src="/assets/img/%s-sm.jpg" width="600"%s/>'
            '<span>%s</span><small>%s</small></a></li>'
            % (href, card_alt(key), key, '' if first else ' loading="lazy"', title, desc))
