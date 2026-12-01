# -*- coding: utf-8 -*-
import sys, os, subprocess, json
sys.path.insert(0, '/downloads/sc_tree/_build')
from imgdata import *

ROOT = '/downloads/sc_tree'
OUT = ROOT + '/assets/img'
TMP = '/tmp/imgbuild'
os.makedirs(TMP, exist_ok=True)
W, WA, WB, A = '#fff', 'rgba(255,255,255,.16)', 'rgba(255,255,255,.5)', '#ffd37a'


def S(w=8, c=W, f='none', extra=''):
    return 'stroke="%s" stroke-width="%s" fill="%s" stroke-linecap="round" stroke-linejoin="round" %s' % (c, w, f, extra)


def magnify():
    return ('<circle cx="240" cy="230" r="150" %s/><circle cx="240" cy="230" r="100" %s/><circle cx="240" cy="230" r="50" %s/>'
            '<line x1="350" y1="340" x2="450" y2="440" %s/><circle cx="410" cy="110" r="14" fill="%s"/><circle cx="90" cy="400" r="10" fill="%s"/>'
            % (S(14, W, WA), S(5, WB), S(5, WB), S(30, A), WB, WB))

def coins():
    out = ''
    for i, (y, w) in enumerate([(380, 300), (310, 300), (240, 300), (170, 300)]):
        out += '<rect x="%d" y="%d" width="%d" height="56" rx="22" %s/>' % (120, y, w, S(6, W, A if i == 3 else WA))
    out += '<circle cx="400" cy="110" r="64" %s/><circle cx="400" cy="110" r="38" %s/>' % (S(10, A), S(4, WB))
    return out

def checklist():
    out = ''
    for i in range(5):
        y = 70 + i * 84
        hi = i == 2
        out += '<circle cx="110" cy="%d" r="30" %s/>' % (y + 30, S(6, A if hi else W, 'rgba(255,211,122,.25)' if hi else WA))
        out += '<path d="M96 %d l10 11 l20 -22" %s/>' % (y + 30, S(7, A if hi else W))
        out += '<rect x="170" y="%d" width="%d" height="26" rx="13" fill="%s"/>' % (y + 17, [300, 250, 320, 220, 280][i], A if hi else WB)
    return out

def audit():
    out = '<path d="M130 50 H340 L420 130 V440 a24 24 0 0 1 -24 24 H154 a24 24 0 0 1 -24 -24 Z" %s/><path d="M340 50 V130 H420" %s/>' % (S(8, W, WA), S(6, WB))
    for i, w in enumerate([220, 160, 250, 120]):
        out += '<rect x="170" y="%d" width="%d" height="22" rx="11" fill="%s"/>' % (190 + i * 52, w, WB)
    out += '<path d="M390 330 l56 100 h-112 Z" %s/><line x1="390" y1="365" x2="390" y2="395" %s/><circle cx="390" cy="412" r="4" fill="#3b2d00"/>' % (S(7, A, 'rgba(255,211,122,.9)'), S(7, '#3b2d00'))
    return out

def hexpath(cx, cy, r):
    import math
    pts = [(cx + r * math.cos(math.radians(60 * k - 30)), cy + r * math.sin(math.radians(60 * k - 30))) for k in range(6)]
    return 'M' + ' L'.join('%.1f %.1f' % p for p in pts) + ' Z'

def hexnet():
    import math
    out = ''
    for k in range(6):
        a = math.radians(60 * k)
        x, y = 250 + 190 * math.cos(a), 250 + 190 * math.sin(a)
        out += '<line x1="250" y1="250" x2="%.1f" y2="%.1f" %s/>' % (x, y, S(4, WB))
        out += '<path d="%s" %s/><circle cx="%.1f" cy="%.1f" r="9" fill="%s"/>' % (hexpath(x, y, 46), S(6, W, WA), x, y, A if k % 2 == 0 else WB)
    out += '<path d="%s" %s/><path d="%s" %s/>' % (hexpath(250, 250, 84), S(10, W, 'rgba(255,211,122,.28)'), hexpath(250, 250, 44), S(5, A))
    return out

