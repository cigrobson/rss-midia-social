"""Monta o vídeo Atalho IA de 02/12: telas trocadas no início de cada trecho (tempos da transcrição), 0,5 s de silêncio antes da voz."""
import json
from build_lib import build, find
W = json.load(open("work/words_video.json"))
W = [x for x in (W["words"] if isinstance(W, dict) else W) if x["type"] == "word"]
marks = ["Setenta e sete", "O guia do", "O Claude da", "Passo um", "Passo dois", "Passo três", "Ao usar essas", "O LIA reúne"]
idx = []; a = 0
for mk in marks:
    i = find(W, mk, a); idx.append(i); a = i + 1
starts = [W[i]["start"] for i in idx]
T, total = build([f"video_telas/{i:02d}.png" for i in range(8)], starts, "work/voz_video.mp3", "../../gerador/trilha_atalho.wav", "video_atalho_planejar_aula.mp4", (1920, 1080), tail=1.5, vol=0.14)
print(json.dumps({"starts": [round(s, 2) for s in starts], "T": [round(t, 2) for t in T], "total": round(total, 2)}))
