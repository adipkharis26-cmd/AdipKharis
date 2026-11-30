# Sumber branding Ibrah Kita: python3 build.py  ->  logo.html, banner.html (lalu: node render.js untuk PNG)
mark = open('mark.svg.txt').read()
FONTS = '''@font-face{font-family:Disp;src:url("file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf")}
@font-face{font-family:Body;src:url("file:///usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")}'''
logo = f'''<!doctype html><meta charset="utf-8"><style>{FONTS}html,body{{margin:0;background:#000}}</style>
<svg id="logo" xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 400 400">
<defs><radialGradient id="bg" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="#ffe58a"/><stop offset="1" stop-color="#ffc83d"/></radialGradient></defs>
<rect width="400" height="400" fill="url(#bg)"/>
<g transform="translate(200,206) scale(0.78) translate(-200,-190)">{mark}</g></svg>'''
open('logo.html', 'w').write(logo)

def palm(x, y, h, s=1):
    f = ''.join(f'<ellipse cx="0" cy="0" rx="{95*s}" ry="{22*s}" transform="rotate({a}) translate({70*s},0)" fill="{c}" stroke="#2a1a0e" stroke-width="9"/>'
                for a, c in [(-165, '#3f9a3a'), (-125, '#46a63e'), (-80, '#3f9a3a'), (-40, '#46a63e'), (-5, '#3f9a3a'), (35, '#46a63e'), (160, '#3f9a3a')])
    return (f'<g transform="translate({x},{y})"><path d="M0 0 L{6*s} {-h}" stroke="#2a1a0e" stroke-width="{44*s}" stroke-linecap="round"/>'
            f'<path d="M0 0 L{6*s} {-h}" stroke="#8a5a2b" stroke-width="{28*s}" stroke-linecap="round"/>'
            f'<g transform="translate({6*s},{-h})">{f}<circle r="{20*s}" cx="0" cy="{16*s}" fill="#d09a30" stroke="#2a1a0e" stroke-width="7"/></g></g>')
def vine(x, y, w):
    o = ''
    for k in range(0, int(w), 150): o += f'<rect x="{x+k}" y="{y-250}" width="22" height="250" fill="#8a5a2b" stroke="#2a1a0e" stroke-width="8"/>'
    o += f'<rect x="{x-20}" y="{y-262}" width="{w+60}" height="22" rx="10" fill="#8a5a2b" stroke="#2a1a0e" stroke-width="8"/>'
    for k in range(-20, int(w)+40, 95): o += f'<ellipse cx="{x+k+40}" cy="{y-268}" rx="78" ry="46" fill="#46b83a" stroke="#2a1a0e" stroke-width="9"/>'
    for k in range(20, int(w), 110):
        for dx, dy in [(0, 0), (-22, 26), (22, 26), (0, 52), (-22, 0)]: o += f'<circle cx="{x+k+dx}" cy="{y-215+dy}" r="21" fill="#7a35a8" stroke="#2a1a0e" stroke-width="7"/>'
    return o
# kebun anggur di belakang, palem di depan; semua di luar kotak teks tengah
sides = vine(-60, 1000, 330) + vine(2330, 1000, 330) + palm(120, 1090, 660, 1.15) + palm(340, 1070, 540, 0.95) + palm(2440, 1090, 660, 1.15) + palm(2220, 1070, 540, 0.95)
banner = f'''<!doctype html><meta charset="utf-8"><style>{FONTS}html,body{{margin:0;background:#000}}
#t{{font-family:Disp;font-size:176px;line-height:1;color:#2a1a0e;letter-spacing:-2px}}
#s{{font-family:Body;font-size:46px;color:#a0602a;margin-top:20px;white-space:nowrap}}</style>
<svg id="banner" xmlns="http://www.w3.org/2000/svg" width="2560" height="1440" viewBox="0 0 2560 1440">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fd3e6"/><stop offset=".55" stop-color="#d8f2e8"/><stop offset="1" stop-color="#ffeec2"/></linearGradient>
<radialGradient id="sun" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff6c8"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient></defs>
<rect width="2560" height="1440" fill="url(#sky)"/><circle cx="1280" cy="640" r="520" fill="url(#sun)"/>
<path d="M0 930 Q300 700 640 820 T1280 780 T1960 830 T2560 740 L2560 1440 L0 1440Z" fill="#c9d890" stroke="#2a1a0e" stroke-width="10"/>
<path d="M0 1010 Q420 900 860 980 T1700 960 T2560 930 L2560 1440 L0 1440Z" fill="#e8cf98" stroke="#2a1a0e" stroke-width="10"/>
<path d="M0 1200 Q640 1120 1280 1190 T2560 1160 L2560 1440 L0 1440Z" fill="#37c9c4" stroke="#2a1a0e" stroke-width="10"/>
<g id="sides">{sides}</g>
<g id="plaque"><rect x="525" y="520" width="1510" height="400" rx="60" fill="#fffaf0" stroke="#2a1a0e" stroke-width="14"/>
<rect x="545" y="540" width="1470" height="360" rx="46" fill="none" stroke="#ffd65c" stroke-width="8"/>
<g transform="translate(578,546) scale(0.82)"><circle cx="200" cy="200" r="194" fill="#ffd65c" stroke="#2a1a0e" stroke-width="12"/><g transform="translate(200,206) scale(0.78) translate(-200,-190)">{mark}</g></g>
<foreignObject x="930" y="568" width="1090" height="330"><div xmlns="http://www.w3.org/1999/xhtml" style="margin-top:14px"><div id="t">Ibrah Kita</div><div id="s">Kisah Al-Qur'an, dekat dengan hidup kita</div></div></foreignObject></g>
</svg>'''
open('banner.html', 'w').write(banner)
