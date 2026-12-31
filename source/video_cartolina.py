"""Il video di «Cartolina» per il repository pubblico: 1920x1080, 60 fotogrammi al secondo, senza suono.

Il cuore è un giro senza stacchi: il menu principale, Explore con tutte le console, i giochi di quattro di loro, e dall'ultima scheda la
ripresa si allarga su tutte le altre. Tutto viene dagli stessi disegni del tema, con i movimenti e i tempi della console: la figura grande
come nei filmati veri (`animazioni.py`), cornice, fascia e schede come con l'aggiunta facoltativa di `scorrimento/` (`movimento.py`), i
giochi come li fa `schede_giochi.py`. Il video dice che la selezione è un'aggiunta.

  /usr/bin/python3 -B video_cartolina.py USCITA.mp4 --copertine CARTELLA      tutte le scene, quattro alla volta
  /usr/bin/python3 -B video_cartolina.py USCITA.mp4 menu libreria-1           solo quelle, nell'ordine dato
  /usr/bin/python3 -B video_cartolina.py --gif VIDEO USCITA.gif               la versione corta per il README, presa dal video
  /usr/bin/python3 -B video_cartolina.py --foglio VIDEO FOGLIO.png            quaranta fotogrammi in un foglio, per guardarlo in un colpo solo

CARTELLA contiene le copertine elencate in `video-giochi.tsv`; senza, al loro posto ci sono la console e il titolo. Con `--pezzi CARTELLA` le
scene finite restano lì: per rifarne una si toglie il suo `.dopo.png`.
"""
import argparse
import csv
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
import schede_giochi
from disegni import scena

L, A, FPS = 1920, 1080, 60
K = 1.8                                                 # quanto è ingrandito lo schermo da 720x480
SCHERMO = (L - round(720 * K)) // 2, 56
SPINTA = 26                                             # fotogrammi con cui una scena spinge via quella di prima
CREMA = c.VARIANTI["Catalogo"]
CHIARO, SCURO = CREMA["foglio"], CREMA["testo"]
INDIRIZZO = "github.com/daniel-g-carrasco/cartolina"
AGGIUNTA = "Smooth selection: an optional add-on"
# (scena, da, a) in secondi dall'inizio della scena
# Il muro delle console non c'è: si muove tutto insieme, e da solo porterebbe la GIF oltre i 10 MB che GitHub mostra
NELLA_GIF = ("apertura", .3, 2.9), ("menu", .4, 4.2), ("libreria-1", 3.4, 6.2), ("libreria-1", 9.4, 12), ("salvataggi", 1.1, 3.6), ("colori", .3, 4.4), ("chiusura", 1.5, 4)
FERMATE = "dc", "genesis", "n64", "snes"                # le console di cui si aprono i giochi, nell'ordine dell'elenco
# Per ogni tratto dell'elenco: fotogrammi per riga a metà corsa, fra le console e poi fra i giochi. A 8 è il tasto tenuto premuto
ANDATURE = (13, 14), (22, 9), (27, 16), (8, 11), (17, None)
SCRITTE = (("93 consoles, each with its maker, year and one fact", "Your games, with their box art"), (AGGIUNTA, ""), ("", ""), ("", ""), ("", ""))
COPERTINE = None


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
    """Una carrellata sulle otto voci, solo tasti adiacenti: le prime due con il gesto intero, poi più svelto, un giro di corsa e di nuovo su Explore."""
    m, voci, ogni = movimento.Menu(CREMA, K), list(c.MENU), FPS // animazioni.FPS
    giro = voci[:4] + voci[:3:-1] + voci[:1]
    intero = lambda x: (animazioni.ATTESA + animazioni.passi(x) + 3) * ogni
    tappe = [*zip(giro, (30 + intero(giro[0]), intero(giro[1]), 74, 54, 40, 40, 60, intero("info"), 26)), *((x, 13) for x in giro[1:-1]), (giro[0], 46)]
    fine, prima, i = sum(n for _, n in tappe), giro[0], 0
    for n, (voce, dura) in enumerate(tappe):
        for j in range(dura):
            tela = pieno(mescola(c.MENU[prima][2], c.MENU[voce][2], dolce(j / 14)))
            passo = (j - (30 if n == 0 else 0)) // ogni - animazioni.ATTESA
            figura = gesto(voce, passo, CREMA["carta"], K) if 0 < passo < animazioni.passi(voce) else None
            posa(tela, m.quadro(prima, voce, movimento.scatto(j * 1000 / FPS), figura))
            didascalia(tela, "Main menu", i, fine)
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


