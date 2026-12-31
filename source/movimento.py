"""Il menu e gli elenchi mentre la scelta si sposta, disegnati come si vedono sulla console con la libreria di `scorrimento/`.

Stesse regole di `scorrimento/scorrimento.c`: la cornice del menu è una finestra sulla tabella tutta accesa; negli elenchi scivola la fascia
oppure, a fascia ferma, scivolano le righe, e il testo cambia colore sul suo bordo; della scheda si muovono solo i pezzi che cambiano.

Ogni oggetto prende le misure di `catalogo.impagina` quando nasce. `k` ingrandisce il disegno.
"""
import functools

from PIL import Image, ImageChops, ImageOps

import animazioni
import catalogo as c

DURATA_MS = 160                                         # un passo, della cornice come della fascia
TOLLERANZA, BORDO, STACCO, SOTTILE, ALTA_SCRITTA = 12, 6, 10, 4, 60  # le soglie di scorrimento.c, in punti della scheda a scala 1


def scatto(ms: float) -> float:
    """Quanta strada è fatta dopo `ms`, da 0 a 1: parte veloce e si posa (mux_curve_bend con 500 e 950)."""
    return animazioni.bezier(500, 950, ms / DURATA_MS)


def disegna(larga: float, alta: float, s: str, k: float):
    return c.d.png(c.d.foglio(larga, alta, s), k)


def schermo(v: dict, s: str, k: float):
    return disegna(c.LARGO, c.ALTO, c.d.R(0, 0, c.LARGO, c.ALTO, v["carta"]) + s, k).convert("RGB")


def punti(k: float, *misure: float) -> tuple[int, ...]:
    return tuple(round(x * k) for x in misure)


class Menu:
    """Il menu principale. `quadro` lo dà con la cornice a `t` della strada, da 0 a 1, tra due voci."""

    def __init__(self, v: dict, k: float):
        self.k, self.voci, self.cella = k, list(c.MENU), c.CELLA
        self.posti = {x: c.posto(i) for i, x in enumerate(self.voci)}
        self.pagine = {x: schermo(v, c.barre_menu(v) + c.menu(v, x), k) for x in self.voci}
        self.accese = schermo(v, c.tabella(v, True), k)
        self.cornice = disegna(*(x + 2 * animazioni.SPORGE for x in c.CELLA), animazioni.cornice(v, c.CELLA), k)
        self.figura = punti(k, *c.ORIGINE)

    def quadro(self, prima: str, voce: str, t: float = 1, figura=None):
        im = self.pagine[voce].copy()
        if figura:
            im.paste(figura, self.figura)
        x, y = (a + (b - a) * t for a, b in zip(self.posti[prima], self.posti[voce]))
        dentro = punti(self.k, x, y, x + self.cella[0], y + self.cella[1])
        im.paste(self.accese.crop(dentro), dentro[:2])
        im.paste(self.cornice, punti(self.k, x - animazioni.SPORGE, y - animazioni.SPORGE), self.cornice)
        return im


def carta(larga: float, alta: float, s: str, k: float):
    return disegna(larga, alta, s, k).convert("RGB")


def console(v: dict, sistemi) -> list:
    """Le voci di un elenco di console, nell'ordine di `catalogo.NOMI_CONSOLE`."""
    tutte = c.SISTEMI | c.SISTEMI_CASA
    return [(tutte[s][0], functools.partial(carta, c.TAVOLA_W, c.TAVOLA_H, c.scheda_console(v, s)))
            for s in sorted(sistemi, key=lambda s: tutte[s][0])]


def scheda_foto(v: dict, foto, righe: tuple, k: float):
    """La scheda di History, di Activity Tracker e di Screenshots: la foto, senza le bande nere, riempie il posto della figura, tagliata ai
    bordi, e sotto ci sono due dati."""
    vuota, foto = disegna(c.TAVOLA_W, c.TAVOLA_H, c.scheda(v, "", "", righe), k), foto.convert("RGB")
    im = Image.new("RGB", vuota.size)
    im.paste(ImageOps.fit(foto.crop(foto.convert("L").point(lambda x: 255 * (x > TOLLERANZA)).getbbox()), punti(k, c.TAVOLA_W - 2 * c.FILO, c.FIGURA_H), Image.LANCZOS), punti(k, c.FILO, c.FILO))
    im.paste(vuota, mask=vuota)
    return im


