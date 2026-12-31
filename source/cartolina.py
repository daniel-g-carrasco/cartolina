"""«Cartolina», il tema «Catalogo» da pubblicare: tutti gli schermi delle console con muOS 2612, e tutte le console disegnate.

Uso: /usr/bin/python3 -IB cartolina.py <opt/muos/share/theme/MustardOS della 2612> <cartella nuova> [--tema X]
     Per ogni colore scrive il tema (`.muxthm`) e il pacchetto delle figure in movimento (`-Animated.muxzip`).

Disegni, colori e misure sono quelli di `catalogo.py`. Cambia ciò che un tema scaricato non può chiedere a chi lo installa:

- le schede stanno al loro posto con le impostazioni con cui esce muOS (`impagina(di_serie=True)`), non con le nostre;
- la libreria di `scorrimento/` è un'applicazione a parte (`scorrimento/applicazione.py`): il tema porta solo l'immagine che le serve;
- i filmati del menu stanno in un pacchetto a parte: muOS li legge solo da `theme/override`, dove un tema non scrive ma un `.muxzip` sì.
  Senza quel pacchetto, o con i video spenti, la figura sta ferma;
- ogni console ha una scheda per ciascuno dei nomi con cui si chiama di solito la sua cartella: muOS cerca solo quello;
- nel tema non c'è niente in italiano. Vedi docs/runbook/pubblicare-il-tema.md.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import animazioni
import catalogo as c
import muxthm
from disegni import scena

TEMI = {"Cartolina Crema": "Catalogo", "Cartolina Scura": "Catalogo Scuro", "Cartolina Grigia": "Catalogo Grigio", "Cartolina Nera": "Catalogo Nero"}
# Con che cosa esce muOS 2612 (letto nell'immagine ufficiale il 31/12/2026). Il carattere sarebbe 2: scegliendo un tema che ne ha uno,
# muOS lo porta a 1 da solo. Le prime sono quelle da cui dipende il posto delle schede; le altre sono gusti di chi gioca.
IMPOSTAZIONI = {"visual/boxartalign": 6, "visual/boxartscale": 0, "visual/boxartpadding": 15, "settings/theme/menu_style": 0,
                "settings/advanced/font": 1}
DI_SERIE = IMPOSTAZIONI | {"visual/name": 0, "visual/selectionanimation": 2, "visual/savescreenshot": 2, "visual/boxarttransition": 0}
# schermo: (misure per impagina, punti per ogni punto del salvaschermo, angolo del taglio in punti del disegno)
SCHERMI = {
    "640x480": ((640, 480), 3, (13, 0)),
    "720x480": ((720, 480), 3, (0, 0)),
    "720x720": ((720, 720, 1, 320), 5, (62, 8)),
    "1024x768": ((1024, 768, 1.6), 5, (18, 3)),
    "1280x720": ((1280, 720, 1.5), 6, (14, 20)),
}
COMUNI = "640x480", "720x480"                           # hanno la stessa scheda, che sta fuori dalle cartelle degli schermi
COLORI_SCHEDA, CRF = 64, 30                             # tengono il pacchetto sotto i 40 MB senza che si veda
CREDITI = """{nome}, a theme for muOS 2612 by Daniel Grasso Carrasco, 2026.
Drawings, layout and screensaver are original work, licensed under GPL-3.0-or-later, see LICENSE.txt.
Made with the help of Claude (Anthropic) and Codex (OpenAI).

