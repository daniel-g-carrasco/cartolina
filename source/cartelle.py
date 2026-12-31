"""Da come si chiama la cartella dei giochi alla console da mostrare.

muOS cerca una figura con lo stesso nome della cartella e non bada solo alle maiuscole. Ci sono quindi due elenchi:

- `CARTELLE`, i nomi più usati: ognuno è un file nel tema, e vale per tutti;
- `nomi-cartelle.tsv`, tutti gli altri che si conoscono: nel tema sono una tabella sola (`tabella`), e la legge la libreria di `scorrimento/`,
  che in più passa sopra a spazi, simboli, parole di contorno e piccoli errori di battitura.
"""
import csv
from pathlib import Path

# disegno: (nome nel catalogo di muOS, altri nomi della cartella). Il nome che si legge sulla console e quello di ES-DE, la chiave, ci sono sempre.
CARTELLE = {
    "3do": ("The 3DO Company - 3DO", "3DO", "Panasonic 3DO"),
    "a2600": ("Atari 2600", "A2600", "Atari2600", "Atari", "2600"),
    "a7800": ("Atari 7800", "A7800", "Atari7800", "7800"),
    "arcade": ("Arcade", "MAME", "FBNeo", "CPS1", "CPS2", "CPS3", "Sega Atomiswave Naomi", "Naomi", "Atomiswave", "HBMAME", "FBA", "CPS", "PGM", "VARCADE"),
    "arduboy": ("Arduboy",),
    "atari5200": ("Atari 5200", "A5200", "Atari5200", "5200"),
    "atarijaguar": ("Atari Jaguar", "Jaguar", "AtariJaguar"),
    "cdimono1": ("Philips CDi", "CDi", "Philips CD-i"),
    "channelf": ("Fairchild Channel F", "ChannelF", "Fairchild"),
    "colecovision": ("ColecoVision", "Coleco", "SVI - ColecoVision - SG1000"),
    "dc": ("Sega Dreamcast", "DC"),
    "dos": ("PC DOS", "MS-DOS", "PC", "DOSBox"),
    "fds": ("Nintendo Famicom Disk System", "FDS", "FamicomDiskSystem"),
    "gameandwatch": ("Handheld Electronic - Game and Watch", "Game and Watch", "GW", "GameAndWatch"),
    "gb": ("Nintendo Game Boy", "GB", "GameBoy", "Nintendo GB"),
    "gba": ("Nintendo Game Boy Advance", "GBA", "GameBoyAdvance"),
    "gbc": ("Nintendo Game Boy Color", "GBC", "GameBoyColor"),
    "genesis": ("Sega Mega Drive - Genesis", "Genesis", "MD", "MegaDrive", "GEN", "Sega Genesis", "Sega Mega Drive"),
    "gg": ("Sega Game Gear", "GG", "GameGear"),
    "intellivision": ("Mattel Intellivision", "INTV", "Mattel"),
    "lynx": ("Atari Lynx", "Lynx", "AtariLynx"),
    "megaduck": ("Mega Duck - Cougar Boy", "MegaDuck", "Cougar Boy"),
    "ms": ("Sega Master System", "SMS", "MS", "MasterSystem"),
    "n3ds": ("Nintendo 3DS", "3DS", "N3DS"),
    "n64": ("Nintendo N64", "N64", "Nintendo64"),
    "nds": ("Nintendo DS", "NDS", "DS", "DSi"),
    "neogeo": ("SNK Neo Geo", "Neo Geo", "NeoGeo", "MVS", "AES"),
    "neogeocd": ("SNK Neo Geo CD", "NeoGeoCD", "NGCD", "NeoCD"),
    "nes": ("Nintendo NES - Famicom", "FC", "Nintendo Entertainment System"),
    "ngp": ("SNK Neo Geo Pocket", "NGP", "NeoGeoPocket"),
    "ngpc": ("SNK Neo Geo Pocket - Color", "NGPC", "NeoGeoPocketColor"),
    "odyssey2": ("Magnavox Odyssey - VideoPac", "Odyssey2", "Odyssey"),
    "pce": ("NEC PC Engine", "PCE", "PCEngine"),
    "pcecd": ("NEC PC Engine CD", "PCECD", "PCEngineCD"),
    "pcfx": ("NEC PC-FX", "PCFX"),
    "pico": ("Sega Pico",),                             # «Pico» da solo per muOS è PICO-8
    "pokemini": ("Nintendo Pokemon Mini", "Pokemini", "POKE", "PokemonMini"),
    "ps": ("Sony PlayStation", "PS", "PS1", "PSX", "PSOne"),
    "ps2": ("Sony PlayStation 2", "PS2"),
    "ps3": ("Sony PlayStation 3", "PS3"),
    "psp": ("Sony PlayStation Portable", "PlayStation Portable"),
    "psvita": ("PSVita", "Vita", "PlayStation Vita"),
    "saturn": ("Sega Saturn", "SegaSaturn", "SS"),
    "scummvm": ("ScummVM",),
    "scv": ("Epoch Super Cassette Vision", "SCV"),
    "sega32x": ("Sega 32X", "32X", "Sega32X", "Genesis 32X"),
    "segacd": ("Sega Mega CD - Sega CD", "Sega CD", "SegaCD", "MegaCD", "Mega CD", "Sega Mega CD", "MCD", "SCD"),
    "sg1000": ("Sega SG-1000", "SG1000", "Sega SG1000"),
    "snes": ("Nintendo SNES - SFC", "SNES", "SFC", "Super Famicom", "SuperFamicom", "Super Nintendo Entertainment System", "SuperNintendo"),
    "supergrafx": ("NEC PC Engine SuperGrafx", "SGFX"),
    "supervision": ("Watara Supervision", "Watara"),
    "tg16": ("TG16", "TurboGrafx", "TurboGrafx16", "TurboGrafx 16"),
    "tg-cd": ("TGCD", "TurboGrafxCD"),
    "uzebox": ("Uzebox",),
    "vectrex": ("GCE Vectrex",),
    "virtualboy": ("Nintendo Virtual Boy", "VB", "VirtualBoy"),
    "ws": ("Bandai WonderSwan", "WS"),
    "wsc": ("Bandai WonderSwan Color", "WSC", "WonderSwanColor"),
    "atarijaguarcd": ("Jaguar CD",),
    "n64dd": ("64DD",),
    "videopac": ("VideoPac",),
    "gc": ("NGC", "Nintendo GameCube"),
    "wii": ("Nintendo Wii",),
    "wiiu": ("Nintendo Wii U",),
    "gamecom": ("Tiger Game.com",),
    "ngage": ("Nokia N-Gage",),
    "satellaview": ("BS-X",),
    "xbox": ("Microsoft Xbox",),
    "xbox360": ("Microsoft Xbox 360",),
}
SEMPLICI = str.maketrans({"é": "e", "²": " 2"})         # nei nomi dei file solo ASCII
AMBIGUI = {"pico"}                                      # «Pico» da solo per muOS è PICO-8
GENERICA = "-"
# parole di tutti i giorni e case di giochi: valgono se la cartella si chiama proprio così, non dentro un altro nome («Advance Wars», «Capcom vs. SNK»)
DA_SOLE = set("""2600 5200 64 7800 advance arcadia atari capcom cave col coleco cube daphne dolphin dos gen igs intv jaguar konami model2 model3 ms namco
    neo nomad odyssey odyssey2 odysseyii pegasus poke sega snk supermodel swan switch taito tiger vcs""".split())


