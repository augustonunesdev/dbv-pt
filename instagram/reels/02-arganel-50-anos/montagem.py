"""Montagem do Reel do arganel dos 50 anos de JA (IASD de Canelas) a partir dos 2 vídeos do telemóvel.

Uso (Docker Desktop aberto):  python -I instagram/reels/02-arganel-50-anos/montagem.py
Os vídeos originais ficam em "video source/arganel 50 anos juventude IASD canelas" (fora do git).
Os vídeos do Pixel vêm em HDR (HLG, 10 bits): são convertidos para SDR bt709, senão ficam lavados.
O áudio original é só ruído; a música e os efeitos são sintetizados em musica.py (originais, sem direitos).
"""
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
FONTE = REPO / "video source" / "arganel 50 anos juventude IASD canelas"
A = "PXL_20260906_002355483.mp4"   # peça pronta, câmara a rodar (12 s)
B = "PXL_20260908_131921037.mp4"   # a tirar os suportes (1 min 45 s)
sys.path.insert(0, str(AQUI))
import musica  # noqa: E402

ASSETS = REPO / "site" / "assets"
IMG = "linuxserver/ffmpeg:latest"
FIM_PARADO = 1.65  # o último plano fica parado este tempo, com o cartão final

# (vídeo, início, fim, velocidade). Cada corte começa num tempo da música (120 BPM = 0,5 s).
CORTES = [
    (A, 7.8, 9.8, 1.0),      # gancho: a frente da peça pronta
    (B, 0.0, 3.0, 2.0),      # acabada de sair da impressora, com suportes
    (B, 25.5, 30.0, 1.5),    # sai o bloco grande de suportes
    (B, 40.0, 46.0, 3.0),    # alicate, acelerado
    (B, 64.0, 70.0, 3.0),
    (B, 95.5, 98.0, 1.0),    # peça limpa na mão
    (B, 100.5, 104.5, 1.0),  # as duas faces lado a lado
    (A, 2.8, 5.3, 1.0),      # volta à peça: a argola por trás
    (A, 9.4, 11.75, 1.0),    # plano final
]

# textos: (id, corte em que começa, corte em que acaba, html)
TEXTOS = [
    ("t1", 0, 0, '<div class="pill big">50 anos de JA 🎉</div><div class="pill sub">Arganel comemorativo · IASD de Canelas</div>'),
    ("t2", 1, 1, '<div class="pill">Acabado de sair da impressora…</div>'),
    ("t3", 2, 4, '<div class="pill">Agora, tirar os suportes ✂️</div>'),
    ("t4", 5, 6, '<div class="pill">Pronto ✅</div>'),
    ("t5", 7, 7, '<div class="pill">Com argola para o lenço</div>'),
]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;700;800&display=block');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 1920px; background: transparent; overflow: hidden; }
body { font-family: 'Montserrat', sans-serif; }
.top { position: absolute; top: 250px; left: 60px; right: 60px; display: flex; flex-direction: column;
  align-items: center; gap: 18px; text-align: center; }
.pill { background: #145660; color: #fff; font-weight: 800; font-size: 62px; line-height: 1.2;
  padding: 18px 36px; border-radius: 26px; box-shadow: 0 10px 30px rgba(0,0,0,.25); }
