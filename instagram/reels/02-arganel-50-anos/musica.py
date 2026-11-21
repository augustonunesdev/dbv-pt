"""Música original (sintetizada aqui, sem direitos de autor) + efeitos sonoros para o Reel do arganel.

120 BPM (1 tempo = 0,5 s), Dó maior, C-G-Am-F. Os cortes da montagem caem nos tempos, e a música
muda nos momentos certos: arranque leve no gancho, sobe na saída da impressora, entra a batida toda
quando se começam a tirar os suportes, "ding" no "Pronto", pausa da bateria na argola e acorde
final no cartão. Por cima: whoosh em cada corte e um "pop" quando aparece cada texto.
"""
import wave

import numpy as np

SR = 48000
BPM = 120
TEMPO = 60 / BPM
COMPASSO = 4 * TEMPO
rng = np.random.default_rng(50)  # 50 anos :)

# acordes (MIDI) por compasso: C, G, Am, F
ACORDES = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def filtro(x, baixo=None, alto=None):
    """Passa-baixo/passa-alto de 2.ª ordem (magnitude) por FFT."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X = np.fft.rfft(x)
    if baixo:
        X /= np.sqrt(1 + (f / baixo) ** 4)
    if alto:
        X *= 1 / np.sqrt(1 + (alto / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X, len(x))


def env(n, a=0.005, r=None, dec=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) if a else np.ones(n)
    if dec:
        e = e * np.exp(-t * dec)
    if r:
        cauda = np.clip((n / SR - t) / r, 0, 1)
        e = e * cauda
    return e


def saw(freq, n, fase=0.0):
    t = np.arange(n) / SR
    return 2 * ((t * freq + fase) % 1) - 1


def por(pista, som, t):
    i = int(round(t * SR))
    if i >= len(pista):
        return
    som = som[: len(pista) - i]
    pista[i:i + len(som)] += som


# ---------- instrumentos ----------

def bombo():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 32)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    s[: int(0.004 * SR)] += rng.uniform(-1, 1, int(0.004 * SR)) * 0.4  # clique
    return s


def palmas():
    n = int(0.3 * SR)
    s = np.zeros(n)
    for k, d in enumerate([0, 0.011, 0.022]):
        i = int(d * SR)
        m = n - i
        s[i:] += rng.uniform(-1, 1, m) * env(m, 0.001, dec=60 if k < 2 else 18)
    return filtro(s, baixo=3500, alto=900) * 1.6


def prato_fechado():
    n = int(0.07 * SR)
    return filtro(rng.uniform(-1, 1, n), alto=7000) * env(n, 0.001, dec=70)


def prato(dur=2.5):
    n = int(dur * SR)
    return filtro(rng.uniform(-1, 1, n), alto=4500) * env(n, 0.001, dec=2.2) * 0.6


def baixo_nota(m, dur):
    n = int(dur * SR)
    f = hz(m)
    s = 0.6 * np.sin(2 * np.pi * f * np.arange(n) / SR) + 0.4 * saw(f, n)
    return s * env(n, 0.004, r=0.04, dec=3)


def pad(acorde, dur):
    n = int(dur * SR)
    s = np.zeros(n)
    for m in acorde:
        for det in (-0.12, 0.0, 0.12):
            s += saw(hz(m + det), n, rng.random())
    return s / 9 * env(n, 0.25, r=0.4)


def pluck(m, dur=0.4):
    n = int(dur * SR)
    f = hz(m)
    s = saw(f, n) * 0.5 + np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.5
    return s * env(n, 0.002, dec=9)


def sino(m=88, dur=1.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
            + 0.25 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9)) * env(n, 0.002, dec=3.5)


def whoosh(dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    forma = np.sin(np.pi * t / dur) ** 2
    return filtro(rng.uniform(-1, 1, n), baixo=2500, alto=400) * forma


def pop():
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    f = 500 + 900 * t / 0.08
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, dec=45)


def subida(dur):
    """Ruído a subir + nota a subir, antes da batida entrar."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ruido = filtro(rng.uniform(-1, 1, n), alto=1500) * (t / dur) ** 2
    f = 200 + 600 * (t / dur) ** 2
    tom = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) * 0.25
    return ruido * 0.5 + tom


# ---------- arranjo ----------

