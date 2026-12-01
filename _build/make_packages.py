# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '/downloads/sc_tree/_build')
from build import *

WA = 'https://wa.link/e0v3om'
URL = BASE + '/packages'

PK = [
 dict(id='starter', name='باقة التأسيس', sub='الإسعافات الأولية للمواقع الجديدة أو المتعثرة', price='1,299', raw=1299,
      lead='الإصلاحات الأساسية اللازمة ليظهر الموقع بشكل صحيح في محرك البحث.',
      yes=['السيو التقني: ملف Robots وخريطة الموقع (Sitemap) والعناوين H1 وH2',
           'عناوين وأوصاف جذابة ومتوافقة مع معايير السيو',
           'معالجة أخطاء الأرشفة ومشكلات الموقع الأساسية'],
      no=['خطة المحتوى', 'حملة الروابط']),
 dict(id='growth', name='باقة النمو والانتشار', sub='الحل المثالي للإصلاح الشامل والمحتوى القوي', price='1,699', raw=1699,
      lead='نجعل الموقع سليمًا تقنيًا وغنيًا بالمحتوى في نظر محرك البحث.',
      yes=['تحليل الكلمات المفتاحية واستخراج الفرص السهلة المنافسة',
           'خطة هيكلة للمحتوى و<bdi dir="ltr">8</bdi> مقالات احترافية',
           'حملة روابط خلفية: <bdi dir="ltr">80</bdi> رابطًا مع Redirect',
           'الإصلاح التقني: الأرشفة والسرعة وعلامات الميتا'],
      no=['الجيست بوست المدفوع', 'سكربت الحماية من السبام']),
 dict(id='authority', name='باقة الهيمنة والسيطرة', sub='الحل المتكامل للمنافسة على الكلمات الصعبة', price='2,499', raw=2499,
      lead='أكبر باقاتنا، وتشمل كل ما في الباقتين السابقتين وأكثر.',
      yes=['<bdi dir="ltr">4</bdi> مقالات جيست بوست في مواقع على مواقع نحددها معك قبل النشر',
           '<bdi dir="ltr">12</bdi> مقالًا حصريًا، كل مقال <bdi dir="ltr">1500</bdi> كلمة',
           'سكربت حماية من السبام، من تطويرنا، يُركَّب على الموقع',
           'حملة روابط كبيرة: <bdi dir="ltr">150</bdi> رابطًا مع Redirect، وروابط متنوعة من Wiki وWeb 2.0 وغيرها',
           'خطة Content Clusters كاملة',
           'كل الإصلاحات التقنية والداخلية والمحتوى والروابط والسيو الخارجي'],
      no=[]),
]

def card(p, feat=False):
    ys = ''.join('<li>%s</li>' % y for y in p['yes'])
    ns = ''.join('<li class="x">%s</li>' % n for n in p['no'])
    nobox = ('<p class="pk-no-h">غير مشمول</p><ul class="pk-no">%s</ul>' % ns) if ns else ''
    return ('<article class="pk" id="%s"><h2>%s</h2><p class="pk-sub">%s</p>'
            '<p class="pk-price"><b dir="ltr">%s</b> <span>ر.س</span></p>'
            '<p class="pk-lead">%s</p><ul class="tick">%s</ul>%s'
            '<p><a class="btn" href="%s" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> اطلب %s</a></p></article>'
            % (p['id'], p['name'], p['sub'], p['price'], p['lead'], ys, nobox, WA, p['name']))