def corsa(quante: int, passo: int, sosta: int, lento: int = 34) -> list[int]:
    """Quanti fotogrammi si resta su ognuna delle prossime righe: si parte piano, si prende velocità, si rallenta e ci si ferma."""
    return [round(passo + max(0, lento - passo) * max(0, 1 - min(i, quante - 1 - i) / 5)) for i in range(quante - 1)] + [sosta]


def scorri(e, fondi: list[str], tappe, scritta: str, fondo: str | None = None):
    """Un elenco riga per riga: `tappe` sono (riga, fotogrammi). Il fondo segue la scheda; `fondo` è quello da cui si arriva."""
    prima, i, fine = tappe[0][0], 0, sum(n for _, n in tappe)
    for riga, quanti in tappe:
        for j in range(quanti):
            t = (j + 1) / quanti if quanti < 10 else min(1, movimento.scatto((j + 1) * 1000 / FPS))
            tela = pieno(mescola(fondo, fondi[riga], dolce((i + 1) / 14)) if fondo and i < 14 else mescola(fondi[prima], fondi[riga], t))
            posa(tela, e.quadro(prima, riga, t))
            if scritta:
                didascalia(tela, scritta, i, fine)
            yield tela
            i += 1
        prima = riga


def tavola(nome: str) -> list[dict]:
    with Path(__file__).with_name(nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader((x for x in f if x[0] != "#"), delimiter="\t", quoting=csv.QUOTE_NONE))


def foto(r: dict):
    """L'ultima cosa vista di quel gioco; senza la cartella delle immagini, la sua console."""
    if COPERTINE:
        return Image.open(COPERTINE / r["foto"])
    return disegna(c.TAVOLA_W, c.FIGURA_H, c.d.R(0, 0, c.TAVOLA_W, c.FIGURA_H, c.d.modello(r["console"])[1])
                   + c.d.centrata(r["console"], 60, 60, c.TAVOLA_W - 120, c.FIGURA_H - 120), 2)


def partite(v: dict, k: float = K):
    """History, con l'ultimo salvataggio di ogni gioco, e Activity Tracker, con quanto si è giocato: (elenco, giochi nel suo ordine)."""
    righe = tavola("video-partite.tsv")
    giocato = lambda r: ("Played", (f"{int(r['minuti']) // 60} h " if int(r["minuti"]) >= 60 else "") + f"{int(r['minuti']) % 60} min")
    breve = lambda r: f"{int(r['minuti']) // 60}h" if int(r["minuti"]) >= 60 else f"{r['minuti']}m"
    scheda = lambda r, *dati: functools.partial(movimento.scheda_foto, v, foto(r), dati)
    per_tempo = sorted(righe, key=lambda r: -int(r["minuti"]))
    return ((movimento.Elenco(v, k, "History", [(r["titolo"], scheda(r, ("Last save", r["salvato"]), giocato(r))) for r in righe]), righe),
            (movimento.Elenco(v, k, "Activity Tracker", [(r["titolo"], scheda(r, giocato(r), ("Launches", r["avvii"])), breve(r)) for r in per_tempo],
                              tasti=(("A", "Details"), ("B", "Back"))), per_tempo))


def giochi(s: str) -> list:
    """Le voci dell'elenco dei giochi di una console, con le schede di `schede_giochi.py`."""
    righe = [r for r in tavola("video-giochi.tsv") if r["console"] == s]
    copertina = lambda r: COPERTINE / r["copertina"] if COPERTINE else None
    return [(r["titolo"], functools.partial(schede_giochi.scheda, CREMA, c.SISTEMI[s][4], r["titolo"], r["anno"], r["casa"], copertina(r))) for r in righe]