.pill.big { font-size: 84px; }
.pill.sub { background: #f46e2c; font-size: 40px; font-weight: 700; padding: 14px 30px; }
.card { position: absolute; left: 90px; right: 90px; top: 250px; background: #fbf8f4; border-radius: 48px;
  padding: 60px 50px 56px; text-align: center; box-shadow: 0 30px 80px rgba(0,0,0,.35); }
.card img { height: 200px; }
.card .l1 { margin-top: 30px; font-weight: 800; font-size: 54px; color: #145660; }
.card .l2 { margin-top: 14px; font-weight: 500; font-size: 38px; color: #12333a; line-height: 1.3; }
.card .l3 { margin-top: 34px; display: inline-block; background: #f46e2c; color: #fff; font-weight: 800;
  font-size: 42px; padding: 18px 36px; border-radius: 999px; }
"""

FIM_HTML = (f'<div class="card"><img src="{(ASSETS / "marca-dbv-forge.svg").as_uri()}">'
            '<div class="l1">Impressão 3D para clubes</div>'
            '<div class="l2">Arganéis, porta-chaves e peças<br>para o teu clube ou evento</div>'
            '<div class="l3">Encomendas por mensagem 📩</div></div>')


def render_png(nome, corpo, tmp):
    return tmp / f"{nome}.png", f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{corpo}</body></html>'


def main():
    tmp = AQUI / "_tmp"
    tmp.mkdir(exist_ok=True)

    # 1. textos em PNG transparente (mesmo estilo da marca)
    pngs = {}
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome")
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        for nome, corpo in [(t[0], f'<div class="top">{t[3]}</div>') for t in TEXTOS] + [("fim", FIM_HTML)]:
            caminho, doc = render_png(nome, corpo, tmp)
            html_tmp = tmp / f"{nome}.html"  # ficheiro (e não set_content) para as imagens file:// carregarem
            html_tmp.write_text(doc, encoding="utf-8")
            pg.goto(html_tmp.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(caminho), omit_background=True)
            pngs[nome] = caminho
        nav.close()

    # 2. tempos de cada corte na montagem final
    inicio, t = [], 0.0
    for i, (_, a, b, v) in enumerate(CORTES):
        inicio.append(t)
        t += (b - a) / v + (FIM_PARADO if i == len(CORTES) - 1 else 0)
    total = t
    fim_corte = inicio[1:] + [total]

    # 3. ffmpeg
    args, filtros = ["-y"], []
    sdr = ("zscale=tin=arib-std-b67:pin=bt2020:min=bt2020nc:t=linear:npl=203,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv")
    for i, (vid, a, b, v) in enumerate(CORTES):
        args += ["-ss", f"{a}", "-t", f"{b - a}", "-i", f"/f/{vid}"]
        pad = f",tpad=stop_mode=clone:stop_duration={FIM_PARADO}" if i == len(CORTES) - 1 else ""
        filtros.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{v},{sdr},scale=1080:1920,setsar=1,fps=30,"
                       f"format=yuv420p{pad}[c{i}]")
    filtros.append("".join(f"[c{i}]" for i in range(len(CORTES))) + f"concat=n={len(CORTES)}:v=1:a=0[v0]")
    n = len(CORTES)
    camadas = [(nome, inicio[c0] + (0.15 if c0 else 0.1), fim_corte[c1] - 0.05) for nome, c0, c1, _ in TEXTOS]
    camadas.append(("fim", inicio[-1] + 0.6, total))
    for k, (nome, a, b) in enumerate(camadas):
        args += ["-loop", "1", "-t", f"{total:.3f}", "-i", f"/w/{nome}.png"]
        fade_out = f",fade=out:st={b - 0.2:.3f}:d=0.2:alpha=1" if b < total - 0.01 else ""
        filtros.append(f"[{n + k}:v]format=rgba,fade=in:st={a:.3f}:d=0.25:alpha=1{fade_out}[o{k}]")
        filtros.append(f"[v{k}][o{k}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k + 1}]")
    musica.gerar(tmp / "musica.wav", inicio, [a for _, a, _ in camadas], total)
    args += ["-i", "/w/musica.wav"]
    args += ["-filter_complex", ";".join(filtros), "-map", f"[v{len(camadas)}]", "-map", f"{n + len(camadas)}:a",
             "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "/o/reel.mp4"]
    cmd = ["docker", "run", "--rm", "-v", f"{FONTE}:/f:ro", "-v", f"{tmp}:/w", "-v", f"{AQUI}:/o", IMG] + args
    subprocess.run(cmd, check=True)
    print(f"{total:.1f} s -> {AQUI / 'reel.mp4'}")
    for c in tmp.iterdir():
        c.unlink()
    tmp.rmdir()


if __name__ == "__main__":
    main()
