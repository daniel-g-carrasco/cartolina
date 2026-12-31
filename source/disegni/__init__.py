"""I disegni del tema «Catalogo»: le console, le voci del menu, i segni delle schermate di sistema. Solo SVG scritto a mano.

Regole: forme piatte viste di fronte, poche forme con i dettagli che contano; allineamenti e
centri si decidono sulle misure del disegno, le foto servono solo per le forme; i tasti hanno uno spessore che parte dal loro
diametro e scende dritto; loghi veri; niente ombre. Una critica si corregge sul disegno che c'è, senza ricominciare.
"""
import functools

from . import pioniere, dischi, nec, cartucce, espansioni, palmari, recenti
from . import altre, maggiori, portatili, salotto, tasche
from .segni import *

# nome della cartella del sistema: (disegno, fondo della tavola)
CONSOLE = {
    "a2600": (altre.a2600, SENAPE), "a7800": (altre.a7800, CIELO), "arcade": (altre.arcade, NOTTE), "dc": (altre.dc, PETROLIO),
    "dos": (altre.dos, PETROLIO), "fds": (altre.fds, OLIVA), "gb": (maggiori.gb, OLIVA), "gba": (portatili.gba, CIELO),
    "gbc": (portatili.gbc, MATTONE), "genesis": (maggiori.md, SENAPE), "gg": (portatili.gg, SENAPE), "lynx": (portatili.lynx, PRUGNA),
    "ms": (altre.ms, CIELO), "n64": (maggiori.n64, PETROLIO), "nes": (maggiori.nes, MATTONE), "ngp": (portatili.ngp, SENAPE),
    "ngpc": (portatili.ngpc, OLIVA), "pce": (altre.pce, PRUGNA), "pcecd": (altre.pcecd, MATTONE), "ps": (maggiori.ps, CIELO),
    "psp": (portatili.psp, SENAPE), "scummvm": (altre.scummvm, MATTONE), "sega32x": (altre.sega32x, MATTONE),
    "segacd": (altre.segacd, CIELO), "sg1000": (altre.sg1000, SENAPE), "snes": (maggiori.snes, PRUGNA),
    "ws": (portatili.ws, CIELO), "wsc": (portatili.wsc, MATTONE),
}


# Per le tavole del portatile e della TV. Il generatore muOS continua a iterare solo CONSOLE.
CONSOLE_CASA = {
    "ps2": (salotto.ps2, CIELO), "ps3": (salotto.ps3, MATTONE),
    "xbox": (salotto.xbox, SENAPE), "xbox360": (salotto.xbox360, PETROLIO),
    "gc": (salotto.gc, SENAPE), "wii": (salotto.wii, NOTTE),
    "wiiu": (salotto.wiiu, PRUGNA), "switch": (salotto.switch, OLIVA),
    "saturn": (salotto.saturn, CIELO), "nds": (tasche.nds, MATTONE),
    "n3ds": (tasche.n3ds, NOTTE), "psvita": (tasche.psvita, SENAPE),
}


ALTRE_CONSOLE = {
    "atari5200": (pioniere.atari5200, SENAPE),
    "atarijaguar": (pioniere.jaguar, CIELO),
    "atarijaguarcd": (pioniere.jaguarcd, OLIVA),
    "atarixe": (pioniere.xegs, PRUGNA),
    "arcadia": (pioniere.arcadia, PETROLIO),
    "astrocade": (pioniere.astrocade, MATTONE),
    "channelf": (pioniere.channelf, CIELO),
    "colecovision": (pioniere.colecovision, SENAPE),
    "crvision": (pioniere.crvision, PETROLIO),
    "intellivision": (pioniere.intellivision, CIELO),
    "odyssey2": (pioniere.odyssey, MATTONE),
    "videopac": (pioniere.videopac, NOTTE),
    "vectrex": (pioniere.vectrex, OLIVA),
    "3do": (dischi.fz1, CIELO),
    "amigacd32": (dischi.cd32, SENAPE),
    "cdimono1": (dischi.cdi, PETROLIO),
    "cdtv": (dischi.cdtv, MATTONE),
    "neogeo": (dischi.aes, SENAPE),
    "neogeocd": (dischi.neocd, CIELO),
    "neogeocdjp": (dischi.neocdjp, PRUGNA),
    "pcfx": (nec.pcfx, NOTTE),
    "supergrafx": (nec.supergrafx, MATTONE),
    "tg16": (nec.turbografx, CIELO),
    "tg-cd": (nec.turbocd, SENAPE),
    "gx4000": (cartucce.gx4000, PETROLIO),
    "mark3": (cartucce.mark3, PRUGNA),
    "multivision": (cartucce.multivision, NOTTE),
    "pv1000": (cartucce.pv1000, SENAPE),
    "scv": (cartucce.scv, MATTONE),
    "supracan": (cartucce.supracan, OLIVA),
    "uzebox": (cartucce.uzebox, NOTTE),
    "vsmile": (cartucce.vsmile, CIELO),
    "pico": (cartucce.pico, MATTONE),
    "loopy": (cartucce.loopy, PETROLIO),
    "famicom": (espansioni.famicom, SENAPE),
    "n64dd": (espansioni.n64dd, CIELO),
    "satellaview": (espansioni.satellaview, PRUGNA),
    "sgb": (espansioni.sgb, NOTTE),
    "sufami": (espansioni.sufami, OLIVA),
    "snesna": (espansioni.snesna, MATTONE),
    "virtualboy": (espansioni.virtualboy, SENAPE),
    "arduboy": (palmari.arduboy, PETROLIO),
    "gamate": (palmari.gamate, CIELO),
    "gameandwatch": (palmari.ball, PRUGNA),
    "gamecom": (palmari.gamecom, SENAPE),
    "gmaster": (palmari.gmaster, NOTTE),
    "megaduck": (palmari.megaduck, MATTONE),
    "ngage": (palmari.ngage, PETROLIO),
    "pokemini": (palmari.pokemini, SENAPE),
    "supervision": (palmari.supervision, PRUGNA),
    "ps4": (recenti.ps4, CIELO),
    "ps5": (recenti.ps5, NOTTE),
    "xboxone": (recenti.xboxone, OLIVA),
}
CONSOLE_CASA.update(ALTRE_CONSOLE)


def modello(nome):
    """Disegno e fondo, senza estendere l'elenco della RG34XX SP."""
    return (CONSOLE if nome in CONSOLE else CONSOLE_CASA)[nome]


@functools.cache
def console(nome: str) -> tuple[str, tuple[float, float, float, float]]:
    """Il disegno e il suo ingombro vero (x0, y0, x1, y1), misurato sull'immagine."""
    s = modello(nome)[0]()
    x = png(foglio(600, 600, s, "0 0 300 300")).getchannel("A").point(lambda a: 255 * (a > 40)).getbbox()
    return s, tuple(v / 2 for v in x)


def centrata(nome: str, x: float, y: float, w: float, h: float) -> str:
    """La console grande quanto entra nel riquadro, centrata sul suo ingombro vero."""
    s, (x0, y0, x1, y1) = console(nome)
    k = min(w / (x1 - x0), h / (y1 - y0))
    return G(round(x + w / 2 - k * (x0 + x1) / 2, 2), round(y + h / 2 - k * (y0 + y1) / 2, 2), s, round(k, 4))
