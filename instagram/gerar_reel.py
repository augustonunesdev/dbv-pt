"""Gera Reels narrados (1080x1920, 30 fps) a partir de reels.py.

Uso:  python -I instagram/gerar_reel.py [pasta]      (sem pasta: gera todos)

Precisa de: Google Chrome, Docker a correr (ffmpeg num container) e
            pip install edge-tts playwright
Fluxo: voz pt-PT com edge-tts (com o tempo de cada palavra) -> cenas em HTML animadas por tempo ->
frames capturados no Chrome (Playwright) -> ffmpeg junta frames + voz em reels/<pasta>/reel.mp4.
"""
import asyncio
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import edge_tts
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from reels import REELS, TROCA_COMUM  # noqa: E402

ASSETS = ROOT.parent / "site" / "assets"
FONTE = ROOT / "_fonte"
SAIDA = ROOT / "reels"
FPS = 30
PAUSA = 0.35       # silêncio entre segmentos (s)
CAUDA = 1.6        # tempo extra no fim, com a última cena parada (s)
FFMPEG_IMG = "linuxserver/ffmpeg:latest"


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


async def falar(texto, voz, ritmo, mp3, tentativas=5):
    """Gera o mp3 e devolve [(palavra, início, fim)] em segundos. O serviço às vezes corta a
    ligação quando se fazem vários pedidos seguidos: tenta de novo com espera."""
    for n in range(tentativas):
        try:
            return await _falar(texto, voz, ritmo, mp3)
        except Exception as e:  # noqa: BLE001
            if n == tentativas - 1:
                raise
            print(f"  voz falhou ({type(e).__name__}), nova tentativa...")
            await asyncio.sleep(2 + 2 * n)


async def _falar(texto, voz, ritmo, mp3):
    com = edge_tts.Communicate(texto, voz, rate=ritmo, boundary="WordBoundary")
    palavras = []
    with open(mp3, "wb") as f:
        async for c in com.stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                ini = c["offset"] / 1e7
                palavras.append([c["text"], ini, ini + c["duration"] / 1e7])
    return palavras


def com_pontuacao(palavras, texto):
    """Troca as palavras do TTS pelas do texto original (com pontuação), na mesma ordem."""
    tokens, j = texto.split(), 0
    for p in palavras:
        for k in range(j, min(j + 3, len(tokens))):
            if norm(tokens[k]) == norm(p[0]):
                p[0], j = tokens[k], k + 1
                break
    return palavras


def trocar(palavras, troca):
    for falado, escrito in troca.items():
        alvo = norm(falado).split()
        i = 0
        while i <= len(palavras) - len(alvo):
            if [norm(p[0]) for p in palavras[i:i + len(alvo)]] == alvo:
                fim = palavras[i + len(alvo) - 1]
                pont = re.sub(r"^.*?([.,!?:;]*)$", r"\1", fim[0])
                palavras[i:i + len(alvo)] = [[escrito + pont, palavras[i][1], fim[2]]]
            i += 1
    return palavras