def pin():
    out = ''
    for i in range(6):
        out += '<line x1="%d" y1="40" x2="%d" y2="470" %s/>' % (60 + i * 80, 100 + i * 60, S(3, 'rgba(255,255,255,.2)'))
        out += '<line x1="40" y1="%d" x2="470" y2="%d" %s/>' % (80 + i * 70, 60 + i * 74, S(3, 'rgba(255,255,255,.2)'))
    out += '<ellipse cx="250" cy="390" rx="170" ry="48" %s/><ellipse cx="250" cy="390" rx="110" ry="30" %s/><ellipse cx="250" cy="390" rx="50" ry="14" %s/>' % (S(4, WB), S(5, WB), S(6, W, WA))
    out += '<path d="M250 380 C190 300 160 270 160 210 a90 90 0 0 1 180 0 C340 270 310 300 250 380 Z" %s/><circle cx="250" cy="210" r="36" fill="%s"/>' % (S(8, W, 'rgba(255,211,122,.92)'), W)
    return out

def shop():
    out = ''
    for r in range(3):
        for c in range(3):
            hi = (r, c) == (1, 1)
            out += '<rect x="%d" y="%d" width="96" height="96" rx="22" %s/>' % (60 + c * 116, 60 + r * 116, S(5, A if hi else W, 'rgba(255,211,122,.55)' if hi else WA))
    out += '<path d="M290 300 h200 l-26 120 a20 20 0 0 1 -20 16 h-108 a20 20 0 0 1 -20 -16 Z" %s/><path d="M335 300 a55 55 0 0 1 110 0" %s/>' % (S(8, W, 'rgba(20,26,90,.55)'), S(8))
    return out

def bubbles():
    pts = [(250, 240, 90, 1), (120, 120, 46, 0), (380, 110, 56, 0), (400, 330, 66, 0), (130, 360, 58, 0), (260, 440, 34, 0), (60, 250, 28, 0)]
    out = ''
    for x, y, r, hi in pts[1:]:
        out += '<line x1="250" y1="240" x2="%d" y2="%d" %s/>' % (x, y, S(4, WB))
    for x, y, r, hi in pts:
        out += '<circle cx="%d" cy="%d" r="%d" %s/>' % (x, y, r, S(6, A if hi else W, 'rgba(255,211,122,.3)' if hi else WA))
    out += '<circle cx="245" cy="235" r="30" %s/><line x1="268" y1="258" x2="296" y2="286" %s/>' % (S(7, A), S(9, A))
    return out

def wire():
    out = '<rect x="50" y="50" width="410" height="420" rx="28" %s/>' % S(7, W, WA)
    out += '<rect x="80" y="80" width="350" height="130" rx="16" fill="%s"/>' % WB
    out += '<rect x="100" y="104" width="190" height="20" rx="10" fill="#fff"/><rect x="100" y="140" width="130" height="14" rx="7" fill="rgba(255,255,255,.8)"/>'
    for i in range(3):
        out += '<rect x="%d" y="240" width="104" height="96" rx="14" %s/>' % (80 + i * 123, S(4, W, 'rgba(255,255,255,.1)'))
    out += '<rect x="80" y="364" width="230" height="14" rx="7" fill="%s"/><rect x="80" y="392" width="170" height="14" rx="7" fill="%s"/><rect x="300" y="396" width="130" height="46" rx="23" fill="%s"/>' % (WB, WB, A)
    return out

def chain():
    out = ('<g transform="rotate(-35 250 250)"><rect x="40" y="170" width="260" height="150" rx="75" %s/><rect x="200" y="170" width="260" height="150" rx="75" %s/></g>' % (S(26, W), S(26, A)))
    for x, y in [(70, 90), (440, 100), (60, 430), (440, 420), (250, 40)]:
        out += '<circle cx="%d" cy="%d" r="14" fill="%s"/><line x1="%d" y1="%d" x2="250" y2="250" %s/>' % (x, y, WB, x, y, S(3, 'rgba(255,255,255,.28)'))
    return out