body = (crumbs([('الرئيسية', '/'), ('الباقات والأسعار', None)]) +
 '<h1>باقات السيو والأسعار</h1>'
 '<p class="lead">ثلاث باقات واضحة لتحسين ظهور موقعك في محركات البحث. كل باقة تذكر ما تشمله وما لا تشمله، والأسعار بالريال السعودي.</p>'
 '<div class="pk-grid">' + ''.join(card(p) for p in PK) + '</div>'

 '<section><h2>كيف تختار الباقة المناسبة</h2>'
 '<p>الاختيار يبدأ من حالة الموقع اليوم، لا من الميزانية وحدها. هذه ثلاث حالات شائعة، وما يناسب كل واحدة:</p>'
 '<div class="feats pk-three" style="max-width:none">'
 '<div class="feat"><span aria-hidden="true" class="chip">1</span><div class="fb2"><div class="ft">موقع جديد أو متعثر</div>'
 '<p class="fd">إذا كان الموقع لا يُفهرس جيدًا، أو فيه أخطاء تقنية واضحة، فابدأ بباقة التأسيس. لا فائدة من كتابة مقالات لموقع لا يستطيع محرك البحث قراءته.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">2</span><div class="fb2"><div class="ft">موقع سليم يحتاج محتوى وروابط</div>'
 '<p class="fd">إذا كانت الأساسيات في مكانها وتريد أن تتسع الكلمات التي يظهر لها الموقع، فباقة النمو والانتشار تجمع الإصلاح والمحتوى وحملة روابط في عمل واحد.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">3</span><div class="fb2"><div class="ft">منافسة على كلمات صعبة</div>'
 '<p class="fd">إذا كنت تنافس مواقع أقدم وأقوى، فالمطلوب عمل أوسع على المحتوى والروابط، وهذا ما تغطيه باقة الهيمنة والسيطرة بمقالاتها وحملة روابطها والجيست بوست.</p></div></div>'
 '</div></section>'

 '<section><h2>ما الذي يعنيه كل بند</h2>'
 '<dl class="pk-dl">'
 '<dt>السيو التقني</dt><dd>إصلاح ما يمنع محرك البحث من قراءة الموقع وفهرسته: ملف Robots وخريطة الموقع وتسلسل العناوين والسرعة.</dd>'
 '<dt>Content Clusters</dt><dd>مجموعات مقالات مترابطة حول موضوع واحد، تدور حول صفحة ركيزة، وتقوّي بعضها بالروابط الداخلية.</dd>'
 '<dt>Redirect Backlink</dt><dd>رابط يمر عبر إعادة توجيه إلى موقعك، ويُضاف ضمن حملة الروابط.</dd>'
 '<dt>الجيست بوست</dt><dd>مقال تحريري يُنشر في موقع قوي ويحمل رابطًا إلى موقعك، وهو من الروابط ذات الوزن الأعلى عادة، ولهذا يقتصر على الباقة الأعلى.</dd>'
 '<dt>سكربت الحماية من السبام</dt><dd>سكربت من تطويرنا يُركَّب على الموقع للحد من روابط السبام والهجمات التي قد تضر بترتيبه.</dd>'
 '</dl>'
 '<p>لا نعد بترتيب محدد ولا بنتيجة في مدة معينة. ما نلتزم به هو ما كُتب في كل باقة: عدد المقالات والروابط والإصلاحات، وننفذه على موقعك.</p></section>'

 '<section><h2>أسئلة عن الباقات</h2>'
 '<div class="feats" style="max-width:none">'
 '<div class="feat"><div class="fb2"><div class="ft">كيف يكون الدفع؟</div>'
'<p class="fd">السعر المعروض هو سعر الباقة بالريال السعودي، وما تشمله مكتوب في بطاقتها. نحدد طريقة الدفع معك قبل البدء.</p></div></div>'
'<div class="feat"><div class="fb2"><div class="ft">لماذا لا تشمل كل باقة كل شيء؟</div>'
'<p class="fd">لأن حاجة الموقع تختلف. موقع يحتاج إصلاحًا تقنيًا أولًا لا يستفيد من حملة روابط كبيرة، فتركّز كل باقة على مرحلة من العمل.</p></div></div>'
'<div class="feat"><div class="fb2"><div class="ft">ما الفرق بين الجيست بوست والروابط العادية؟</div>'
 '<p class="fd">الروابط العادية تبني ملف روابط متنوعًا. أما الجيست بوست فمقال منشور على موقع نختاره معك، وله وزن أعلى عادة، ولهذا هو في باقة الهيمنة والسيطرة فقط.</p></div></div>'
 '<div class="feat"><div class="fb2"><div class="ft">هل توجد باقة مناسبة لموقعي؟</div>'
 '<p class="fd">أرسل لنا رابط الموقع على واتساب، ونقترح الباقة التي تناسب حالته قبل أن تقرر.</p></div></div>'
 '</div></section>'

 '<section class="card" style="margin-top:32px;text-align:center">'
 '<h2 style="margin-top:0">لست متأكدًا أي باقة تناسبك؟</h2>'
 '<p>أرسل لنا رابط موقعك، ونرد باقتراح الباقة المناسبة وسبب اختيارها.</p>'
 '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> تواصل معنا على واتساب</a></p></section>'

 '<section><h2>اقرأ أيضًا</h2><ul class="svc">'
 '<li><a href="/seo-services"><svg aria-hidden="true" class="ic"><use href="#i-srv"></use></svg><span>خدمات SEO</span><small>ما ننفذه على الموقع والمحتوى والروابط.</small></a></li>'
 '<li><a href="/blog/seo-cost-saudi"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg><span>كم تكلفة تحسين محركات البحث</span><small>ما الذي يحدد السعر وما تدفع مقابله.</small></a></li>'
 '<li><a href="/blog/backlinks-guide"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg><span>دليل الروابط الخلفية</span><small>أي الروابط تفيد وأيها يضر.</small></a></li>'
 '</ul></section>')

offers = [{"@type": "Offer", "price": str(p['raw']), "priceCurrency": "SAR", "url": URL + '#' + p['id'],
           "availability": "https://schema.org/InStock", "seller": {"@id": BASE + "/#org"},
           "itemOffered": {"@type": "Service", "name": p['name'], "description": p['sub'] + '. ' + p['lead'],
                           "provider": {"@id": BASE + "/#org"}}} for p in PK]
schema = [ORG,
  breadcrumb_schema([('الرئيسية', '/'), ('الباقات والأسعار', None)], URL),
  {"@context": "https://schema.org", "@type": "OfferCatalog", "@id": URL + "#catalog", "url": URL,
   "name": "باقات السيو من سيو كرافت", "inLanguage": "ar", "itemListElement": offers}]

page('packages.html', 'باقات السيو والأسعار بالريال السعودي | سيو كرافت',
     'ثلاث باقات سيو بالريال السعودي: التأسيس 1,299 والنمو والانتشار 1,699 والهيمنة والسيطرة 2,499، مع تفصيل ما تشمله كل باقة وما لا تشمله.',
     URL, schema, body, '/packages')
print('packages written')
