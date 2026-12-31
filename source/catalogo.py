"""Tema «Catalogo» per muOS 2612 a 720x480, disegnato da zero per la RG34XX SP (30/12/2026), in più colori (`VARIANTI`).

Uso: /usr/bin/python3 -IB catalogo.py <opt/muos/share/theme/MustardOS/720x480/theme.json della 2612> <cartella nuova> [--variante X]
Accanto a ogni tema nasce la cartella dei suoi filmati del menu, da copiare a parte. Vedi docs/notes/2026-12-30-tema-animato.md.

Serve PIL, cairo, Pango e Rsvg (python3 di sistema su Fedora) e ffmpeg. Si parte dal theme.json ufficiale: cambiano solo le chiavi
scritte qui. Disegni in `disegni/`; carattere Jost* (Owen Earl, SIL OFL 1.1).

- Menu principale: figura, titolo e una frase sul fondo nudo, sotto una tabella 4×2. L'immagine della voce
  (`image/static/muxlaunch`) ha la tabella spenta e lascia vedere i gesti della figura sullo sfondo. La cornice è la
  «mascotte» di muOS. Con la libreria di `scorrimento/` è una finestra che scivola sulla tabella tutta accesa
  (`image/scorrimento/muxlaunch.png`); senza, muOS accende la cella con la sua immagine della griglia.
- Elenchi: nove righe dentro un riquadro nero, che sta negli sfondi (`image/wall`); righe e testi li mette muOS. In Explore,
  Collection e History a destra c'è la scheda della console, oppure la copertina del gioco sul fondo nudo, con il suo contorno
  e basta (`schede_giochi.py`).
- Salvaschermo: la barca nella notte di `disegni/scena.py`, un filmato. Con le immagini ferme (Slideshow) muOS aggiunge uno
  zoom lento che fa tremare le linee.
- Schede e copertine stanno al loro posto solo con le impostazioni di `IMPOSTAZIONI`: posto e grandezza li decide l'utente in
  muOS, non il tema, e una copertina più stretta non finisce al centro. Per questo sono tutte immagini di TAVOLA_W × TAVOLA_H.

`version.txt` deve dire esattamente 2612: con «2612.0» muOS torna in silenzio al tema di serie e cambia lo stile del menu.
"""

import argparse
import copy
import io
import json
import sys
from pathlib import Path

from PIL import ImageFont

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import animazioni
import carattere
import cartelle
import disegni as d
import muxthm
from disegni import scena, sistema, voci

COLONNE = 4
ETICHETTA = 34                                          # la fascia col nome, in fondo alla cella
DATO, CORPO_DATO, ORLO_DATO = 38, 23, 12               # le righe sotto la figura delle schede: altezza, carattere, distanza dal contorno
# lunghezze di theme.json: si scrivono a 480 punti d'altezza e si moltiplicano per la scala dello schermo
LUNGHE = {"size", "panel_size", "font_size", "left", "right", "top", "bottom", "height", "width", "x", "y", "y_pos", "spacing", "radius", "around", "side",
          "padding", "border_width", "padding_top", "main", "selected"}


