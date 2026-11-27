import json, subprocess, os, random
from playwright.sync_api import sync_playwright
ACC=[("#00E5FF","#FF2E88"),("#B4FF39","#00A3FF"),("#FFB020","#7C4DFF"),("#FF5470","#00D1B2"),("#7CF5FF","#FFD23F"),("#C084FC","#22D3EE")]
TRANS=["smoothup","slideleft","fadeblack","wipeup","circleopen","smoothleft"]
def css(a):
    return f"""*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px}}
body{{background:#0A0A0A;color:#fff;font-family:Inter,sans-serif;position:relative;overflow:hidden}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(120px);opacity:.35}}
.brand{{position:absolute;top:110px;left:0;right:0;text-align:center;font-weight:800;font-size:40px;letter-spacing:.08em}} .brand span{{color:{a}}}
.wrap{{position:absolute;left:90px;right:90px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}}
.k{{font-weight:700;font-size:44px;color:{a};text-transform:uppercase;letter-spacing:.1em;margin-bottom:36px}}
h1{{font-weight:900;font-size:100px;line-height:1.02;letter-spacing:-.02em}} h1 em{{font-style:normal;color:{a}}}
p{{font-size:56px;line-height:1.3;color:#D6D6D6;margin-top:44px}} p b{{color:#fff}}
.tool{{margin-top:44px;font-size:50px;color:#D6D6D6;line-height:1.25}} .tool b{{display:block;color:{a};font-size:62px}}
.n{{font-weight:900;font-size:300px;line-height:.9;color:{a}}}
.foot{{position:absolute;bottom:150px;left:0;right:0;text-align:center;font-size:36px;color:#8A8A8A}}"""
pauta=json.load(open("pauta.json"))
with sync_playwright() as pw:
    br=pw.chromium.launch(); pg=br.new_page(viewport={"width":1080,"height":1920},device_scale_factor=1)
    for idx,v in enumerate(pauta):
        a,b=ACC[(idx+1)%len(ACC)]; tr=TRANS[(idx+1)%len(TRANS)]
        G=f'<div class="glow" style="background:{a};top:-300px;right:-400px"></div><div class="glow" style="background:{b};bottom:-350px;left:-400px"></div>'
        B=f'<div class="brand">ATALHO <span>IA</span><div style="font-size:30px;font-weight:500;letter-spacing:.03em;color:#BDBDBD;margin-top:12px">por Robson Santos da Silva</div></div>'
        sc=[f'<div class="wrap"><div class="k">{v["k"]}</div><h1>{v["h"]}</h1><p>{v["sub"]}</p></div>',
            '<div class="wrap"><div class="k">Ferramentas indicadas</div>'+"".join(f'<div class="tool"><b>{t}</b>{d}</div>' for t,d in v["tools"])+'</div>']
        sc+= [f'<div class="wrap"><div class="n">{i}</div><h1>{t}</h1><p>{d}</p></div>' for i,(t,d) in enumerate(v["steps"],1)]
        sc.append('<div class="wrap"><div class="k">Mais atalhos</div><h1>334 ferramentas de IA organizadas por tarefa</h1><p><b>lia.digitalinteligencia.com</b><br>Siga para um atalho de IA por dia.</p></div>')
        d=f"v/{v['slug']}"; os.makedirs(d,exist_ok=True)
        for i,s in enumerate(sc):
            pg.set_content(f"<html><head><meta charset='utf-8'><style>{css(a)}</style></head><body>{G}{B}{s}<div class='foot'>Fonte: guia do LIA – Laboratório de IA Aplicada</div></body></html>")
            pg.screenshot(path=f"{d}/{i}.png")
        D=5.5; inp=" ".join(f"-loop 1 -t {D} -i {d}/{i}.png" for i in range(6))
        fc="";prev="[0]"
        for i in range(1,6):
            lab=f"[x{i}]" if i<5 else ",format=yuv420p[v]"
            fc+=f"{prev}[{i}]xfade=transition={tr}:duration=0.4:offset={5.1*i:.1f}{lab};"; prev=f"[x{i}]"
        cmd=f'ffmpeg -y -loglevel error {inp} -i trilha.wav -filter_complex "{fc.rstrip(";")}" -map "[v]" -map 6:a -r 30 -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 160k -shortest {d}.mp4'
        subprocess.run(cmd,shell=True,check=True); print(v["slug"],a,tr)
    br.close()
