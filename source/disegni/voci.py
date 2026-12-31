"""Le otto voci del menu principale, piatte. Tela 300 × 300.

La fase va da 0 a 1. Agli estremi si usa lo stesso SVG delle icone piccole.
"""
from .pixel import alieno
from .segni import *

PASSI = 16
SECONDI = {"info": 2.8}  # quanto dura il gesto; gli altri 1,6


def riga(x1, y1, x2, y2, s, w): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{s}" stroke-width="{w}"/>'
def girato(come, s): return f'<g transform="{come}">{s}</g>'


def scatto(fase):
    """I gesti a scatti hanno PASSI pose, tutte della stessa durata anche quando il filmato ha più fotogrammi."""
    return int(fase * PASSI + .5)


def corsa(fase):
    """Una corsa con sosta a fine binario e ritorno."""
    return min(1, fase * 3, (1 - fase) * 3)


def morbido(t):
    return t * t * (3 - 2 * t)


def rotazione(s, gradi, x, y):
    return girato(f"rotate({gradi} {x} {y})", s) if gradi else s


def explore(fase=0):
    """La lente che trova un alieno. Tutto è centrato su (126, 122)."""
    x, y = 126, 122
    s = R(x + 92, y - 9, 26, 18, "#8E8C86") + R(x + 112, y - 17, 86, 34, "#5A3C22", 12) + R(x + 112, y - 17, 86, 25, "#7A5636", 12)
    s = girato(f"rotate(45 {x} {y})", s + R(x + 112, y - 17, 12, 34, "#4A3524", 4))
    s += C(x, y + 7, 100, "#8E8C86") + C(x, y, 100, "#C9C7BF") + C(x, y, 86, "#22345F")
    s += "".join(C(x + a, y + b, 2.6, "#7C8AB8") for a, b in ((-52, -36), (48, -50), (58, 30), (-30, 58), (16, -68), (-66, 14)))
    ospite = alieno(1, GIALLO)
    passo = int(fase * 8 + .5)
    if passo % 2:
        ospite.g[-2:] = [[None] * ospite.l for _ in range(2)]
        ospite.figura(0, 5, "X..X.X..X .XX...XX.", GIALLO)
    dx = (0, 6, 11, 6, 0, -6, -11, -6, 0)[passo]
    s += ospite.svg(x - 49.5 + dx, y - 36 - 6 * (passo % 2), 11)
    return s + TR(f"M{x - 66} {y - 26}A71 71 0 0 1 {x - 26} {y - 66}", "#F0ECE0", 7)  # il riflesso è del vetro: sta fermo


def stella(x, y, r, f):
    """Cinque punte appena smussate, tutte a distanza r da (x, y)."""
    p = [(x + q * math.sin(math.pi * i / 5), y - q * math.cos(math.pi * i / 5)) for i in range(10) for q in (r if i % 2 == 0 else r / 2,)]
    return f'<path d="{linea(p)}" fill="{f}" stroke="{f}" stroke-width="7" stroke-linejoin="round"/>'


