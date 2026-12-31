"""Il video di «Cartolina» per il repository pubblico: 1920x1080, 60 fotogrammi al secondo, senza suono.

Tutto viene dagli stessi disegni del tema, con i movimenti e i tempi della console: la figura grande come nei filmati veri (`animazioni.py`),
cornice, fascia e schede come con l'aggiunta facoltativa di `scorrimento/` (`movimento.py`). Il video dice che è un'aggiunta.

  /usr/bin/python3 -B video_cartolina.py USCITA.mp4              tutte le scene, tre alla volta
  /usr/bin/python3 -B video_cartolina.py USCITA.mp4 menu elenco  solo quelle, nell'ordine dato
  /usr/bin/python3 -B video_cartolina.py --gif VIDEO USCITA.gif       la versione corta per il README, presa dal video
  /usr/bin/python3 -B video_cartolina.py --foglio VIDEO FOGLIO.png    quaranta fotogrammi in un foglio, per guardarlo in un colpo solo
"""
import functools
import json
import math
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

import animazioni
import cartolina
import catalogo as c
import movimento
from disegni import scena

L, A, FPS = 1920, 1080, 60
K = 1.8                                                 # quanto è ingrandito lo schermo da 720x480
SCHERMO = (L - round(720 * K)) // 2, 56
COPRE = 24                                              # fotogrammi del passaggio da una scena all'altra
CREMA = c.VARIANTI["Catalogo"]
CHIARO, SCURO = CREMA["foglio"], CREMA["testo"]
INDIRIZZO = "github.com/daniel-g-carrasco/cartolina"
AGGIUNTA = "Smooth selection: an optional add-on"
# (scena, da, a) in secondi dall'inizio della scena
NELLA_GIF = ("apertura", .3, 2.9), ("menu", .4, 4.9), ("menu", 17.3, 21.3), ("elenco", 1, 6), ("colori", .3, 5.3), ("chiusura", 1.5, 4)
IN_VETRINA = "n64", "dc", "snes", "saturn", "gc", "vectrex", "psp", "genesis", "virtualboy", "ps2", "lynx", "switch"


# ---------- attrezzi

def dolce(t: float) -> float:
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def arriva(t: float) -> float:
    """Parte veloce e si posa."""
    return 1 - (1 - min(1, max(0, t))) ** 3


@functools.lru_cache(400)
def disegna(larga: float, alta: float, s: str, k: float = 1):
    return c.d.png(c.d.foglio(larga, alta, s), k)


def pieno(colore: str, misura=(L, A)):
    return Image.new("RGB", misura, colore)


def mescola(a: str, b: str, t: float) -> str:
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(c.d.rgb(a), c.d.rgb(b)))


def schermata(v: dict, s: str, k: float = K):
    """Una schermata del tema per 720x480, ridisegnata più grande con le stesse misure."""
    return disegna(c.LARGO, c.ALTO, c.d.R(0, 0, c.LARGO, c.ALTO, v["carta"]) + s, k).convert("RGB")


def posa(tela, im, x=SCHERMO[0], y=SCHERMO[1], filo=5):
    """Lo schermo sul fondo, con un contorno piatto."""
    ImageDraw.Draw(tela).rectangle((x - filo, y - filo, x + im.width + filo - 1, y + im.height + filo - 1), fill=SCURO)
    tela.paste(im, (x, y))


def didascalia(tela, testo: str, i: int, fine: int):
    """La fascia degli elenchi, che entra da sinistra e poi esce."""
    larga = misura(testo, 44)
    fascia = disegna(96 + larga + 40, 76, c.d.R(0, 0, 96 + larga + 40, 76, SCURO) + c.d.T(96, 53, testo, 44, CHIARO, "start"))
    x = -fascia.width * (1 - arriva((i - 8) / 24)) - fascia.width * dolce((i - fine + 40) / 20)
    if x > -fascia.width:
        tela.paste(fascia, (round(x), 968), fascia)


@functools.cache
def misura(testo: str, corpo: float) -> int:
    return round(c.d.tracciato(testo, 600)[1] * corpo / 100)


