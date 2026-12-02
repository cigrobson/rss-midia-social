"""Telas do vídeo Atalho IA (1920x1080) e thumbnail (1280x720) de 02/12/2026. Paleta ameixa-menta."""
from PIL import Image, ImageDraw, ImageFont
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + {"b": "InterDisplay-Bold.otf", "sb": "Inter-SemiBold.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf"}[w], s)
P = dict(bg="#1C1430", ink="#FFFFFF", acc="#5EEAD4", acc2="#F9A8D4", mut="#B9B2CC", line="#3A2F55", card="#271D40")
W, H, M = 1920, 1080, 120

def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        s = (cur + " " + w).strip()
        if d.textlength(s, font=f) <= mw: cur = s
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out
def para(d, x, y, t, f, fill, mw, gap=1.28):
    for ln in wrap(d, t, f, mw): d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y
def base(kicker, fonte):
    im = Image.new("RGB", (W, H), P["bg"]); d = ImageDraw.Draw(im)
    d.ellipse([W - 520, -380, W + 380, 420], fill="#251A3F")
    d.text((M, 70), kicker, font=font("sb", 30), fill=P["acc"])
    nm = "ATALHO IA · Robson Santos da Silva, Dr."; fn = font("m", 28)
    d.text((W - M - d.textlength(nm, font=fn), 72), nm, font=fn, fill=P["mut"])
    if fonte:
        d.line([(M, H - 120), (W - M, H - 120)], fill=P["line"], width=2)
        para(d, M, H - 98, fonte, font("r", 25), P["mut"], W - 2 * M)
    return im, d
def bullets(d, y, items, size=46, x=M, mw=W - 2 * M):
    f = font("m", size)
    for it in items:
        d.ellipse([x, y + size * 0.42, x + 16, y + size * 0.42 + 16], fill=P["acc"])
        y = para(d, x + 44, y, it, f, P["ink"], mw - 44, 1.25) + 26
    return y

T = []
# 0 tarefa
im, d = base("ATALHO IA · PLANEJAR AULA", "Fonte: OCDE, TALIS 2024, nota sobre o Brasil (dados autodeclarados; coleta pelo Inep em jun. e jul. de 2024)")
d.text((M - 8, 170), "77%", font=font("b", 300), fill=P["acc"])
para(d, M, 520, "dos professores brasileiros que usam IA geram com ela planos de aula ou atividades", font("m", 46), P["mut"], 1100)
para(d, M, 720, "Planejar uma aula com IA em 3 passos", font("b", 82), P["ink"], W - 2 * M, 1.1)
T.append(im)
# 1 Gemini
im, d = base("FERRAMENTA INDICADA 1", "Fontes: guia do LIA (lia.digitalinteligencia.com); Google for Education, página Gemini for Education (acesso em 01/12/2026)")
para(d, M, 170, "Gemini for Education (Google)", font("b", 86), P["ink"], W - 2 * M, 1.1)
bullets(d, 340, ["Cria planos de aula a partir de objetivos de aprendizagem e normas educacionais",
                 "A instituição pode adquiri-lo sem custo financeiro, segundo o Google",
                 "Dados da conta institucional não são usados para treinar modelos"])
T.append(im)
# 2 Claude e ChatGPT
im, d = base("FERRAMENTAS INDICADAS 2 E 3", "Fontes: guia do LIA; OpenAI, \"ChatGPT para professores\" (19/11/2025) e Central de Ajuda da OpenAI")
y = 170
for nome, desc in [("Claude (Anthropic)", "Planos de aula e rubricas de avaliação"), ("ChatGPT (OpenAI)", "Exercícios em níveis diferentes de dificuldade")]:
    d.text((M, y), nome, font=font("b", 64), fill=P["acc"]); para(d, M, y + 86, desc, font("m", 46), P["ink"], W - 2 * M); y += 220
d.rounded_rectangle([M, y + 10, W - M, y + 190], radius=18, fill=P["card"])
para(d, M + 40, y + 40, "ChatGPT para Professores, com proteção para dados de alunos: só para escolas dos EUA, grátis até jun. de 2028", font("m", 42), P["acc2"], W - 2 * M - 80)
T.append(im)
# 3-5 passos
passos = [("1", "Dê o contexto", ["Série e componente curricular", "Habilidades da BNCC que a aula deve trabalhar", "Tempo disponível", "O que a turma já estudou"]),
          ("2", "Peça a estrutura", ["Objetivos de aprendizagem", "Sequência de atividades com o tempo de cada uma", "Materiais e forma de avaliação", "Uma versão com mais apoio e outra para quem avança mais rápido"]),
          ("3", "Revise antes de usar", ["Conceitos e datas corretos", "Códigos das habilidades conferidos na BNCC", "Tempo das atividades cabe na aula", "Ajuste ao ritmo e às dificuldades da turma"])]
for n, t, its in passos:
    im, d = base(f"PASSO {n} DE 3", "BNCC: Base Nacional Comum Curricular")
    d.text((M - 10, 130), n, font=font("b", 380), fill=P["acc"])
    para(d, 470, 200, t, font("b", 84), P["ink"], W - 470 - M)
    bullets(d, 360, its, 44, x=470, mw=W - 470 - M)
    T.append(im)
# 6 cuidado
im, d = base("CUIDADO COM DADOS DE ESTUDANTES", "Fonte: Lei 13.709/2018 (LGPD), art. 14")
para(d, M, 170, "Não envie nomes, notas, laudos ou outros dados pessoais de estudantes", font("b", 72), P["ink"], W - 2 * M, 1.12)
bullets(d, 460, ["LGPD, art. 14: o tratamento de dados de crianças e adolescentes deve ser feito no melhor interesse deles",
                 "Se a escola oferece conta institucional, use essa conta e siga as regras da rede de ensino"])
T.append(im)
# 7 LIA
im, d = base("MAIS ATALHOS", "")
d.text((M - 6, 150), "334", font=font("b", 260), fill=P["acc"])
para(d, M, 450, "ferramentas de IA organizadas por tarefa, com guias de uso", font("b", 64), P["ink"], 1300, 1.12)
d.text((M, 640), "lia.digitalinteligencia.com", font=font("sb", 56), fill=P["acc2"])
d.text((M, 760), "Sábado: resumir documentos longos com IA", font=font("m", 44), fill=P["ink"])
d.text((M, 900), "youtube.com/@cigrobson · @robsonss_digital · linkedin.com/in/cigrobson", font=font("r", 36), fill=P["mut"])
T.append(im)
for i, im in enumerate(T): im.save(f"video_telas/{i:02d}.png")
# thumbnail
th = Image.new("RGB", (1280, 720), P["bg"]); d = ImageDraw.Draw(th)
d.ellipse([820, -260, 1500, 420], fill="#251A3F")
d.text((70, 50), "ATALHO IA", font=font("sb", 40), fill=P["acc"])
d.text((60, 95), "77%", font=font("b", 250), fill=P["acc"])
para(d, 70, 380, "dos professores brasileiros que usam IA geram planos de aula", font("sb", 40), P["mut"], 1150)
para(d, 70, 500, "Planejar aula com IA em 3 passos", font("b", 76), P["ink"], 1140, 1.05)
th.save("thumbnail.png")
