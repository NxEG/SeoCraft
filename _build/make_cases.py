# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '/downloads/sc_tree/_build')
from build import *

WA = 'https://wa.link/e0v3om'

# ---------- /case-studies ----------
idx = (crumbs([('الرئيسية', '/'), ('دراسات الحالة', None)]) +
 '<h1>دراسات الحالة</h1>'
 '<p class="lead">ننشر هنا ما نستطيع أن نقيسه ونثبته. الأرقام التي تظهر في هذه الصفحة هي نفسها المنشورة على الموقع، ولا نضيف رقمًا لم نقسه.</p>'

 '<section class="card" style="margin-top:28px">'
 '<h2 style="margin-top:0">الأرقام التي نعتمد عليها</h2>'
 '<div class="stats" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:18px">'
 '<div class="stat"><b><bdi dir="ltr">+10</bdi></b>سنوات خبرة</div>'
 '<div class="stat"><b><bdi dir="ltr">+600</bdi></b>مشروع ناجح</div>'
 '<div class="stat"><b>100%</b>رضا العملاء</div>'
 '<div class="stat"><b><bdi dir="ltr">+1500%</bdi></b>نمو الظهور لأحد العملاء في 12 شهرًا</div>'
 '</div>'
 '<p style="margin-bottom:0">هذه الأرقام منشورة على الصفحة الرئيسية، ونعيدها هنا كما هي. لا نضيف إليها أرقامًا جديدة، ولا ننشر أسماء عملاء أو تفاصيل مشاريعهم بلا موافقتهم.</p>'
 '</section>'

 '<section><h2>دراسات متاحة</h2>'
 '<ul class="svc">'
 '<li><a href="/case-studies/visibility-growth"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg>'
 '<span>نمو الظهور <bdi dir="ltr">1500%</bdi> في <bdi dir="ltr">12</bdi> شهرًا</span><small>ما الذي يحدث في مشروع بهذا الهدف، وكيف يُقاس الشهر بشهر.</small></a></li>'
 '</ul>'
 '<p>نشر تفاصيل حالة عميل يحتاج موافقته، ولهذا ننشر ما وافق عليه العملاء فقط. وإن كنت عميلًا لدينا وتريد نشر حالتك، أخبرنا وسنجهزها بالأرقام التي تقبل نشرها.</p>'
 '</section>'

 '<section><h2>لماذا لا ننشر كل المشاريع</h2>'
 '<p>كثير من عملائنا يعملون في أسواق تنافسية، ونشر تفاصيل مشروعهم يعني كشف كلماتهم المستهدفة وبنية موقعهم لمن ينافسهم. '
 'ولهذا ننشر الحالات التي يوافق أصحابها على النشر، ونكتفي بذكر المنهج في غيرها.</p>'
 '<p>وما نستطيع أن نلتزم به في كل مشروع هو ما لا يحتاج رقمًا لنشره: خطة مكتوبة، وتنفيذ على الموقع نفسه، وتقارير شهرية تعرض ما تغيّر وما لم يتغيّر.</p>'
 '</section>'

 '<section class="card" style="margin-top:32px;text-align:center">'
 '<h2 style="margin-top:0">تريد أن تعرف ما يمكن أن يتحقق في موقعك؟</h2>'
 '<p>أرسل لنا الرابط، ونرد بتصور أولي عن الحالة والخطوة التالية.</p>'
 '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> تواصل معنا على واتساب</a></p></section>')