def passaggio(tela, t: float, entra: bool, tinte=CREMA["nastro"]):
    """Le cinque strisce del nastro attraversano lo schermo: prima lo coprono, poi scoprono la scena nuova."""
    q, alta = ImageDraw.Draw(tela), A // 5
    for n, tinta in enumerate(tinte):
        x = round(L * dolce(t * 1.6 - n * .15))
        if entra and x < L:
            q.rectangle((x, n * alta, L, n * alta + alta - 1), fill=tinta)
        elif not entra and x > 0:
            q.rectangle((0, n * alta, x - 1, n * alta + alta - 1), fill=tinta)


def lunghezza(percorso: str) -> float:
    """Di un tracciato fatto solo di M, H, V e archi di cerchio relativi."""
    x = y = tot = 0
    for lettera, resto in re.findall(r"([MHVa])([^MHVa]*)", percorso):
        n = [float(z) for z in re.findall(r"-?[\d.]+", resto)]
        if lettera == "M":
            x, y = n
        elif lettera == "H":
            tot, x = tot + abs(n[0] - x), n[0]
        elif lettera == "V":
            tot, y = tot + abs(n[0] - y), n[0]
        else:
            for i in range(0, len(n), 7):
                r, dx, dy = n[i], n[i + 5], n[i + 6]
                tot, x, y = tot + 2 * r * math.asin(min(1, math.hypot(dx, dy) / 2 / r)), x + dx, y + dy
    return tot


def srotola(s: str, t: float) -> str:
    """Il nastro disegnato fino a `t`, da 0 a 1."""
    def tratto(m):
        lungo = lunghezza(m[1])
        return f'<path d="{m[1]}" stroke-dasharray="{lungo * t:.1f} {lungo * 2:.0f}"' + m[2].replace('linecap="round"', 'linecap="butt"')
    return re.sub(r'<path d="([^"]*)"((?: fill="none")[^>]*)', tratto, s) if t < 1 else s


def rapida(larga, alta, s, k):
    """Come `disegna`, senza ingrandire e ridurre: per i disegni che cambiano a ogni fotogramma."""
    import cairo
    import gi
    gi.require_version("Rsvg", "2.0")
    from gi.repository import Rsvg
    w, h = round(larga * k), round(alta * k)
    tela = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    r = Rsvg.Rectangle()
    r.x = r.y = 0
    r.width, r.height = w, h
    Rsvg.Handle.new_from_data(c.d.foglio(larga, alta, s).encode()).render_document(cairo.Context(tela), r)
    return Image.frombuffer("RGB", (w, h), bytes(tela.get_data()), "raw", "BGRX", tela.get_stride(), 1)


# ---------- scene: ognuna dà i suoi fotogrammi

def titolo(righe, secondi, da=0):
    """Il sole e il nastro dell'accensione, spostati a sinistra per fare posto al testo."""
    larga, alta, k = 1280, 720, 1.5
    arco = c.sistema.accensione(CREMA, 840, alta)
    sole, nastro = re.match(r"(<circle[^>]*>)(.*)", arco, re.S).groups()
    x, y, r = (float(z) for z in re.findall(r'(?:cx|cy|r)="([\d.]+)"', sole))
    asse = alta - c.sistema.RIENTRO
    dritto = c.sistema.nastro(CREMA["nastro"], lambda q: f"M840 {asse + q}H{larga + 40}")
    intero = None
    for i in range(round(secondi * FPS)):
        t = i / FPS - da
        if t > 3.4 and intero:
            yield intero.copy()
            continue
        s = c.d.R(0, 0, larga, alta, CREMA["carta"]) + srotola(nastro, dolce(t / 1.5)) + srotola(dritto, min(1, max(0, (t - 1.4) / .35)))
        s += c.d.C(x, y + 150 * (1 - arriva((t - 1.1) / .8)), r * arriva((t - 1.1) / .5), CREMA["nastro"][1])
        for n, (testo, corpo, dove, colore, peso) in enumerate(righe):
            q = arriva((t - 1.7 - n * .22) / .6)
            if q > 0:
                s += f'<g opacity="{q:.3f}">{c.d.T(660 + 40 * (1 - q), dove, testo, corpo, colore, "start", peso)}</g>'
        im = rapida(larga, alta, s, k)
        if t > 3.4:
            intero = im
        yield im