Typeface: Jost* by Owen Earl (indestructible type*), SIL Open Font License 1.1, see font/OFL.txt.
Console logos: vector outlines from the Linear theme for ES-DE (MIT, see licenses/Linear.txt) and from Wikimedia Commons.
Console names and logos are trademarks of their respective owners. This is a fan-made theme, with no affiliation or endorsement.
"""
# disegno: (nome nel catalogo di muOS, altri nomi della cartella). Il nome che si legge sulla console c'è sempre.
CARTELLE = {
    "3do": ("The 3DO Company - 3DO", "3DO"),
    "a2600": ("Atari 2600", "A2600", "Atari2600"),
    "a7800": ("Atari 7800", "A7800", "Atari7800"),
    "arcade": ("Arcade", "MAME", "FBNeo", "CPS1", "CPS2", "CPS3", "Sega Atomiswave Naomi", "Naomi", "Atomiswave"),
    "arduboy": ("Arduboy",),
    "atari5200": ("Atari 5200", "A5200", "Atari5200"),
    "atarijaguar": ("Atari Jaguar", "Jaguar", "AtariJaguar"),
    "cdimono1": ("Philips CDi", "CDi"),
    "channelf": ("Fairchild Channel F", "ChannelF"),
    "colecovision": ("ColecoVision", "Coleco", "SVI - ColecoVision - SG1000"),
    "dc": ("Sega Dreamcast", "DC"),
    "dos": ("PC DOS", "MS-DOS", "PC"),
    "fds": ("Nintendo Famicom Disk System", "FDS"),
    "gameandwatch": ("Handheld Electronic - Game and Watch", "Game and Watch", "GW"),
    "gb": ("Nintendo Game Boy", "GB", "GameBoy"),
    "gba": ("Nintendo Game Boy Advance", "GBA"),
    "gbc": ("Nintendo Game Boy Color", "GBC"),
    "genesis": ("Sega Mega Drive - Genesis", "Genesis", "MD", "MegaDrive"),
    "gg": ("Sega Game Gear", "GG", "GameGear"),
    "intellivision": ("Mattel Intellivision", "INTV"),
    "lynx": ("Atari Lynx", "Lynx", "AtariLynx"),
    "megaduck": ("Mega Duck - Cougar Boy", "MegaDuck"),
    "ms": ("Sega Master System", "SMS", "MS", "MasterSystem"),
    "n3ds": ("Nintendo 3DS", "3DS", "N3DS"),
    "n64": ("Nintendo N64", "N64"),
    "nds": ("Nintendo DS", "NDS", "DS"),
    "neogeo": ("SNK Neo Geo", "Neo Geo", "NeoGeo"),
    "neogeocd": ("SNK Neo Geo CD", "NeoGeoCD", "NGCD"),
    "nes": ("Nintendo NES - Famicom", "FC"),
    "ngp": ("SNK Neo Geo Pocket", "NGP"),
    "ngpc": ("SNK Neo Geo Pocket - Color", "NGPC"),
    "odyssey2": ("Magnavox Odyssey - VideoPac", "Odyssey2"),
    "pce": ("NEC PC Engine", "PCE", "PCEngine"),
    "pcecd": ("NEC PC Engine CD", "PCECD", "PCEngineCD"),
    "pcfx": ("NEC PC-FX", "PCFX"),
    "pico": ("Sega Pico",),                             # «Pico» da solo per muOS è PICO-8
    "pokemini": ("Nintendo Pokemon Mini", "Pokemini"),
    "ps": ("Sony PlayStation", "PS", "PS1", "PSX"),
    "ps2": ("Sony PlayStation 2", "PS2"),
    "ps3": ("Sony PlayStation 3", "PS3"),
    "psp": ("Sony PlayStation Portable",),
    "psvita": ("PSVita", "Vita"),
    "saturn": ("Sega Saturn",),
    "scummvm": ("ScummVM",),
    "scv": ("Epoch Super Cassette Vision", "SCV"),
    "sega32x": ("Sega 32X", "32X", "Sega32X"),
    "segacd": ("Sega Mega CD - Sega CD", "Sega CD", "SegaCD", "MegaCD"),
    "sg1000": ("Sega SG-1000", "SG1000"),
    "snes": ("Nintendo SNES - SFC", "SNES", "SFC"),
    "supergrafx": ("NEC PC Engine SuperGrafx", "SGFX"),
    "supervision": ("Watara Supervision",),
    "tg16": ("TG16",),
    "tg-cd": ("TGCD",),
    "uzebox": ("Uzebox",),
    "vectrex": ("GCE Vectrex",),
    "virtualboy": ("Nintendo Virtual Boy", "VB", "VirtualBoy"),
    "ws": ("Bandai WonderSwan", "WS"),
    "wsc": ("Bandai WonderSwan Color", "WSC"),
}
SEMPLICI = str.maketrans({"é": "e", "²": " 2"})         # nei nomi dei file solo ASCII


def impostazioni(tema: str) -> dict[str, int]:
    """Quelle che il tema dà per scontate, per chi lo mette su una scheda senza passare dal menu di muOS."""
    return IMPOSTAZIONI if tema in TEMI else c.IMPOSTAZIONI


def nomi(disegno: str) -> list[str]:
    """I nomi della cartella che portano a questo disegno. muOS non distingue le maiuscole: niente doppioni."""
    tutti = [*CARTELLE.get(disegno, ()), *([(c.SISTEMI | c.SISTEMI_CASA)[disegno][0].translate(SEMPLICI)] if disegno != "pico" else [])]
    return list({n.lower(): n for n in reversed(tutti)}.values())[::-1]


def schede(v: dict) -> dict[str, bytes]:
    """Le schede per lo schermo del momento, senza la cartella."""
    def stampa(s):
        return c.file(c.d.png(c.d.foglio(c.TAVOLA_W, c.TAVOLA_H, s), c.SCALA).convert("RGB"), quanti=COLORI_SCHEDA)

    nuove = {}
    for disegno in c.SISTEMI | c.SISTEMI_CASA:
        im = stampa(c.scheda_console(v, disegno))
        nuove |= {f"Folder/box/{{}}{n}.png": im for n in nomi(disegno)}
        nuove |= {f"Collection/box/{{}}{n}.png": im for n in (nomi(disegno)[0], nomi(disegno)[-1])}
    return nuove | {"Folder/box/{}default.png": stampa(c.scheda_voce(v, "explore")), "Collection/box/{}default.png": stampa(c.scheda_voce(v, "collection"))}


def salvaschermo(misura: str) -> bytes:
    (larga, alta, *_), k, (x, y) = SCHERMI[misura]
    return scena.filmato(k, (larga, alta, x * k, y * k), CRF)


def tema(nome: str, ufficiali: Path) -> muxthm.Voci:
    v = c.VARIANTI[TEMI[nome]]
    nuove = c.identita(nome, CREDITI.format(nome=nome)) | {
        "LICENSE.txt": (QUI / "GPL-3.0.txt").read_bytes(), "licenses/Linear.txt": (QUI / "disegni/loghi/LICENSE-Linear.txt").read_bytes()}
    for misura, (misure, *_) in SCHERMI.items():
        c.impagina(*misure, di_serie=True)
        base = json.loads((ufficiali / misura / "theme.json").read_text())
        nuove[f"{misura}/theme.json"] = muxthm.scrivi_json(c.schema(base, v))
        nuove |= c.immagini(v, misura) | c.menu_acceso(v, misura) | {f"{misura}/image/screensaver.mp4": salvaschermo(misura)}
        for voce in c.MENU:
            nuove |= c.figura_menu(v, voce, misura)
        if misura != COMUNI[1]:
            nuove |= {"catalogue/" + n.format("" if misura in COMUNI else f"{misura}/"): x for n, x in schede(v).items()}
    c.impagina()
    nuove |= {n: nuove[f"{COMUNI[0]}/{n}"] for n in ("theme.json", "preview.png", "preview.0.png", "preview.1.png")}
    return [(muxthm.voce(n), dati) for n, dati in nuove.items()]


def figure(nome: str) -> muxthm.Voci:
    """I filmati delle otto figure del menu per ogni schermo. L'Archive Manager di muOS mette `theme/` tra i temi (script/archive/theme.sh)."""
    v, voci = c.VARIANTI[TEMI[nome]], []
    with tempfile.TemporaryDirectory() as t:
        for misura, (misure, *_) in SCHERMI.items():
            c.impagina(*misure, di_serie=True)
            for voce in c.MENU:
                percorso = Path(t) / misura / f"{voce}.mp4"
                animazioni.filmato(percorso, voce, v, misure[:2], c.ORIGINE, c.SCALA)
                voci.append((muxthm.voce(f"theme/override/{misura}/muxlaunch/{voce}.mp4"), percorso.read_bytes()))
    c.impagina()
    return voci


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ufficiali", type=Path)
    parser.add_argument("uscita", type=Path)
    parser.add_argument("--tema", choices=TEMI)
    args = parser.parse_args()
    args.uscita.mkdir(parents=True, exist_ok=True)
    for nome in [args.tema] if args.tema else TEMI:
        archivio_tema = args.uscita / f"{nome}.muxthm"
        for archivio, contenuto in (archivio_tema, lambda: tema(nome, args.ufficiali)), (muxthm.pacco_filmati(archivio_tema), lambda: figure(nome)):
            if archivio.exists():
                raise SystemExit(f"Archivio già presente: {archivio}")
            muxthm.scrivi(contenuto(), archivio)
            print(f"{archivio}: {archivio.stat().st_size / 1e6:.1f} MB")
