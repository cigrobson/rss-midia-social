"""Telas do vídeo (1920x1080), do Reel (1080x1920) e thumbnail (1280x720) de 01/12/2026."""
import sys, os
from PIL import Image, ImageDraw, ImageFont

F = "/usr/share/fonts/opentype/inter/"
def font(w, s):
    return ImageFont.truetype(F + {"b": "InterDisplay-Bold.otf", "sb": "Inter-SemiBold.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf"}[w], s)

PAL_V = dict(bg="#F3F0E8", ink="#1B2433", acc="#1F7A5A", acc2="#B5651D", mut="#5D6470", track="#E2DDD1", bar="#9DB8AC", grid="#E9E5DB")
PAL_R = dict(bg="#14213D", ink="#FFFFFF", acc="#FCA311", acc2="#7FD1B9", mut="#AEB7C7", track="#263555", bar="#8FA3C4", grid="#1A2A4B")

FONTE_TIC = "Fonte: Cetic.br/NIC.br, TIC Governo 2025 (coleta jul/2025 a abr/2026; divulgada em 23/07/2026)"

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def para(d, xy, text, f, fill, maxw, gap=1.25):
    x, y = xy
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y

def base(W, H, P, kicker, fonte):
    im = Image.new("RGB", (W, H), P["bg"]); d = ImageDraw.Draw(im)
    step = 60
    for x in range(0, W, step): d.line([(x, 0), (x, H)], fill=P["grid"], width=1)
    for y in range(0, H, step): d.line([(0, y), (W, y)], fill=P["grid"], width=1)
    m = int(W * 0.0625)
    if kicker:
        d.text((m, int(H * 0.06)), kicker, font=font("sb", int(W * 0.0145)), fill=P["acc"])
        nm = "Robson Santos da Silva, PhD"; fn = font("m", int(W * 0.0145))
        d.text((W - m - d.textlength(nm, font=fn), int(H * 0.06)), nm, font=fn, fill=P["mut"])
    if fonte:
        fy = H - int(H * 0.1)
        d.line([(m, fy - 22), (W - m, fy - 22)], fill=P["track"], width=2)
        para(d, (m, fy), fonte, font("r", int(W * 0.0125)), P["mut"], W - 2 * m)
    return im, d, m

def bars(d, P, x0, y, W, m, items, lab_w, f_lab, f_val, h=44, gap=34, maxv=100):
    bx0 = x0 + lab_w; bx1 = W - m - 190
    for it in items:
        lab, v, hi = it
        ly = para(d, (x0, y), lab, f_lab, P["ink"], lab_w - 30, 1.15)
        cy = y + max(h, ly - y) / 2 - h / 2 if ly - y > h else y
        d.rounded_rectangle([bx0, cy, bx1, cy + h], radius=8, fill=P["track"])
        d.rounded_rectangle([bx0, cy, bx0 + (bx1 - bx0) * v / maxv, cy + h], radius=8, fill=P["acc"] if hi else P["bar"])
        s = f"{v}%"; d.text((W - m - d.textlength(s, font=f_val), cy - 6), s, font=f_val, fill=P["acc"] if hi else P["ink"])
        y = max(ly, cy + h) + gap
    return y

def title(d, P, m, y, text, W, size):
    return para(d, (m, y), text, font("b", size), P["ink"], W - 2 * m, 1.12)