def skyline():
    out = ''
    blds = [(50, 250, 90), (150, 170, 100), (260, 70, 110, 1), (380, 200, 90)]
    for b in blds:
        x, y, w = b[:3]
        hi = len(b) > 3
        out += '<rect x="%d" y="%d" width="%d" height="%d" rx="10" %s/>' % (x, y, w, 440 - y, S(6, A if hi else W, 'rgba(255,211,122,.3)' if hi else WA))
        for r in range(int((440 - y) / 46)):
            for c in range(2):
                out += '<rect x="%d" y="%d" width="18" height="18" rx="4" fill="%s"/>' % (x + 20 + c * 36, y + 24 + r * 46, A if hi else WB)
    out += '<line x1="20" y1="440" x2="490" y2="440" %s/>' % S(7)
    out += '<path d="M410 330 l45 -40 l45 40" %s/>' % S(7, A)
    return out

def cross():
    out = '<rect x="90" y="40" width="330" height="330" rx="70" %s/>' % S(8, W, WA)
    out += '<path d="M255 110 v190 M160 205 h190" %s/>' % S(34, A)
    out += '<polyline points="20,440 130,440 170,390 215,480 270,400 310,440 490,440" %s/>' % S(9)
    return out

def plate():
    out = ('<circle cx="255" cy="240" r="170" %s/><circle cx="255" cy="240" r="125" %s/><circle cx="255" cy="240" r="70" %s/>' % (S(10, W, WA), S(5, WB), S(8, A)))
    out += '<path d="M30 110 v110 M54 110 v110 M78 110 v110 M30 220 q24 22 48 0 M54 220 v200" %s/>' % S(8)
    out += '<path d="M470 110 q-40 60 0 130 v180" %s/>' % S(8)
    return out

def steps():
    out = ''
    for i in range(3):
        out += '<rect x="%d" y="%d" width="140" height="%d" rx="18" %s/>' % (50 + i * 150, 330 - i * 100, 150 + i * 100, S(6, A if i == 2 else W, 'rgba(255,211,122,.4)' if i == 2 else WA))
    out += '<path d="M110 280 Q180 120 270 150 T420 80" %s/>' % S(5, WB, 'none', 'stroke-dasharray="4 14"')
    out += '<line x1="440" y1="70" x2="440" y2="20" %s/><path d="M440 20 l62 18 l-62 18 Z" fill="%s"/>' % (S(8), A)
    return out

def split():
    out = '<rect x="20" y="60" width="220" height="380" rx="26" %s/><rect x="270" y="60" width="220" height="380" rx="26" %s/>' % (S(5, W, WA), S(5, A, 'rgba(255,211,122,.12)'))
    for i, h in enumerate([240, 190, 130, 60]):
        out += '<rect x="%d" y="%d" width="34" height="%d" rx="12" fill="%s"/>' % (48 + i * 48, 400 - h, h, WB)
    out += '<path d="M295 400 C340 390 360 330 390 280 S450 160 470 100" %s/><circle cx="470" cy="100" r="14" fill="%s"/>' % (S(11, A), A)
    return out

def browser():
    out = '<rect x="30" y="50" width="450" height="310" rx="28" %s/><line x1="30" y1="112" x2="480" y2="112" %s/>' % (S(7, W, WA), S(5, WB))
    out += ''.join('<circle cx="%d" cy="81" r="9" fill="%s"/>' % (68 + i * 30, A if i == 0 else WB) for i in range(3))
    out += '<path d="M180 190 l-60 52 l60 52 M330 190 l60 52 l-60 52" %s/><line x1="275" y1="180" x2="235" y2="304" %s/>' % (S(14), S(14, A))
    out += '<rect x="205" y="395" width="100" height="40" rx="12" %s/><line x1="255" y1="360" x2="255" y2="395" %s/><line x1="120" y1="470" x2="390" y2="470" %s/><line x1="255" y1="435" x2="255" y2="470" %s/>' % (S(5, W, WA), S(5), S(5), S(5))
    out += '<rect x="90" y="450" width="60" height="40" rx="10" %s/><rect x="360" y="450" width="60" height="40" rx="10" %s/>' % (S(4, W, WA), S(4, W, WA))
    return out

