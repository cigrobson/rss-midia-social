"""Gerador de carrosséis com variação de cor, layout e formato.
Uso: python3 gen.py post.json SAIDA [--tema N] [--layout X] [--formato F]
Sem parâmetros, a combinação é escolhida pela data (rotação diária)."""
import json, re, sys, os, datetime
from playwright.sync_api import sync_playwright

TEMAS = [
 dict(nome="noite-ambar",   bg="#0F1F3D", fg="#FFFFFF", sub="#D9E1EE", muted="#8FA0BC", ac="#E8A33D", grid=.035, dark=True),
 dict(nome="papel-terracota", bg="#F5F1E8", fg="#1B1B1B", sub="#3D3A35", muted="#7A746A", ac="#C8553D", grid=.05, dark=False),
 dict(nome="petroleo-coral", bg="#0E3B43", fg="#FFFFFF", sub="#D4E4E6", muted="#8DB3B8", ac="#FF7A59", grid=.04, dark=True),
 dict(nome="branco-azul",   bg="#FFFFFF", fg="#111827", sub="#374151", muted="#6B7280", ac="#2563EB", grid=.045, dark=False),
 dict(nome="grafite-lima",  bg="#1C1C1E", fg="#F5F5F5", sub="#D1D1D6", muted="#8E8E93", ac="#C6F432", grid=.04, dark=True),
 dict(nome="areia-verde",   bg="#EDE6D6", fg="#1F2A24", sub="#34433A", muted="#6E7B72", ac="#2F7D5B", grid=.05, dark=False),
]
LAYOUTS = ["classico", "numero", "faixa"]
FORMATOS = {"quadrado": (1080, 1080), "retrato": (1080, 1350)}
MOTIVOS = ["paineis", "rede", "documento"]
ASSINATURA = "Robson Santos da Silva, Dr."  # assinatura oficial; altere só aqui

def svg(motivo, t):
    c, a = t["fg"], t["ac"]
    base = f'fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
    if motivo == "paineis":
        return f'''<svg width="600" height="340" viewBox="0 0 600 340" {base}>
<rect x="20" y="40" width="200" height="140" rx="14"/><line x1="50" y1="85" x2="190" y2="85"/><line x1="50" y1="115" x2="160" y2="115"/><line x1="50" y1="145" x2="130" y2="145"/>
<rect x="390" y="20" width="190" height="220" rx="14"/><polyline points="415,75 430,90 455,62"/><line x1="475" y1="78" x2="555" y2="78"/>
<polyline points="415,135 430,150 455,122"/><line x1="475" y1="138" x2="555" y2="138"/><rect x="415" y="180" width="36" height="30" rx="6"/><line x1="475" y1="195" x2="555" y2="195"/>
<path d="M220 110 C 290 110, 320 130, 390 130"/><circle cx="305" cy="120" r="10"/>
<polyline points="20,315 140,298 210,305 300,285"/><polyline points="300,285 430,272 590,262" stroke="{a}" stroke-width="3.5"/>
<line x1="10" y1="330" x2="590" y2="330" stroke-opacity=".5"/></svg>'''
    if motivo == "rede":
        pts = [(80,170),(200,70),(200,270),(330,170),(460,80),(460,260),(560,170)]
        lines = [(0,1),(0,2),(1,3),(2,3),(3,4),(3,5),(4,6),(5,6),(1,4)]
        l = "".join(f'<line x1="{pts[i][0]}" y1="{pts[i][1]}" x2="{pts[j][0]}" y2="{pts[j][1]}"/>' for i,j in lines)
        n = "".join(f'<circle cx="{x}" cy="{y}" r="{18 if k!=3 else 30}" {"stroke=\""+a+"\" stroke-width=\"3.5\"" if k==3 else ""}/>' for k,(x,y) in enumerate(pts))
        return f'<svg width="640" height="340" viewBox="0 0 640 340" {base}>{l}{n}</svg>'
    return f'''<svg width="560" height="340" viewBox="0 0 560 340" {base}>
<path d="M60 20 h170 l50 50 v250 h-220 z"/><polyline points="230,20 230,70 280,70"/>
<line x1="95" y1="120" x2="245" y2="120"/><line x1="95" y1="160" x2="245" y2="160"/><line x1="95" y1="200" x2="200" y2="200"/><line x1="95" y1="240" x2="225" y2="240"/>
<path d="M400 60 l90 35 v70 c0 70 -50 110 -90 130 c-40 -20 -90 -60 -90 -130 v-70 z"/>
<polyline points="360,175 392,207 445,150" stroke="{a}" stroke-width="3.5"/></svg>'''