idx_schema = [ORG,
  breadcrumb_schema([('الرئيسية', '/'), ('دراسات الحالة', None)], BASE + '/case-studies'),
  {"@context": "https://schema.org", "@type": "CollectionPage", "@id": BASE + "/case-studies#page",
   "url": BASE + "/case-studies", "name": "دراسات الحالة | سيو كرافت",
   "inLanguage": "ar", "dateModified": "2026-12-01",
   "isPartOf": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"}}]

page('case-studies.html', 'دراسات الحالة: أرقام نشرناها وكيف نعمل | سيو كرافت',
     'دراسات حالة سيو كرافت بالأرقام المنشورة على الموقع: نمو الظهور 1500% في 12 شهرًا، وكيف يُدار المشروع ويُقاس شهرًا بشهر.',
     BASE + '/case-studies', idx_schema, idx, '/case-studies.html')

# ---------- /case-studies/visibility-growth ----------
cs = (crumbs([('الرئيسية', '/'), ('دراسات الحالة', '/case-studies'), ('دراسة حالة', None)]) +
 '<h1>نمو الظهور <bdi dir="ltr">1500%</bdi> في <bdi dir="ltr">12</bdi> شهرًا</h1>'
 '<p class="lead">هذا الرقم منشور على الصفحة الرئيسية، وهو نتيجة مشروع عملنا عليه اثني عشر شهرًا. هذه الصفحة تشرح كيف يُدار مشروع بهذا الهدف، وكيف يُقاس، وما لا يعنيه الرقم.</p>'

 '<section class="card" style="margin-top:24px"><h2 style="margin-top:0">ماذا يعني «نمو الظهور» بالضبط</h2>'
 '<p>الظهور (Impressions) هو عدد المرات التي ظهرت فيها صفحات الموقع في نتائج البحث، كما تقيسه Google Search Console. '
 'نموه يعني أن الموقع صار يظهر لعدد أكبر من عمليات البحث، أو في مراتب أعلى تُتيح له أن يُرى. '
 'هو مؤشر على اتساع الحضور، لا على المبيعات، ولهذا نقرأه مع النقرات والاستفسارات لا وحده.</p>'
 '<p>والرقم <bdi dir="ltr">1500%</bdi> يعني أن الظهور ارتفع بمقدار <bdi dir="ltr">15</bdi> ضعفًا، أي صار نحو <bdi dir="ltr">16</bdi> ضعف ما كان عليه خلال اثني عشر شهرًا. رقم كبير، ولذلك يحتاج سياقًا: '
 'من نقطة بداية صغيرة يسهل أن تنمو النسبة بسرعة، والنمو من قاعدة كبيرة أصعب. ولهذا لا نعرض الرقم كوعد لأحد، بل كدليل على أن المنهج يعمل في مشروع طويل.</p>'
 '</section>'

 '<section><h2>ما الذي يحدث في مشروع بهذا الهدف</h2>'
 '<p>مشروع يمتد سنة لا يُدار بحركة واحدة، بل بأربع مراحل، كل واحدة تبني على التي قبلها:</p>'
 '<div class="feats tl" style="max-width:none">'
 '<div class="feat"><span aria-hidden="true" class="chip">1</span><div class="fb2"><div class="ft">الأساس: الفهرسة والبنية</div>'
 '<p class="fd">إصلاح ما يمنع الفهرسة، وبناء خريطة موقع صحيحة، وتنظيم الصفحات في بنية واضحة، وتحديد نقطة البداية بالأرقام قبل أي تغيير.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">2</span><div class="fb2"><div class="ft">صفحات الخدمات</div>'
 '<p class="fd">صفحة لكل خدمة تخدم كلمة واضحة، بمحتوى يجيب على أسئلة من يبحث، لا نصًا عامًا يُنسخ من مكان آخر.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">3</span><div class="fb2"><div class="ft">المحتوى الذي يوسّع الظهور</div>'
 '<p class="fd">مقالات وصفحات أسئلة تستهدف بحثًا لم يكن الموقع يظهر له أصلًا، وكل واحدة مرتبطة بالخدمة التي تخدمها.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">4</span><div class="fb2"><div class="ft">التقوية والقياس الشهري</div>'
 '<p class="fd">روابط داخلية منظمة، وتحسينات على الصفحات التي تظهر بلا نقرات، ومراجعة شهرية تقرر ما يُضاعف وما يتوقف.</p></div></div>'
 '</div></section>'

 '<section><h2>كيف يُقاس الشهر بشهر</h2>'
 '<ul class="tick">'
 '<li><b>الظهور والنقرات:</b> من Search Console، مقارنة بالشهر السابق وبالشهر نفسه من السنة الماضية عند الإمكان.</li>'
 '<li><b>عدد الكلمات التي يظهر لها الموقع:</b> هل تتزايد أم ثابتة؟ هذا مؤشر أسرع من الترتيب نفسه.</li>'
 '<li><b>الصفحات المفهرسة:</b> هل الصفحات الجديدة تدخل الفهرس، أم تبقى مستبعدة؟</li>'
 '<li><b>الاستفسارات:</b> الرقم الذي يهم في النهاية، ومصدره من المحادثة الأولى مع العميل.</li>'
 '</ul>'
 '<p>وننشر التقرير كما هو: الشهور التي تحركت فيها الأرقام، والشهور التي لم تتحرك. المنهج الذي يعمل لا يعني أن كل شهر أفضل من سابقه.</p>'
 '</section>'

 '<section><h2>ما لا يعنيه هذا الرقم</h2>'
 '<ul style="list-style:none;padding:0;margin:0">'
 '<li style="padding:10px 0;border-bottom:1px solid rgba(20,26,58,.08);color:var(--muted)">— لا يعني أن كل مشروع سيحقق نفس النسبة. البداية والصعوبة والمنافسة تختلف من سوق لآخر.</li>'
 '<li style="padding:10px 0;border-bottom:1px solid rgba(20,26,58,.08);color:var(--muted)">— لا يعني ضمان ترتيب في كلمة معينة. الظهور يتسع بطرق كثيرة، وأكثرها لا علاقة له بالمركز الأول.</li>'
 '<li style="padding:10px 0;border-bottom:1px solid rgba(20,26,58,.08);color:var(--muted)">— لا يعني زيادة مبيعات بنفس النسبة. الظهور يجلب الفرصة، والصفحة والسعر والخدمة تحولها أو تفقدها.</li>'
 '<li style="padding:10px 0;color:var(--muted)">— لا يعني نتيجة سريعة. الرقم تحقق على مدى اثني عشر شهرًا، والعمل التراكمي هو ما أنتجه.</li>'
 '</ul></section>'

 '<section class="card" style="margin-top:32px;text-align:center">'
 '<h2 style="margin-top:0">تريد خطة مثل هذه لموقعك؟</h2>'
 '<p>نبدأ بفحص يحدد من أين تنطلق، ثم خطة مكتوبة لاثني عشر شهرًا بمراحل واضحة.</p>'
 '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> تواصل معنا على واتساب</a></p></section>'

 '<section><h2>اقرأ أيضًا</h2><ul class="svc">'
 '<li><a href="/blog/seo-cost-saudi"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg><span>كم تكلفة تحسين محركات البحث</span><small>ما الذي يحدد السعر وما تدفع مقابله.</small></a></li>'
 '<li><a href="/blog/measurement-reports"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg><span>كيف تقيس التسويق</span><small>الأرقام التي تهم صاحب العمل.</small></a></li>'
 '<li><a href="/seo-services"><svg aria-hidden="true" class="ic"><use href="#i-srv"></use></svg><span>خدمات SEO</span><small>ما ننفذه على الموقع والمحتوى والروابط.</small></a></li>'
 '</ul></section>')

cs_url = BASE + '/case-studies/visibility-growth'
cs_schema = [ORG,
  breadcrumb_schema([('الرئيسية', '/'), ('دراسات الحالة', '/case-studies'), ('دراسة حالة', None)], cs_url),
  {"@context": "https://schema.org", "@type": "Article", "@id": cs_url + '#article',
   "headline": 'دراسة حالة: نمو الظهور 1500% في 12 شهرًا',
   "description": 'كيف يُدار مشروع سيو بهدف نمو الظهور، وكيف يُقاس شهرًا بشهر، وما لا يعنيه الرقم.',
   "inLanguage": "ar", "datePublished": "2026-12-01", "dateModified": "2026-12-01",
   "mainEntityOfPage": {"@type": "WebPage", "@id": cs_url},
   "image": BASE + "/assets/og-default.png",
   "author": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"}}]

page('case-studies/visibility-growth.html',
     'دراسة حالة: نمو الظهور 1500% في 12 شهرًا | سيو كرافت',
     'كيف يدار مشروع سيو لمدة سنة: الأساس والبنية، وصفحات الخدمات، والمحتوى، والقياس الشهري، وما يعنيه نمو الظهور 1500% وما لا يعنيه.',
     cs_url, cs_schema, cs)

print('case studies written')