def bars():
    out = '<line x1="40" y1="450" x2="480" y2="450" %s/>' % S(6)
    for i, h in enumerate([120, 170, 220, 280, 340]):
        out += '<rect x="%d" y="%d" width="62" height="%d" rx="14" %s/>' % (60 + i * 84, 450 - h, h, S(5, A if i == 4 else W, 'rgba(255,211,122,.7)' if i == 4 else WA))
    out += '<polyline points="91,230 175,190 259,150 343,120 427,60" %s/>' % S(6, WB)
    for x, y in [(91, 230), (175, 190), (259, 150), (343, 120), (427, 60)]:
        out += '<circle cx="%d" cy="%d" r="10" fill="%s"/>' % (x, y, W)
    return out

def phones():
    out = '<rect x="50" y="80" width="170" height="340" rx="36" %s/><line x1="100" y1="112" x2="170" y2="112" %s/>' % (S(8, W, WA), S(7, WB))
    out += '<rect x="85" y="150" width="100" height="70" rx="14" fill="%s"/><rect x="85" y="240" width="100" height="14" rx="7" fill="%s"/><rect x="85" y="268" width="70" height="14" rx="7" fill="%s"/>' % (WB, WB, WB)
    out += '<rect x="260" y="140" width="230" height="220" rx="24" %s/><line x1="260" y1="190" x2="490" y2="190" %s/><circle cx="288" cy="166" r="7" fill="%s"/>' % (S(7, W, WA), S(4, WB), A)
    out += '<rect x="285" y="215" width="180" height="22" rx="11" fill="%s"/><rect x="285" y="255" width="130" height="16" rx="8" fill="%s"/>' % (WB, WB)
    out += '<path d="M200 460 H300 M236 430 L200 460 L236 490 M264 430 L300 460 L264 490" %s/>' % S(9, A)
    return out

def social():
    out = ''
    for r in range(2):
        for c in range(3):
            out += '<rect x="%d" y="%d" width="142" height="190" rx="26" %s/>' % (30 + c * 160, 90 + r * 210, S(6, W, WA))
    out += '<path d="M101 170 c-30 -34 -64 -2 -34 32 l34 30 l34 -30 c30 -34 -4 -66 -34 -32 Z" fill="%s"/>' % A
    out += '<path d="M222 160 h80 a14 14 0 0 1 14 14 v40 a14 14 0 0 1 -14 14 h-44 l-24 22 v-22 h-12 a14 14 0 0 1 -14 -14 v-40 a14 14 0 0 1 14 -14 Z" %s/>' % S(6, W)
    out += '<path d="M390 160 l50 36 l-50 36 Z" %s/>' % S(6, W, A)
    for c in range(3):
        out += '<rect x="%d" y="%d" width="90" height="14" rx="7" fill="%s"/><rect x="%d" y="%d" width="60" height="14" rx="7" fill="%s"/>' % (56 + c * 160, 330 + 0, WB, 56 + c * 160, 360, WB)
    return out