def impagina(larga: int = 720, alta: int = 480, scala: float = 1, tavola: int = 286, di_serie: bool = False) -> None:
    """Decide tutte le misure per uno schermo di `larga` × `alta` punti.

    Le misure del disegno sono a scala 1, cioè per uno schermo alto 480; moltiplicate per SCALA danno punti interi.
    `di_serie`: la scheda sta al suo posto con le impostazioni con cui esce muOS. Il margine delle copertine lì vale
    altezza × 15 / 400 su tutti i lati, quindi riquadri e schede si staccano di altrettanto anche sopra e sotto.
    """
    global LARGO, ALTO, SCALA, TESTATA, PIEDE, RIGHE, RIGA, X0, X1, Y0, FILO, Y1, STACCO
    global TAVOLA_W, TAVOLA_H, FIGURA_H, SCHEDA, ELENCO, VETRINA, ELENCO_STRETTO, ALTO_MENU, TABELLA, CELLA, ORIGINE

    def punti(n): return round(n * scala)
    def misura(n): return n if scala == 1 else n / scala
    SCALA, LARGO, ALTO = scala, misura(larga), misura(alta)
    testata, piede, righe, riga, filo, stacco = 43, 40, 9, 43, punti(3), 0
    if di_serie:
        testata, piede = punti(43), punti(39)
        while True:                                     # il piede prende i punti che le righe non riempiono
            zona = alta - testata - piede - 4           # i 4 sono di muOS: due sopra e due sotto la zona dell'elenco
            stacco = zona * 15 // 400
            interno = zona - 2 * stacco - 2 * filo
            righe = round(interno / (45 * scala)) // 2 * 2 + 1      # dispari: muOS tiene la scelta al centro, e con 8 righe ne taglia due a metà
            riga = interno // righe
            if interno == righe * riga:
                break
            piede += 1
    TESTATA, PIEDE, RIGHE, RIGA, FILO, STACCO = misura(testata), misura(piede), righe, misura(riga), misura(filo), misura(stacco)
    lato = stacco or 14
    X0, X1 = misura(lato), misura(larga - lato)
    Y0 = misura(testata + 2 + stacco)                   # il riquadro nero, a filo esterno
    Y1 = misura(testata + 2 + stacco + 2 * filo + righe * riga)
    TAVOLA_W, TAVOLA_H = misura(punti(tavola)), misura(2 * filo + righe * riga)     # la scheda: tutta la zona a destra dell'elenco
    FIGURA_H = TAVOLA_H - 2 * FILO - 2 * DATO
    SCHEDA = misura(larga - lato - punti(tavola))       # dove comincia la scheda e dove finisce l'elenco, a filo esterno
    ELENCO = misura(larga - lato - punti(tavola) - punti(10))
    VETRINA = misura(larga - lato - 2 * filo - int(larga * .45))                    # le anteprime di temi e loghi sono larghe al più il 45 % dello schermo
    ELENCO_STRETTO = VETRINA - misura(punti(10))
    sopra = punti(141) + max(0, (punti(TAVOLA_H) - punti(393)) * 2 // 5)            # nel menu principale, la parte sopra la tabella
    sopra += (2 * filo + righe * riga - sopra) % 2      # celle di punti interi
    ALTO_MENU, TABELLA = misura(sopra), misura(testata + 2 + stacco + sopra)
    CELLA = misura((larga - 2 * lato) // COLONNE), misura((2 * filo + righe * riga - sopra) // 2)
    ORIGINE = X0 + 10, Y0 + int(max(0, ALTO_MENU - 144) // 2)                       # figura grande del menu, a metà se avanza posto


impagina()
# `font` è il carattere di finestre, aiuti e messaggi, che muOS scrive grandi come gli elenchi: si rimpicciolisce nel file
CARATTERI = {"font": "500-Medium", "font/panel": "500-Medium", "font/header": "600-Semi", "font/footer": "500-Medium"}
CORPO, CORPO_TASTI = 27, 23                             # elenchi e scritte dei tasti nel piede
FINESTRE = 24 / 27, 27 / 27                             # 24 punti invece di 27, righe di 27: «More» con otto scelte ci sta

# impostazioni di muOS che il tema dà per scontate, in /opt/muos/config
IMPOSTAZIONI = {
    "visual/boxartalign": 8,                            # copertine a destra, a metà altezza
    "visual/boxartscale": 40,                           # larghe al più il 40% dello schermo: TAVOLA_W ci sta senza ritocchi
    "visual/boxartpadding": 15,                         # 15/400 di TAVOLA_H: fino a X1
    "visual/savescreenshot": 2,                         # History mostra l'ultimo salvataggio, nella scheda che fa la libreria
    # video_wallpaper resta una preferenza del giocatore (anche nei profili di accessibilità).
    "visual/name": 3,                                   # titoli senza regioni e sigle, che nella riga non entravano
    "visual/selectionanimation": 0,                     # nessuno scossone sulla riga scelta
    "visual/boxarttransition": 13, "visual/elementtransition": 13, "visual/blackfade": 0,
    "settings/power/saver_type": 12,                    # salvaschermo: il filmato del tema
    "settings/theme/menu_style": 0, "settings/advanced/font": 1,
}

# cartella del sistema sulla SD2: (nome corto, casa, anno, dato, nome della cartella in Collection)
SISTEMI = {
    "a2600": ("Atari 2600", "Atari", "1977", ("Processor", "8-bit"), "Atari 2600"),
    "a7800": ("Atari 7800", "Atari", "1986", ("Processor", "8-bit"), "Atari 7800"),
    "arcade": ("Arcade", "Coin-op", "since 1971", ("First", "Computer Space"), "Arcade"),
    "dc": ("Dreamcast", "Sega", "1998", ("Medium", "GD-ROM"), "Sega Dreamcast"),
    "dos": ("DOS", "Microsoft", "1981", ("Runs on", "IBM PC"), "PC DOS"),
    "fds": ("Famicom Disk System", "Nintendo", "1986", ("Medium", "Disk Card"), "Nintendo Famicom Disk System"),
    "gb": ("Game Boy", "Nintendo", "1989", ("Screen", "160 × 144"), "Nintendo Game Boy"),
    "gba": ("Game Boy Advance", "Nintendo", "2001", ("Screen", "240 × 160"), "Nintendo Game Boy Advance"),
    "gbc": ("Game Boy Color", "Nintendo", "1998", ("Screen", "160 × 144"), "Nintendo Game Boy Color"),
    "genesis": ("Mega Drive", "Sega", "1988", ("Processor", "16-bit"), "Sega Mega Drive - Genesis"),
    "gg": ("Game Gear", "Sega", "1990", ("Screen", "160 × 144"), "Sega Game Gear"),
    "lynx": ("Atari Lynx", "Atari", "1989", ("Screen", "160 × 102"), "Atari Lynx"),
    "ms": ("Master System", "Sega", "1986", ("Processor", "8-bit"), "Sega Master System"),
    "n64": ("Nintendo 64", "Nintendo", "1996", ("Processor", "64-bit"), "Nintendo N64"),
    "nes": ("NES", "Nintendo", "1985", ("Processor", "8-bit"), "Nintendo NES - Famicom"),
    "ngp": ("Neo Geo Pocket", "SNK", "1998", ("Screen", "160 × 152"), "SNK Neo Geo Pocket"),
    "ngpc": ("Neo Geo Pocket Color", "SNK", "1999", ("Screen", "160 × 152"), "SNK Neo Geo Pocket - Color"),
    "pce": ("PC Engine", "NEC", "1987", ("Processor", "8-bit"), "NEC PC Engine"),
    "pcecd": ("PC Engine CD", "NEC", "1988", ("Medium", "CD-ROM"), "NEC PC Engine CD"),
    "ps": ("PlayStation", "Sony", "1994", ("Processor", "32-bit"), "Sony PlayStation"),
    "psp": ("PSP", "Sony", "2004", ("Screen", "480 × 272"), "Sony PlayStation Portable"),
    "scummvm": ("ScummVM", "Lucasfilm Games", "1987", ("Engine", "SCUMM"), "ScummVM"),
    "sega32x": ("Mega Drive 32X", "Sega", "1994", ("Processor", "32-bit"), "Sega 32X"),
    "segacd": ("Mega-CD", "Sega", "1991", ("Medium", "CD-ROM"), "Sega Mega CD - Sega CD"),
    "sg1000": ("SG-1000", "Sega", "1983", ("Processor", "8-bit"), "Sega SG-1000"),
    "snes": ("Super Nintendo", "Nintendo", "1990", ("Processor", "16-bit"), "Nintendo SNES - SFC"),
    "ws": ("WonderSwan", "Bandai", "1999", ("Screen", "224 × 144"), "Bandai WonderSwan"),
    "wsc": ("WonderSwan Color", "Bandai", "2000", ("Screen", "224 × 144"), "Bandai WonderSwan Color"),
}
# Le console che la SP non ha, per le schede di ES-DE (`tema_esde.py`): come sopra, senza la cartella in Collection
SISTEMI_CASA = {
    "ps2": ("PlayStation 2", "Sony", "2000", ("Medium", "DVD")),
    "ps3": ("PlayStation 3", "Sony", "2006", ("Medium", "Blu-ray")),
    "xbox": ("Xbox", "Microsoft", "2001", ("Medium", "DVD")),
    "xbox360": ("Xbox 360", "Microsoft", "2005", ("Medium", "DVD")),
    "gc": ("GameCube", "Nintendo", "2001", ("Medium", "mini DVD")),
    "wii": ("Wii", "Nintendo", "2006", ("Medium", "DVD")),
    "wiiu": ("Wii U", "Nintendo", "2012", ("Screen", "854 × 480")),
    "switch": ("Nintendo Switch", "Nintendo", "2017", ("Screen", "1280 × 720")),
    "saturn": ("Saturn", "Sega", "1994", ("Processor", "32-bit")),
    "nds": ("Nintendo DS", "Nintendo", "2004", ("Screen", "256 × 192")),
    "n3ds": ("Nintendo 3DS", "Nintendo", "2011", ("Screen", "400 × 240")),
    "psvita": ("PS Vita", "Sony", "2011", ("Screen", "960 × 544")),
    "atari5200": ("Atari 5200", "Atari", "1982", ("Medium", "Cartridge")),
    "atarijaguar": ("Atari Jaguar", "Atari", "1993", ("Medium", "Cartridge")),
    "atarijaguarcd": ("Atari Jaguar CD", "Atari", "1995", ("Medium", "CD-ROM")),
    "atarixe": ("Atari XEGS", "Atari", "1987", ("Medium", "Cartridge")),
    "arcadia": ("Arcadia 2001", "Emerson Radio", "1982", ("Medium", "Cartridge")),
    "astrocade": ("Astrocade", "Bally", "1978", ("Medium", "Cartridge")),
    "channelf": ("Channel F", "Fairchild", "1976", ("Medium", "Cartridge")),
    "colecovision": ("ColecoVision", "Coleco", "1982", ("Medium", "Cartridge")),
    "crvision": ("CreatiVision", "VTech", "1982", ("Medium", "Cartridge")),
    "intellivision": ("Intellivision", "Mattel", "1979", ("Medium", "Cartridge")),
    "odyssey2": ("Odyssey²", "Magnavox", "1978", ("Medium", "Cartridge")),
    "videopac": ("Videopac G7000", "Philips", "1978", ("Medium", "Cartridge")),
    "vectrex": ("Vectrex", "GCE", "1982", ("Medium", "Cartridge")),
    "3do": ("3DO FZ-1", "Panasonic", "1993", ("Medium", "CD-ROM")),
    "amigacd32": ("Amiga CD32", "Commodore", "1993", ("Medium", "CD-ROM")),
    "cdimono1": ("CD-i", "Philips", "1991", ("Medium", "CD-i")),
    "cdtv": ("CDTV", "Commodore", "1991", ("Medium", "CD-ROM")),
    "neogeo": ("Neo Geo AES", "SNK", "1990", ("Medium", "Cartridge")),
    "neogeocd": ("Neo Geo CD", "SNK", "1994", ("Medium", "CD-ROM")),
    "neogeocdjp": ("Neo Geo CD (JP)", "SNK", "1994", ("Medium", "CD-ROM")),
    "pcfx": ("PC-FX", "NEC", "1994", ("Medium", "CD-ROM")),
    "supergrafx": ("SuperGrafx", "NEC", "1989", ("Medium", "HuCard")),
    "tg16": ("TurboGrafx-16", "NEC", "1989", ("Medium", "TurboChip")),
    "tg-cd": ("TurboGrafx-CD", "NEC", "1989", ("Medium", "CD-ROM")),
    "gx4000": ("GX4000", "Amstrad", "1990", ("Medium", "Cartridge")),
    "mark3": ("Mark III", "Sega", "1985", ("Medium", "Cartridge")),
    "multivision": ("Othello Multivision", "Tsukuda Original", "1983", ("Medium", "Cartridge")),
    "pv1000": ("PV-1000", "Casio", "1983", ("Medium", "Cartridge")),
    "scv": ("Super Cassette Vision", "Epoch", "1984", ("Medium", "Cartridge")),
    "supracan": ("Super A'Can", "Funtech", "1995", ("Medium", "Cartridge")),
    "uzebox": ("Uzebox", "Belogic", "2008", ("Processor", "8-bit")),
    "vsmile": ("V.Smile", "VTech", "2004", ("Medium", "Cartridge")),
    "pico": ("Pico", "Sega", "1993", ("Medium", "Storyware")),
    "loopy": ("Loopy", "Casio", "1995", ("Medium", "Cartridge")),
    "famicom": ("Famicom", "Nintendo", "1983", ("Medium", "Cartridge")),
    "n64dd": ("Nintendo 64DD", "Nintendo", "1999", ("Medium", "Disk")),
    "satellaview": ("Satellaview", "Nintendo", "1995", ("Signal", "Satellite")),
    "sgb": ("Super Game Boy", "Nintendo", "1994", ("Runs on", "SNES")),
    "sufami": ("SuFami Turbo", "Bandai", "1996", ("Slot", "2")),
    "snesna": ("Super NES (USA)", "Nintendo", "1991", ("Medium", "Cartridge")),
    "virtualboy": ("Virtual Boy", "Nintendo", "1995", ("Medium", "Cartridge")),
    "arduboy": ("Arduboy", "Kevin Bates", "2016", ("Screen", "128 × 64")),
    "gamate": ("Gamate", "Bit Corp.", "1990", ("Medium", "ROM Card")),
    "gameandwatch": ("Game & Watch", "Nintendo", "1980", ("Screen", "LCD")),
    "gamecom": ("Game.com", "Tiger Electronics", "1997", ("Screen", "Touch")),
    "gmaster": ("Game Master", "Hartung", "1990", ("Medium", "Cartridge")),
    "megaduck": ("Mega Duck", "Welback", "1993", ("Medium", "Cartridge")),
    "ngage": ("N-Gage", "Nokia", "2003", ("Medium", "MMC")),
    "pokemini": ("Pokémon mini", "Nintendo", "2001", ("Medium", "Cartridge")),
    "supervision": ("Supervision", "Watara", "1992", ("Medium", "Cartridge")),
    "ps4": ("PlayStation 4", "Sony", "2013", ("Medium", "Blu-ray")),
    "ps5": ("PlayStation 5", "Sony", "2020", ("Medium", "Blu-ray UHD")),
    "xboxone": ("Xbox One", "Microsoft", "2013", ("Medium", "Blu-ray")),
}
NOMI_CONSOLE = sorted(x[0] for x in SISTEMI.values())
FACCIATA = "Nintendo 64", "Dreamcast"                   # le console delle anteprime
FERRO = "#3A3C45"
# I colori della RG34XX SP, misurati sulle foto del venditore e di Anbernic (docs/notes/2026-12-30-tema-catalogo.md)
GUSCIO, GRAFITE, VIOLA, LILLA = "#C9C9CB", "#5B5C62", "#6850B8", "#BAB0DB"
TASTO_X, TASTO_A, TASTO_B, TASTO_Y = "#3548D6", "#D23A46", "#EACF52", "#55A65B"
# voce del menu: (nome nella tabella, frase, colore quando è scelta)
MENU = {
    "explore": ("Explore", "All your games, console by console", d.OLIVA),
    "collection": ("Collection", "Hand-picked games for each console", d.PETROLIO),
    "history": ("History", "Pick up where you left off", d.SENAPE),
    "apps": ("Apps", "Tools and extra programs", d.MATTONE),
    "info": ("Info", "About this console", d.NOTTE),
    "config": ("Config", "Screen, sound, network and more", d.CIELO),
    "reboot": ("Reboot", "Restart the console", d.PRUGNA),
    "shutdown": ("Shutdown", "Turn the console off", FERRO),
}
# `carta` è lo sfondo, `foglio` l'interno dei riquadri, `riga` il filo fra le righe, `nastro` le strisce delle schermate di sistema,
# `scelta` fondo e testo di ciò che è selezionato, `tinte` i colori che la variante mette al posto di quelli dei fondi.
# `tastiera`: fondo, lettere, tasto, tasto scelto e sua lettera. Le lettere sono chiare in tutti i temi: muOS scrive con
# lo stesso colore i suggerimenti sotto la tastiera, sopra lo schermo scurito a metà
TASTIERA_SCURA = ("#1A1815", "#E9DFC8", "#3A352F", "#E9DFC8", "#221F1C")
# Per le finestre che mostrano anche lo sfondo, carta_video compensa gli arrotondamenti
# di andata e ritorno RGB / BT.601. Il PNG usa sempre la carta originale.
VARIANTI = {
    "Catalogo": {
        "carta_video": "#F0E6CC",
        "carta": d.CARTA, "foglio": d.CHIARA, "testo": d.NERO, "spento": "#6F675A", "riga": "#CFC4AA", "segno": d.MATTONE,
        "tastiera": (d.NERO, d.CHIARA, "#4A433C", d.CARTA, d.NERO),
        "nastro": (d.SENAPE, d.ARANCIO, d.MATTONE, "#8E2F2A", d.PETROLIO)},
    "Catalogo Scuro": {
        "carta_video": "#24211E",
        "carta": "#221F1C", "foglio": "#2C2925", "testo": "#E9DFC8", "spento": "#A89E8C", "riga": "#4A443C", "segno": "#D9553D",
        "tastiera": TASTIERA_SCURA,
        "nastro": ("#E3B23C", "#E08A3E", "#D9553D", "#A2668F", "#3E9A94")},
    "Catalogo Grigio": {
        "carta": GUSCIO, "foglio": "#E9E8ED", "testo": "#26242C", "spento": "#54525C", "riga": "#BDBCC4", "segno": VIOLA,
        "scelta": (VIOLA, "#FFFFFF"), "di notte": ("Catalogo Nero", (LILLA, "#1C1C1E")),
        "tinte": {d.OLIVA: VIOLA, d.PETROLIO: "#9486CB", d.SENAPE: LILLA, d.MATTONE: "#8674C6", d.NOTTE: "#4B3A8F",
                  d.CIELO: "#A9A4C4", d.PRUGNA: "#7A7488", FERRO: GRAFITE},
        "tastiera": ("#26242C", "#F4F3F7", "#45434D", VIOLA, "#FFFFFF"),
        "nastro": ("#372573", VIOLA, "#9079CE", LILLA, "#503B93")},
    "Catalogo Nero": {
        "carta_video": "#1E1D20",
        "carta": "#1C1C1E", "foglio": "#27272A", "testo": "#EDEDEA", "spento": "#A3A3A6", "riga": "#434347", "segno": TASTO_A,
        "scelta": (TASTO_B, "#1C1C1E"),
        "tinte": {d.OLIVA: TASTO_Y, d.PETROLIO: TASTO_X, d.SENAPE: TASTO_B, d.MATTONE: TASTO_A, d.NOTTE: TASTO_X,
                  d.CIELO: TASTO_Y, d.PRUGNA: TASTO_A, FERRO: TASTO_B},
        "tastiera": ("#141416", "#EDEDEA", "#36363A", TASTO_B, "#1C1C1E"),
        "nastro": (TASTO_B, TASTO_A, TASTO_X, TASTO_Y, "#EDEDEA")},
}
# Questi programmi stanno sopra un gioco, un filmato o un terminale. Nella 2612 installata il velo dietro al menu di gioco è
# sempre nero, qualunque sia il tema (5ec1d626, del 29/12/2026, lo fa scegliere): le scritte devono essere chiare anche nei temi chiari.
SOPRA_IL_NERO = ("muxretro", "muxmedia", "muxreader", "muxterm")
# immagine di muOS: disegno di `sistema.py`
SCHERMATE = {"bootlogo": "accensione", "load": "caricamento", "splash": "caricamento", "reboot": "riavvio", "reset": "riavvio",
             "shutdown": "spegnimento", "charge": "ricarica", "wall/muxcharge": "ricarica", "wall/muxmessage": "messaggio"}
# Le mostra il boot. Solo BMP: un PNG muOS lo compone su un fondo nero, che ImageMagick salva in grigio, e i colori si perdono
A_SPENTO = ("bootlogo", "charge")
# Le schermate con l'elenco in una scheda e una figura in un'altra, e i loro sfondi. `<schermata>.png` lo mette muOS, che `/default.png` lo guarda solo in
# Explore, quando la cartella non è vuota. Gli altri li mette la libreria di `scorrimento/`: `/vuoto` a elenco vuoto, perché il messaggio di muOS sta in mezzo allo
# schermo e senza la libreria attraversa il bordo dell'elenco; `/default` con le voci; `/lookup` sulle voci di Search che non sono giochi.
VETRINE = ("muxtheme", "muxthemedown", "muxlogo")       # l'anteprima è larga quasi metà schermo
DIVISI = {m: {"": "diviso", "/vuoto": "intero"} for m in ("muxcollect", "muxhistory", "muxactivity", "muxshot")} | {
    m: {"": "vetrina" if m == "muxlogo" else "temi", "/vuoto": "intero"} for m in VETRINE} | {
    "muxplore": {"": "intero", "/default": "diviso"}, "muxsearch": {"": "diviso", "/lookup": "cerca"}, "muxactdetail": {"": "diviso"},
    "muxactglobal": {"": "diviso", "/default": "intero"}}    # il riepilogo ha nomi lunghi: con la libreria sta a tutta larghezza

# ---------- theme.json

def scelta(v: dict) -> tuple[str, str]:
    """Fondo e testo di ciò che è selezionato."""
    return v.get("scelta", (v["testo"], v["foglio"]))


def tinta(v: dict, colore: str) -> str:
    return v.get("tinte", {}).get(colore, colore)


def sfondo(carta: str) -> dict:
    return {"background.background": carta, "background.alpha": 255,
            "background.gradient": {"color": carta, "start": 0, "stop": 0, "direction": 0, "dither": 0, "blur": 0}}


def colori(v: dict) -> dict:
    """Tutto ciò che dipende dalla variante, e niente altro: serve anche ai programmi che stanno sopra il nero."""
    carta, foglio, testo, spento = v["carta"], v["foglio"], v["testo"], v["spento"]
    tastiera, lettere, tasto, scelto, su_scelto = v["tastiera"]
    banda, su_banda = scelta(v)
    return sfondo(carta) | {
        "date.text": testo, "header.background": carta, "header.text": testo, "footer.background": carta, "footer.text": testo,
        "help.background": foglio, "help.border": testo, "help.content": testo, "help.title": testo,
        "dialogue.background": foglio, "dialogue.border": testo, "dialogue.title": testo,
        # nelle finestre `option` è la scritta della scelta selezionata e `selection` il suo fondo; le altre scritte sono `content`
        "dialogue.content": testo, "dialogue.option": su_banda, "dialogue.selection": banda,
        "grid.background": carta,
        "list.default.background": foglio, "list.default.indicator": v["riga"], "list.default.text": testo,
        "list.default.glyph.recolour": testo, "list.disabled.text": spento,
        "list.focus.background": banda, "list.focus.indicator": banda, "list.focus.text": su_banda,
        "list.focus.glyph.recolour": su_banda,
        "charging.background": carta, "charging.text": testo, "verbose.boot.background": carta, "verbose.boot.text": testo,
        "keyboard.background": tastiera, "keyboard.border": testo, "keyboard.text": lettere, "keyboard.text_focus": su_scelto,
        "keyboard.item.background": tasto, "keyboard.item.background_focus": scelto,
        "notification.background": testo, "notification.border": testo, "notification.text": foglio,
        "bar.background": foglio, "bar.border": testo, "bar.progress.background": v["riga"],
        "bar.progress.active.background": v["segno"], "bar.icon": testo,
        "roll.text": spento, "roll.background": foglio, "roll.select.text": su_banda, "roll.select.background": banda,
        "roll.border.colour": testo, "counter.background": carta, "counter.text": testo,
        "terminal.foreground": testo[1:], "terminal.background": carta[1:],
    } | {f"{n}.{x}": testo if n == "battery" or x == "active" else spento
         for n in ("battery", "network", "bluetooth") for x in ("normal", "active")} | {"battery.low": v["segno"]}


def colora(s: dict, v: dict) -> None:
    muxthm.imposta(s, colori(v))
    for n in s["navigation"].values():
        if isinstance(n, dict) and "glyph" in n:
            n.update(glyph=v["testo"], text=v["testo"], glyph_recolour_alpha=255)


def scalate(chiavi: dict, dentro: str = "") -> dict:
    """Le stesse chiavi con le lunghezze in punti dello schermo. `side` dei bordi è un lato, non una lunghezza."""
    def valore(nome, x):
        if isinstance(x, dict):
            return scalate(x, nome)
        ultima = nome.rsplit(".", 1)[-1]
        if ultima not in LUNGHE or (ultima == "side" and "border" in nome) or (SCALA == 1 and not isinstance(x, float)):
            return x
        return str(round(float(x) * SCALA)) if isinstance(x, str) else round(x * SCALA)
    return {k: valore(f"{dentro}.{k}" if dentro else k, x) for k, x in chiavi.items()}


def caratteri() -> dict[str, bytes]:
    nuovi = {f"{c}/default.ttf": (QUI / f"Jost-{peso}.ttf").read_bytes() for c, peso in CARATTERI.items()}
    return nuovi | {"font/default.ttf": carattere.ritocca(nuovi["font/default.ttf"], *FINESTRE)}


def alto_contatore() -> float:
    """Da dove far cominciare il contatore («1/26») perché poggi sulla stessa riga delle scritte dei tasti.

    muOS mette quelle a metà del piede, un punto o due più su, e il contatore a partire dall'alto, con il carattere delle finestre.
    Con una distanza fissa le cifre stavano da 4 a 10 punti più in alto, secondo lo schermo (foto dei cinque formati, 31/12/2026)."""
    def altezze(quale, corpo): return ImageFont.truetype(io.BytesIO(caratteri()[f"{quale}/default.ttf"]), round(corpo * SCALA)).getmetrics()
    (su, giu), (cifre, _) = altezze("font/footer", CORPO_TASTI), altezze("font", CORPO)
    return ALTO - PIEDE / 2 + ((su - giu) / 2 - 1.7 - cifre) / SCALA - 4


def schema(base: dict, v: dict) -> dict:
    t = copy.deepcopy(base)
    s = t["scheme"]
    if "height" in s.get("misc", {}).get("content", {}).get("item", {}):       # la 2612 la fissa a 1280x720
        s["misc"]["content"]["item"]["height"] = round(RIGA * SCALA)
    muxthm.imposta(s, scalate({
        "font.list.size": CORPO, "font.header.size": CORPO, "font.footer.size": CORPO_TASTI, "font.panel_size": 26,
        "font.list.pad.left": 14, "font.list.pad.right": 12,
        "status.align": 1, "status.padding.left": 0, "status.padding.right": X0,
        "date.alpha": 255, "date.align": 3, "date.padding.left": 10, "date.padding.right": 0, "date.status_position": 9,
        "header.height": TESTATA, "header.background_alpha": 0,
        "header.text_align": 1, "header.padding.left": 16, "header.padding.right": 258,
        "footer.height": PIEDE, "footer.background_alpha": 0, "help.border_alpha": 255, "help.radius": 0,
        "dialogue.border_alpha": 255, "dialogue.radius": {"main": 0, "selected": 0}, "dialogue.dim_alpha": 150,
        "navigation.alignment": 0, "navigation.spacing": 6,
        "list.default.radius": 0, "list.default.background_alpha": 0, "list.default.indicator_alpha": 255,
        "list.default.border": {"width": 1, "side": 1},
        "list.default.glyph.pad": {"left": 14, "right": 12}, "list.default.label_long_mode": 1,
        "list.focus.background_alpha": 255, "list.focus.gradient": {"start": 0, "stop": 255, "direction": 0},
        "list.focus.indicator_alpha": 255, "list.focus.border": {"width": 1, "side": 1},
        "image_list.pad": {"top": 0, "bottom": 0, "left": 0, "right": 0}, "image_list.radius": 0,
        "charging.background_alpha": 0, "charging.y_pos": 170 * ALTO // 480, "verbose.boot.background_alpha": 0,
        "verbose.boot.y_pos": ALTO // 3,
        "keyboard.border_alpha": 255, "keyboard.radius": 0, "keyboard.text_alpha": 255, "keyboard.item.background_alpha": 255,
        "keyboard.item.border_alpha": 0, "keyboard.item.border_focus_alpha": 0, "keyboard.item.radius": 3,
        "notification.radius": 0, "bar.background_alpha": 255, "bar.border_alpha": 255, "bar.radius": 0, "bar.progress.radius": 0,
        # volume e luminosità al posto dell'ultima riga: il loro bordo, di 2 punti, cade sui 2 interni della cornice
        "bar.width": X1 - X0 - 2, "bar.height": RIGA + FILO + 2, "bar.y_pos": Y1 - 1 - (RIGA + FILO + 2),
        "bar.progress.width": X1 - X0 - 87,  # così l'altoparlante cade sotto le icone delle righe
        "roll.text_alpha": 255, "roll.radius": 0, "roll.select.radius": 0, "roll.border": {"alpha": 255, "radius": 0},
        # il contatore sta nel piede, a destra
        "counter.alignment": 2, "counter.padding": {"around": 4, "side": X0 - 4, "top": alto_contatore()},
        "counter.border.alpha": 0, "counter.radius": 0, "counter.background_alpha": 0,
        "counter.text_alpha": 255, "counter.text_fade_time": 0,
        "misc.content.item.count": RIGHE, "misc.content.item.spacing": 0, "misc.content.height": RIGHE * RIGA,
        "misc.content.width": X1 - X0 - 2 * FILO, "misc.content.padding": {"left": X0 + FILO, "top": STACCO + FILO},
        "misc.static_alignment": 3, "misc.antialiasing": 1, "misc.peek_opacity": 0, "terminal.font_size": "20",
    }))
    # nessuna ombra: muOS ne disegna una nera sotto i testi quando il tema non dice altro
    muxthm.imposta(s, {f"{x}.shadow.alpha": 0 for x in ("list.default", "list.focus", "dialogue", "keyboard.item")}
                 | {f"{x}.shadow.alpha_focus": 0 for x in ("dialogue", "keyboard.item")})
    colora(s, v)
    senza_glifi = {"default": {"glyph": {"alpha": 0, "pad": {"left": 14}}}, "focus": {"glyph": {"alpha": 0}}}
    # Nell'Activity Tracker l'icona, trasparente e lunga quanto la riga, è il posto dove la libreria scrive il tempo di gioco
    lunga = {"glyph": {"alpha": 255, "recolour_alpha": 0, "pad": {"left": 14}}}
    t["modules"] = {}
    for m in DIVISI:
        suo = {"misc": {"content": {"width": fine_elenco(m) - X0 - 2 * FILO}}, "list": senza_glifi}
        if m == "muxactivity":
            suo |= {"glyph": {"list": -1}, "list": {"default": lunga, "focus": lunga}}
        if m in VETRINE:                                # muOS appoggia l'anteprima in basso a destra, alta al più il 45 % dello schermo
            suo["image_list"] = {"pad": {"right": LARGO - X1 + FILO, "bottom": ALTO - Y1 + (Y1 - Y0 - .45 * ALTO) / 2}}
        t["modules"][m] = {"scheme": copy.deepcopy(scalate(suo))}
    # «207.64 GB / 220.87 GB (94%)» deve stare in mezza riga
    t["modules"]["muxspace"] = {"scheme": scalate({"font": {"list": {"size": 23}}})}
    if sopra_il_nero(v) is not v:
        for m in SOPRA_IL_NERO:
            t["modules"][m] = {"scheme": {"navigation": {k: {"glyph": x["glyph"]} for k, x in s["navigation"].items()
                                                         if isinstance(x, dict) and "glyph" in x}}}
            colora(t["modules"][m]["scheme"], sopra_il_nero(v))
    larga, alta = CELLA
    niente = {"background_alpha": 0, "border_alpha": 0, "text_alpha": 0}
    t["modules"]["muxlaunch"] = {"layout": animazioni.indice(round(larga * SCALA)), "scheme": scalate({
        "glyph": {"grid": -1},                          # le tessere si mostrano alla loro grandezza
        "grid": {"navigation_type": 2, "location": {"x": X0, "y": TABELLA}, "background_alpha": 0,
                 "column": {"count": COLONNE, "width": larga, "padding": 0}, "row": {"count": 2, "height": alta, "padding": 0},
                 "cell": {"width": larga, "height": alta, "border_width": 0, "radius": 0, "shadow_width": 0,
                          "image": {"padding_top": 0}, "animation_time": animazioni.SCATTO_MS,
                          "default": niente | {"image": {"alpha": 0, "recolour_alpha": 0}},
                          "focus": niente | {"image": {"alpha": 255, "recolour_alpha": 0}}},
                 "current": {"item": {"label": {"background_alpha": 0, "border_alpha": 0, "text_alpha": 0, "shadow_width": 0}}}}})}
    return t


def sopra_il_nero(v: dict) -> dict:
    """La variante da usare sopra un velo nero: se stessa, quando le sue scritte sono già chiare."""
    if sum(d.rgb(v["testo"])) > sum(d.rgb(v["carta"])):
        return v
    nome, banda = v.get("di notte", ("Catalogo Scuro", None))
    return VARIANTI[nome] | ({"scelta": banda} if banda else {})


# ---------- immagini

def riquadro(v: dict, x0: float, y0: float, x1: float, y1: float, pieno: bool = True) -> str:
    """Un riquadro con il filo nero dentro le misure date."""
    return ((d.R(x0, y0, x1 - x0, y1 - y0, v["foglio"]) if pieno else "")
            + d.cornice(x0 + FILO / 2, y0 + FILO / 2, x1 - x0 - FILO, y1 - y0 - FILO, v["testo"], FILO))


def file(im, formato: str = "PNG", quanti: int = 256) -> bytes:
    if im.mode == "RGB" and formato == "PNG":
        im = im.quantize(quanti, dither=0)
    out = io.BytesIO()
    im.save(out, formato, **({"optimize": True} if formato == "PNG" else {}))
    return out.getvalue()


def intera(v: dict, s: str):
    """Una schermata piena, senza trasparenze."""
    return d.png(d.foglio(LARGO, ALTO, d.R(0, 0, LARGO, ALTO, v["carta"]) + s), SCALA).convert("RGB")


def cella(v: dict, voce: str, accesa: bool) -> str:
    """Una cella della tabella, con l'origine nel suo angolo."""
    larga, alta = CELLA
    nome, _, colore = MENU[voce]
    fondo, su = (tinta(v, colore), v["foglio"]) if accesa else (v["foglio"], v["testo"])
    q = .26 * min((alta - ETICHETTA) / 92, larga / 140)
    return (d.R(0, 0, larga, alta, fondo) + (d.R(0, alta - ETICHETTA, larga, ETICHETTA, v["testo"]) if accesa else "")
            + d.G(larga / 2 - 150 * q, (alta - ETICHETTA) / 2 - 150 * q + 1, getattr(voci, voce)(), q)
            + d.T(larga / 2, alta - 10, nome, 24, su, p=500))


def menu(v: dict, voce: str) -> str:
    """Il corpo del menu principale con la tabella spenta: ciò che è acceso ci passa sopra."""
    nome, frase, _ = MENU[voce]
    s = (d.G(*ORIGINE, animazioni.figura(voce)) + d.T(X0 + 170, ORIGINE[1] + 66, nome, 52, v["testo"], "start")
         + d.T(X0 + 172, ORIGINE[1] + 101, frase, 25, v["spento"], "start", 500))
    return s + tabella(v, False)


def tabella(v: dict, accesa: bool) -> str:
    """Le otto voci, tutte spente o tutte accese. La cornice che scorre è una finestra sulla tabella accesa."""
    larga, alta = CELLA
    return ("".join(d.G(*posto(i), cella(v, x, accesa)) for i, x in enumerate(MENU))
            + d.R(X0, TABELLA + alta - 1, X1 - X0, 2, v["testo"])
            + "".join(d.R(X0 + larga * i - 1, TABELLA, 2, Y1 - TABELLA, v["testo"]) for i in range(1, COLONNE))
            + riquadro(v, X0, TABELLA, X1, Y1, False))


def posto(i: int) -> tuple[int, int]:
    return X0 + CELLA[0] * (i % COLONNE), TABELLA + CELLA[1] * (i // COLONNE)


def acceso(v: dict, voce: str) -> str:
    """La cella accesa e la sua cornice, al loro posto."""
    x, y = posto(list(MENU).index(voce))
    return d.G(x, y, cella(v, voce, True)) + d.G(x - animazioni.SPORGE, y - animazioni.SPORGE, animazioni.cornice(v, CELLA))


def scritta(v: dict, x: float, y: float, s: str, dato: bool, ancora: str = "start") -> str:
    """Una scritta nella riga di dati che comincia a `y`: il nome del dato, più tenue, o il dato."""
    return d.T(x, y + 28, s, CORPO_DATO, v["testo" if dato else "spento"], ancora, 500)


def scheda(v: dict, figura: str, fondo: str, righe: tuple = (), alta: float = 0) -> str:
    """La figura sul suo fondo e due righe di dati sotto, dentro il contorno. L'origine della figura è l'interno.

    Senza fondo il posto della figura resta trasparente; `alta` è l'altezza del fondo, se non è quella di sempre."""
    larga, da = TAVOLA_W - 2 * FILO, 0 if fondo else FIGURA_H
    s = d.R(0, da, larga, TAVOLA_H - 2 * FILO - da, v["foglio"]) + (d.R(0, 0, larga, alta or FIGURA_H, fondo) if fondo else "") + figura
    for i, (a, b) in enumerate(righe):
        y = FIGURA_H + i * DATO
        s += d.R(0, y, larga, 1 if i else FILO, v["riga"] if i else v["testo"])
        s += scritta(v, ORLO_DATO, y, a, False) + scritta(v, larga - ORLO_DATO, y, b, True, "end")
    return d.G(FILO, FILO, s) + riquadro(v, 0, 0, TAVOLA_W, TAVOLA_H, False)


def dati(sistema_: str) -> tuple:
    """Le due righe sotto la figura."""
    _, casa, anno, dato = (SISTEMI | SISTEMI_CASA)[sistema_][:4]
    return (casa, anno), dato


def immagine_scheda(v: dict, s: str) -> bytes:
    return file(d.png(d.foglio(TAVOLA_W, TAVOLA_H, s), SCALA))


def scheda_console(v: dict, sistema_: str, righe: tuple = ()) -> str:
    margine = 14
    return scheda(v, d.centrata(sistema_, margine, margine, TAVOLA_W - 2 * (FILO + margine), FIGURA_H - 2 * margine),
                  tinta(v, d.modello(sistema_)[1]), righe or dati(sistema_))


def scheda_voce(v: dict, voce: str, righe: tuple = (), piena: bool = False) -> str:
    """Una scheda con la figura di una voce del menu al posto della console; `piena` se sotto non ci va mai niente."""
    lato, alta = 204, TAVOLA_H - 2 * FILO if piena else FIGURA_H
    return scheda(v, d.G(TAVOLA_W / 2 - FILO - lato / 2, alta / 2 - lato / 2, getattr(voci, voce)(), lato / 300),
                  tinta(v, "#8A8375"), righe, alta)


def fine_elenco(schermata_: str) -> float:
    return ELENCO_STRETTO if schermata_ in VETRINE else ELENCO


def sfondo_diviso(v: dict) -> str:
    """Solo il riquadro dell'elenco: la scheda si porta dietro il suo contorno."""
    return riquadro(v, X0, Y0, ELENCO, Y1)


def sfondo_vetrina(v: dict, dentro: str = "") -> str:
    """L'elenco e il riquadro per l'anteprima, che è di un altro tema o un logo e non ha contorno."""
    return (riquadro(v, X0, Y0, ELENCO_STRETTO, Y1) + d.R(VETRINA, Y0, X1 - VETRINA, Y1 - Y0, tinta(v, "#8A8375")) + dentro
            + riquadro(v, VETRINA, Y0, X1, Y1, False))


def sfondo_temi(v: dict) -> str:
    """Dietro l'anteprima quattro schermi piccoli, uno per variante: si vedono solo sulle voci che non sono un tema, come «Theme Download»."""
    larga, alta, stacco = 90, 60, 14
    s = ""
    for i, altra in enumerate(VARIANTI.values()):
        fondo, testo = altra["carta"], altra["testo"]
        schermo = d.R(0, 0, larga, alta, fondo) + d.cornice(1, 1, larga - 2, alta - 2, testo, 2)
        for x, w in ((8, 42), (54, 28)):
            schermo += d.R(x, 10, w, 40, altra["foglio"]) + d.cornice(x + .5, 10.5, w - 1, 39, testo, 1)
        schermo += d.R(9, 20, 40, 9, scelta(altra)[0]) + d.R(55, 11, 26, 26, tinta(altra, d.PETROLIO)) + d.R(55, 37, 26, 1, testo)
        s += d.G((X1 + VETRINA) / 2 - larga - stacco / 2 + (larga + stacco) * (i % 2), (Y0 + Y1) / 2 - alta - stacco / 2 + (alta + stacco) * (i // 2), schermo)
    return sfondo_vetrina(v, s)


def sfondo_intero(v: dict) -> str:
    """Un riquadro solo: gli elenchi senza scheda e quelli vuoti, che hanno il messaggio di muOS in mezzo allo schermo."""
    return riquadro(v, X0, Y0, X1, Y1)


def schermata(v: dict, nome: str) -> str:
    return getattr(sistema, nome)(v, LARGO, ALTO)


def barre(v, titolo, tasti):
    s = d.T(16, 32, titolo, 27, v["testo"], "start") + d.T(LARGO - X0, 32, "20:26", 27, v["testo"], "end")
    x = 16
    for lettera, nome in tasti:
        s += (d.C(x + 11, ALTO - 22, 12, v["testo"]) + d.T(x + 11, ALTO - 16, lettera, 17, v["carta"])
              + d.T(x + 30, ALTO - 14, nome, 23, v["testo"], "start", 500))
        x += 46 + d.tracciato(nome, 500)[1] * 23 / 100
    return s


def barre_menu(v):
    return barre(v, "Main Menu", (("A", "Select"),))


def prima_riga(scelta_: int, quante: int, righe: int | None = None) -> int:
    """La prima voce in alto: quella scelta sta al centro finché può (nav.c)."""
    righe = righe or RIGHE
    return max(0, min(scelta_ - righe // 2, quante - righe))


def riga(v: dict, nome: str, accesa: bool, dato: str = "") -> str:
    """Una riga degli elenchi, con l'origine nel suo angolo; `dato` sta in fondo, come i tempi dell'Activity Tracker."""
    larga, colore = ELENCO - X0 - 2 * FILO, scelta(v)[1] if accesa else v["testo"]
    return ((d.R(0, 0, larga, RIGA, scelta(v)[0]) if accesa else d.R(0, RIGA - 1, larga, 1, v["riga"]))
            + d.T(14, RIGA / 2 + 9.5, nome, 27, colore, "start", 500) + d.T(larga - 12, RIGA / 2 + 9.5, dato, 27, colore, "end", 500))


def conto(v: dict, i: int, quante: int) -> str:
    """A che punto dell'elenco si è, in basso a destra."""
    return d.T(LARGO - X0, ALTO - 14, f"{i + 1}/{quante}", 23, v["testo"], "end", 500)


def pagina_elenco(v: dict, titolo: str, tasti: tuple = (("A", "Open"), ("B", "Back"))) -> str:
    """Un elenco senza ciò che cambia con la scelta: righe, scheda e conto."""
    return barre(v, titolo, tasti) + sfondo_diviso(v)


def elenco(v, titolo, scelto):
    scelta_, quante = NOMI_CONSOLE.index(scelto), len(NOMI_CONSOLE)
    prima = prima_riga(scelta_, quante)
    righe = "".join(d.G(X0 + FILO, Y0 + FILO + i * RIGA, riga(v, nome, nome == scelto)) for i, nome in enumerate(NOMI_CONSOLE[prima:prima + RIGHE]))
    console = next(k for k, x in SISTEMI.items() if x[0] == scelto)
    return pagina_elenco(v, titolo) + conto(v, scelta_, quante) + righe + d.G(SCHEDA, Y0, scheda_console(v, console))


def anteprime(v: dict) -> dict[str, str]:
    """Il tema come si presenta sulla console, per il selettore dei temi di muOS."""
    return {"preview": barre_menu(v) + menu(v, "explore") + acceso(v, "explore"),
            "preview.0": elenco(v, "Explore", FACCIATA[0]), "preview.1": elenco(v, "Collection", FACCIATA[1])}


def identita(nome: str, crediti: str) -> dict[str, bytes]:
    """Nome, versione, crediti e caratteri: ciò che non dipende dallo schermo."""
    nuove = {"name.txt": f"{nome}\n".encode(), "version.txt": b"2612\n", "credits.txt": crediti.encode(),
             "font/OFL.txt": (QUI / "Jost-OFL.txt").read_bytes()}
    nuove |= caratteri()
    return nuove


def immagini(v: dict, misura: str) -> dict[str, bytes]:
    """Cornice e celle del menu, sfondi e schermate di sistema per lo schermo del momento."""
    from PIL import Image
    spessa = round(animazioni.SPESSA * SCALA)
    nuove = {"menu/muxlaunch/mascot.png": file(animazioni.immagine_cornice(v, tuple(round(x * SCALA) for x in CELLA), spessa)),
             "wall/muxlaunch.png": file(intera(v, "")), "wall/default.png": file(intera(v, sfondo_intero(v)))}
    for voce in MENU:
        nuove[f"grid/muxlaunch/{voce}.png"] = file(d.png(d.foglio(*CELLA, cella(v, voce, True)), SCALA).convert("RGB"))
    sfondi = {"intero": nuove["wall/default.png"], "diviso": file(intera(v, sfondo_diviso(v))), "vetrina": file(intera(v, sfondo_vetrina(v))),
              "temi": file(intera(v, sfondo_temi(v))),
              "cerca": file(intera(v, sfondo_diviso(v) + d.G(SCHEDA, Y0, scheda_voce(v, "explore", piena=True))))}
    nuove |= {f"wall/{m}{dove}.png": sfondi[quale] for m, quali in DIVISI.items() for dove, quale in quali.items()}
    for schermo, disegno in SCHERMATE.items():
        im = intera(v, schermata(v, disegno))
        formato = "BMP" if schermo in A_SPENTO else "PNG"
        nuove[f"{schermo}.{formato.lower()}"] = file(im, formato)
    nuove = {f"{misura}/image/{n}": x for n, x in nuove.items()}
    nuove[f"{misura}/glyph/muxactivity/rom.png"] = riga_trasparente()
    for anteprima, s in anteprime(v).items():
        im = intera(v, s)
        nuove[f"{misura}/{anteprima}.png"] = file(im.resize([round(x * .45) for x in im.size], Image.LANCZOS))
    return nuove


def riga_trasparente() -> bytes:
    """Dal testo alla fine della riga, senza niente."""
    from PIL import Image
    return file(Image.new("RGBA", tuple(round(x * SCALA) for x in (ELENCO - X0 - 2 * FILO - 14, RIGA)), "#0000"))


# le scritte delle schede con una foto, nell'ordine che si aspetta `scorrimento.c`: i nomi dei dati e i loro pezzi
NOMI_FOTO = ("Last save", "Played", "Launches", "Taken", "Size")
DATI_FOTO = (*"0123456789:, ", " h", " min", "–", " × ", *"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())


def striscia(parole: list, alta: float, stacco: float, segno: str = "#000000"):
    """Le scritte una accanto all'altra, alte una riga e grandi il doppio: la libreria le accosta a mezzo punto e poi le rimpicciolisce.
    `parole`: (testo, corpo, funzione da x a disegno). Nella prima fila di punti c'è l'inizio e la fine di ognuna; prima della prima c'è lo
    stacco dal contorno."""
    from PIL import ImageColor
    k = 2 * SCALA
    x, s, segni = round(stacco * k), "", []
    for parola, corpo, disegna in parole:
        s += disegna(x / k)
        segni += [x, x + round(d.tracciato(parola, 500)[1] * corpo / 100 * k)]
        x = segni[-1] + round(4 * k)
    im = d.png(d.foglio(x / k, alta, s), k).crop((0, 0, x, 2 * round(alta * SCALA)))
    for x in segni:
        im.putpixel((x, 0), (*ImageColor.getrgb(segno), 255))
    return im


def scritte_foto(v: dict):
    return striscia([(p, CORPO_DATO, lambda x, p=p, dato=dato: scritta(v, x, 0, p, dato)) for dato, parole in ((False, NOMI_FOTO), (True, DATI_FOTO))
                     for p in parole], DATO, ORLO_DATO)


def tempi(v: dict):
    """I tempi in fondo alle righe dell'Activity Tracker, con il carattere dell'elenco; i segni hanno il colore della riga scelta."""
    return striscia([(p, 27, lambda x, p=p: d.T(x, RIGA / 2 + 9.5, p, 27, v["testo"], "start", 500)) for p in "0123456789hm"], RIGA, 12 + FILO, scelta(v)[1])


def per_la_libreria(v: dict, misura: str) -> dict[str, bytes]:
    """Ciò che serve alla libreria di `scorrimento/`, e che muOS da solo non guarda: il menu con tutti i colori, che la cornice scopre dove
    passa; la scheda con una foto, come quella delle console, senza la figura e senza le scritte; le scritte da metterci; i tempi delle righe."""
    nuove = {"muxlaunch": intera(v, tabella(v, True)).convert("RGBA"),
             "salvataggio": d.png(d.foglio(TAVOLA_W, TAVOLA_H, scheda(v, "", "", (("", ""),) * 2)), SCALA),
             "salvataggio-scritte": scritte_foto(v), "tempi": tempi(v)}
    return {f"{misura}/image/scorrimento/{n}.png": file(im) for n, im in nuove.items()}


def tabella_cartelle(carte: dict[str, str]) -> dict[str, bytes]:
    """Per la libreria anche questa: i nomi delle cartelle e la scheda di ognuno. `carte`: disegno -> nome della sua scheda."""
    return {"image/scorrimento/cartelle.tsv": cartelle.tabella(SISTEMI | SISTEMI_CASA, carte)}


def figura_menu(v: dict, voce: str, misura: str) -> dict[str, bytes]:
    """La pagina del menu con la finestra sul filmato della figura, e la figura ferma che si vede quando il filmato non c'è."""
    im, fondo = animazioni.piani(intera(v, menu(v, voce)), voce, v["carta"], ORIGINE, SCALA)
    return {f"{misura}/image/static/muxlaunch/{voce}.png": file(im), f"{misura}/image/wall/muxlaunch/{voce}.png": file(fondo.convert("RGBA"))}


def tema(nome: str, base: dict, console: tuple = tuple(SISTEMI)) -> muxthm.Voci:
    v, misura = VARIANTI[nome], f"{LARGO}x{ALTO}"
    testo = muxthm.scrivi_json(schema(base, v))
    nuove = identita(nome, "Disegni e tema: Daniel Grasso Carrasco, con l'aiuto di Claude e Codex, 2026. Carattere: Jost* (Owen Earl, SIL OFL 1.1). I loghi sulle console "
                           "sono marchi dei rispettivi proprietari; i tracciati vengono dal tema Linear di ES-DE e da "
                           "Wikimedia Commons.\n") | {"theme.json": testo, f"{misura}/theme.json": testo} | immagini(v, misura)
    # Explore cerca in `Folder` il nome della cartella dei giochi, Collection in `Collection` il nome della raccolta
    for sistema_ in console:
        raccolta = SISTEMI[sistema_][4]
        im = immagine_scheda(v, scheda_console(v, sistema_))
        for dove, cosa in (("Folder", sistema_), ("Folder", raccolta), ("Collection", raccolta)):
            nuove[f"catalogue/{dove}/box/{cosa}.png"] = im
    altra = immagine_scheda(v, scheda_voce(v, "explore"))
    nuove |= {f"catalogue/{dove}/box/default.png": altra for dove in ("Folder", "Collection")}
    nuove |= per_la_libreria(v, misura) | tabella_cartelle({x: SISTEMI[x][4] for x in console})
    for voce in MENU:
        nuove |= figura_menu(v, voce, misura)
    nuove[f"{misura}/image/screensaver.mp4"] = scena.filmato()
    nuove |= {f"{a}.png": nuove[f"{misura}/{a}.png"] for a in ("preview", "preview.0", "preview.1")}
    return [(muxthm.voce(n), dati) for n, dati in nuove.items()]


def nomi_corti() -> dict[str, str]:
    """Le voci da aggiungere a `info/name/folder.json`: valgono per Explore (cartella) e per Collection (raccolta)."""
    return {chiave.lower(): x[0] for s, x in SISTEMI.items() for chiave in (s, x[4])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ufficiale", type=Path)
    parser.add_argument("uscita", type=Path)
    parser.add_argument("--variante", choices=VARIANTI)
    args = parser.parse_args()
    ufficiale = json.loads(args.ufficiale.read_text())
    for variante, v in VARIANTI.items():
        if args.variante and args.variante != variante:
            continue
        archivio = args.uscita / f"{variante}.muxthm"
        if archivio.exists():
            raise SystemExit(f"Archivio già presente: {archivio}")
        contenuto = tema(variante, ufficiale)
        muxthm.scrivi(contenuto, archivio)
        immagini = {i.filename: dati for i, dati in contenuto}
        suffisso = variante.removeprefix("Catalogo").replace(" ", "-").lower()
        testata = d.png(d.foglio(LARGO, ALTO, barre_menu(v)))
        animazioni.genera(args.uscita, variante, suffisso, immagini, v, MENU, ORIGINE, testata)
        print(f"{archivio}: {archivio.stat().st_size / 1e6:.1f} MB")