class Elenco:
    """Un elenco con la scheda accanto. `quadro` lo dà a `t` della strada, da 0 a 1, tra due righe vicine.

    `voci` sono (nome, scheda) o (nome, scheda, dato in fondo alla riga), dove scheda(k) dà l'immagine, trasparente se lascia vedere la
    pagina; di suo le console della SP. `tasti` sono quelli scritti in basso."""

    def __init__(self, v: dict, k: float, titolo: str = "Explore", voci: list | None = None, **tasti):
        voci = voci or console(v, c.SISTEMI)
        self.v, self.k, self.nomi, self.schede = v, k, [x[0] for x in voci], [x[1] for x in voci]
        self.riga, self.righe, self.dove = c.RIGA, c.RIGHE, (c.X0 + c.FILO, c.Y0 + c.FILO)
        self.scheda = punti(k, c.SCHEDA, c.Y0)
        larga = c.ELENCO - c.X0 - 2 * c.FILO
        alta = len(self.nomi) * c.RIGA
        self.spente, self.accese = (disegna(larga, alta, c.d.R(0, 0, larga, alta, v["foglio"]) + "".join(
            c.d.G(0, i * c.RIGA, c.riga(v, nome, accesa, *dato)) for i, (nome, _, *dato) in enumerate(voci)), k).convert("RGB") for accesa in (False, True))
        self.pagina = functools.cache(functools.partial(carta, c.LARGO, c.ALTO, c.d.R(0, 0, c.LARGO, c.ALTO, v["carta"]) + c.pagina_elenco(v, titolo, **tasti)))
        self.posto_scheda = c.SCHEDA, c.Y0
        self.conto = functools.cache(lambda i, piede=c.PIEDE, sposta=(120 - c.LARGO, c.PIEDE - c.ALTO), scritte=[
            c.conto(v, i, len(self.nomi)) for i in range(len(self.nomi))]: disegna(120, piede, c.d.G(*sposta, scritte[i]), k))
        self.carte, self.tagli = {}, {}

    def inizio(self, i: int) -> int:
        return c.prima_riga(i, len(self.nomi), self.righe)

    def carta(self, i: int, k: float):
        if (i, k) not in self.carte:
            im = self.schede[i](k)
            if im.mode == "RGBA":
                sotto = self.pagina(k).crop((*(da := punti(k, *self.posto_scheda)), da[0] + im.width, da[1] + im.height))
                sotto.paste(im, mask=im)
                im = sotto
            self.carte[i, k] = im
        return self.carte[i, k]

    def quadro(self, prima: int, dopo: int, t: float = 1):
        im, conto = self.pagina(self.k).copy(), self.conto(dopo)
        im.paste(conto, (im.width - conto.width, im.height - conto.height), conto)
        da, a = self.inizio(prima), self.inizio(dopo)
        salita = (da + (a - da) * t) * self.riga        # di quanto le righe sono già salite
        fascia = ((prima - da) + ((dopo - a) - (prima - da)) * t) * self.riga   # la riga scelta, dall'alto dell'elenco
        x, y = self.dove
        for sorgente, su, alta in (self.spente, 0, self.righe * self.riga), (self.accese, fascia, self.riga):
            alto = round((salita + su) * self.k)
            im.paste(sorgente.crop((0, alto, sorgente.width, alto + round(alta * self.k))), punti(self.k, x, y + su))
        im.paste(self.carta_in_moto(prima, dopo, t), self.scheda)
        return im

    def carta_in_moto(self, prima: int, dopo: int, t: float):
        nuova = self.carta(dopo, self.k)
        if t >= 1 or prima == dopo:
            return nuova
        if (prima, dopo) not in self.tagli:
            self.tagli[prima, dopo] = pezzi(self.carta(prima, 1), self.carta(dopo, 1))
        vecchia, im, verso = self.carta(prima, self.k), nuova.copy(), 1 if dopo > prima else -1
        for pezzo in self.tagli[prima, dopo]:
            zona = punti(self.k, *pezzo)
            larga, alta = zona[2] - zona[0], zona[3] - zona[1]
            entra = round(verso * (1 - t) * alta)
            finestra = Image.new("RGB", (larga, alta))
            finestra.paste(nuova.crop(zona), (0, entra))
            finestra.paste(vecchia.crop(zona), (0, entra - verso * alta))
            im.paste(finestra, zona[:2])
        return im


def pezzi(vecchia, nuova) -> list[tuple[int, int, int, int]]:
    """Le zone che cambiano tra due schede della stessa misura, tagliate dove una riga o una colonna è uguale in tutte e due e di un
    colore solo. Le fasce basse sono scritte e si muovono intere; di quelle alte si muove solo la parte diversa.
    I fili e gli angoli smussati non si muovono: prendono subito i colori nuovi."""
    larga, alta = nuova.size
    diversi = Image.new("L", nuova.size)
    for canale in ImageChops.difference(vecchia, nuova).split():
        diversi = ImageChops.lighter(diversi, canale)
    diversi = diversi.point(lambda x: 255 if x > TOLLERANZA else 0)

    def vuota(*zona):
        colore = nuova.getpixel(zona[:2])
        return all(abs(x - c0) <= TOLLERANZA for im in (vecchia, nuova) for c0, estremi in zip(colore, im.crop(zona).getextrema()) for x in estremi)

    def riga_vuota(y):
        return vuota(BORDO, y, larga - BORDO, y + 1) and not any(
            diversi.crop((x, y, x + BORDO, y + 1)).getbbox() for x in (0, larga - BORDO))

    def tratti(quanti, e_vuoto, stacco=1):
        """Gli intervalli pieni. Quelli separati da meno di `stacco` vuoti sono uno solo."""
        trovati = []
        for n in range(quanti):
            if e_vuoto(n):
                continue
            if trovati and n - trovati[-1][1] < stacco:
                trovati[-1][1] = n + 1
            else:
                trovati.append([n, n + 1])
        return trovati

    zone = []
    for alto, basso in tratti(alta, riga_vuota):
        scritta = basso - alto <= ALTA_SCRITTA
        for da, fino in tratti(larga, lambda x: vuota(x, alto, x + 1, basso), STACCO) if scritta else [(0, larga)]:
            cambia = min(basso - alto, fino - da) > SOTTILE and diversi.crop((da, alto, fino, basso)).getbbox()
            if cambia:
                zone.append((da, alto, fino, basso) if scritta else (cambia[0], alto + cambia[1], cambia[2], alto + cambia[3]))
    return zone