def css(t, W, H, layout):
    g = "255,255,255" if t["dark"] else "0,0,0"
    pad = 96
    return f"""*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px}}
body{{background:{t['bg']};color:{t['fg']};font-family:Inter,sans-serif;position:relative;overflow:hidden;
 background-image:linear-gradient(rgba({g},{t['grid']}) 1px,transparent 1px),linear-gradient(90deg,rgba({g},{t['grid']}) 1px,transparent 1px);background-size:54px 54px}}
.top{{position:absolute;top:80px;left:{pad}px;right:{pad}px;display:flex;justify-content:space-between;font-weight:600;font-size:26px;text-transform:uppercase;letter-spacing:.14em}}
.cat{{color:{t['ac']}}} .num{{color:{t['muted']}}}
h1{{font-family:'Bitstream Charter','Caladea','DejaVu Serif',serif;font-weight:700;line-height:1.08}}
p{{font-size:40px;line-height:1.42;color:{t['sub']}}} p b{{color:{t['fg']};font-weight:700}}
.bar{{width:96px;height:6px;background:{t['ac']};margin:36px 0}}
.foot{{position:absolute;left:{pad}px;right:{pad}px;bottom:64px;border-top:1px solid rgba({g},.15);padding-top:22px;display:flex;justify-content:space-between;font-size:24px;color:{t['muted']};white-space:nowrap}}
.c-wrap{{position:absolute;left:{pad}px;right:{pad}px;top:200px;bottom:170px;display:flex;flex-direction:column;justify-content:center}}
.c-wrap h1{{font-size:68px}}
.n-stat{{font-family:Inter,sans-serif;font-weight:800;font-size:{200 if H>1080 else 170}px;line-height:1;color:{t['ac']};letter-spacing:-.03em;margin-bottom:28px}}
.n-wrap h1{{font-size:52px;margin-bottom:24px}}
.band{{position:absolute;left:0;top:0;bottom:0;width:28px;background:{t['ac']}}}
.f-wrap h1{{font-size:64px}}
.f-card{{margin-top:44px;padding:44px 48px;border-radius:28px;background:rgba({g},{.06 if t['dark'] else .045});border:1px solid rgba({g},.12)}}
.cover-svg{{display:flex;justify-content:{'center' if layout!='faixa' else 'flex-start'};margin-bottom:56px}}
.cover-t{{font-size:{74 if H>1080 else 66}px}}
"""

def first_bold(html):
    m = re.search(r"<b>(.*?)</b>", html)
    return m.group(1) if m else None

def cover_html(post, t, layout, motivo):
    top = f'<div class="top"><span class="cat">{post["categoria"]}</span></div>'
    band = '<div class="band"></div>' if layout == "faixa" else ""
    stat = f'<div class="n-stat">{post["capa_numero"]}</div>' if layout == "numero" and post.get("capa_numero") else f'<div class="cover-svg">{svg(motivo, t)}</div>'
    return f'{band}{top}<div class="c-wrap">{stat}<h1 class="cover-t">{post["capa_titulo"]}</h1></div>'

def slide_html(post, t, layout, i, n, titulo, texto):
    top = f'<div class="top"><span class="cat">{post["categoria"]}</span><span class="num">{i:02d} / {n:02d}</span></div>'
    if layout == "numero" and first_bold(texto) and len(first_bold(texto)) <= 9:
        body = f'<div class="c-wrap n-wrap"><div class="n-stat">{first_bold(texto)}</div><h1>{titulo}</h1><p>{texto}</p></div>'
    elif layout == "faixa":
        body = f'<div class="band"></div><div class="c-wrap f-wrap"><h1>{titulo}</h1><div class="f-card"><p>{texto}</p></div></div>'
    else:
        body = f'<div class="c-wrap"><h1>{titulo}</h1><div class="bar"></div><p>{texto}</p></div>'
    return top + body

def foot(post):
    return f'<div class="foot"><span>{ASSINATURA}</span><span>Fonte: {post["fonte_curta"]}</span></div>'

def escolher(data=None):
    d = (data or datetime.date.today()).toordinal()
    return d % len(TEMAS), LAYOUTS[d % 3], ("retrato" if d % 2 else "quadrado"), MOTIVOS[(d // 2) % 3]

def render(post, out, tema=None, layout=None, formato=None, motivo=None):
    ti, la, fo, mo = escolher()
    ti = ti if tema is None else tema; la = layout or la; fo = formato or fo; mo = motivo or mo
    t = TEMAS[ti]; W, H = FORMATOS[fo]
    os.makedirs(out, exist_ok=True)
    pages = [cover_html(post, t, la, mo)] + [slide_html(post, t, la, i, len(post["laminas"]), a, b) for i, (a, b) in enumerate(post["laminas"], 1)]
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        files = []
        for k, body in enumerate(pages):
            pg.set_content(f"<html><head><meta charset='utf-8'><style>{css(t, W, H, la)}</style></head><body>{body}{foot(post)}</body></html>")
            f = f"{out}/{k:02d}.png"; pg.screenshot(path=f); files.append(f)
        br.close()
    return dict(tema=t["nome"], layout=la, formato=fo, motivo=mo, arquivos=files)

if __name__ == "__main__":
    a = sys.argv
    post = json.load(open(a[1])); out = a[2]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    r = render(post, out, int(opt("--tema")) if opt("--tema") else None, opt("--layout"), opt("--formato"), opt("--motivo"))
    print(json.dumps(r, ensure_ascii=False))
