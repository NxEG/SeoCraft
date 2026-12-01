import re,sys
sys.path.insert(0,'.')
from build import card_alt, IMGKEY
ROOT='..'
M={'/'+k[:-5]:v for k,v in IMGKEY.items() if k.startswith(('seo-services/','web-development/','digital-marketing/','backlinks/','app-development/','social-media-management/','marketing-consulting/'))}
for svc in ['seo-services','web-development','digital-marketing','backlinks','app-development','social-media-management','marketing-consulting']:
    f='%s/%s.html'%(ROOT,svc)
    s=open(f,encoding='utf-8').read()
    m=re.search(r'<section id="specialty-block">.*?</section>',s,re.S)
    if not m: continue
    blk=m.group(0)
    def li(x):
        h,t,d=x.group(1),x.group(2),x.group(3)
        k=M[h]
        return ('<li><a href="%s"><img alt="%s" decoding="async" height="315" loading="lazy" src="/assets/img/%s-sm.jpg" width="600"/><span>%s</span><small>%s</small></a></li>'%(h,card_alt(k),k,t,d))
    nb=re.sub(r'<li><a href="([^"]+)"><svg[^>]*><use[^>]*></use></svg><span>(.*?)</span><small>(.*?)</small></a></li>',li,blk)
    nb=nb.replace('<ul class="svc">','<ul class="svc pics">')
    s=s.replace(blk,nb)
    open(f,'w',encoding='utf-8').write(s)
    print('patched',svc,nb.count('<img'))