def libreria(tratto: int):
    """Explore con tutte le console, a velocità mista. A ogni fermata si aprono i giochi, si scorrono e si torna indietro.

    I tratti si disegnano ognuno per conto suo: ognuno riprende dall'ultimo fotogramma di quello prima."""
    tutte = c.SISTEMI | c.SISTEMI_CASA
    ordine = sorted(tutte, key=lambda s: tutte[s][0])
    e, fondi = _elenco_intero(), [c.d.modello(s)[1] for s in ordine]
    fermate = [0, *(ordine.index(s) for s in FERMATE), len(ordine) - 1]
    da, a = fermate[tratto:tratto + 2]
    svelto, fra_i_giochi = ANDATURE[tratto]
    tappe = [(da, 26 if tratto else 60), *zip(range(da + 1, a + 1), corsa(a - da, svelto, 60))]
    yield from scorri(e, fondi, tappe, SCRITTE[tratto][0], None if tratto else c.MENU["explore"][2])
    if tratto < len(FERMATE):
        voci = giochi(FERMATE[tratto])
        g = movimento.Elenco(CREMA, K, tutte[FERMATE[tratto]][0], voci)
        yield from scorri(g, [fondi[a]] * len(voci), [(0, 56), *zip(range(1, len(voci)), corsa(len(voci) - 1, fra_i_giochi, 54))], SCRITTE[tratto][1])


def salvataggi():
    """History e Activity Tracker, uno dopo l'altro."""
    prima = None
    for (e, righe), scritta in zip(partite(CREMA), ("History, with the add-on: your last save", "Activity Tracker, with the add-on: your play time")):
        fondi = [c.d.modello(r["console"])[1] for r in righe]
        yield from scorri(e, fondi, [(0, 70), *zip(range(1, len(righe)), corsa(len(righe) - 1, 26, 70, 48))], scritta, prima)
        prima = fondi[-1]


def anno(s: str) -> int:
    return int((c.SISTEMI | c.SISTEMI_CASA)[s][2].split()[-1])


def strada(secondi: float, tappe) -> list[float]:
    """Dove si è a ogni fotogramma, da 0 a 1, con le velocità di `tappe`: (secondo, velocità)."""
    fatta, tot = [], 0.
    for i in range(round(secondi * FPS)):
        t = i / FPS
        (t0, v0), (t1, v1) = next((x, y) for x, y in zip(tappe, tappe[1:]) if t <= y[0])
        tot += v0 + (v1 - v0) * dolce((t - t0) / (t1 - t0))
        fatta.append(tot)
    return [x / tot for x in fatta]


