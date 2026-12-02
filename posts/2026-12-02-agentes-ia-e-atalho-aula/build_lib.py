"""Monta vídeo/Reel: telas trocadas no início de cada trecho (tempos da transcrição), 0,5 s de silêncio antes da voz, trilha original."""
import json, subprocess, sys

def build(telas, starts, voz, trilha, out, size, tail=1.5, pad=0.5, vol=0.14, fade=0.4):
    dur_voz = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz]))
    total = pad + dur_voz + tail
    T = [0.0] + [s + pad for s in starts[1:]]
    n = len(telas); inp = []; fc = ""
    offs = [max(0, T[k] - fade / 2) for k in range(n)]
    for i, t in enumerate(telas):
        L = (offs[i + 1] - offs[i] + fade + 1) if i < n - 1 else total - offs[i]
        inp += ["-loop", "1", "-t", f"{L:.3f}", "-i", t]
    w, h = size
    for i in range(n):
        fc += f"[{i}:v]scale={w}:{h},format=yuv420p,setsar=1,fps=30[s{i}];"
    prev = "[s0]"
    for k in range(1, n):
        lab = "[v]" if k == n - 1 else f"[x{k}]"
        fc += f"{prev}[s{k}]xfade=transition=fade:duration={fade}:offset={offs[k]:.3f}{lab};"
        prev = lab
    ms = int(pad * 1000)
    fc += f"[{n}:a]adelay={ms}|{ms},apad=whole_dur={total:.3f}[vo];"
    fc += f"[{n+1}:a]volume={vol},afade=t=out:st={total-2:.3f}:d=2[tr];[vo][tr]amix=inputs=2:duration=first:normalize=0[a]"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", voz, "-stream_loop", "-1", "-i", trilha,
           "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-r", "30",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return T, total

def find(words, seq, after=0):
    toks = seq.split()
    for i in range(after, len(words)):
        if all(words[i + j]["text"].strip(".,:;").lower() == toks[j].lower() for j in range(len(toks))):
            return i
    raise ValueError(seq)

if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "video":
        W = [x for x in json.load(open("work/words_video.json"))["words"] if x["type"] == "word"]
        marks = ["Vinte e sete", "O Cetic.br departamento", "O uso cresce", "Entre os órgãos", "Nas prefeituras as", "A pesquisa também", "A oferta de", "A falta de capacitação", "Os percentuais são", "Em São Paulo", "A partir desses", "Na quarta-feira"]
        idx = []; a = 0
        for mk in marks:
            i = find(W, mk, a); idx.append(i); a = i + 1
        starts = [W[i]["start"] for i in idx]
        T, total = build([f"video_telas/{i:02d}.png" for i in range(12)], starts, "work/voz_video.mp3", "../../gerador/trilha_calma.wav", "video_prefeituras_ia.mp4", (1920, 1080))
    else:
        W = [x for x in json.load(open("work/words_reel.json"))["words"] if x["type"] == "word"]
        marks = ["Vinte e sete", "O uso foi", "Trinta e um", "A falta de", "A análise completa"]
        idx = []; a = 0
        for mk in marks:
            i = find(W, mk, a); idx.append(i); a = i + 1
        starts = [W[i]["start"] for i in idx]
        T, total = build([f"reel_telas/{i:02d}.png" for i in range(5)], starts, "work/voz_reel.mp3", "../../gerador/trilha_atalho.wav", "reel_prefeituras_ia.mp4", (1080, 1920), tail=1.0, vol=0.15)
    print(json.dumps({"T": [round(t, 2) for t in T], "total": round(total, 2)}))