def sparkle():
    out = '<path d="M155 395 H395 a26 26 0 0 0 26 -26 V150 a26 26 0 0 0 -26 -26 H155 a26 26 0 0 0 -26 26 V369 a26 26 0 0 0 26 26 Z" %s/>' % S(0, WA, WA)
    out += '<rect x="120" y="110" width="320" height="250" rx="30" %s/><path d="M180 360 l-30 56 l86 -56" %s/>' % (S(7, W, 'rgba(255,255,255,.1)'), S(7, W, 'rgba(255,255,255,.1)'))
    for i, w in enumerate([220, 170, 200]):
        out += '<rect x="150" y="%d" width="%d" height="16" rx="8" fill="%s"/>' % (220 + i * 36, w, WB)
    out += '<path d="M330 40 Q338 120 400 140 Q338 160 330 240 Q322 160 260 140 Q322 120 330 40 Z" %s/>' % S(5, A, A)
    out += '<path d="M430 220 Q434 250 460 260 Q434 270 430 300 Q426 270 400 260 Q426 250 430 220 Z" fill="%s"/><path d="M80 80 Q84 100 104 106 Q84 112 80 132 Q76 112 56 106 Q76 100 80 80 Z" fill="%s"/>' % (W, W)
    return out

def tiers():
    out = ''
    for i, (w, y) in enumerate([(200, 70), (300, 210), (420, 350)]):
        x = 250 - w // 2 + 10
        hi = i == 0
        out += '<rect x="%d" y="%d" width="%d" height="110" rx="26" %s/>' % (x, y, w, S(6, A if hi else W, 'rgba(255,211,122,.55)' if hi else WA))
        for k in range(i + 2):
            out += '<path d="M%d %d l10 11 l20 -22" %s/>' % (x + 34 + k * 56, y + 56, S(7, '#3b2d00' if hi else W))
    return out

def landing():
    out = '<rect x="40" y="40" width="430" height="430" rx="30" %s/>' % S(7, W, WA)
    out += '<rect x="80" y="90" width="250" height="26" rx="13" fill="#fff"/><rect x="80" y="134" width="190" height="18" rx="9" fill="%s"/>' % WB
    out += '<rect x="80" y="190" width="350" height="130" rx="22" %s/><path d="M110 300 l60 -50 l50 36 l70 -66 l90 80" %s/>' % (S(5, WB, 'rgba(255,255,255,.08)'), S(6))
    out += '<rect x="140" y="360" width="230" height="64" rx="32" fill="%s"/><rect x="190" y="384" width="130" height="16" rx="8" fill="#3b2d00"/>' % A
    return out

def target():
    out = '<circle cx="230" cy="240" r="170" %s/><circle cx="230" cy="240" r="115" %s/><circle cx="230" cy="240" r="60" %s/><circle cx="230" cy="240" r="16" fill="%s"/>' % (S(8, W, WA), S(6, WB), S(6, W), A)
    out += '<path d="M255 215 L420 70" %s/><path d="M420 70 h-6 M420 70 v6 M395 55 l40 -10 l-10 40 Z" %s/>' % (S(10, A), S(5, A, A))
    for i, h in enumerate([70, 110, 160]):
        out += '<rect x="%d" y="%d" width="34" height="%d" rx="10" fill="%s"/>' % (390 + i * 0, 0, 0, WB)
    out += ''.join('<rect x="%d" y="%d" width="32" height="%d" rx="10" fill="%s"/>' % (380 + i * 44, 460 - h, h, WB) for i, h in enumerate([70, 110, 160]))
    return out

def linkscan():
    out = '<g transform="rotate(-35 220 230)"><rect x="60" y="150" width="200" height="120" rx="60" %s/><rect x="170" y="150" width="200" height="120" rx="60" %s/></g>' % (S(20, W), S(20, WB))
    out += '<circle cx="340" cy="320" r="96" %s/><line x1="410" y1="392" x2="470" y2="452" %s/>' % (S(12, A, 'rgba(255,211,122,.15)'), S(26, A))
    for x, y in [(70, 90), (420, 90), (70, 430)]:
        out += '<circle cx="%d" cy="%d" r="12" fill="%s"/>' % (x, y, WB)
    return out