def carrellata(meta_del_giro: int):
    """Dall'ultima scheda dell'elenco si apre una finestra su tutte le altre: la ripresa le passa a due file per volta, dalla più recente alla
    più vecchia, a velocità mista, e alla fine si allontana finché si vedono tutte. In due metà, 0 e 1, che si disegnano insieme."""
    tutte, stacco, giri, colonne = c.SISTEMI | c.SISTEMI_CASA, 28, 3, 16
    ultima = max(tutte, key=lambda s: tutte[s][0])
    ordine = sorted(tutte, key=lambda s: (-anno(s), tutte[s][0]))
    carte = {s: disegna(c.TAVOLA_W, c.TAVOLA_H, c.scheda_console(CREMA, s), K).convert("RGB") for s in ordine}
    larga, alta = (x + stacco for x in carte[ultima].size)
    bordo = 1200, 900                                   # carta attorno al muro: all'inizio e alla fine la ripresa la vede
    muro = pieno(CREMA["carta"], (colonne * larga - stacco + 2 * bordo[0], 2 * giri * alta - stacco + 2 * bordo[1]))
    posti = {}
    for i, s in enumerate(ordine):
        giro, resto = divmod(i, 2 * colonne)            # si riempiono per colonne di due, nel verso in cui passa la ripresa
        q, r = divmod(resto, 2)
        q = colonne - 1 - q if giro % 2 else q
        posti[s] = bordo[0] + q * larga, bordo[1] + (2 * giro + r) * alta
        muro.paste(carte[s], posti[s])

    # vista: centro e punti del muro per ogni punto dello schermo
    x, y = posti[ultima]
    scheda = SCHERMO[0] + round(c.SCHEDA * K), SCHERMO[1] + round(c.Y0 * K)
    inizio = x - scheda[0] + L / 2, y - scheda[1] + A / 2, 1.
    vicino = (2 * alta + stacco) / A
    sinistra, destra = bordo[0] - stacco + vicino * L / 2, muro.width - bordo[0] + stacco - vicino * L / 2
    file = [bordo[1] - stacco / 2 + (2 * g + 1) * alta - stacco / 2 for g in range(giri)]
    curva = 260                                         # le svolte sono mezze ellissi dentro il muro
    punti = []
    for g, su in enumerate(file):
        a, b = (sinistra, destra) if g % 2 == 0 else (destra, sinistra)
        verso = 1 if b > a else -1
        parte, arriva_ = a + (verso * curva if g else 0), b - (verso * curva if g < giri - 1 else 0)
        punti += [(parte + (arriva_ - parte) * i / 400, su) for i in range(401)]
        if g < giri - 1:
            giu = file[g + 1] - su
            punti += [(arriva_ + verso * curva * math.sin(math.pi * i / 200), su + giu * (1 - math.cos(math.pi * i / 200)) / 2) for i in range(1, 200)]
    passi = [0.]
    for (x0, y0), (x1, y1) in zip(punti, punti[1:]):
        passi.append(passi[-1] + math.hypot(x1 - x0, y1 - y0))

    def lungo_la_strada(t):
        meta = t * passi[-1]
        i = min(len(passi) - 2, max(0, next((n for n, p in enumerate(passi) if p >= meta), 1) - 1))
        q = (meta - passi[i]) / (passi[i + 1] - passi[i] or 1)
        return tuple(a + (b - a) * q for a, b in zip(punti[i], punti[i + 1]))

    finestra, attacco = 34, 80
    andatura = strada(19, ((0, 3), (1.5, 6), (2.6, 34), (3.6, 34), (4.6, 7), (6, 7), (6.8, 26), (7.6, 26), (8.6, 7), (10.2, 7), (11, 42), (12.2, 42), (13.2, 8), (14.6, 8),
                           (15.4, 30), (16.2, 30), (17.4, 7), (19, 2)))
    lontano = max((colonne * larga + stacco) / L, (2 * giri * alta + stacco) / A) * 1.05
    centro, indietro = (muro.width / 2, muro.height / 2), 170
    apre, quanti = 14, 14 + len(andatura) + indietro + 80
    taglio = quanti // 2
    for i in range(quanti)[slice(taglio) if meta_del_giro == 0 else slice(taglio, None)]:
        j = i - apre
        px, py = lungo_la_strada(andatura[min(max(j, 0), len(andatura) - 1)])
        z = vicino
        if j < attacco:                                 # dalla scheda alla strada
            t = dolce(j / attacco)
            px, py, z = inizio[0] + (px - inizio[0]) * t, inizio[1] + (py - inizio[1]) * t, vicino ** t
        elif j >= len(andatura):                        # e dalla strada a tutto il muro
            t = dolce((j - len(andatura)) / indietro)
            z = vicino * (lontano / vicino) ** t
            q = (z - vicino) / (lontano - vicino)
            px, py = px + (centro[0] - px) * q, py + (centro[1] - py) * q
        im = muro.resize((L, A), Image.LANCZOS if z > 1 else Image.BICUBIC, (px - z * L / 2, py - z * A / 2, px + z * L / 2, py + z * A / 2), reducing_gap=3)
        if i < finestra:                                # la finestra parte dai bordi della scheda e scopre il resto
            t, sotto = dolce((i + 1) / finestra), ultimo_quadro()
            w, h = carte[ultima].size
            zona = tuple(round(a + (b - a) * t) for a, b in zip((*scheda, scheda[0] + w, scheda[1] + h), (0, 0, L, A)))
            sotto.paste(im.crop(zona), zona[:2])
            im = sotto
        didascalia(im, f"From {anno(ordine[0])} back to {anno(ordine[-1])}", i - finestra, quanti - finestra - 120)
        yield im


def ultimo_quadro():
    """La pagina con cui finisce `libreria`, da cui parte `carrellata`."""
    tutte = c.SISTEMI | c.SISTEMI_CASA
    e = _elenco_intero()
    tela = pieno(c.d.modello(max(tutte, key=lambda s: tutte[s][0]))[1])
    posa(tela, e.quadro(len(e.nomi) - 1, len(e.nomi) - 1))
    return tela