def blocos(palavras):
    """Agrupa as palavras em blocos curtos para a legenda (até 3, ou até à pontuação)."""
    out, cur = [], []
    for p in palavras:
        cur.append(p)
        if len(cur) == 3 or re.search(r"[.,!?:;]$", p[0]):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [{"w": [[html.escape(w), a, b] for w, a, b in b_], "a": b_[0][1], "b": b_[-1][2]} for b_ in out]


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=block');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 1920px; overflow: hidden; }
body { font-family: 'Montserrat', sans-serif; color: #12333a;
  background: radial-gradient(1100px 800px at 85% -150px, rgba(244,110,46,.22), transparent 70%),
              radial-gradient(900px 700px at -10% 110%, rgba(20,86,96,.14), transparent 70%), #fbf8f4; }
.bar { position: absolute; top: 0; left: 0; height: 10px; background: #f46e2c; }
.scene { position: absolute; inset: 0; padding: 330px 90px 0; display: flex; flex-direction: column;
  align-items: center; text-align: center; opacity: 0; }
.a { opacity: 0; }
.kicker { font-weight: 700; font-size: 38px; letter-spacing: .14em; text-transform: uppercase; color: #f46e2c; }
.badge { width: 460px; height: 460px; object-fit: contain; margin: 50px 0 40px;
  filter: drop-shadow(0 22px 44px rgba(20,86,96,.28)); }
h1 { font-weight: 800; font-size: 96px; line-height: 1.04; color: #145660; letter-spacing: -.02em; }
.num { width: 230px; height: 230px; border-radius: 50%; background: #f46e2c; color: #fff; font-weight: 800;
  font-size: 150px; display: grid; place-items: center; margin-top: 30px;
  box-shadow: 0 24px 50px rgba(244,110,46,.35); }
.item h1 { font-size: 120px; margin-top: 60px; }
.texto { font-size: 56px; line-height: 1.28; font-weight: 600; margin-top: 36px; max-width: 860px; }
.chip { margin-top: 56px; background: #145660; color: #fff; font-weight: 800; font-size: 46px;
  padding: 26px 46px; border-radius: 999px; }
.fim h1 { font-size: 92px; }
.fim .logo { width: 260px; margin: 70px 0 40px; }
.url { font-weight: 800; font-size: 150px; color: #f46e2c; letter-spacing: -.03em; line-height: 1; }
.sub { margin-top: 24px; font-size: 44px; font-weight: 600; color: #5d6b6e; }
.follow { margin-top: 50px; font-size: 44px; font-weight: 800; color: #145660; }
#cap { position: absolute; left: 70px; right: 70px; top: 1330px; text-align: center; }
#cap span.box { display: inline; background: #145660; color: #fff; font-weight: 800; font-size: 70px;
  line-height: 1.5; padding: 10px 26px; border-radius: 22px; box-decoration-break: clone;
  -webkit-box-decoration-break: clone; }
#cap i { font-style: normal; }
#cap i.on { color: #f9a65a; }
"""

JS = """
const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x, 0), 1), 3);
window.render = (t) => {
  document.querySelector('.bar').style.width = (100 * t / DUR) + '%';
  SCENES.forEach((s, i) => {
    const el = document.getElementById('s' + i);
    const fin = i + 1 < SCENES.length ? SCENES[i + 1].a : 1e9;
    const lt = t - s.a;
    let op = lt < 0 ? 0 : (t > fin ? 0 : Math.min(1, ease(lt / .25)));
    if (i + 1 < SCENES.length && t > fin - .2 && t <= fin) op = Math.min(op, (fin - t) / .2);
    el.style.opacity = op;
    if (op <= 0) return;
    el.querySelectorAll('.a').forEach(a => {
      const p = ease((lt - parseFloat(a.dataset.d)) / .45);
      a.style.opacity = p;
      a.style.transform = a.dataset.k === 'pop'
        ? `scale(${.6 + .4 * p + .05 * Math.sin(Math.PI * Math.min(1, (lt - parseFloat(a.dataset.d)) / .45))})`
        : `translateY(${(1 - p) * 50}px)`;
    });
    el.style.transform = `scale(${1 + .03 * Math.min(1, lt / Math.min(fin - s.a, 30))})`;
  });
  const cap = document.getElementById('cap');
  const b = CAPS.find((c, i) => t >= c.a - .05 && t < (CAPS[i + 1] ? Math.min(CAPS[i + 1].a - .05, c.b + .6) : c.b + .6));
  cap.innerHTML = b ? '<span class="box">' + b.w.map(w =>
      `<i class="${t >= w[1] - .03 ? 'on' : ''}">${w[0]}</i>`).join(' ') + '</span>' : '';
};
"""


def cena_html(c, badge, i):
    e = html.escape
    if c[0] == "capa":
        _, kicker, titulo = c
        inner = (f'<div class="kicker a" data-d=".05">{e(kicker)}</div>'
                 f'<img class="badge a" data-d=".15" data-k="pop" src="{badge.as_uri()}">'
                 f'<h1 class="a" data-d=".35">{e(titulo)}</h1>')
        cls = "capa"
    elif c[0] == "item":
        _, n, titulo, texto, chip = c
        inner = (f'<div class="num a" data-d=".05" data-k="pop">{e(n)}</div>'
                 f'<h1 class="a" data-d=".3">{e(titulo)}</h1>'
                 f'<div class="texto a" data-d="1.4">{e(texto)}</div>'
                 f'<div class="chip a" data-d="CHIP">{e(chip)}</div>')
        cls = "item"
    else:
        _, pergunta, sub = c
        inner = (f'<h1 class="a" data-d=".05">{e(pergunta)}</h1>'
                 f'<img class="logo a" data-d=".3" data-k="pop" src="{(ASSETS / "logo-dbv-pt.svg").as_uri()}">'
                 f'<div class="url a" data-d="URL">dbv.pt</div>'
                 f'<div class="sub a" data-d="URL">{e(sub)}</div>'
                 f'<div class="follow a" data-d="URL">Segue @dbv.forge 🔥</div>')
        cls = "fim"
    return f'<div class="scene {cls}" id="s{i}">{inner}</div>'


def palavra_em(palavras, ini_seg, alvo):
    """Instante (relativo à cena) em que a voz diz a primeira palavra que começa por `alvo`."""
    for w, a, _ in palavras:
        if norm(w).startswith(norm(alvo)):
            return max(0.0, a - ini_seg)
    return None


def frase_em(palavras, ini_seg, fala, m):
    """Instante (relativo à cena) em que começa a frase m da fala (frases separadas por . ou :)."""
    frases = re.split(r"(?<=[.:])\s+", fala)
    if m >= len(frases):
        return None
    idx = min(len(" ".join(frases[:m]).split()), len(palavras) - 1)
    return max(0.0, palavras[idx][1] - ini_seg)


def docker(args, mounts):
    cmd = ["docker", "run", "--rm"]
    for host, cont in mounts:
        cmd += ["-v", f"{host}:{cont}"]
    subprocess.run(cmd + [FFMPEG_IMG] + args, check=True)


def gerar(reel):
    out = SAIDA / reel["pasta"]
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="reel-"))
    (tmp / "f").mkdir()
    badge = FONTE / f"{reel['slug']}.png"
    troca = {**TROCA_COMUM, **reel.get("troca", {})}

    # 1. voz, segmento a segmento
    t, segs, todas = 0.4, [], []
    for k, (fala, cena) in enumerate(reel["segmentos"]):
        mp3 = tmp / f"v{k}.mp3"
        pal = asyncio.run(falar(fala, reel["voz"], reel["ritmo"], mp3))
        pal = trocar(com_pontuacao(pal, fala), troca)
        fim_fala = pal[-1][2]
        for p in pal:
            p[1] += t
            p[2] += t
        segs.append({"a": t, "mp3": mp3, "pal": pal, "cena": cena})
        todas += pal
        t += fim_fala + PAUSA
    dur = t - PAUSA + CAUDA
    print(f"{reel['pasta']}: {dur:.1f} s, {len(todas)} palavras")

    # 2. página com as cenas
    scenes = []
    for i, s in enumerate(segs):
        h = cena_html(s["cena"], badge, i)
        if s["cena"][0] == "item":  # texto quando a voz começa a explicar; chip na frase seguinte
            fala = reel["segmentos"][i][0]
            d_txt = frase_em(s["pal"], s["a"], fala, 2) or 1.4
            d_chip = frase_em(s["pal"], s["a"], fala, 3)
            if d_chip is None:  # sem 4.ª frase: chip a meio da explicação
                d_chip = s["pal"][int(len(s["pal"]) * .6)][1] - s["a"]
            h = h.replace('data-d="1.4"', f'data-d="{d_txt:.2f}"').replace('data-d="CHIP"', f'data-d="{d_chip:.2f}"')
        if s["cena"][0] == "fim":
            d_url = palavra_em(s["pal"], s["a"], "requisitos") or 2.0
            h = h.replace('data-d="URL"', f'data-d="{d_url:.2f}"')
        scenes.append(h)
    dados = (f"const DUR={dur:.3f}; const SCENES={json.dumps([{'a': s['a']} for s in segs])};"
             f" const CAPS={json.dumps([c for s in segs for c in blocos(s['pal'])], ensure_ascii=False)};")
    pagina = tmp / "reel.html"
    pagina.write_text(
        f'<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
        f'<div class="bar"></div>{"".join(scenes)}<div id="cap"></div>'
        f'<script>{dados}{JS}</script></body></html>', encoding="utf-8")

    # 3. frames
    n = int(dur * FPS)
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome")
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(pagina.as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        for f in range(n):
            pg.evaluate(f"render({f / FPS})")
            pg.screenshot(path=str(tmp / "f" / f"{f:05d}.jpg"), type="jpeg", quality=93)
            if f % 150 == 0:
                print(f"  frame {f}/{n}")
        # capa: cena de abertura completa, sem legenda nem barra de progresso
        pg.evaluate(f"render({segs[1]['a'] - .3 if len(segs) > 1 else 2})")
        pg.evaluate("document.getElementById('cap').innerHTML='';"
                    "document.querySelector('.bar').style.width='0'")
        pg.screenshot(path=str(out / "capa.jpg"), type="jpeg", quality=92)
        nav.close()

    # 4. ffmpeg: voz (cada segmento no seu instante) + frames
    entradas, filtros = [], []
    for k, s in enumerate(segs):
        entradas += ["-i", f"/w/v{k}.mp3"]
        ms = int(s["a"] * 1000)
        filtros.append(f"[{k + 1}:a]adelay={ms}|{ms}[a{k}]")
    mix = "".join(f"[a{k}]" for k in range(len(segs)))
    filtro = ";".join(filtros) + f";{mix}amix=inputs={len(segs)}:normalize=0,apad[a]"
    docker(["-y", "-framerate", str(FPS), "-i", "/w/f/%05d.jpg", *entradas,
            "-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-t", f"{n / FPS:.3f}",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "/o/reel.mp4"],
           [(str(tmp), "/w"), (str(out), "/o")])

    (out / "legenda.txt").write_text(reel["legenda"] + "\n", encoding="utf-8")
    (out / "roteiro.txt").write_text("\n\n".join(f for f, _ in reel["segmentos"]) + "\n", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  -> {out / 'reel.mp4'}")


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else None
    for r in REELS:
        if alvo in (None, r["pasta"]):
            gerar(r)