def collection(fase=0):
    """Il gettone da sala giochi, tutto centrato su (150, 142). Lo spessore è il bordo stesso che scende di `h`, pieno anche ai lati."""
    x, y, r, h, onde = 150, 142, 128, 16, 28
    ombra, faccia, campo = "#A87814", SENAPE, "#F0C24E"
    bordo = []
    for i in range(onde * 24):
        g = 2 * math.pi * i / (onde * 24)
        q = r - 6 * (.5 - .5 * math.cos(g * onde)) ** 2
        bordo.append((x + q * math.sin(g), y - q * math.cos(g)))
    fianco = "".join(P(linea([a, b, (b[0], b[1] + h), (a[0], a[1] + h)]), ombra) for a, b in zip(bordo[::4], bordo[4::4] + bordo[:1]))
    s = fianco + P(linea([(a, b + h) for a, b in bordo]), ombra) + P(linea(bordo), faccia)
    s += C(x, y, r * .86, ombra) + C(x, y, r * .835, campo)
    # Uno o due passi del bordo per scatto: le onde tornano su se stesse,
    # la faccia gira e lo spessore resta sempre pieno verso il basso.
    n = scatto(fase)
    passi = n + max(0, min(n - 2, onde - PASSI))
    gradi = (passi % onde) * 360 / onde
    centro = "".join(C(x + r * .745 * math.cos(math.radians(g)), y + r * .745 * math.sin(math.radians(g)), 4.2, ombra) for g in range(0, 360, 15))
    centro += C(x, y, r * .655, ombra) + C(x, y, r * .62, MATTONE) + stella(x, y, 53, "#FAF0D2")
    s += rotazione(centro, gradi, x, y)
    q = r * .573
    return s + TR(f"M{x - q * .97:.1f} {y - q * .24:.1f}A{q:.1f} {q:.1f} 0 0 1 {x - q * .5:.1f} {y - q * .866:.1f}", "#F7EBCB", 4.4)


def history(fase=0):
    s = R(136, 14, 28, 44, "#8E8C86", 4) + R(128, 8, 44, 18, "#C9C7BF", 5) + R(128, 21, 44, 5, "#A3A199", 2) + girato("translate(230 74) rotate(42)", R(-8, -8, 16, 30, "#8E8C86", 4))
    s += C(150, 166, 110, "#8E8C86") + C(150, 161, 110, "#D3D1C8") + C(150, 161, 95, "#F3F0E6")
    for i in range(60):
        a = math.radians(i*6); g = i % 5 == 0; r1, r2 = 88, 74 if g else 82
        s += riga(round(150+r1*math.sin(a), 2), round(161-r1*math.cos(a), 2), round(150+r2*math.sin(a), 2), round(161-r2*math.cos(a), 2), "#2A2B30", 4.4 if g else 1.6)
    s += C(150, 198, 21, "#DAD6C8") + riga(150, 198, 150, 183, "#2A2B30", 2.4)
    ora = min(12, max(0, scatto(fase) - 2)) % 12
    s += girato("translate(150 161) rotate(-48)", R(-4, -66, 8, 80, "#2A2B30", 4)) + girato(f"translate(150 161) rotate({62 + 30 * ora})", R(-1.8, -78, 3.6, 98, "#C5452F", 1.8))
    return s + C(150, 161, 9, "#2A2B30") + C(150, 161, 4, "#C5452F")


def buco(x, y, w, h, bx, by, bw, bh, f):
    """Un rettangolo con un foro vero: quello che c'è sotto si vede."""
    return f'<path d="M{x} {y}H{x + w}V{y + h}H{x}ZM{bx} {by}V{by + bh}H{bx + bw}V{by}Z" fill="{f}" fill-rule="evenodd"/>'


def apps(fase=0):
    """Il dischetto: scorre tutta la lamiera, con il suo foro, e scopre il disco che gira. Poi la molla la riporta a posto."""
    s = P("M40 42H238L262 66V268H40Z", "#181C2B") + P("M40 34H238L262 58V260H40Z", "#2B3A63") + R(52, 34, 158, 74, "#222E50")
    corsa_foro = 38
    dx = round(corsa_foro * morbido(corsa(fase)))
    x, y, w, h = 130, 42, 26, 58
    finestra = R(x, y, w, h, "#0E0F14")
    if dx:
        # I riflessi ruotano intorno al mozzo. La custodia e poi la lamiera li ritagliano.
        giro = 96 * fase % 18
        luce = P("M146 35H154L152 110H148Z", "#3C3F4C")
        raggi = "".join(rotazione(luce, giro + g, 150, 150) for g in (-36, -18, 0, 18))
        finestra += f'<defs><clipPath id="disco">{finestra}</clipPath></defs><g clip-path="url(#disco)">{raggi}</g>'
    s += finestra + R(92 - dx, 108, 118, 4, "#8E9096")
    s += buco(92 - dx, 34, 118, 74, x + corsa_foro - dx, y, w, h, "#D3D4D6")
    s += R(92 - dx, 34, 3, 74, "#EDEDEE") + R(207 - dx, 34, 3, 74, "#A9ABB0")
    s += R(64, 138, 174, 122, "#F0ECE0", 4) + R(64, 138, 174, 26, "#DDA62B", 4) + R(64, 154, 174, 10, "#DDA62B")
    s += "".join(R(80, y, w, 4, "#B9B4A4", 2) for y, w in ((184, 142), (204, 142), (224, 96)))
    return s + "".join(R(x, 238, 9, 13, "#181C2B") for x in (48, 245))