# ------------------------------------------------------------------ vídeo
def video(out):
    W, H, P = 1920, 1080, PAL_V; K = "IA NAS ORGANIZAÇÕES"
    os.makedirs(out, exist_ok=True); telas = []
    fl, fv, fs = font("r", 38), font("b", 50), font("r", 34)

    im, d, m = base(W, H, P, K, FONTE_TIC)
    d.text((m, 230), "27%", font=font("b", 250), fill=P["acc"])
    para(d, (m + 10, 500), "das prefeituras brasileiras usaram IA nos 12 meses anteriores à pesquisa", font("m", 46), P["ink"], 820)
    d.text((1060, 230), "58%", font=font("b", 250), fill=P["acc2"])
    para(d, (1070, 500), "dos órgãos públicos estaduais usam IA", font("m", 46), P["ink"], 700)
    telas.append(im)

    im, d, m = base(W, H, P, K, "Fonte: Cetic.br, release da TIC Governo 2025 (23/07/2026)")
    y = title(d, P, m, 200, "TIC Governo 2025: a pesquisa", W, 76) + 40
    for t in ["Pesquisa do Cetic.br (NIC.br), feita a cada dois anos; esta é a 7ª edição",
              "Entrevistas por telefone de julho de 2025 a abril de 2026",
              "576 órgãos públicos federais e estaduais e 3.253 prefeituras",
              "Resultados divulgados em 23 de julho de 2026"]:
        d.ellipse([m, y + 18, m + 14, y + 32], fill=P["acc"]); y = para(d, (m + 40, y), t, font("r", 44), P["ink"], W - 2 * m - 40) + 26
    telas.append(im)

    im, d, m = base(W, H, P, K, FONTE_TIC)
    y = title(d, P, m, 190, "Uso de IA nas prefeituras, por porte do município", W, 64) + 60
    bars(d, P, m, y, W, m, [("Mais de 500 mil habitantes", 85, True), ("Capitais", 81, False), ("Todas as prefeituras", 27, False), ("Até 10 mil habitantes", 22, False)], 620, fl, fv)
    telas.append(im)

    im, d, m = base(W, H, P, K, FONTE_TIC)
    y = title(d, P, m, 190, "Órgãos federais e estaduais que usam IA, por poder", W, 64) + 60
    bars(d, P, m, y, W, m, [("Judiciário", 94, True), ("Ministério Público", 92, False), ("Legislativo", 83, False), ("Executivo", 55, False)], 620, fl, fv)
    telas.append(im)

    def grouped(t, sub, rows, legend):
        im, d, m = base(W, H, P, K, FONTE_TIC)
        y = title(d, P, m, 170, t, W, 62) + 18
        if sub: y = para(d, (m, y), sub, fs, P["mut"], W - 2 * m) + 10
        lx = m
        for (nm, col) in legend:
            d.rounded_rectangle([lx, y + 8, lx + 34, y + 34], radius=6, fill=col); d.text((lx + 48, y), nm, font=fs, fill=P["ink"]); lx += 90 + d.textlength(nm, font=fs)
        y += 80; bx0 = m + 640; bx1 = W - m - 190
        for lab, vals in rows:
            para(d, (m, y + 14), lab, fl, P["ink"], 600)
            for (v, (nm, col)) in zip(vals, legend):
                d.rounded_rectangle([bx0, y, bx1, y + 38], radius=8, fill=P["track"])
                d.rounded_rectangle([bx0, y, bx0 + (bx1 - bx0) * v / 100, y + 38], radius=8, fill=col)
                s = f"{v}%"; d.text((W - m - d.textlength(s, font=font("b", 44)), y - 6), s, font=font("b", 44), fill=P["ink"]); y += 50
            y += 40
        return im
    leg = [("Prefeituras", P["acc"]), ("Órgãos estaduais", P["acc2"])]
    telas.append(grouped("Aplicações de IA mais comuns", "percentuais divulgados pelo Cetic.br para cada grupo", [("Automatização de processos", (14, 38)), ("Mineração de texto e análise de linguagem", (12, 34))], leg))

    im, d, m = base(W, H, P, K, FONTE_TIC)
    y = title(d, P, m, 190, "IA generativa nas prefeituras", W, 70) + 70
    for v, t in [("31%", "têm iniciativas de uso em processos internos"), ("17%", "já usam em serviços ao público")]:
        d.text((m, y - 30), v, font=font("b", 150), fill=P["acc"]); para(d, (m + 400, y + 30), t, font("m", 50), P["ink"], W - 2 * m - 400); y += 230
    telas.append(im)

    telas.append(grouped("IA generativa: uso, formação e regras", None, [("Iniciativas em processos internos", (31, 56)), ("Curso ou treinamento", (14, 44)), ("Guia, manual ou diretrizes de uso", (10, 30))], leg))

    im, d, m = base(W, H, P, K, FONTE_TIC)
    y = title(d, P, m, 170, "Barreiras citadas pelas prefeituras", W, 64) + 50
    bars(d, P, m, y, W, m, [("Falta de capacitação", 40, True), ("Não é prioridade de governo", 36, False), ("Sem necessidade ou interesse", 35, False), ("Disponibilidade e qualidade dos dados", 35, False), ("Custos elevados", 34, False)], 720, font("r", 36), font("b", 46), h=38, gap=30)
    telas.append(im)

    im, d, m = base(W, H, P, K, FONTE_TIC)
    y = title(d, P, m, 200, "Limites dos dados", W, 76) + 40
    for t in ["Percentuais declarados pelos gestores entrevistados", "Não medem a qualidade nem o resultado do uso", "A divulgação não traz recorte por estado"]:
        d.ellipse([m, y + 18, m + 14, y + 32], fill=P["acc2"]); y = para(d, (m + 40, y), t, font("r", 48), P["ink"], W - 2 * m - 40) + 30
    telas.append(im)

    im, d, m = base(W, H, P, K, "Fonte: Jornal da USP, \"Novo centro com apoio da USP vai usar IA para ajudar a gestão pública paulista na análise de leis e decretos\" (24/06/2026)")
    y = title(d, P, m, 170, "Exemplo em São Paulo: Centro de IA e Gestão Pública", W, 62) + 24
    y = para(d, (m, y), "Criado por pesquisadores da USP e da Secretaria da Casa Civil do Estado de SP, com apoio da Fapesp. Desenvolve protótipos para acompanhar a tramitação de decretos e projetos de lei, apontar referências a normas revogadas e resumir pareceres extensos.", font("r", 42), P["ink"], W - 2 * m) + 40
    d.rectangle([m, y, m + 10, y + 150], fill=P["acc"])
    yy = para(d, (m + 40, y + 6), "\"A ferramenta não decide nada.\"", font("b", 60), P["acc"], W - 2 * m)
    d.text((m + 40, yy + 12), "Marcelo Fantinato, coordenador (EACH-USP)", font=font("m", 38), fill=P["mut"])
    telas.append(im)

    im, d, m = base(W, H, P, K, "Sugestões do canal a partir da TIC Governo 2025 (Cetic.br)")
    y = title(d, P, m, 180, "Três medidas para começar", W, 76) + 50
    for i, t in enumerate(["Publicar diretrizes de uso de IA generativa, com regras para dados pessoais e revisão humana",
                           "Formar servidores a partir das tarefas que eles já fazem com IA",
                           "Organizar os dados da administração antes de contratar soluções (35% das prefeituras citam os dados como barreira)"], 1):
        d.ellipse([m, y, m + 70, y + 70], fill=P["acc"]); n = str(i); fn = font("b", 44)
        d.text((m + 35 - d.textlength(n, font=fn) / 2, y + 8), n, font=fn, fill="#FFFFFF")
        y = para(d, (m + 110, y + 6), t, font("r", 44), P["ink"], W - 2 * m - 110) + 40
    telas.append(im)

    im, d, m = base(W, H, P, K, None)
    y = title(d, P, m, 220, "Quarta-feira: Atalho IA", W, 80) + 10
    y = para(d, (m, y), "como planejar uma aula com inteligência artificial", font("m", 52), P["acc"], W - 2 * m) + 70
    for t in ["Guias de ferramentas por tarefa: lia.digitalinteligencia.com", "YouTube: youtube.com/@cigrobson", "Instagram: @robsonss_digital", "LinkedIn: linkedin.com/in/cigrobson"]:
        y = para(d, (m, y), t, font("r", 44), P["ink"], W - 2 * m) + 18
    telas.append(im)

    for i, t in enumerate(telas): t.save(f"{out}/{i:02d}.png")
    return len(telas)