def gerar(saida, inicio, textos_t, total):
    """inicio: tempo de início de cada corte; textos_t: quando aparece cada texto (e o cartão final)."""
    n = int((total + 0.05) * SR)
    pistas = {k: np.zeros(n) for k in ("bombo", "palmas", "pratos", "baixo", "pad", "arp", "sfx")}
    t_impressora, t_batida, t_pronto, t_argola, t_final = inicio[1], inicio[2], inicio[5], inicio[7], inicio[8]

    # harmonia: pad e baixo em todo o vídeo (até ao acorde final)
    c = 0
    while c * COMPASSO < t_final:
        acorde = ACORDES[c % 4]
        t0 = c * COMPASSO
        dur = min(COMPASSO, t_final - t0)
        por(pistas["pad"], pad(acorde, dur + 0.3), t0)
        if t0 + 0.01 >= t_impressora:
            for k in range(8):  # baixo em colcheias, oitava abaixo
                tk = t0 + k * TEMPO / 2
                if tk < t_final:
                    por(pistas["baixo"], baixo_nota(acorde[0] - 24 + (12 if k % 2 else 0), TEMPO / 2 * 0.9), tk)
        # arpejo em colcheias
        padrao = [0, 1, 2, 1, 0, 1, 2, 3]
        for k, p in enumerate(padrao):
            tk = t0 + k * TEMPO / 2
            if tk >= t_final:
                break
            nota = acorde[p] if p < 3 else acorde[0] + 12
            por(pistas["arp"], pluck(nota + 12) * (1.0 if tk >= t_pronto else 0.75), tk)
            if t_pronto <= tk < t_argola:  # mais brilho depois do "Pronto"
                por(pistas["arp"], pluck(nota + 24) * 0.35, tk + 0.01)
        c += 1

    # bateria
    t = 0.0
    while t < t_final - 0.01:
        tempo_n = int(round(t / TEMPO))
        em_pausa = t_argola <= t < t_final
        if not em_pausa:
            if t < t_impressora or t >= t_batida or tempo_n % 2 == 0:
                por(pistas["bombo"], bombo(), t)
            if t >= t_batida and tempo_n % 2 == 1:
                por(pistas["palmas"], palmas(), t)
            if t >= t_batida:
                por(pistas["pratos"], prato_fechado(), t + TEMPO / 2)
                por(pistas["pratos"], prato_fechado() * 0.5, t)
        t += TEMPO
    por(pistas["sfx"], subida(t_batida - t_impressora) * 0.5, t_impressora)
    por(pistas["pratos"], prato(), t_batida)
    por(pistas["pratos"], prato(), t_pronto)
    por(pistas["sfx"], subida(t_final - t_argola) * 0.35, t_argola)

    # final: acorde em Dó, bombo + prato, e o pad a desvanecer
    resto = total - t_final + 0.05
    por(pistas["bombo"], bombo() * 1.2, t_final)
    por(pistas["pratos"], prato(3.5), t_final)
    por(pistas["pad"], pad([48, 60, 64, 67, 72], resto) * 1.3, t_final)
    por(pistas["baixo"], baixo_nota(36, min(resto, 2.0)) * 1.2, t_final)
    por(pistas["arp"], pluck(72, 1.5) + pluck(79, 1.5) * 0.6, t_final)

    # efeitos: whoosh antes de cada corte, pop nos textos, sino no "Pronto"
    for tc in inicio[1:]:
        por(pistas["sfx"], whoosh() * 0.35, tc - 0.3)
    for tt in textos_t:
        por(pistas["sfx"], pop() * 0.3, tt)
    por(pistas["sfx"], sino() * 0.35, t_pronto + 0.05)
    por(pistas["sfx"], sino(84) * 0.25, t_final + 0.6)

    # sidechain: o pad e o baixo "respiram" com o bombo
    duck = np.ones(n)
    tb = np.arange(n) / SR
    t = 0.0
    while t < t_final:
        if not (t_argola <= t < t_final):
            i = int(t * SR)
            m = min(int(TEMPO * SR), n - i)
            duck[i:i + m] = np.minimum(duck[i:i + m], 1 - 0.55 * np.exp(-(tb[:m]) * 9))
        t += TEMPO

    pad_ = filtro(pistas["pad"], baixo=1800) * duck
    baixo_ = filtro(pistas["baixo"], baixo=380) * duck
    arp_ = filtro(pistas["arp"], baixo=3200)
    mono = (pistas["bombo"] * 0.9 + pistas["palmas"] * 0.35 + pistas["pratos"] * 0.22
            + baixo_ * 0.45 + pad_ * 0.32 + pistas["sfx"])
    # estéreo: arpejo e pad ligeiramente abertos (atraso de poucos ms num dos lados)
    d = int(0.012 * SR)
    L = mono + arp_ * 0.22 + pad_ * 0.06
    R = mono + np.concatenate([np.zeros(d), arp_[:-d]]) * 0.22 + np.concatenate([np.zeros(d), pad_[:-d]]) * 0.06
    st = np.stack([L, R], axis=1)

    # fade final e master (saturação suave, pico a -3 dB: o AAC sobe os picos)
    fade = int(1.2 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    st = np.tanh(st * 1.2)
    st *= 10 ** (-3 / 20) / np.max(np.abs(st))
    with wave.open(str(saida), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