# Il volume è un'estrusione lungo y. Nella sezione (x, z) un numero complesso
# rappresenta un punto, con la quota z verso l'occhio. Moltiplicare per i ruota di 90°.
_PIATTO, _SPESSORE, _CARTONE = 172, 72, 10
_H, _PAGINA = 111, _PIATTO - 9                     # semialtezza del piatto, larghezza dei fogli
_H_FOGLIO = _H - 6
_ASCISSE = tuple(_PAGINA * i / 32 for i in range(33))
_CARTA, _TAGLIO, _PIEGA = "#F3F0E6", "#C9C1A8", "#A79F88"
_DORSO, _RETRO = "#9A3323", "#7E2718"


def _sezione(angolo):
    """I quattro spigoli interni dal taglio posteriore a quello anteriore.
    Ciascuna cerniera prende metà apertura. Il dorso parte verticale e si stende a sinistra."""
    u = complex(math.cos(angolo / 2), math.sin(angolo / 2))
    cerniera = 1j * _SPESSORE * u
    return _PIATTO + 0j, 0j, cerniera, cerniera + _PIATTO * u**2


def _emblema(x, y, scala, fondo, testo):
    asta = [(-15, -10), (9, -10), (9, 26), (19, 26), (19, 36), (-17, 36),
            (-17, 26), (-7, 26), (-7, 0), (-15, 0)]
    return [(ce(x, y, 56 * scala), fondo)] + [
        ([(x + a * scala, y + b * scala) for a, b in p], testo) for p in (ce(0, -27, 9.5), asta)]


_FRONTE = [(rr(0, -_H, 14, 2 * _H), _DORSO)] + _emblema(93, -23, 1, _CARTA, MATTONE) + [
    (rr(42, 55, 102, 8, 2), _CARTA), (rr(42, 73, 66, 6, 2), "#E39A86")]
_RIGHE = [(rr(28, 38 + i * 18, w, 7), _PIEGA) for i, w in enumerate((106, 106, 70))]
_INDICE = _emblema(81, -31, .75, MATTONE, _CARTA) + _RIGHE
_COMANDI = [(rr(29, -63, 104, 58, 12), NOTTE), (rr(42, -39, 32, 10), _CARTA), (rr(53, -50, 10, 32), _CARTA),
            (ce(96, -29, 8), SENAPE), (ce(115, -40, 8), MATTONE)] + _RIGHE