def apertura():
    yield from titolo((("Cartolina", 142, 330, SCURO, 600), ("A postcard-like theme for muOS 2612", 33, 394, CREMA["spento"], 500)), 5.4, .35)


def chiusura():
    yield from titolo((("Cartolina", 142, 300, SCURO, 600), ("Four colours, free and open source", 33, 364, CREMA["spento"], 500),
                       (INDIRIZZO, 30, 424, CREMA["segno"], 600)), 6.5, .35)


def menu():
    """Prima riga verso destra, poi giù e ritorno: solo tasti adiacenti. Su ogni voce il gesto si vede per intero; poi un giro svelto."""
    m, voci, ogni = movimento.Menu(CREMA, K), list(c.MENU), FPS // animazioni.FPS
    giro = voci[:4] + voci[:3:-1] + voci[:1]
    durate = [(animazioni.ATTESA + animazioni.passi(x) + 3) * ogni for x in giro]
    durate[0] += 30
    tappe = [*zip(giro, durate[:-1]), *((x, 24) for x in giro[:1] + giro[1:] * 2)]
    tappe[-1] = tappe[-1][0], 60
    lento, fine, prima, i = sum(durate[:-1]), sum(n for _, n in tappe), giro[0], 0
    for n, (voce, dura) in enumerate(tappe):
        for j in range(dura):
            tela = pieno(mescola(c.MENU[prima][2], c.MENU[voce][2], dolce(j / 14)))
            passo = (j - (30 if n == 0 else 0)) // ogni - animazioni.ATTESA
            figura = gesto(voce, passo, CREMA["carta"], K) if 0 < passo < animazioni.passi(voce) else None
            posa(tela, m.quadro(prima, voce, movimento.scatto(j * 1000 / FPS), figura))
            if i < lento:
                didascalia(tela, "Main menu", i, lento)
            else:
                didascalia(tela, AGGIUNTA, i - lento, fine - lento)
            yield tela
            i += 1
        prima = voce


@functools.lru_cache(400)
def gesto(voce, passo, carta, k):
    return animazioni.tassello(voce, passo / animazioni.passi(voce), carta, k).convert("RGB")


def figure():
    """Le otto figure grandi, ognuna sul suo colore, che partono una dopo l'altra."""
    colonne, larga, alta, lato = 4, L // 4, A // 2, 380
    k = lato / animazioni.LATO
    dx, dy = (larga - lato) // 2, (alta - lato) // 2
    quanti, ritardo, ogni = 400, 14, FPS // animazioni.FPS
    for i in range(quanti):
        tela = pieno(CREMA["carta"])
        for n, voce in enumerate(c.MENU):
            t = arriva((i - 6 - n * 5) / 22)
            if t <= 0:
                continue
            r, q = divmod(n, colonne)
            fondo = c.MENU[voce][2]
            passo = (i - 50 - (q + r * 2) * ritardo) // ogni
            giro = animazioni.passi(voce) + 14                     # due gesti con una pausa in mezzo
            passo = passo % giro if 0 <= passo < 2 * giro else 0
            im = gesto(voce, passo if passo < animazioni.passi(voce) else 0, fondo, k)
            y = r * alta + round((A - r * alta) * (1 - t))
            ImageDraw.Draw(tela).rectangle((q * larga, y, q * larga + larga - 1, y + alta - 1), fill=fondo)
            tela.paste(im, (q * larga + dx, y + dy))
        yield tela