def pwa():
    out = '<rect x="130" y="40" width="210" height="420" rx="42" %s/><line x1="190" y1="76" x2="280" y2="76" %s/>' % (S(8, W, WA), S(7, WB))
    out += '<rect x="172" y="120" width="126" height="126" rx="30" fill="%s"/><path d="M215 183 l20 20 l30 -36" %s/>' % (A, S(9, '#3b2d00'))
    out += '<rect x="172" y="280" width="126" height="16" rx="8" fill="%s"/><rect x="172" y="312" width="90" height="16" rx="8" fill="%s"/>' % (WB, WB)
    out += '<path d="M420 120 v150 M370 230 l50 50 l50 -50" %s/><line x1="380" y1="330" x2="460" y2="330" %s/>' % (S(14, A), S(8, A))
    return out

def frames():
    out = ''
    for x, y, w, h, hi in [(40, 60, 230, 170, 0), (290, 60, 180, 170, 0), (40, 250, 150, 220, 0), (210, 250, 260, 220, 1)]:
        out += '<rect x="%d" y="%d" width="%d" height="%d" rx="26" %s/>' % (x, y, w, h, S(6, A if hi else W, 'rgba(255,211,122,.22)' if hi else WA))
    out += '<path d="M310 320 l90 52 l-90 52 Z" %s/>' % S(6, A, A)
    out += '<path d="M60 200 l50 -60 l40 40 l30 -30 l60 50" %s/><circle cx="85" cy="100" r="14" fill="%s"/>' % (S(5, WB), WB)
    return out

def talk():
    out = '<path d="M60 70 h260 a30 30 0 0 1 30 30 v130 a30 30 0 0 1 -30 30 h-150 l-70 60 v-60 h-40 a30 30 0 0 1 -30 -30 v-130 a30 30 0 0 1 30 -30 Z" %s/>' % S(8, W, WA)
    out += '<path d="M200 230 h250 a30 30 0 0 1 30 30 v120 a30 30 0 0 1 -30 30 h-30 v60 l-70 -60 h-150 a30 30 0 0 1 -30 -30 v-120 a30 30 0 0 1 30 -30 Z" %s/>' % S(8, A, 'rgba(255,211,122,.28)')
    out += ''.join('<rect x="%d" y="%d" width="%d" height="16" rx="8" fill="%s"/>' % (100, 110 + i * 38, w, W) for i, w in enumerate([190, 140, 100]))
    out += ''.join('<rect x="%d" y="%d" width="%d" height="16" rx="8" fill="%s"/>' % (240, 290 + i * 38, w, A) for i, w in enumerate([190, 120]))
    return out

def growth():
    out = ''.join('<line x1="30" y1="%d" x2="490" y2="%d" %s/>' % (80 + i * 90, 80 + i * 90, S(3, 'rgba(255,255,255,.2)')) for i in range(5))
    out += '<path d="M30 430 C120 420 160 380 220 330 S320 250 370 170 S450 80 490 50" %s/>' % S(14, A)
    out += '<path d="M30 430 C120 420 160 380 220 330 S320 250 370 170 S450 80 490 50 V470 H30 Z" fill="rgba(255,255,255,.1)"/>'
    for x, y in [(110, 410), (240, 318), (370, 172), (480, 55)]:
        out += '<circle cx="%d" cy="%d" r="20" %s/>' % (x, y, S(7, W, '#3d4fff'))
    return out

def cards3():
    out = ''
    for i, (x, y, h) in enumerate([(40, 160, 300), (190, 100, 360), (340, 40, 420)]):
        hi = i == 2
        out += '<rect x="%d" y="%d" width="130" height="%d" rx="26" %s/>' % (x, y, h, S(6, A if hi else W, 'rgba(255,211,122,.3)' if hi else WA))
        out += '<rect x="%d" y="%d" width="70" height="14" rx="7" fill="%s"/>' % (x + 30, y + 36, A if hi else W)
        for k in range(i + 3):
            out += '<rect x="%d" y="%d" width="90" height="10" rx="5" fill="%s"/>' % (x + 20, y + 80 + k * 30, WB)
    return out