_TESTO = [(rr(28, -74, 106, 15), MATTONE)] + [(rr(28, -36 + i * 18 + (i // 3) * 12, w, 7), _PIEGA)
                                             for i, w in enumerate((106, 106, 75, 106, 90, 62))]


def _pila(cardine, direzione, normale, cucitura, apertura):
    """Il taglio poggia sul piatto, la facciata flette solo verso la cucitura comune."""
    radice = cardine + normale * (_SPESSORE / 2)
    arco = 11 * apertura * abs(normale.imag)

    def faccia(x):
        q = x / _PAGINA
        piega = max(0, 1 - 3 * q)**2
        return (radice + direzione * (x - arco * q) + normale * (arco * math.sin(math.pi * q))
                + (cucitura - radice) * piega)

    return faccia


class _Libro:
    """A e B sono le cerniere del piatto posteriore e anteriore. L'asse è la normale interna al dorso."""

    focale, pendenza = 950, .62

    def __init__(self, angolo):
        self.retro, self.a, self.b, self.fronte = _sezione(angolo)
        self.asse = (self.b - self.a) / (1j * _SPESSORE)
        self.centro = (self.a + self.b) / 2
        self.cucitura = self.centro + 5 * self.asse
        self.giunto_a = self.giunto(self.a, 1j)
        self.giunto_b = self.giunto(self.b, -1j * self.asse**2)
        # Camera fissa con centro di proiezione sulla tela in (150, 150).
        # L'occhio è espresso nelle coordinate locali del volume.
        # Il volume arretra per fare posto al secondo piatto.
        apertura = self.asse.imag
        arretra = 54 + 400 * apertura + 245 * math.sin(angolo)
        centro = self.centro.real + (_PIATTO - _CARTONE) / 2 * (1 - apertura**4)
        self.occhio = complex(centro, self.focale + arretra)
        # Centra fra l'orlo più vicino e il fondo, lasciando aria sopra il foglio in volo.
        medio = self.fronte.imag / 2
        r = medio + _CARTONE
        self.quota = (self.pendenza * medio + (_H + self.pendenza * r) * r / (self.occhio.imag - medio)
                      + 32 * apertura**4)

    def proietta(self, p, y):
        k = self.focale / (self.occhio.imag - p.imag)
        return 150 + (p.real - self.occhio.real) * k, 150 + (y + self.quota - self.pendenza * p.imag) * k

    def stampa(self, profilo, forme):
        return "".join(P(linea([self.proietta(profilo(x), y) for x, y in forma]), colore) for forma, colore in forme)

    def giunto(self, cardine, normale):
        # I due cartoni condividono anche lo spigolo esterno, sulla bisettrice.
        return cardine - (self.asse + normale) * (_CARTONE / (1 + self.asse.imag))

    def tavola(self, inizio, fine, fuori, primo, ultimo, fregi=()):
        punti = (inizio, fine, ultimo, primo)
        contorno = linea(inviluppo([self.proietta(p, y) for p in punti for y in (-_H, _H)]))
        s = P(contorno, _RETRO) + TR(contorno, _RETRO, 1.5)
        profondita = ((self.occhio - inizio) / fuori).real
        if 0 <= profondita <= 1:
            return s                                    # si vede solo il taglio del cartone
        origine = inizio + fuori if profondita > 1 else inizio
        lato = fine - inizio
        punto = lambda x: origine + lato * (x / abs(lato))
        s += self.stampa(punto, [(rr(0, -_H, abs(lato), 2 * _H), MATTONE)])
        return s + (self.stampa(punto, fregi) if profondita > 1 else "")

    def facciata(self, profilo, verso, disegno):
        h = _H_FOGLIO
        sopra = [profilo(x) for x in _ASCISSE]
        foglio = [self.proietta(p, -h) for p in sopra] + [self.proietta(p, h) for p in reversed(sopra)]
        punto = profilo if verso == 1 else lambda x: profilo(_PAGINA - x)
        s = P(linea(foglio), CHIARA if disegno is _TESTO else _CARTA)
        return s + self.stampa(punto, disegno) + self.stampa(profilo, [(rr(0, -h, 5, 2 * h), _TAGLIO)])

    def taglio(self, origine, direzione, profilo, verso):
        h = _H_FOGLIO
        fondo = [origine + x * direzione for x in _ASCISSE]
        cima = [profilo(x) for x in _ASCISSE]
        visibile = verso * (self.proietta(fondo[-1], h)[0] - self.proietta(cima[-1], h)[0]) > 0

        # Le righe percorrono senza interruzione il piede e il bordo libero.
        def strato(t):
            fila = [p + (q - p) * t for p, q in zip(fondo, cima)]
            return [self.proietta(p, h) for p in fila] + ([self.proietta(fila[-1], -h)] if visibile else [])

        s = P(linea([self.proietta(self.centro, h)] + strato(0) + strato(1)[::-1]), _TAGLIO)
        for t in (.32, .67):
            s += P(linea(strato(t) + strato(t + .085)[::-1]), _PIEGA)
        return s

    def meta(self, cardine, giunto, fine, verso, disegno):
        direzione = (fine - cardine) / _PIATTO
        normale = verso * 1j * direzione
        fuori = -normale * _CARTONE
        piatto = self.tavola(cardine, fine, fuori, giunto, fine + fuori, _FRONTE if verso < 0 else ())
        faccia = _pila(cardine, direzione, normale, self.cucitura, self.asse.imag)
        pagine = self.taglio(cardine, direzione, faccia, verso)
        # Il piano interno del cartone separa la pila dalla copertina.
        if ((self.occhio - cardine) / normale).real > 0:
            return piatto + pagine + self.facciata(faccia, verso, disegno)
        return pagine + piatto

    def sfoglia(self, volta):
        # Parte dalla superficie della pila destra e termina speculare a sinistra.
        pagina = _pila(self.a, 1, 1j, self.cucitura, 1)
        f = math.sin(volta)

        def foglio(x):
            p = pagina(x) - self.cucitura
            lato = p.real * math.cos(volta) * (1 - .36 * f * (1 - x / _PAGINA))
            return self.cucitura + complex(lato, p.imag * (1 - f) + p.real * f * (1 - .12 * f))

        return self.facciata(foglio, 1 if volta < math.pi / 2 else -1, _TESTO)

    def disegna(self, volta):
        dorso = self.tavola(self.a, self.b, -self.asse * _CARTONE, self.giunto_a, self.giunto_b)
        destra = self.meta(self.a, self.giunto_a, self.retro, 1, _TESTO if not volta else _COMANDI)
        sinistra = self.meta(self.b, self.giunto_b, self.fronte, -1, _TESTO if volta == math.pi else _INDICE)
        # Il dorso è dietro le due metà. Il piano della cucitura indica quale viene prima.
        davanti = ((self.occhio - self.centro) / self.asse).imag > 0
        s = dorso + (destra + sinistra if davanti else sinistra + destra)
        return s + (self.sfoglia(volta) if 0 < volta < math.pi else "")


def info(fase=0):
    """Apri fino alla metà del manuale, volta una pagina e richiudi."""
    # Una breve sosta ai due estremi del giro di pagina, a piatti già distesi.
    t = min(1, fase / .319, ((1 - fase) / .34)**1.06)
    angolo = math.radians(round(180 * morbido(t)))
    volta = math.radians(round(180 * morbido(max(0, min(1, (fase - .378) / .25)))))
    return _Libro(angolo).disegna(volta if angolo else 0)


def config(fase=0):
    s = R(26, 46, 248, 222, "#A3A199", 10) + R(26, 38, 248, 222, "#D9D7CF", 10)
    for x, a in ((92, -40), (208, 35)):
        s += "".join(girato(f"translate({x} 104) rotate({g})", R(-1.4, -51, 2.8, 8, "#6E6D69", 1)) for g in range(-135, 136, 30))
        s += C(x, 109, 37, "#17181C") + C(x, 104, 37, "#2A2B30") + C(x, 104, 28, "#3C3D44") + girato(f"translate({x} 104) rotate({a})", R(-2.6, -34, 5.2, 20, "#F0ECE0", 2))
    for i, (y, f) in enumerate(((172, "#C5452F"), (212, "#DDA62B"), (190, "#1F706C"), (226, "#2B3A63"))):
        t = min(1, max(0, (fase * PASSI - i * 2) / (PASSI - 6)))
        y += round((48, -32, 34, -52)[i] * corsa(t))
        x = 74+i*51; s += R(x-4, 162, 8, 82, "#8E8C86", 4) + "".join(R(x-17, 166+j*18, 7, 2, "#A3A199") for j in range(5)) + R(x-14, y-4, 28, 16, "#17181C", 3) + R(x-14, y-7, 28, 16, f, 3) + R(x-14, y, 28, 2, "#F0ECE0")
    return s


def reboot(fase=0):
    s = R(46, 58, 208, 208, "#A3A199", 14) + R(46, 50, 208, 208, "#D9D7CF", 14) + C(150, 154, 82, "#C1BFB6")
    # In basso la testa della freccia deve scavalcare anche lo spessore del tasto.
    interno = 120 - round(7 * math.sin(math.pi * fase) ** 2)
    freccia = TR("M150 96A58 58 0 1 0 208 154", "#2A2B30", 13) + P(f"M146 72L180 96L146 {interno}Z", "#2A2B30")
    s += rotazione(freccia, 360 * fase % 360, 150, 154)
    return s + C(150, 158, 31, "#7E2718") + C(150, 153, 31, "#C5452F") + "".join(C(x, y, 5, "#A3A199") for x in (64, 236) for y in (68, 240))


def shutdown(fase=0):
    """Il televisore che si spegne come quelli a tubo: l'immagine si schiaccia in una riga, la riga in un punto, poi il buio."""
    q = scatto(fase) % PASSI
    spento = 2 <= q <= 13
    x, y, w, h = 58, 92, 148, 124                       # lo schermo
    cx, cy = x + w / 2, y + h / 2
    s = TR("M118 62L78 14M150 62L196 10", "#8E8C86", 5) + C(78, 14, 6, "#C9C7BF") + C(196, 10, 6, "#C9C7BF") + R(104, 50, 60, 16, "#124A47", 6)
    s += "".join(R(a, 252, 26, 26, "#5A3C22", 4) for a in (62, 212)) + R(30, 68, 240, 196, "#124A47", 16) + R(30, 60, 240, 196, PETROLIO, 16)
    s += R(44, 78, 176, 152, "#17181C", 18) + R(x, y, w, h, "#23262B", 14)
    k = 0
    if not spento:
        barre = ("#F0ECE0", "#DDA62B", "#6CB0BA", "#6E9C4A", "#A2668F", "#C5452F", "#33467C")
        # Segui anche i fotogrammi fra uno scatto e l'altro. Il riflesso si riaccende con le barre.
        passo = fase * PASSI
        k = 1 - .82 * morbido(passo / 1.5) if passo < 1.5 else morbido((passo - 13) / 3)
        l, a = w / len(barre), h * k
        r = max(0, 14 - (h - a) / 2)
        for i, colore in enumerate(barre):
            sx, dx = r if not i else 0, r if i == len(barre) - 1 else 0
            s += P(linea(rr(x + l * i, cy - a / 2, l + (.4 if i < len(barre) - 1 else 0), a, (sx, dx, dx, sx))), colore)
    lampo = {2: (w, 22), 3: (w - 8, 6), 4: (74, 5), 5: (20, 6), 6: (9, 9), 7: (6, 6)}.get(q)
    if lampo:
        l, a = lampo
        s += R(cx - l / 2, cy - a / 2, l, a, "#FFFDF2" if q < 7 else "#8C9AA6", min(l, a) / 2)
    s += TR(f"M{x + 12} {y + 40}Q{x + 12} {y + 12} {x + 40} {y + 12}", "#4A4E57" if k < .6 else "#FFFDF2", 5)
    s += C(245, 104, 14, "#124A47") + C(245, 101, 13, "#D9D7CF") + R(243.5, 90, 3, 11, "#2A2B30") + C(245, 146, 14, "#124A47") + C(245, 143, 13, "#D9D7CF") + R(235, 141.5, 11, 3, "#2A2B30")
    s += "".join(R(234, a, 22, 4, "#124A47", 2) for a in (172, 182, 192))
    giu = 2 * (q in (1, 2, 13, 14))
    return s + R(234, 212, 22, 16, "#0D3331", 4) + R(236, 212 + giu, 18, 13, "#8A3225" if spento else "#E0503C", 3)
