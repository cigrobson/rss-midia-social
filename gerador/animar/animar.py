"""Motor de vídeo animado de RSS: roteiro JSON + narração + tempos por palavra -> MP4.

Uso:
  python3 -I gerador/animar/animar.py ROTEIRO.json --voz voz.mp3 --palavras words.json \
      --formato vertical|horizontal --saida SAIDA.mp4 [--trilha trilha.mp3] [--efeito swish.mp3] \
      [--tempo 1.0] [--quadros]

--quadros  só gera PNGs (meio e fim de cada cena) em SAIDA_quadros/ para conferência; não renderiza o vídeo.
--tempo    acelera a fala sem mudar o tom (ex.: 1.1 = 10% mais rápida). Os tempos das palavras são
           os da fala ORIGINAL; o script converte.
Requisitos: Chrome em /usr/bin/google-chrome (ou CHROME=...), playwright (python), ffmpeg, numpy, Pillow.
"""
import argparse, json, os, pathlib, re, subprocess, sys, unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
FPS = 30
LEAD = 0.40     # silêncio antes da fala (s)
CAUDA = 1.6     # tela final após a fala (s)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def carregar_palavras(p):
    d = json.load(open(p, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("words") or d.get("palavras") or []
    out = []
    for w in d:
        if w.get("type", "word") != "word":
            continue
        out.append({"t": w.get("text", w.get("t")), "s": float(w.get("start", w.get("s"))), "e": float(w.get("end", w.get("e")))})
    return out


def achar(palavras, ancora, desde=0):
    """Índice da primeira palavra (>= desde) onde a sequência da âncora começa."""
    alvo = [norm(x) for x in ancora.split() if norm(x)]
    for i in range(desde, len(palavras)):
        ok = True
        for k, a in enumerate(alvo):
            if i + k >= len(palavras) or not norm(palavras[i + k]["t"]).startswith(a):
                ok = False
                break
        if ok:
            return i
    raise SystemExit(f"Âncora não encontrada na transcrição: '{ancora}' (a partir da palavra {desde})")


def resolver(roteiro, palavras):
    cenas = roteiro["cenas"]
    idx = 0
    for c in cenas:
        if "inicio" not in c:
            raise SystemExit(f"Cena sem 'inicio': {c}")
        i = 0 if c is cenas[0] else achar(palavras, c["inicio"], idx)
        c["_i"] = i
        c["t0"] = -1.0 if c is cenas[0] else palavras[i]["s"] - 0.15
        idx = i
    fim = palavras[-1]["e"]
    for k, c in enumerate(cenas):
        c["t1"] = cenas[k + 1]["t0"] if k + 1 < len(cenas) else fim + 99
        i0 = c["_i"]
        if "quando" in c:
            c["tq"] = palavras[achar(palavras, c["quando"], i0)]["s"]
        if "chips_quando" in c:
            c["tq_chips"] = palavras[achar(palavras, c["chips_quando"], i0)]["s"]
        for it in c.get("itens", []):
            if isinstance(it, dict) and "quando" in it:
                it["tq"] = palavras[achar(palavras, it["quando"], i0)]["s"]
    return fim


def ruido():
    import numpy as np
    from PIL import Image
    for i in range(4):
        f = AQUI / f"ruido{i}.png"
        if not f.exists():
            n = np.random.default_rng(i).normal(128, 40, (512, 512)).clip(0, 255).astype("uint8")
            Image.fromarray(n, "L").save(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roteiro"); ap.add_argument("--voz", required=True); ap.add_argument("--palavras", required=True)
    ap.add_argument("--formato", default="vertical", choices=["vertical", "horizontal"]); ap.add_argument("--saida", required=True)
    ap.add_argument("--trilha"); ap.add_argument("--efeito"); ap.add_argument("--tempo", type=float, default=1.0)
    ap.add_argument("--quadros", action="store_true")
    a = ap.parse_args()

    roteiro = json.load(open(a.roteiro, encoding="utf-8"))
    palavras = carregar_palavras(a.palavras)
    fim = resolver(roteiro, palavras)
    pal = json.load(open(AQUI / "paletas.json", encoding="utf-8"))
    pilar = pal["pilares"][roteiro.get("pilar", "dado")]
    cfg = {"formato": a.formato, "paleta": {**pal["base"], "destaque": pilar["destaque"]},
           "rotulo": roteiro.get("rotulo", pilar["rotulo"]), "fonte_curta": roteiro.get("fonte_curta", ""),
           "cenas": roteiro["cenas"], "palavras": palavras, "fim_fala": fim}
    W, H = (1080, 1920) if a.formato == "vertical" else (1920, 1080)
    T = a.tempo
    total = LEAD + fim / T + CAUDA
    fala = lambda v: (v - LEAD) * T
    ruido()

    from playwright.sync_api import sync_playwright
    saida = pathlib.Path(a.saida).resolve()
    with sync_playwright() as p:
        chrome = os.environ.get("CHROME", "/usr/bin/google-chrome")
        kw = {"executable_path": chrome} if os.path.exists(chrome) else {}  # sem Chrome do sistema: usa o Chromium do Playwright
        b = p.chromium.launch(args=["--allow-file-access-from-files"], **kw)
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto((AQUI / "motor.html").as_uri())
        pg.evaluate("window.ready")
        pg.evaluate("cfg => build(cfg)", cfg)
        pg.evaluate("Promise.all(['400 40px Fraunces','italic 400 40px Fraunces','800 40px Fraunces','400 40px Plex','500 40px Plex','600 40px Plex','500 20px Mono'].map(f=>document.fonts.load(f)))")
        if a.quadros:
            pasta = saida.with_name(saida.stem + "_quadros"); pasta.mkdir(parents=True, exist_ok=True)
            for k, c in enumerate(roteiro["cenas"]):
                t0 = max(c["t0"], 0); t1 = min(c["t1"], fim + CAUDA)
                for nome, t in (("meio", (t0 + t1) / 2), ("fim", t1 - 0.3)):
                    pg.evaluate(f"renderAt({t},0)"); pg.screenshot(path=str(pasta / f"c{k}_{c['tipo']}_{nome}.png"))
            print("quadros em", pasta); b.close(); return
        tmpdir = saida.with_name(saida.stem + "_cenas"); tmpdir.mkdir(parents=True, exist_ok=True)
        cortes = [c["t0"] for c in roteiro["cenas"][1:]]
        bounds = [0] + [round((LEAD + c / T) * FPS) for c in cortes] + [round(total * FPS)]
        lista = []
        for k in range(len(bounds) - 1):
            out = tmpdir / f"c{k}.mp4"; tmp = tmpdir / f"c{k}.tmp.mp4"
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)], stdin=subprocess.PIPE)
            for f in range(bounds[k], bounds[k + 1]):
                pg.evaluate(f"renderAt({fala(f / FPS)},{f})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() != 0:
                raise SystemExit(f"ffmpeg falhou na cena {k}")
            os.replace(tmp, out); lista.append(f"file '{out}'")
            print(f"cena {k}: {bounds[k+1]-bounds[k]} quadros", flush=True)
        b.close()
    (tmpdir / "lista.txt").write_text("\n".join(lista))
    mudo = tmpdir / "mudo.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmpdir / "lista.txt"), "-c", "copy", str(mudo)], check=True)

    # áudio: voz (com tempo), trilha com ducking, efeito nas trocas de cena; loudnorm -14 LUFS
    ins = ["-i", str(mudo), "-i", a.voz]; fc = []
    fc.append(f"[1:a]atempo={T},adelay={int(LEAD*1000)}:all=1,apad=whole_dur={total:.2f},asplit=2[v][vsc]")
    mix = ["[v]"]; n = 2
    if a.trilha:
        ins += ["-i", a.trilha]
        fc.append(f"[{n}:a]aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume=0.22,afade=t=in:d=0.8,afade=t=out:st={total-2.2:.2f}:d=2.2[m0]")
        fc.append("[m0][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[m]"); mix.append("[m]"); n += 1
    else:
        fc.append("[vsc]anullsink")
    if a.efeito:
        ins += ["-i", a.efeito]; ts = [max(0, LEAD + c / T - 0.18) for c in cortes]
        fc.append(f"[{n}:a]volume=0.45,asplit={len(ts)}" + "".join(f"[s{i}]" for i in range(len(ts))))
        for i, t in enumerate(ts):
            fc.append(f"[s{i}]adelay={int(t*1000)}:all=1,apad=whole_dur={total:.2f}[d{i}]"); mix.append(f"[d{i}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    tmpf = saida.with_suffix(".tmp.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{total:.2f}", str(tmpf)])
    if r.returncode != 0:
        raise SystemExit("ffmpeg falhou na mixagem")
    os.replace(tmpf, saida)
    print(f"ok: {saida} ({total:.1f} s, {saida.stat().st_size/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