# ------------------------------------------------------------------ Reel
def reel(out):
    W, H, P = 1080, 1920, PAL_R; os.makedirs(out, exist_ok=True); telas = []
    K = "IA NAS ORGANIZAÇÕES"; m = 80
    def big(num, txt, sub=None, color=None):
        im, d, _ = base(W, H, P, K, FONTE_TIC)
        d.text((m, 520), num, font=font("b", 300), fill=color or P["acc"])
        y = para(d, (m + 6, 900), txt, font("b", 64), P["ink"], W - 2 * m, 1.15)
        if sub: para(d, (m + 6, y + 40), sub, font("m", 44), P["mut"], W - 2 * m)
        return im
    telas.append(big("27%", "das prefeituras brasileiras usaram IA", "TIC Governo 2025, Cetic.br · coleta de julho de 2025 a abril de 2026"))
    im, d, _ = base(W, H, P, K, FONTE_TIC)
    y = para(d, (m, 330), "Uso de IA nas prefeituras, por porte", font("b", 70), P["ink"], W - 2 * m) + 120
    for v, t, c in [("85%", "cidades com mais de 500 mil habitantes", P["acc"]), ("22%", "cidades com até 10 mil habitantes", P["acc2"])]:
        d.text((m, y), v, font=font("b", 230), fill=c); y = para(d, (m + 6, y + 260), t, font("m", 52), P["ink"], W - 2 * m) + 110
    telas.append(im)
    im, d, _ = base(W, H, P, K, FONTE_TIC)
    y = para(d, (m, 330), "IA generativa nas prefeituras", font("b", 72), P["ink"], W - 2 * m) + 110
    for v, t, hi in [(31, "têm iniciativas em processos internos", True), (14, "oferecem curso ou treinamento", False), (10, "têm guia ou diretrizes de uso", False)]:
        d.text((m, y), f"{v}%", font=font("b", 130), fill=P["acc"] if hi else P["ink"])
        y = para(d, (m + 6, y + 160), t, font("m", 48), P["ink"], W - 2 * m) + 20
        d.rounded_rectangle([m, y, W - m, y + 34], radius=10, fill=P["track"]); d.rounded_rectangle([m, y, m + (W - 2 * m) * v / 100, y + 34], radius=10, fill=P["acc"] if hi else P["bar"]); y += 110
    telas.append(im)
    telas.append(big("40%", "das prefeituras citam a falta de capacitação como barreira", None, P["acc2"]))
    im, d, _ = base(W, H, P, K, None)
    y = para(d, (m, 560), "Análise completa hoje, às 16h, no YouTube", font("b", 84), P["ink"], W - 2 * m, 1.12) + 60
    y = para(d, (m, y), "youtube.com/@cigrobson", font("b", 60), P["acc"], W - 2 * m) + 60
    para(d, (m, y), "Órgãos estaduais, barreiras e um exemplo de São Paulo", font("m", 48), P["mut"], W - 2 * m)
    telas.append(im)
    for i, t in enumerate(telas): t.save(f"{out}/{i:02d}.png")

# ------------------------------------------------------------------ thumbnail
def thumb(path):
    W, H, P = 1280, 720, PAL_V
    im = Image.new("RGB", (W, H), P["ink"]); d = ImageDraw.Draw(im)
    d.text((70, 60), "27%", font=font("b", 300), fill="#7FD1A8")
    para(d, (80, 400), "das prefeituras usaram IA", font("b", 72), "#FFFFFF", 1100)
    para(d, (80, 500), "10% têm guia ou diretrizes de uso de IA generativa", font("m", 46), "#F3F0E8", 1150)
    d.text((80, 640), "TIC Governo 2025 · Cetic.br", font=font("sb", 32), fill="#9DB8AC")
    im.save(path)

if __name__ == "__main__":
    what = sys.argv[1]
    if what == "video": print(video(sys.argv[2]))
    elif what == "reel": reel(sys.argv[2])
    elif what == "thumb": thumb(sys.argv[2])