def nomi(disegno: str, si_legge: str) -> list[str]:
    """I nomi della cartella che portano a questo disegno, senza doppioni. L'ultimo è quello che si legge sulla console."""
    tutti = [*CARTELLE.get(disegno, ()), disegno, si_legge.translate(SEMPLICI)]
    return [n for n in {n.lower(): n for n in reversed(tutti)}.values() if n.lower() not in AMBIGUI][::-1]


def norma(nome: str) -> str:
    """Come la fa anche scorrimento.c: minuscole e cifre, il resto non conta."""
    return "".join(x for x in nome.lower() if x.isascii() and x.isalnum())


def altri() -> dict[str, str]:
    """Nome normalizzato -> disegno, da `nomi-cartelle.tsv`."""
    with Path(__file__).with_name("nomi-cartelle.tsv").open(encoding="utf-8", newline="") as f:
        return {n: disegno for disegno, tutti in csv.reader((r for r in f if r[0] != "#"), delimiter="\t") for n in tutti.split("|")}


def tabella(sistemi: dict, carte: dict[str, str]) -> bytes:
    """`sistemi`: disegno -> (nome che si legge, casa, …). `carte`: disegno -> nome della scheda nel tema; gli altri restano generici."""
    tutti = altri()
    for s, (si_legge, casa, *_) in sistemi.items():
        for n in (*nomi(s, si_legge), si_legge, casa + si_legge):
            if norma(n) not in AMBIGUI:
                tutti.setdefault(norma(n), s)
    return "".join(f"{n}\t{carte.get(s, GENERICA)}{'\t=' * (n in DA_SOLE)}\n" for n, s in sorted(tutti.items())).encode()
