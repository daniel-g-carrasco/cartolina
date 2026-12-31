"""Le schede dei giochi dei temi «Catalogo» e «Cartolina»: la copertina con il suo contorno e, subito sotto, la casa e l'anno sulla carta.

Uso: /usr/bin/python3 -IB schede_giochi.py <catalogo> <dati.tsv> <uscita> [--variante "Catalogo Scuro"] [--di-serie]

<catalogo> ha le copertine in <sistema>/box/<gioco>.png, con i nomi dei sistemi del catalogo di muOS; <dati.tsv> è l'elenco dei giochi (colonne
sistema, nome, anno, casa). In <uscita>/<sistema>/box/ nasce una scheda per ogni gioco dell'elenco. Le scritte hanno il colore
della variante: una scheda dei giochi si fa per il tema chiaro o per quello scuro. Con --di-serie hanno la misura di «Cartolina»
(cartolina.py), che ha la zona più bassa: quelle di «Catalogo» lì escono dalla cornice.

Perché così: muOS non sa mettere al centro una copertina più stretta o più bassa delle altre, quindi
l'immagine è grande come tutta la zona, trasparente attorno alla copertina. Niente riquadro grande dietro (provati e scartati
carta a disegnini, carta liscia, tinta piatta, copertina sfocata) e niente targhetta attaccata: «sembra che faccia parte della
copertina». Casa e anno seguono la copertina: attaccati al suo bordo di sotto e larghi come lei («non metterli tutti in basso, ma
proprio in basso alla copertina»). Copertina e scritte insieme stanno a metà altezza. Senza copertina: la console e il titolo.
"""
import argparse
import csv
import functools
import math
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import catalogo as c
import disegni as d

DIDASCALIA = 34                                         # sotto la copertina: casa a sinistra, anno a destra


def misure(di_serie: bool = False) -> None:
    """Le schede grandi come la zona di «Catalogo» o, `di_serie`, come quella di «Cartolina»."""
    global W, H, FILO, LARGA, ALTA
    c.impagina(di_serie=di_serie)
    W, H, FILO = c.TAVOLA_W, c.TAVOLA_H, c.FILO
    LARGA, ALTA = W - 2 * FILO, H - 2 * FILO - DIDASCALIA                                   # lo spazio per la copertina
    c.impagina()
    _console.cache_clear()


SISTEMA = {x[4]: s for s, x in c.SISTEMI.items()}       # cartella del catalogo di muOS -> cartella dei giochi


def misura(w: int, h: int, k: float = 1) -> tuple[int, int]:
    """Più grande che si può."""
    k = min(LARGA * k / w, ALTA * k / h)
    return max(1, round(w * k)), max(1, round(h * k))


@functools.cache
def carattere(peso: str, corpo: float):
    from PIL import ImageFont
    return ImageFont.truetype(str(QUI / f"Jost-{peso}.ttf"), corpo)


def accorcia(testo: str, larga: float, font) -> str:
    if font.getlength(testo) <= larga:
        return testo
    while testo and font.getlength(testo + "…") > larga:
        testo = testo[:-1].rstrip(" ,.-")
    return testo + "…"


SOCIETA = re.compile(r"(?:,?\s+(?:Inc|Incorporated|Corp|Corporation|Co|Company|Ltd|Limited|LLC|GmbH|KK)\b\.?|\s*\([^)]*\))+$")
GENERICHE = {"America", "Computer", "Entertainment", "Europe", "Games", "Interactive", "International", "Japan", "Productions",
             "Laboratories", "Media", "Network", "Publishing", "Software", "Studio", "Studios", "Technologies"}
MARCHI = {"Blizzard Classic Arcade": "Blizzard", "Fuji Television": "Fuji TV", "JVC Musical Industries": "JVC",
          "NEC Home Electronics": "NEC", "New World Computing": "New World", "Sony Computer": "Sony", "Sony Electronic": "Sony",
          "Square Electronic Arts": "Square EA", "Strategic Simulations": "SSI", "Victor Musical Industries": "Victor"}


def casa_breve(casa: str, larga: float, font) -> str:
    """Senza forma societaria; se ancora non entra, solo la prima casa, senza articolo, senza parole generiche in fondo."""
    entra = lambda x: font.getlength(x) <= larga
    breve = SOCIETA.sub("", casa).strip() or casa
    if not entra(breve):
        breve = SOCIETA.sub("", breve.split(" / ")[0]).removeprefix("The ")
    parole = breve.split()
    while len(parole) > 1 and parole[-1] in GENERICHE and not entra(" ".join(parole)):
        parole.pop()
    breve = " ".join(parole)
    return accorcia(breve if entra(breve) and not breve.startswith("Sony ") else MARCHI.get(breve, breve), larga, font)


def a_capo(testo: str, larga: float, font, righe: int) -> list[str]:
    v = [""]
    for parola in testo.split():
        prova = f"{v[-1]} {parola}".strip()
        if font.getlength(prova) <= larga or not v[-1]:
            v[-1] = prova
        else:
            v.append(parola)
    return [accorcia(x, larga, font) for x in v[:righe - 1] + ([" ".join(v[righe - 1:])] if len(v) >= righe else [])]


