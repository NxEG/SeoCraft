# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '/downloads/sc_tree/_build')
from build import *

WA = 'https://wa.link/e0v3om'

contact_main = (
 crumbs([('الرئيسية', '/'), ('اتصل بنا', None)]) +
 '<h1>اتصل بنا</h1>'
 '<p class="lead">قناة التواصل الوحيدة معنا هي واتساب. لا يوجد على الموقع نموذج اتصال ولا بريد إلكتروني منشور، لأن كل مشروع يبدأ بمحادثة نفهم فيها الحالة قبل أن نرسل أي عرض.</p>'

 '<section class="card" style="margin-top:28px;text-align:center">'
 '<h2 style="margin-top:0">راسلنا على واتساب</h2>'
 '<p>اضغط الزر وستفتح محادثة مباشرة. اكتب لنا سطرين عن موقعك وما تريد الوصول إليه، وسنرد عليك بالخطوة التالية.</p>'
 '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> ابدأ محادثة واتساب</a></p>'
 '<p style="color:var(--muted);font-size:14px;margin-bottom:0">نرد في أقرب وقت خلال ساعات العمل، وغالبًا في اليوم نفسه.</p>'
 '</section>'

 '<section><h2>ماذا ترسل في أول رسالة</h2>'
 '<p>كلما كانت رسالتك الأولى أوضح، كان ردنا الأول أنفع. هذه العناصر تكفي لنبدأ:</p>'
 '<div class="feats two tl">'
 '<div class="feat"><span aria-hidden="true" class="chip">1</span><div class="fb2"><div class="ft">رابط موقعك</div>'
 '<p class="fd">الرابط الحالي، أو كلمة «لا يوجد موقع بعد» إن كنت تبدأ من الصفر. إن كان لديك موقع قديم معطّل أرسله أيضًا.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">2</span><div class="fb2"><div class="ft">نشاطك ومن تبيع له</div>'
 '<p class="fd">ما تبيعه، وفي أي مدينة أو منطقة تخدم عملاءك، وهل تبيع للأفراد أم للشركات. هذه المعلومة تغيّر الكلمات المستهدفة بالكامل.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">3</span><div class="fb2"><div class="ft">ما تريد الوصول إليه</div>'
 '<p class="fd">زيارات، أو طلبات شراء، أو مكالمات، أو حجوزات، أو ظهور لاسم نشاطك. حدد النتيجة التي تحسبها نجاحًا، لا الوسيلة فقط.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">4</span><div class="fb2"><div class="ft">أي قيد تعرفه</div>'
 '<p class="fd">ميزانية تقريبية، أو موعد نهائي، أو منصة موقعك، أو تجربة سابقة لم تنجح. القيود تختصر الطريق ولا تضيّقه.</p></div></div>'
 '</div>'
 '<p>لا نطلب منك في الرسالة الأولى أي مستند أو رقم هوية أو بيانات دفع. المحادثة الأولى تعريفية فقط.</p></section>'

 '<section><h2>ماذا يحدث بعد رسالتك</h2>'
 '<div class="feats two tl">'
 '<div class="feat"><span aria-hidden="true" class="chip">1</span><div class="fb2"><div class="ft">رد أولي وتصور</div>'
 '<p class="fd">نقرأ موقعك ونرد بتصور مختصر: أين المشكلة الأوضح، وهل ما تريده يناسب حالتك أصلًا. أحيانًا يكون الرد أن ما تحتاجه ليس خدمة نقدمها.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">2</span><div class="fb2"><div class="ft">أسئلة قبل السعر</div>'
 '<p class="fd">نسأل عن حجم الموقع وعدد الخدمات والمنافسين ومن ينفّذ التعديلات. السعر قبل هذه الأسئلة يكون رقمًا بلا معنى.</p></div></div>'
 '<div class="feat"><span aria-hidden="true" class="chip">3</span><div class="fb2"><div class="ft">عرض سعر مكتوب</div>'
 '<p class="fd">مستند يحدد النطاق والمدة والدفعات وما لن نفعله. تقرأه على راحتك، ولا يبدأ شيء قبل موافقتك الكتابية عليه.</p></div></div>'
 '</div></section>'

 '<section><h2>ما لا يحدث عبر واتساب</h2>'
 '<ul class="tick">'
 '<li>لا نستقبل أي مبلغ على واتساب ولا نطلب بيانات بطاقة في المحادثة. الدفع يُتفق عليه كتابيًا في عرض السعر ويُسدَّد بالقناة المذكورة فيه.</li>'
 '<li>لا نعطي سعرًا نهائيًا قبل فهم المشروع. الأرقام المعروضة في صفحة الباقات هي أسعار بداية معلنة، والسعر النهائي يأتي في العرض.</li>'
 '<li>لا نوعد بترتيب محدد في جوجل ولا بعدد زيارات، لا في المحادثة ولا خارجها.</li>'
 '<li>لا نرسل رسائل جماعية أو عروضًا ترويجية على واتساب. المحادثة تبقى بيننا وبينك.</li>'
 '</ul></section>'

 '<section><h2>تريد قراءة شيء قبل أن تراسل</h2>'
 '<p>هذه الصفحات تجيب على أغلب ما يُسأل في الرسالة الأولى:</p>'
 '<ul class="svc">'
 '<li><a href="/faq"><svg aria-hidden="true" class="ic"><use href="#i-doc"></use></svg><span>الأسئلة الشائعة</span><small>المدة، والتكلفة، والضمانات، وطريقة البدء.</small></a></li>'
 '<li><a href="/about"><svg aria-hidden="true" class="ic"><use href="#i-star"></use></svg><span>من نحن</span><small>كيف نعمل وما لا نفعله في المشروع.</small></a></li>'
 '<li><a href="/seo-services"><svg aria-hidden="true" class="ic"><use href="#i-srv"></use></svg><span>خدمات SEO</span><small>ما ننفذه فعليًا على الموقع والمحتوى والروابط.</small></a></li>'
 '</ul></section>'

 '<section class="card" style="margin-top:32px;text-align:center">'
 '<h2 style="margin-top:0">جاهز للبدء؟</h2>'
 '<p>أرسل رابط موقعك في رسالة واحدة، وسنعود إليك بتصور أولي عن الحالة والخطوة التالية.</p>'
 '<p><a class="btn" href="' + WA + '" rel="noopener" target="_blank"><svg aria-hidden="true" class="ic"><use href="#i-wa"></use></svg> تواصل معنا على واتساب</a></p></section>')

contact_schema = [ORG,
  breadcrumb_schema([('الرئيسية', '/'), ('اتصل بنا', None)], BASE + '/contact'),
  {"@context": "https://schema.org", "@type": "ContactPage", "@id": BASE + "/contact#page",
   "url": BASE + "/contact", "name": "اتصل بنا | سيو كرافت",
   "inLanguage": "ar", "dateModified": "2026-12-01",
   "isPartOf": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"}}]

page('contact.html', 'اتصل بنا | سيو كرافت لخدمات SEO',
     'التواصل مع سيو كرافت عبر واتساب: ماذا ترسل في أول رسالة، وكيف يسير الرد والعرض، وما لا يحدث عبر المحادثة. لا نموذج اتصال ولا بريد منشور.',
     BASE + '/contact', contact_schema, contact_main, '/contact.html')

print('contact written')
