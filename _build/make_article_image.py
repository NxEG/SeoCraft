# -*- coding: utf-8 -*-
"""Article hero + thumbnail, from a spec on the command line.

Why this is in the repo: the previous images were produced by a script that lived in
a scratch directory and pointed at a path that no longer exists, so no image could be
regenerated or corrected. An image you cannot rebuild is an image you cannot fix.

Usage: python3 _build/make_article_image.py '<slug>' '<kicker>' '<title>' '<price line>'
Writes assets/img/<slug>.jpg (1200x630) and assets/img/<slug>-sm.jpg (600x315).
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'img')

TMPL = """<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<style>
@font-face {{ font-family:'Naskh'; src:url('file:///usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf') format('truetype'); font-weight:700; }}
@font-face {{ font-family:'Naskh'; src:url('file:///usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf') format('truetype'); font-weight:400; }}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#0f172a;font-family:'Naskh',serif;overflow:hidden}}
.wrap{{position:relative;width:1200px;height:630px;padding:64px 72px;display:flex;flex-direction:column;justify-content:space-between}}
.glow{{position:absolute;z-index:0;inset:auto -120px -180px auto;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,#1d4ed8 0%,rgba(29,78,216,0) 70%)}}
.kick{{color:#93c5fd;font-size:26px;font-weight:700;letter-spacing:.5px}}
h1{{color:#fff;font-size:64px;line-height:1.3;font-weight:700;margin-top:18px;max-width:900px}}
.price{{display:flex;gap:18px;align-items:center;margin-top:28px}}
.pill{{background:rgba(255,255,255,.10);border:2px solid rgba(255,255,255,.28);border-radius:18px;padding:14px 26px;color:#fff;font-size:30px;font-weight:700}}
.brand{{color:#cbd5e1;font-size:24px}}
.bar{{height:8px;width:150px;background:#fbbf24;border-radius:8px;margin-bottom:20px}}
</style></head><body><div class="wrap"><div class="glow"></div>
<div style="position:relative;z-index:2"><div class="bar"></div><div class="kick">{kick}</div><h1>{title}</h1>
<div class="price">{pills}</div></div>
<div class="brand" style="position:relative;z-index:2">seocraft.net · أسعار وأرقام من المصدر</div>
</div></body></html>"""


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    slug, kick, title, prices = sys.argv[1:5]
    pills = ''.join('<div class="pill">%s</div>' % p.strip() for p in prices.split('|') if p.strip())
    html = TMPL.format(kick=kick, title=title, pills=pills)
    tmp = tempfile.mkdtemp(prefix='artimg-')
    src = os.path.join(tmp, 'a.html')
    open(src, 'w', encoding='utf-8').write(html)
    png = os.path.join(tmp, 'a.png')
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--window-size=1200,630', '--screenshot=' + png, 'file://' + src],
                   check=True, capture_output=True)
    from PIL import Image
    im = Image.open(png).convert('RGB')
    im.save(os.path.join(OUT, '%s.jpg' % slug), quality=88, optimize=True, progressive=True)
    im.resize((600, 315), Image.LANCZOS).save(os.path.join(OUT, '%s-sm.jpg' % slug), quality=86)
    print('wrote %s.jpg and %s-sm.jpg' % (slug, slug))
    return 0


if __name__ == '__main__':
    sys.exit(main())