@functools.cache
def _console(sistema: str, k: float = 1):
    """La console sul suo colore, grande come una copertina intera."""
    s, colore = SISTEMA[sistema], d.CONSOLE[SISTEMA[sistema]][1]
    return d.png(d.foglio(LARGA, ALTA, d.R(0, 0, LARGA, ALTA, colore) + d.centrata(s, 60, 34, LARGA - 120, 150)), k).convert("RGB")


def titolo(sistema: str, nome: str, k: float = 1):
    """Al posto della copertina che non c'è."""
    from PIL import ImageDraw
    im, font = _console(sistema, k).copy(), carattere("600-Semi", 28 * k)
    righe = a_capo(nome.partition(" (")[0], (LARGA - 32) * k, font, 4)
    for i, riga in enumerate(righe):
        ImageDraw.Draw(im).text((LARGA * k / 2, (262 + (i - (len(righe) - 1) / 2) * 32) * k), riga, font=font, fill=d.CHIARA, anchor="mm")
    return im


def scheda(v: dict, sistema: str, nome: str, anno: str, casa: str, copertina: Path | None, k: float = 1):
    """`k` la ingrandisce, per il video."""
    from PIL import Image, ImageDraw
    if copertina:
        with Image.open(copertina) as im:
            im = im.convert("RGBA")
        piatta = Image.new("RGB", im.size, v["foglio"])
        piatta.paste(im, mask=im)
        im = piatta.resize(misura(*im.size, k), Image.Resampling.LANCZOS)
    else:
        im = titolo(sistema, nome, k)
    (w, h), (tutta, alta, filo, spazio) = im.size, (round(x * k) for x in (W, H, FILO, ALTA))
    o = Image.new("RGBA", (tutta, alta), v["carta"] + "00")     # trasparente, ma del colore della carta: i bordi delle lettere restano puliti
    q, x, y = ImageDraw.Draw(o), (tutta - w) // 2, filo + (spazio - h) // 2     # l'angolo della copertina, dentro il contorno
    q.rectangle((x - filo, y - filo, x + w + filo - 1, y + h + filo - 1), fill=v["testo"])
    o.paste(im, (x, y))
    testo, forte, base = carattere("500-Medium", 23 * k), carattere("600-Semi", 25 * k), y + h + filo + round((DIDASCALIA - 7) * k)
    dell_anno = forte.getlength(anno) + 14 * k if anno else 0
    casa = casa_breve(casa or c.SISTEMI[SISTEMA[sistema]][0], tutta - 2 - dell_anno, testo)
    # larghe come la copertina; se è troppo stretta le scritte si allargano, restando al centro
    larga = min(tutta, max(w + 2 * filo, math.ceil(testo.getlength(casa) + dell_anno) + 2))
    sinistra = (tutta - larga) // 2
    q.text((sinistra + larga - 1, base), anno, font=forte, fill=v["testo"], anchor="rs")
    q.text((sinistra + 1, base), casa, font=testo, fill=v["spento"], anchor="ls")
    return o


def _fai(lavoro: tuple) -> str:
    variante, (sistema, nome, anno, casa), sorgente, uscita = lavoro
    f = uscita / sistema / "box" / f"{nome}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    try:
        scheda(c.VARIANTI[variante], sistema, nome, anno, casa, sorgente).save(f)
    except (OSError, ValueError) as e:                  # una copertina rovinata non ferma le altre
        print(f"errore: {sistema}/{nome}: {e}", file=sys.stderr)
        return "errore"
    return "con copertina" if sorgente else "senza copertina"


misure()


def leggi(dati: Path) -> list[tuple[str, str, str, str]]:
    with dati.open(encoding="utf-8", newline="") as f:
        return [(r["sistema"], r["nome"], r["anno"], r["casa"]) for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("catalogo", type=Path)
    p.add_argument("dati", type=Path)
    p.add_argument("uscita", type=Path)
    p.add_argument("--variante", choices=c.VARIANTI, default="Catalogo")
    p.add_argument("--di-serie", action="store_true", help="la misura di Cartolina")
    a = p.parse_args()
    lavori = []
    for g in leggi(a.dati):
        sorgente = a.catalogo / g[0] / "box" / f"{g[1]}.png"
        lavori.append((a.variante, g, sorgente if sorgente.is_file() else None, a.uscita))
    conti: dict[tuple[str, str], int] = defaultdict(int)
    with ProcessPoolExecutor(6, initializer=misure, initargs=(a.di_serie,)) as pool:
        for x, esito in zip(lavori, pool.map(_fai, lavori, chunksize=32)):
            conti[x[1][0], esito] += 1
    for (sistema, esito), n in sorted(conti.items()):
        print(f"{sistema}: {n} {esito}")
    return 1 if any(e == "errore" for _, e in conti) else 0


if __name__ == "__main__":
    raise SystemExit(main())