MOTIF = {k: v for k, v in globals().items() if callable(v) and k in
         'magnify coins checklist audit hexnet pin shop bubbles wire chain skyline cross plate steps split browser bars phones social sparkle tiers landing target linkscan pwa frames talk growth cards3'.split()}

LOGO = 'file://' + ROOT + '/assets/seocraft-lockup.svg'
FONT_B = 'file://' + ROOT + '/assets/noto-ar-bold.woff2'
FONT_R = 'file://' + ROOT + '/assets/noto-ar-regular.woff2'


def html(key, svc, label, motif):
    c1, c2 = PAL[svc]
    size = 74 if len(label) <= 18 else 64 if len(label) <= 26 else 56
    return '''<!doctype html><html lang="ar"><meta charset="utf-8"><style>
@font-face{font-family:N;src:url(%s);font-weight:700}@font-face{font-family:N;src:url(%s);font-weight:400}
*{box-sizing:border-box;margin:0}html{direction:ltr;width:1200px;height:630px;overflow:hidden}body{width:1200px;height:630px;overflow:hidden;font-family:N,sans-serif;color:#fff;
background:linear-gradient(135deg,%s,%s);position:relative;direction:rtl}
.bg1{position:absolute;width:760px;height:760px;border-radius:50%%;left:-260px;top:-300px;background:rgba(255,255,255,.07)}
.bg2{position:absolute;width:520px;height:520px;border-radius:50%%;right:-180px;bottom:-260px;background:rgba(255,255,255,.06)}
.art{position:absolute;left:44px;top:40px;width:520px;height:520px}
.col{position:absolute;right:64px;top:58px;width:560px;text-align:right}
.chip{display:inline-block;font-size:27px;font-weight:700;padding:6px 22px 8px;border-radius:99px;background:rgba(255,255,255,.18);border:2px solid rgba(255,255,255,.35)}
h1{font-size:%dpx;line-height:1.38;font-weight:700;margin-top:26px}
p{font-size:35px;line-height:1.55;margin-top:20px;color:#ffe3a3;font-weight:700}
.band{position:absolute;right:64px;bottom:44px;width:560px;display:flex;justify-content:flex-start}
.logo{background:#fff;border-radius:22px;padding:4px 16px;display:flex;box-shadow:0 12px 30px -10px rgba(10,15,70,.5)}
.logo img{height:60px;width:auto;display:block}
</style><body><div class="bg1"></div><div class="bg2"></div>
<svg class="art" viewBox="0 0 520 520" xmlns="http://www.w3.org/2000/svg">%s</svg>
<div class="col"><span class="chip">%s</span><h1>%s</h1><p>%s</p></div>
<div class="band"><div class="logo"><img src="%s" alt=""></div></div></body></html>''' % (
        FONT_B, FONT_R, c1, c2, size, MOTIF[motif](), TAG.get(key, CAT[svc]), label, SUB[key], LOGO)


def main(only=None):
    from PIL import Image
    meta = {}
    for key, svc, label, motif, alt in ITEMS:
        if only and key not in only:
            continue
        label_ = label
        # items tuple: key, svc, label, motif, alt  (see imgdata)
        h = TMP + '/%s.html' % key
        png = TMP + '/%s.png' % key
        open(h, 'w', encoding='utf-8').write(html(key, svc, label_, motif))
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--hide-scrollbars', '--force-device-scale-factor=1',
                        '--window-size=1200,630', '--allow-file-access-from-files', '--virtual-time-budget=3000',
                        '--screenshot=' + png, 'file://' + h], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        im = Image.open(png).convert('RGB')
        assert im.size == (1200, 630), im.size
        im.save('%s/%s.jpg' % (OUT, key), 'JPEG', quality=80, optimize=True, progressive=True)
        im.resize((600, 315), Image.LANCZOS).save('%s/%s-sm.jpg' % (OUT, key), 'JPEG', quality=80, optimize=True, progressive=True)
    print('images done')


if __name__ == '__main__':
    main(sys.argv[1:] or None)