def elenco():
    """Piano fino al Dreamcast, e si vede scivolare la fascia; poi a tasto tenuto, dove ogni passo dura quanto la ripetizione, fino al Nintendo 64."""
    e, tenuto = movimento.Elenco(CREMA, K), 8
    fondi = {x[0]: c.d.modello(s)[1] for s, x in c.SISTEMI.items()}
    sosta, ultima = sorted(e.nomi.index(x) for x in c.FACCIATA)
    piano = [(0, 50), *((i, 30) for i in range(1, sosta)), (sosta, 80)]                         # (riga, fotogrammi)
    svelto = [*((i, tenuto) for i in range(sosta + 1, ultima - 1)), (ultima - 1, 14), (ultima, 80),
              *((ultima + i, 30) for i in (1, 2, 1)), (ultima, 80)]
    i, prima, meta, fine = 0, 0, sum(n for _, n in piano), sum(n for _, n in piano + svelto)
    for riga, quanti in piano + svelto:
        for j in range(quanti):
            t = (j + 1) / tenuto if quanti == tenuto else min(1, movimento.scatto((j + 1) * 1000 / FPS))
            tela = pieno(mescola(fondi[e.nomi[prima]], fondi[e.nomi[riga]], t))
            posa(tela, e.quadro(prima, riga, t))
            if i < meta:
                didascalia(tela, "Every card: maker, year and one fact", i, meta)
            else:
                didascalia(tela, AGGIUNTA, i - meta, fine - meta)
            yield tela
            i += 1
        prima = riga


def vetrina():
    """Le console grandi, una dopo l'altra, sul colore della loro scheda."""
    dati, quadri = c.SISTEMI | c.SISTEMI_CASA, []
    for k in IN_VETRINA:
        nome, casa, anno, _ = dati[k][:4]
        fondo = c.d.modello(k)[1]
        s = c.d.R(0, 0, L, A, fondo) + c.d.centrata(k, 130, 110, 940, 860) + c.d.T(1190, 560, nome, 92 if misura(nome, 92) < 640 else 64, CHIARO, "start")
        quadri.append(disegna(L, A, s + c.d.T(1194, 636, f"{casa}, {anno}", 44, CHIARO, "start", 500)).convert("RGB"))
    passo, scorre = 54, 20
    for n, im in enumerate(quadri):
        for j in range(passo + (30 if n in (0, len(quadri) - 1) else 0)):
            t = arriva((j + 1) / scorre)
            if n == 0 or t >= 1:
                yield im.copy()
                continue
            tela, y = pieno(SCURO), round(A * (1 - t))
            tela.paste(quadri[n - 1], (0, y - A))
            tela.paste(im, (0, y))
            yield tela


def carte(k: float) -> list:
    v = CREMA
    return [disegna(c.TAVOLA_W, c.TAVOLA_H, c.scheda_console(v, s), k).convert("RGB") for s in c.SISTEMI | c.SISTEMI_CASA]


