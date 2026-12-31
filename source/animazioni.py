"""Catalogo in movimento. Il PNG della voce lascia una finestra sul gesto.
Lo sfondo per voce è un MP4 nell'override di muOS, oppure un PNG dentro il tema.
"""
import functools
import io
import itertools
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import disegni as d
from disegni import voci

FFMPEG = Path(shutil.which("ffmpeg", path=f"/home/linuxbrew/.linuxbrew/bin:{os.environ.get('PATH', os.defpath)}") or "ffmpeg")
FPS, ATTESA, DURATA = 20, 4, 108
SCATTO_MS = 180                     # il tempo della cornice da una voce all'altra
SPORGE, SPESSA, MASCOTTE = 2, 5, 8  # quanto la cornice esce dalla cella, quanto è spessa; il lato che muOS le attribuisce
FPS_ANTEPRIMA = 2 * FPS  # muOS muove la cornice indipendentemente dal filmato
SCALA = .43
LATO = round(300 * SCALA)


def indice(larga):
    """La cornice è la «mascotte» di muOS: mascot.c la tiene al centro della cella e sopra il bordo, con un distacco di lato/8."""
    return {"mascot": MASCOTTE, "mascot_side": "above", "mascot_bounce": [0, 0],
            "mascot_offset": [MASCOTTE // 2 - (larga - 1) // 2 - SPORGE, MASCOTTE + MASCOTTE // 8 - SPORGE]}


def cornice(v, cella, spessa=SPESSA):
    larga, alta = (x + 2 * SPORGE for x in cella)
    return d.cornice(spessa / 2, spessa / 2, larga - spessa, alta - spessa, v["testo"], spessa)


def immagine_cornice(v, cella, spessa=SPESSA):
    return d.png(d.foglio(*(x + 2 * SPORGE for x in cella), cornice(v, cella, spessa)))


def passi(voce):
    """Quanti fotogrammi dura il gesto."""
    return round(voci.SECONDI.get(voce, 1.6) * FPS)


def figura(voce, fase=0):
    return d.G(0, 0, getattr(voci, voce)(fase), SCALA)


def tassello(voce, fase, carta=None, k=1):
    lato = math.ceil(LATO * k) / k      # punti interi sullo schermo: se no il disegno si allarga e non combacia con la pagina
    fondo = d.R(0, 0, lato, lato, carta) if carta else ""
    return d.png(d.foglio(lato, lato, fondo + figura(voce, fase)), k)


@functools.cache
def apertura(voce, k=1):
    from PIL import Image, ImageChops, ImageFilter

    # Apri solo dove cambia il disegno. Due punti di margine per la crominanza 4:2:0.
    fermo = tassello(voce, 0, k=k)
    mosso = Image.new("L", fermo.size)
    for i in range(1, passi(voce)):
        diff = ImageChops.difference(fermo, tassello(voce, i / passi(voce), k=k))
        for canale in diff.split():  # anche l'alfa del contorno può cambiare
            mosso = ImageChops.lighter(mosso, canale)
    return mosso.point(lambda x: 255 if x > 2 else 0).filter(ImageFilter.MaxFilter(5))


def piani(menu, voce, carta, origine, k=1):
    """Il PNG sotto la finestra ricostruisce il menu anche a video spento."""
    from PIL import Image

    x, y = (round(n * k) for n in origine)
    finestra = apertura(voce, k)
    sopra = menu.convert("RGBA")
    sopra.paste((0, 0, 0, 0), (x, y), finestra)
    sotto = Image.new("RGB", menu.size, carta)
    sotto.paste(menu.crop((x, y, x + finestra.width, y + finestra.height)), (x, y))
    return sopra, sotto


def ciclo(voce, fondo, origine, carta, k=1):
    """Due intervalli fermi per la modalità Static. Dopo il gesto torna il fotogramma originale."""
    for i in range(DURATA):
        if ATTESA < i < ATTESA + passi(voce):
            im = fondo.copy()
            im.paste(tassello(voce, (i - ATTESA) / passi(voce), carta, k), origine)
            yield im
        else:
            yield fondo


def filmato(percorso, voce, v, misura, origine, k=1):
    """Stessa carta compensata in movimento e in pausa. Il PNG statico resta invariato."""
    from PIL import Image

    carta = v.get("carta_video", v["carta"])
    punti = tuple(round(n * k) for n in origine)
    fondo = Image.new("RGB", misura, carta)
    fondo.paste(tassello(voce, 0, carta, k), punti)
    codifica(percorso, ciclo(voce, fondo, punti, carta, k), misura, mossi=ATTESA + passi(voce) + 1)


def codifica(percorso, immagini, misura, fps=FPS, mossi=0):
    """Un riferimento, nessun fotogramma B, avvio senza leggere la coda del file.

    Dei filmati del menu si vede anche la carta: i primi `mossi` fotogrammi sono tutti interi, così nessuna posa lascia
    residui di colore nella successiva. Gli altri ripetono l'ultimo e non pesano."""
    percorso.parent.mkdir(parents=True, exist_ok=True)
    filtro = "scale=out_color_matrix=bt601:out_range=tv" + (":flags=area" if mossi else "")
    livello = "3.0" if misura[0] * misura[1] <= 720 * 576 else "3.1"
    cmd = [FFMPEG, "-v", "error", "-n", "-filter_threads", "1",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % misura, "-r", str(fps), "-i", "-",
           "-an", "-vf", filtro, "-pix_fmt", "yuv420p",
           "-colorspace", "smpte170m", "-color_range", "tv", "-c:v", "libx264", "-threads", "2",
           "-preset", "veryfast", "-profile:v", "baseline", "-level", livello, "-refs", "1", "-qp", "1" if mossi else "12",
           "-sc_threshold", "0", "-movflags", "+faststart"]
    if mossi:
        cmd += ["-g", "9999", "-force_key_frames", f"expr:lt(n,{mossi})"]
    with subprocess.Popen([*cmd, percorso], stdin=subprocess.PIPE) as p:
        for im in immagini:
            p.stdin.write(im.tobytes())
        p.stdin.close()
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode, p.args)


def decodifica(percorso, origine, quanti):
    """Per le anteprime si rilegge il filmato effettivo, limitandosi alla zona della figura."""
    from PIL import Image

    x, y = origine
    cmd = [FFMPEG, "-v", "error", "-threads", "1", "-filter_threads", "1", "-i", percorso,
           "-frames:v", str(quanti), "-vf", f"format=rgb24,crop={LATO}:{LATO}:{x}:{y}", "-f", "rawvideo", "-"]
    dati = subprocess.check_output(cmd)
    n = LATO * LATO * 3
    if len(dati) != n * quanti:
        raise ValueError(f"{percorso}: numero di fotogrammi inatteso")
    for i in range(0, len(dati), n):
        yield Image.frombytes("RGB", (LATO, LATO), dati[i:i+n])


def bezier(a, b, t):
    t = min(1, max(0, t))
    return t**3 + 3 * t * (1 - t) * (a * (1 - t) + b * t) / 1024


def curva(t):
    """mux/src/clock.c, mux_curve_in_out: così si muove la cornice."""
    return bezier(50, 952, t)


def posizione(modulo, i):
    """L'angolo della cornice sulla voce i, con i conti di mascot.c."""
    griglia = modulo["scheme"]["grid"]
    riga, colonna = divmod(i, griglia["column"]["count"])
    x = griglia["location"]["x"] + colonna * griglia["column"]["width"]
    y = griglia["location"]["y"] + riga * griglia["row"]["height"]
    dx, dy = modulo["layout"]["mascot_offset"]
    return (x + (griglia["cell"]["width"] - 1) // 2 - MASCOTTE // 2 + dx,
            y - MASCOTTE - MASCOTTE // 8 + dy)


def navigazione(percorso, nomi, righe, zona, pagina, menu):
    """Passi di Explore, con il centro della lista fermo dopo le prime righe (nav.c). La fascia scorre da una riga all'altra."""
    from PIL import Image
    sinistra, alto, destra, altezza = zona

    def sequenza():
        yield from [menu] * FPS_ANTEPRIMA
        prima, da = None, 0
        for i in (*range(10), 8, 7):
            inizio = max(0, min(i - righe // 2, len(nomi) - righe))
            im = pagina(nomi[inizio:inizio + righe], nomi[i], f"{i + 1}/{len(nomi)}")
            a = alto + (i - inizio) * altezza
            for j in range(round(.7 * FPS_ANTEPRIMA) if i else FPS_ANTEPRIMA):
                t = curva(j * 1000 / FPS_ANTEPRIMA / SCATTO_MS)
                if prima is None or t >= 1 or a == da:
                    yield im
                    continue
                y, passo = round(da + (a - da) * t), im.copy()
                # sotto la fascia le righe spente, dentro la fascia quelle accese
                passo.paste(spente(prima, im, da, a, sinistra, destra, altezza), (sinistra, min(a, da)))
                fascia = Image.new("RGB", (destra - sinistra, altezza))
                for origine, sorgente in ((da, prima), (a, im)):
                    fascia.paste(sorgente.crop((sinistra, origine, destra, origine + altezza)), (0, origine - y))
                passo.paste(fascia, (sinistra, y))
                yield passo
            prima, da = im, a
        yield from [menu] * FPS_ANTEPRIMA

    codifica(percorso, sequenza(), menu.size, fps=FPS_ANTEPRIMA)


def spente(prima, dopo, da, a, sinistra, destra, altezza):
    """Le due righe vicine senza la fascia: ognuna si prende dalla pagina in cui l'altra è scelta."""
    alto = min(da, a)
    im = dopo.crop((sinistra, alto, destra, alto + 2 * altezza))
    im.paste(prima.crop((sinistra, a, destra, a + altezza)), (0, a - alto))
    return im


def genera(uscita, nome, suffisso, immagini, v, menu, origine, barre):
    """Override separato per ciascuna variante. Le anteprime mostrano un gesto e accorciano la pausa."""
    from PIL import Image

    misura = barre.size
    dim = "%dx%d" % misura
    destinazione = uscita / nome / "override" / dim / "muxlaunch"
    anteprime = uscita / "anteprime"

    def apri(file):
        return Image.open(io.BytesIO(immagini[f"{dim}/image/{file}.png"]))

    modulo = json.loads(immagini[f"{dim}/theme.json"])["modules"]["muxlaunch"]
    segno = apri("menu/muxlaunch/mascot")
    accese = apri("scorrimento/muxlaunch").convert("RGB")
    cella = modulo["scheme"]["grid"]["cell"]
    # Una riga per voce, estremi compresi. Nel video i tasti e la testata sono simulati.
    pose = (0, .12, .25, .45, .6, .85, 1)
    tavola = Image.new("RGB", (LATO * len(pose), LATO * len(menu)), v["carta"])

    def selezioni():
        # Prima riga verso destra, poi giù e ritorno verso sinistra. Solo tasti adiacenti.
        ordine = list(range(len(menu)))
        colonne = modulo["scheme"]["grid"]["column"]["count"]
        ordine[colonne:] = reversed(ordine[colonne:])
        precedente = posizione(modulo, 0)
        voci_menu = tuple(menu)
        for riga in ordine:
            voce = voci_menu[riga]
            arrivo = posizione(modulo, riga)
            video = destinazione / f"{voce}.mp4"
            sopra = apri(f"static/muxlaunch/{voce}")
            fondo = apri(f"wall/muxlaunch/{voce}").convert("RGB")
            filmato(video, voce, v, misura, origine)
            indici = [ATTESA + round(q * passi(voce)) for q in pose]
            for i, pezzo in enumerate(decodifica(video, origine, indici[-1] + round(.8 * FPS))):
                im = fondo.copy()
                im.paste(pezzo, origine)
                im.paste(sopra, mask=sopra)
                im.paste(barre, mask=barre)
                if i in indici:
                    x, y = origine
                    tavola.paste(im.crop((x, y, x + LATO, y + LATO)), (indici.index(i) * LATO, riga * LATO))
                for j in range(FPS_ANTEPRIMA // FPS):
                    ms = 1000 * (i / FPS + j / FPS_ANTEPRIMA)
                    t = curva(ms / SCATTO_MS)
                    xy = tuple(a + int((b - a) * t) for a, b in zip(precedente, arrivo))
                    pagina = im.copy()
                    x, y = (n + SPORGE for n in xy)         # il colore si vede solo dentro la cornice
                    pagina.paste(accese.crop((x, y, x + cella["width"], y + cella["height"])), (x, y))
                    pagina.paste(segno, xy, segno)
                    yield pagina
            precedente = arrivo

    pagine = selezioni()
    inizio = next(pagine)
    codifica(anteprime / f"menu-animato{suffisso}.mp4", itertools.chain([inizio], pagine), misura, fps=FPS_ANTEPRIMA)
    with (anteprime / f"fotogrammi{suffisso}.png").open("xb") as f:
        tavola.save(f, "PNG")
    return inizio