@functools.cache
def _elenco_intero():
    return movimento.Elenco(CREMA, K, voci=movimento.console(CREMA, c.SISTEMI | c.SISTEMI_CASA))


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
    """Lo stesso giro nei quattro colori: la ripresa passa da uno all'altro di lato, e alla fine si vedono tutti insieme."""
    varianti, dura, meta, scivola = [c.VARIANTI[x] for x in cartolina.TEMI.values()], 190, 84, 34
    fondi = [*(c.tinta(v, c.d.modello("n64")[1]) for v in varianti[:3]), "#3548D6", "#767676"]
    pagine = [(movimento.Menu(v, K), movimento.Elenco(v, K)) for v in varianti]
    k = min((L - 3 * 40) / 1440, (A - 3 * 40) / 960)
    w, h = round(720 * k), round(480 * k)
    x0, y0 = (L - 2 * w - 40) // 2, (A - 2 * h - 40) // 2
    piccole = [(movimento.Menu(v, k), movimento.Elenco(v, k)) for v in varianti]
    for i in range(4 * dura + 220):
        n = min(4, i // dura)
        p = n - (1 - dolce((i - n * dura) / scivola) if n else 0)         # a che pagina è la ripresa
        tela = pieno(fondi[n])
        for q in range(5):
            x = round((q - p) * L)
            if abs(x) >= L:
                continue
            ImageDraw.Draw(tela).rectangle((x, 0, x + L - 1, A - 1), fill=fondi[q])
            j = i - q * dura
            if q < 4:
                posa(tela, giretto(*pagine[q], max(0, j), meta), SCHERMO[0] + x)
            else:
                for m, coppia in enumerate(piccole):
                    posa(tela, giretto(*coppia, max(0, j - m * 7), 110), x + x0 + m % 2 * (w + 40), y0 + m // 2 * (h + 40), 4)
        if n < 4:
            didascalia(tela, tema_colori(varianti[n]), i - n * dura - (scivola if n else 0), dura - (scivola if n else 0) + 4)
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
            quadri.append((m.replace("x", " x "), x, (484, 986)[r] - round(c.ALTO * w / c.LARGO), pagine, c.FACCIATA[len(quadri) % 2]))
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


SCENE = {"apertura": apertura, "menu": menu, **{f"libreria-{i + 1}": functools.partial(libreria, i) for i in range(len(ANDATURE))},
         **{f"carrellata-{i + 1}": functools.partial(carrellata, i) for i in range(2)},
         **{f.__name__: f for f in (salvataggi, figure, colori, schermi, sistema, salvaschermo, chiusura)}}
# Queste continuano la scena di prima: nessun passaggio
CONTINUA = {(a, b) for a, b in zip(SCENE, list(SCENE)[1:]) if b.startswith(("libreria", "carrellata"))}


def comando(dove: Path) -> list:
    return [animazioni.FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-", "-an",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-threads", "3",
            "-tune", "animation", "-g", "120", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(dove)]


def filma(quadri, dove: Path) -> int:
    """Scrive i fotogrammi in un pezzo di video e mette accanto il primo e l'ultimo."""
    n, im = 0, None
    with subprocess.Popen(comando(dove), stdin=subprocess.PIPE) as p:
        for im in quadri:
            if n == 0:
                im.save(dove.with_suffix(".prima.png"), compress_level=1)
            p.stdin.write(im.tobytes())
            n += 1
        p.stdin.close()
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode, "ffmpeg")
    im.save(dove.with_suffix(".dopo.png"), compress_level=1)
    return n


def prepara(copertine: Path | None):
    global COPERTINE
    COPERTINE = copertine
    schede_giochi.misure(di_serie=True)
    c.impagina(720, 480, di_serie=True)


def gira(lavoro) -> int:
    nome, dove = lavoro
    if dove.with_suffix(".dopo.png").exists():          # si scrive per ultimo: la scena è intera
        return fotogrammi(dove)
    c.impagina(720, 480, di_serie=True)
    return filma(SCENE[nome](), dove)


def fotogrammi(filmato_: Path) -> int:
    return int(subprocess.check_output([animazioni.FFMPEG.with_name("ffprobe"), "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries",
                                        "stream=nb_read_packets", "-of", "csv=p=0", filmato_]))


def spinta(vecchia: Path, nuova: Path):
    """La scena nuova sale e spinge via quella di prima, come le schede negli elenchi."""
    a, b = (Image.open(x).convert("RGB") for x in (vecchia, nuova))
    for i in range(1, SPINTA):
        tela, y = pieno(SCURO), round(A * (1 - dolce(i / SPINTA)))
        tela.paste(a, (0, y - A))
        tela.paste(b, (0, y))
        yield tela


def video(uscita: Path, nomi: list[str], copertine: Path | None, tenuti: Path | None = None):
    """`tenuti`: dove restano le scene finite. Quelle che ci sono già non si rifanno."""
    with tempfile.TemporaryDirectory(dir=uscita.parent) as t, ProcessPoolExecutor(4, initializer=prepara, initargs=(copertine,)) as e:
        if tenuti:
            tenuti.mkdir(exist_ok=True)
        pezzi = [(tenuti or Path(t)) / f"{n}.mp4" for n in nomi]
        prima_le_lunghe = sorted(range(len(nomi)), key=lambda i: not nomi[i].startswith("carrellata"))
        fatti = dict(zip(prima_le_lunghe, e.map(gira, [(nomi[i], pezzi[i]) for i in prima_le_lunghe])))
        lunghi = [fatti[i] for i in range(len(nomi))]
        tutto, in_fila, segni = 0, [], []
        for i, (nome, pezzo, n) in enumerate(zip(nomi, pezzi, lunghi)):
            if i and (nomi[i - 1], nome) not in CONTINUA:
                passa = Path(t) / f"{i:02}-spinta.mp4"
                tutto += filma(spinta(pezzi[i - 1].with_suffix(".dopo.png"), pezzo.with_suffix(".prima.png")), passa)
                in_fila.append(passa)
            print(f"{nome}: da {tutto / FPS:.1f} s, dura {n / FPS:.1f} s", flush=True)
            segni.append((nome, tutto, tutto + n))
            in_fila.append(pezzo)
            tutto += n
        (Path(t) / "elenco").write_text("".join(f"file '{p}'\n" for p in in_fila))
        (Path(t) / "capitoli").write_text(";FFMETADATA1\n" + "".join(
            f"[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={a}\nEND={b}\ntitle={n}\n" for n, a, b in segni))
        subprocess.run([animazioni.FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", Path(t) / "elenco", "-i", Path(t) / "capitoli",
                        "-map_metadata", "1", "-c", "copy", "-movflags", "+faststart", uscita], check=True)
    print(f"{uscita}: {tutto / FPS:.1f} s, {uscita.stat().st_size / 1e6:.1f} MB")


def capitoli(filmato_: Path) -> dict[str, float]:
    """Il secondo in cui comincia ogni scena, scritto nel video come capitolo."""
    dati = subprocess.check_output([animazioni.FFMPEG.with_name("ffprobe"), "-v", "error", "-show_chapters", "-of", "json", filmato_])
    return {x["tags"]["title"]: float(x["start_time"]) for x in json.loads(dati)["chapters"]}


def gif(filmato_: Path, uscita: Path):
    """I pezzi di `NELLA_GIF` di seguito, 960x540 a 33 fotogrammi al secondo (una GIF conta in centesimi), senza retino: le tinte sono piatte."""
    inizi = capitoli(filmato_)
    tratti = [(inizi[n] + a, inizi[n] + b) for n, a, b in NELLA_GIF]
    scelta = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in tratti)
    subprocess.run([animazioni.FFMPEG, "-v", "error", "-y", "-i", filmato_, "-an", "-filter_complex",
                    f"[0:v]select='{scelta}',setpts=N/{FPS}/TB,fps=100/3,scale=960:540:flags=area,split[a][b];"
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
        p = argparse.ArgumentParser()
        p.add_argument("uscita", type=lambda x: Path(x).resolve())
        p.add_argument("scene", nargs="*", metavar="scena")
        p.add_argument("--copertine", type=Path)
        p.add_argument("--pezzi", type=Path)
        a = p.parse_args()
        if ignote := set(a.scene) - set(SCENE):
            p.error(f"scene che non ci sono: {', '.join(sorted(ignote))}; ci sono {', '.join(SCENE)}")
        video(a.uscita, a.scene or list(SCENE), a.copertine, a.pezzi and a.pezzi.resolve())