def nastri():
    """Tutte le schede in tre file che scorrono in versi alterni."""
    k, stacco, quanti = .82, 26, 660
    tutte = carte(k)
    larga, alta = tutte[0].width + stacco, tutte[0].height + stacco
    file = [tutte[i::3] for i in range(3)]
    righe = []
    for f in file:
        riga = pieno(CREMA["carta"], (len(f) * larga + stacco, alta))
        for i, im in enumerate(f):
            riga.paste(im, (stacco + i * larga, stacco // 2))
        righe.append(riga)
    sopra = (A - 3 * alta) // 2
    for i in range(quanti):
        tela, t = pieno(CREMA["carta"]), i / (quanti - 1)
        for n, riga in enumerate(righe):
            x = (riga.width - L) * (1 - t if n == 1 else t)
            tela.paste(riga.crop((round(x), 0, round(x) + L, alta)), (0, sopra + n * alta))
        didascalia(tela, "93 consoles, drawn one by one", i, quanti)
        yield tela


def muro():
    """Dal Nintendo 64 a tutte e 93 insieme."""
    colonne, k, stacco = 16, 1.5, 24
    tutte, chiavi = carte(k), list(c.SISTEMI | c.SISTEMI_CASA)
    chiavi_ordinate = chiavi[:]
    # il Nintendo 64 e il Dreamcast in mezzo, dove parte l'inquadratura
    centro = 2 * colonne + colonne // 2
    for posto, chi in ((centro, "n64"), (centro - 1, "dc")):
        j = chiavi_ordinate.index(chi)
        chiavi_ordinate[posto], chiavi_ordinate[j] = chiavi_ordinate[j], chiavi_ordinate[posto]
    larga, alta = tutte[0].width + stacco, tutte[0].height + stacco
    righe = -(-len(chiavi) // colonne)
    W, H = colonne * larga + stacco, righe * alta + stacco
    grande = pieno(CREMA["carta"], (W, H))
    resto = len(chiavi) - (righe - 1) * colonne
    for i, chi in enumerate(chiavi_ordinate):
        r, q = divmod(i, colonne)
        x = stacco + q * larga + ((colonne - resto) * larga // 2 if r == righe - 1 else 0)
        grande.paste(tutte[chiavi.index(chi)], (x, stacco + r * alta))
    livelli = [grande, grande.reduce(2), grande.reduce(4)]
    cx, cy = stacco + (colonne // 2) * larga - stacco / 2, stacco + 2 * alta + (alta - stacco) / 2
    fine = max(W / L, H / A) * 1.04
    for i in range(330):
        t = dolce((i - 50) / 190)
        z = .72 * (fine / .72) ** t                     # punti del muro per ogni punto dello schermo
        px, py = cx + (W / 2 - cx) * t, cy + (H / 2 - cy) * t
        n = 2 if z > 4 else 1 if z > 2 else 0
        f = 2 ** n
        a, b = px - z * L / 2, py - z * A / 2
        im = livelli[n].transform((L, A), Image.AFFINE, (z / f, 0, a / f, 0, z / f, b / f), Image.BICUBIC, fillcolor=CREMA["carta"])
        yield im


def tema_colori(v: dict):
    return {"Catalogo": "Crema", "Catalogo Scuro": "Scura", "Catalogo Grigio": "Grigia", "Catalogo Nero": "Nera"}[next(k for k, x in c.VARIANTI.items() if x is v)]


def tratto(j: int, tasti: tuple[int, ...]) -> tuple[int, float]:
    """Quanti tasti sono già stati premuti al fotogramma `j` e a che punto è il movimento dell'ultimo."""
    premuti = [x for x in tasti if x <= j]
    return len(premuti), min(1, movimento.scatto((j - premuti[-1] + 1) * 1000 / FPS)) if premuti else 1


def giretto(m, e, j: int, meta: int, passo: int = 20, arrivo: str = c.FACCIATA[0]):
    """Tre passi nel menu e, da `meta` in poi, tre nell'elenco fino a una console di facciata."""
    if j < meta:
        n, t = tratto(j, tuple(range(meta - 3 * passo, meta, passo)))
        return m.quadro(m.voci[max(0, n - 1)], m.voci[n], t)
    n, t = tratto(j - meta, tuple(range(passo, 4 * passo, passo)))
    riga = e.nomi.index(arrivo) - 3 + n
    return e.quadro(riga - (n > 0), riga, t)


def colori():
    """Lo stesso giro nei quattro colori: il nastro di ognuno porta il suo."""
    varianti, dura, meta = [c.VARIANTI[x] for x in cartolina.TEMI.values()], 200, 88
    for n, v in enumerate(varianti):
        fondo, m, e = c.tinta(v, c.d.modello("n64")[1]) if n < 3 else "#3548D6", movimento.Menu(v, K), movimento.Elenco(v, K)
        for j in range(dura):
            tela = pieno(fondo)
            posa(tela, giretto(m, e, j, meta))
            if n and j < COPRE:
                passaggio(tela, j / COPRE, True, v["nastro"])
            elif n < 3 and j >= dura - COPRE:
                passaggio(tela, (j - dura + COPRE) / COPRE, False, varianti[n + 1]["nastro"])
            didascalia(tela, tema_colori(v), j, dura + 6)
            yield tela
    k = min((L - 3 * 40) / 1440, (A - 3 * 40) / 960)
    w, h = round(720 * k), round(480 * k)
    x0, y0 = (L - 2 * w - 40) // 2, (A - 2 * h - 40) // 2
    coppie = [(movimento.Menu(v, k), movimento.Elenco(v, k)) for v in varianti]
    for j in range(230):
        tela = pieno("#767676")
        for n, (m, e) in enumerate(coppie):
            t = arriva((j - n * 7) / 26)
            verso = -1 if n % 2 == 0 else 1
            posa(tela, giretto(m, e, j, 122), round(x0 + n % 2 * (w + 40) + verso * L * (1 - t)), y0 + n // 2 * (h + 40), 4)
        yield tela


def schermi():
    """I cinque schermi con le loro proporzioni, prima il menu e poi un elenco."""
    v, k, righe, quadri = CREMA, .575, (("640x480", "720x480", "720x720"), ("1024x768", "1280x720")), []
    for r, riga in enumerate(righe):
        larghe = [round(int(m.split("x")[0]) * k) for m in riga]
        x = (L - sum(larghe) - 70 * (len(riga) - 1)) // 2
        for m, w in zip(riga, larghe):
            c.impagina(*cartolina.SCHERMI[m][0], di_serie=True)
            pagine = movimento.Menu(v, w / c.LARGO), movimento.Elenco(v, w / c.LARGO)
            quadri.append((m.replace("x", " x "), x, (484, 986)[r] - pagine[1].vuota.height, pagine, c.FACCIATA[len(quadri) % 2]))
            x += w + 70
    c.impagina(720, 480, di_serie=True)
    for i in range(420):
        tela = pieno(c.d.SENAPE)
        for n, (nome, x, y, pagine, arrivo) in enumerate(quadri):
            t = arriva((i - 14 - n * 9) / 26)
            if t <= 0:
                continue
            giu = round((A - y + 40) * (1 - t))
            im = giretto(*pagine, i - n * 9, 200, 30, arrivo)
            posa(tela, im, x, y + giu, 4)
            etichetta = disegna(300, 44, c.d.T(0, 32, nome, 30, SCURO, "start"))
            tela.paste(etichetta, (x - 2, y + im.height + 6 + giu), etichetta)
        yield tela


def sistema():
    """Riavvio, accensione e caricamento sono un nastro solo; poi la luna dello spegnimento e il fulmine della ricarica."""
    v, k = CREMA, A / 480
    w = round(720 * k)
    lungo = pieno(v["carta"], (3 * w, A))
    for n, nome in enumerate(("riavvio", "accensione", "caricamento")):
        lungo.paste(schermata(v, c.schermata(v, nome), k), (n * w, 0))
    larga = L / k
    altri = [rapida(larga, 480, c.d.R(0, 0, larga, 480, v["carta"]) + getattr(c.sistema, nome)(v, larga, 480), k) for nome in ("spegnimento", "ricarica")]
    pan = 330
    fine = pan + 2 * 105
    for i in range(fine):
        if i < pan:
            x = round((lungo.width - L) * dolce((i - 20) / (pan - 50)))
            tela = lungo.crop((x, 0, x + L, A))
        else:
            n, j = divmod(i - pan, 105)
            prima = altri[n - 1] if n else lungo.crop((lungo.width - L, 0, lungo.width, A))
            t = arriva((j + 1) / 24)
            tela = pieno(v["carta"])
            y = round(A * (1 - t))
            tela.paste(prima, (0, y - A))
            tela.paste(altri[n], (0, y))
        didascalia(tela, "Restart, boot, loading" if i < pan else ("Shutdown", "Charging")[(i - pan) // 105],
                   i if i < pan else (i - pan) % 105, pan if i < pan else 110)
        yield tela


def salvaschermo():
    """Il lago, a otto punti per punto. Gira a 10 fotogrammi al secondo come sulla console."""
    quanti = 9 * scena.AL_SECONDO
    for t in range(quanti):
        g = scena.fotogramma(t * 2 % scena.GIRO).convert("RGB")
        k = L // scena.LARGA
        im = g.resize((scena.LARGA * k, scena.ALTA * k), Image.NEAREST)
        su = (im.height - A) // 2
        im = im.crop((0, su, L, su + A))
        for j in range(FPS // scena.AL_SECONDO):
            tela = im.copy()
            didascalia(tela, "Night-lake screensaver", t * FPS // scena.AL_SECONDO + j, quanti * FPS // scena.AL_SECONDO)
            yield tela


SCENE = {f.__name__: f for f in (apertura, menu, figure, elenco, vetrina, nastri, muro, colori, schermi, sistema, salvaschermo, chiusura)}


def fotogrammi(nome: str, primo: bool, ultimo: bool):
    """La scena con i passaggi ai due capi. Gli ultimi fotogrammi si tengono da parte per sapere quando finisce."""
    c.impagina(720, 480, di_serie=True)
    coda = []
    for i, im in enumerate(SCENE[nome]()):
        if i < COPRE and not primo:
            passaggio(im, i / COPRE, True)
        coda.append(im)
        if len(coda) > COPRE:
            yield coda.pop(0)
    for i, im in enumerate(coda):
        if not ultimo:
            passaggio(im, (i + 1) / COPRE, False)
        yield im


def filma(lavoro):
    nome, primo, ultimo, dove = lavoro
    comando = [animazioni.FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-", "-an",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-threads", "3",
               "-tune", "animation", "-g", "120", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(dove)]
    n = 0
    with subprocess.Popen(comando, stdin=subprocess.PIPE) as p:
        for im in fotogrammi(nome, primo, ultimo):
            p.stdin.write(im.tobytes())
            n += 1
        p.stdin.close()
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode, comando[0])
    return nome, n


def video(uscita: Path, nomi: list[str]):
    with tempfile.TemporaryDirectory(dir=uscita.parent) as t, ProcessPoolExecutor(3) as e:
        pezzi = [Path(t) / f"{i:02}-{n}.mp4" for i, n in enumerate(nomi)]
        tutto, capitoli_ = 0, []
        for nome, n in e.map(filma, [(n, i == 0, i == len(nomi) - 1, p) for i, (n, p) in enumerate(zip(nomi, pezzi))]):
            print(f"{nome}: da {tutto / FPS:.1f} s, dura {n / FPS:.1f} s", flush=True)
            capitoli_.append((nome, tutto, tutto + n))
            tutto += n
        (Path(t) / "elenco").write_text("".join(f"file '{p}'\n" for p in pezzi))
        (Path(t) / "capitoli").write_text(";FFMETADATA1\n" + "".join(
            f"[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={a}\nEND={b}\ntitle={n}\n" for n, a, b in capitoli_))
        subprocess.run([animazioni.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", Path(t) / "elenco", "-i", Path(t) / "capitoli",
                        "-map_metadata", "1", "-c", "copy", "-movflags", "+faststart", uscita], check=True)
    print(f"{uscita}: {tutto / FPS:.1f} s, {uscita.stat().st_size / 1e6:.1f} MB")


def capitoli(filmato_: Path) -> dict[str, float]:
    """Il secondo in cui comincia ogni scena, scritto nel video come capitolo."""
    dati = subprocess.check_output([animazioni.FFMPEG.with_name("ffprobe"), "-v", "error", "-show_chapters", "-of", "json", filmato_])
    return {x["tags"]["title"]: float(x["start_time"]) for x in json.loads(dati)["chapters"]}


def gif(filmato_: Path, uscita: Path):
    """I pezzi di `NELLA_GIF` di seguito, 960x540 a 50 fotogrammi al secondo, il massimo di una GIF, senza retino: le tinte sono piatte."""
    inizi = capitoli(filmato_)
    tratti = [(inizi[n] + a, inizi[n] + b) for n, a, b in NELLA_GIF]
    scelta = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in tratti)
    subprocess.run([animazioni.FFMPEG, "-v", "error", "-y", "-i", filmato_, "-an", "-filter_complex",
                    f"[0:v]select='{scelta}',setpts=N/{FPS}/TB,fps=50,scale=960:540:flags=area,split[a][b];"
                    "[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", uscita], check=True)
    print(f"{uscita}: {sum(b - a for a, b in tratti):.1f} s, {uscita.stat().st_size / 1e6:.1f} MB")


def foglio(filmato_: Path, uscita: Path, quanti: int = 40):
    """Un foglio di fotogrammi a distanza uguale, per guardare il video in un colpo solo."""
    durata = float(subprocess.check_output([animazioni.FFMPEG.with_name("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", filmato_]))
    subprocess.run([animazioni.FFMPEG, "-v", "error", "-y", "-i", filmato_, "-vf",
                    f"fps={quanti}/{durata},scale=384:216,tile=6x{-(-quanti // 6)}:padding=6:color=gray", "-frames:v", "1", uscita], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] in ("--foglio", "--gif"):
        (foglio if sys.argv[1] == "--foglio" else gif)(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        video(Path(sys.argv[1]).resolve(), sys.argv[2:] or list(SCENE))
