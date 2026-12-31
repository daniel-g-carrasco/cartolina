"""Una notte a vela su un lago sconosciuto. Pixel tripli, un giro in 72 secondi.

La barca va a destra di bolina: il vento arriva da davanti e porta verso sinistra tutto ciò che è libero, cioè bandierina, lembi delle
vele, fumo, nubi, nebbia, erba e onde.
"""
import functools
import math
import random
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

LARGA, ALTA, K, GIRO, AL_SECONDO = 240, 160, 3, 720, 10
FASI_MARE = 36
NOTTE, BLU, PINO, VERDE, ERBA = "#0B1128", "#162642", "#113039", "#1D5250", "#41816A"
BIANCO, LUME, ORO, MIELE, RAME = "#FFF3D2", "#FFE591", "#FFB557", "#EE8840", "#934335"
VINO, RUBINO, ROSSO, CORALLO = "#751F38", "#B72B3C", "#EF423B", "#FF8052"
LEGNO, TAVOLA = "#351E2D", "#663437"
RETINO = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


ORIZZONTE, ROTTA, LUNA = 82, 120, (157, 44, 20)
CIELO = ("#110F30", "#1D1944", "#2B2355", "#433568", "#5A457B", "#805B89", "#B87693", "#F8B594")
MONTI = ("#76568A", "#553F72", "#362D58", "#242346")
MARE = ("#10152F", "#181C40", "#232752", "#313564", "#434573", "#625987", "#A37B9F", "#D99BA9")
NEVE, PIETRA = "#B793B0", (NOTTE, MONTI[3], MONTI[2])
SASSO = ("#2A2747", "#3D3860", "#575079", "#8C76A0")            # dall'ombra allo spigolo preso dalla luna
ASSE, SECCO = ("#2B1F35", "#46303F", "#63434A"), ("#7D5753", "#A67A62")
TETTO = ("#172B3A", "#1E4047", "#2B5752", "#467365", "#9DAA98")
TERRE = ("#A98E8B", "#C2A596", "#D8BDA2", "#EBD5B2", "#F8E8C6", "#FFF6DF")
# La faccia vera della luna. Mari: longitudine, latitudine, semiassi in gradi, quanto scuri.
MARI = ((-17, 34, 19, 17, 1), (18, 27, 12, 11, 1), (30, 8, 15, 12, 1.1), (59, 17, 9, 7, 1.1), (51, -6, 9, 14, .9), (35, -15, 6, 6, .9),
        (-55, 20, 17, 26, .95), (-48, 0, 17, 13, .85), (-39, -24, 7, 7, 1), (-17, -20, 12, 11, .85), (-24, -9, 9, 7, .8), (-31, 7, 11, 8, .7),
        (4, 13, 5, 5, .7), (-15, 57, 26, 4, .6), (22, 57, 20, 4, .55), (-68, -5, 3, 4, .8), (88, 13, 6, 9, .5),
        (-34, 22, 14, 13, .75), (24, 18, 8, 7, .85), (42, 0, 9, 7, .9), (-32, -13, 12, 9, .75), (-8, -8, 7, 6, .45))
# Crateri con la raggiera, il primo è Tycho: longitudine, latitudine, raggio in gradi, forza.
CRATERI = ((-11, -43, 32, 1), (-20, 10, 11, .75), (-38, 8, 7, .5), (-47, 24, 5, .7), (61, -9, 6, .35), (-60, 74, 12, .3), (39, -45, 9, .3))


def tono(tinte, valore, x, y):
    """Retino ordinato solo fra due toni vicini, sempre ancorato alla griglia."""
    i = math.floor(valore + .5 + (RETINO[y % 4][x % 4] - 7.5) / 19)
    return tinte[max(0, min(len(tinte)-1, i))]


def disco(q, x, y, r, tinta):
    q.ellipse((x-r, y-r, x+r, y+r), tinta)


def gradi(lon, lat, a, b, ra, rb):
    """Distanza da un punto della luna, in semiassi."""
    return math.hypot((lon-a)*math.cos(math.radians((lat+b)/2))/ra, (lat-b)/rb)


def luna(r, giro=math.radians(14)):
    """La luna piena appena sorta, inclinata a sinistra: mari e crateri alle loro coordinate, bordo più scuro."""
    im = Image.new("RGBA", (2*r+1, 2*r+1))
    q = ImageDraw.Draw(im)
    caso = random.Random(5)
    grana = [[caso.random()-.5 for _ in range(2*r+1)] for _ in range(2*r+1)]
    for y in range(2*r+1):
        for x in range(2*r+1):
            if math.hypot(x-r, y-r) > r+.3:
                continue
            luce = 0
            for dx, dy in ((-.25, -.25), (-.25, .25), (.25, -.25), (.25, .25)):
                a, b = (x+dx-r)/(r+.3), (r-y+dy)/(r+.3)
                u, v = a*math.cos(giro)+b*math.sin(giro), b*math.cos(giro)-a*math.sin(giro)
                z = math.sqrt(max(0, 1-u*u-v*v))
                lat, lon = math.degrees(math.asin(max(-1, min(1, v)))), math.degrees(math.atan2(u, z))
                buio = max(f*max(0, min(1, (1.22-gradi(lon, lat, *m))/.42)) for *m, f in MARI)
                luce += 4.1 - 3.1*min(1.1, buio) - 1.5*(1-z)**2.6
                for a, b, raggio, f in CRATERI:
                    d = gradi(lon, lat, a, b, raggio, raggio)
                    if d < 1:
                        raggiera = math.cos(7*math.atan2(lat-b, lon-a)+a) > .45
                        luce += f*(1.7*(1-d)**2 + .55*(1-d)*raggiera)
            luce = luce/4 + .42*grana[y][x] + (RETINO[y % 4][x % 4]-7.5)/30
            q.point((x, y), TERRE[max(0, min(5, round(luce)))])
    return im


@functools.cache
def cielo():
    im = Image.new("RGB", (LARGA, ALTA))
    q = ImageDraw.Draw(im)
    cx, cy, r = LUNA
    for y in range(ORIZZONTE):
        quota = y/ORIZZONTE
        for x in range(LARGA):
            d = max(0, math.hypot(x-cx, y-cy)-r)
            luce = .2 + 2.8*quota + 4*quota**4 + 3.2*max(0, 1-d/37)**2
            q.point((x, y), tono(CIELO, luce, x, y))
    caso = random.Random(143)
    for _ in range(78):
        a, b = caso.randrange(LARGA), caso.randrange(cy+20)
        if math.hypot(a-cx, b-cy) > r+7:
            q.point((a, b), caso.choice((CIELO[4], CIELO[5], "#A6B6CE")))
    disco(q, cx, cy, r, TERRE[1])
    faccia = luna(r)
    im.paste(faccia, (cx-r, cy-r), faccia)
    return im


def stelle_e_nubi(q, t):
    cx, cy, r = LUNA
    for i, (x, y) in enumerate(((15, 19), (37, 46), (78, 13), (101, 34), (132, 22),
                                (187, 10), (209, 32), (231, 15), (113, 9), (22, 36))):
        if math.hypot(x-cx, y-cy) < r+3:
            continue
        v = (t + i*47) % 120
        q.point((x, y), BIANCO if v < 67 else CIELO[5])
        if v < 14:
            q.point(((x-1, y), (x+1, y), (x, y-1), (x, y+1)), "#A7C9D2")
    # Nuvole basse a diverse altezze. Il contorno prende luce sotto la luna.
    for origine, y, w in ((10, 60, 57), (146, 66, 75), (85, 44, 44), (216, 22, 38)):
        pos = (origine - t//3) % LARGA
        corpo, bordo = (2, 4) if y < 50 else (3, 5)
        for x in (pos, pos-LARGA, pos+LARGA):
            if not -w-8 <= x <= LARGA+6:
                continue
            for j in range(w):
                u = j/w
                h = round(w/10 * (math.sin(math.pi*u)**2 + .16*math.cos(17*u) + .11*math.sin(j*.8)))
                if h <= 0:
                    continue
                a = x+j
                q.line((a, y-h, a, y), CIELO[corpo])
                q.point((a, y-h), "#E8C3A6" if abs(a-cx) < r+13 else CIELO[bordo])
                if h > 2:
                    q.point((a, y), CIELO[corpo-1])
            q.line((x-4, y+1, x+w//3, y+1), CIELO[corpo])
            q.line((x+w//2, y+3, x+w, y+3), CIELO[corpo])


@functools.cache
def montagne():
    """Cime innevate e tre profili in controluce."""
    im = Image.new("RGBA", (LARGA, ORIZZONTE))
    q = ImageDraw.Draw(im)
    y = ORIZZONTE
    caso = random.Random(12)
    for x, h, w in ((115, 29, 42), (212, 50, 46), (59, 54, 57), (92, 40, 35), (180, 31, 35)):
        a = y-h
        q.polygon(((x-w, y), (x, a), (x+w, y)), MONTI[0])
        q.polygon(((x, a), (x+w, y), (x+8, y), (x+12, a+22)), MONTI[1])
        for i in range(4, h-1):
            bordo = x-round(i*w/h)
            q.line((bordo, a+i, bordo+caso.randrange(3), a+i), "#96678C")
            if i > 7:
                lato = i*(x%7+4)//17
                q.line((x-lato+caso.randrange(4), a+i, x+i//3, a+i), MONTI[1])
                if i > 17:
                    q.line((bordo+i//7, a+i, bordo+i//4+caso.randrange(5), a+i), MONTI[1])
        q.polygon(((x-12, a+round(h*12/w)), (x, a), (x+12, a+round(h*12/w)), (x+5, a+7),
                   (x+3, a+9), (x, a+5), (x-4, a+10), (x-6, a+8)), "#D9A6AF")
    for j in range(3):
        for x in range(LARGA):
            f = .6 + .4*math.cos(x*.033+j*1.6)
            apertura = min(1, abs(x-LUNA[0])/57)
            h = round((19-5*j)*(f+.32*math.sin(x*.108+j)+.08*math.cos(x*.37))*apertura + 3-j)
            q.line((x, y, x, y-h-caso.randrange(2)), MONTI[j+1])
            if j == 2 and h > 4 and x % 4 == 0:
                pino(q, x, y-h+3, caso.randrange(5, 10), (MONTI[3],)*3)
    return im


@functools.lru_cache(maxsize=FASI_MARE)
def mare(fase):
    """La fase avanza verso sinistra. Onde corte sotto costa, riflessi spezzati vicino a chi guarda."""
    h = ALTA - ORIZZONTE
    im = Image.new("RGB", (LARGA, h))
    q = ImageDraw.Draw(im)
    cx, _, r = LUNA
    chiaro = (MARE[5], MARE[6], MARE[7], "#F9DDA9", BIANCO)
    for j in range(h):
        d = j/h
        base = 4.6 - 3.3*d**.7
        larga = r*(.48+1.35*d)
        for x in range(LARGA):
            luce = max(0, 1-abs(x-cx)/larga)
            q.point((x, j), tono(MARE, base + luce*1.6, x, j))
        # La stessa filza di creste trasla di un periodo intero in 72 fotogrammi.
        passo = 12 + int(d*22)
        avvio = (j*17 + 3*j*j + (j*103 % 47) - fase*passo//FASI_MARE) % passo
        for a in range(avvio-passo, LARGA, passo):
            fine = a + passo*(3+j%3)//10
            if j % 4:
                q.line((a, j, fine, j), MARE[round(base)+(-1 if j % 3 else 1)])
            if abs(a-cx) < larga+passo:
                for x in range(max(a, 0), min(LARGA, fine+1)):
                    luce = 1 - abs(x-cx)/larga
                    if luce > .05*(j % 7) and j % 6 != 5:
                        indice = round(3.7*luce + .45 - d*1.7)
                        q.point((x, j), chiaro[max(0, min(indice, 4))])
    return im


def specchio(im, zona, x, y, altezza, t, tinta):
    """Inverte e comprime la sagoma. Le creste interrompono la copia e spostano i tratti visibili."""
    for j in range(1, altezza+1):
        if j % 3 == 0:
            continue
        riga = max(0, zona.height-1-j*2)
        striscia = zona.crop((0, riga, zona.width, riga+1))
        alfa = striscia.getchannel('A')
        striscia = Image.blend(striscia, Image.new("RGBA", striscia.size, tinta), .38+.4*j/altezza)
        sposta = round(2*math.sin(math.tau*(t%36)/36 - j*.77))
        im.paste(striscia, (x+sposta, y+j), alfa)


def riflesso(q, x, y, t, h, colore, r=3):
    """Le luci e i loro riflessi variano insieme. Le creste scorrono dentro ogni scia."""
    for j in range(1, h, 2):
        lato = 1 + j*r//h
        fase = (t + j*j*5 + 13*j) % 36
        a = x+lato - fase*(2*lato+1)//36
        c = colore if j < h//3 else MIELE if j < h*.7 else RAME
        if j % 7 != 0:
            q.line((a, y+j, a+min(lato, 2), y+j), c)


def tremolio(t, seme):
    periodo = (36, 45, 48, 60, 72, 90)[seme % 6]
    v = (t + 17*seme) % periodo
    return LUME if v < periodo//2 else ORO if v < periodo-6 else MIELE


def lanterna(q, x, y, t, acqua, h=12):
    c = tremolio(t, x)
    disco(q, x, y, 2, RAME)
    q.rectangle((x-1, y-1, x+1, y+1), c)
    q.line((x, y-1, x, y), BIANCO)
    riflesso(q, x, acqua, t, h, c)


def pino(q, x, y, h, colori=(NOTTE, PINO, VERDE)):
    q.line((x, y, x, y-h), colori[0])
    for j in (3, 5, 7, 9):
        d = max(1, h*j//36)
        a = y-h + h*j//10
        q.polygon(((x, a-2*d-1), (x-d, a), (x+d+2, a)), colori[0])
        q.polygon(((x, a-2*d), (x-d, a-1), (x+1, a-3), (x+d, a-1)), colori[1])
        q.line((x-1, a-2*d+2, x-d, a-1), colori[2])


def roccia(q, x, y, r, colori):
    q.polygon(((x-r, y), (x-r//2, y-r//2), (x+2, y-r//2-1), (x+r, y)), colori[0])
    q.polygon(((x-r, y), (x-r//2, y-r//2), (x+2, y-r//2-1), (x-2, y-2)), colori[1])
    q.line((x-r//2, y-r//2, x+1, y-r//2-1), colori[2])
    q.line((x-r//2, y-r//2+2, x-r+2, y-1), colori[2])
    q.line((x+1, y-r//2+1, x+r//3, y-2), colori[1])


def terreno():
    """La riva: pini, un dolmen con una candela, pietre ritte e una casa bassa col tetto d'erba."""
    y = ORIZZONTE+9
    riva = Image.new("RGBA", (LARGA, y+1))
    q = ImageDraw.Draw(riva)
    for x, h in ((1, 30), (6, 22), (11, 36), (17, 26), (23, 17), (90, 9), (95, 6)):
        pino(q, x, y-14 if x < 60 else y-1, h)
    profilo = (0, y-20), (20, y-17), (46, y-14), (58, y-9), (72, y-5), (90, y-3), (106, y)
    q.polygon(profilo+((0, y),), NOTTE)
    q.line(profilo, "#3A3560")
    return riva, q


def pietra_ritta(q, x, y, h, l, piega=0):
    for j in range(h):
        w, a = l-(j > h-3), x+round(piega*j/h)
        q.line((a-w, y-j, a+w, y-j), SASSO[1])
        q.point((a+w, y-j), SASSO[3])
        q.point((a-w+j % 3, y-j), SASSO[0])
        if j % 4 == 2:
            q.point((a, y-j), SASSO[2])
    q.line((x+piega-l+2, y-h, x+piega+l-1, y-h), NEVE)


def dolmen(q, y, t, luci):
    for x, a, h, l, piega in ((28, 16, 7, 1, -1), (34, 15, 10, 2, 0), (45, 14, 9, 2, 0)):
        pietra_ritta(q, x, y-a, h, l, piega)
    q.rectangle((31, y-27, 48, y-24), SASSO[1])
    q.line((32, y-28, 47, y-28), NEVE)
    q.line((31, y-24, 48, y-24), SASSO[0])
    q.point(((35, y-26), (41, y-25), (45, y-26)), SASSO[2])
    q.rectangle((37, y-23, 42, y-15), "#1A1834")
    q.rectangle((39, y-17, 40, y-16), tremolio(t, 40))
    q.point((39, y-18), BIANCO)
    q.line((38, y-15, 41, y-15), SECCO[0])
    pietra_ritta(q, 53, y-11, 6, 1, 1)


def fumo(q, x, y, t):
    for i in range(4):
        v = (t//6 + 5*i + x) % 20
        if v < 17:
            a = x - v//2 - v*v//40
            q.line((a-1-v//7, y-v, a, y-v), "#8A7599" if v < 9 else "#6C5B85")


def casa(q, x, y, t, luci):
    """Muri bassi a secco, falda larga, colmo che cede. La luna, a destra, prende il colmo e gli spigoli."""
    l, muro, falda = 10, 4, 7
    a, cima = x+l//2, y-muro-falda
    q.rectangle((a, cima-4, a+2, cima+2), SASSO[1])
    q.line((a+2, cima-4, a+2, cima+1), SASSO[3])
    q.line((a, cima-4, a+2, cima-4), SASSO[2])
    fumo(q, a+1, cima-6, t)
    q.rectangle((x-l+2, y-muro, x+l-2, y+1), SASSO[1])
    for j in range(muro+2):
        for i in range(x-l+2, x+l-1):
            n = (i*5+j*7+i*j+4) % 11
            if n in (0, 1, 5):
                q.point((i, y-muro+j), SASSO[2 if n == 5 else 0])
    q.line((x+l-2, y-muro, x+l-2, y+1), SASSO[3])
    q.rectangle((x-l+5, y-3, x-l+7, y+1), ASSE[0])
    q.line((x-l+7, y-3, x-l+7, y+1), ASSE[2])
    c = tremolio(t, x+2)
    q.rectangle((x+1, y-4, x+4, y-1), ASSE[0])
    q.rectangle((x+2, y-3, x+3, y-2), c)
    luci.append((x+2, 13, c, 2))
    for j in range(falda+1):
        w = l-4 + 4*j/falda
        for i in range(round(x-w), round(x+w)+1):
            if j == 0 and abs(i-x) < (l-4)*.6:
                continue
            f, n = (i-x+w)/(2*w), (i*7+j*3+8) % 9
            c = 1 if f < .5 else 2
            if n in (0, 4):
                c = 0 if f < .55 else 1
            if n == 7:
                c = 2 if f < .5 else 3
            if j == falda:
                c = 0
            elif i == round(x+w):
                c = 4
            elif j == 1 and f > .25:
                c = 3
            q.point((i, cima+j), TETTO[c])
    for i in range(x-l+4, x+l-3, 2):                    # ciuffi sul colmo, mossi dal vento
        if (i*7+4) % 5 < 3:
            q.point((i-(math.sin(math.tau*(t % 48)/48+i*.5) > .3), cima), TETTO[3 if i > x else 2])


def pontile(q, t, y):
    """Pali storti e assi sconnesse. Una lanterna sola, in punta."""
    for k, x in enumerate((3, 12, 21)):
        q.line((x, y-4+k, x+x % 2, y+6), ASSE[1], 2)
        q.point((x, y-4+k), SECCO[1])
    for x in range(24):
        if x % 7 != 6:
            a = y-(x//7 % 3 == 1)
            q.point((x, a), SECCO[0])
            q.point((x, a+1), ASSE[0])
    q.line(((22, y), (22, y-13), (25, y-13)), ASSE[2])
    lanterna(q, 25, y-10, t, y+6, 17)


def altra_riva(q, t):
    """Una finestra accesa lontano, dall'altra parte del lago."""
    q.rectangle((201, 75, 205, 77), "#1B1A36")
    q.line((202, 74, 204, 74), "#1B1A36")
    c = tremolio(t, 4)
    q.point((203, 76), c)
    riflesso(q, 203, ORIZZONTE+1, t, 6, c, 1)


def nebbia(im, t):
    """Banchi bassi che scorrono piano. Il retino resta fermo sulla griglia."""
    p, tinta = im.load(), (150, 122, 170)
    for origine, y, w, h, forza in ((190, 80, 70, 4, .95), (60, 82, 75, 4, .9), (125, 86, 50, 2, .6)):
        for j in range(-h, h+1):
            for i in range(-w, w+1):
                x = (origine - t//3 + i) % LARGA
                d = forza*(1-(i/w)**2)*(1-(j/(h+.5))**2)*(1+.25*math.sin(i*.19+j))
                k = min(.5, .17*math.floor(3*d+(RETINO[(y+j) % 4][x % 4]+.5)/16))
                if k > 0:
                    p[x, y+j] = tuple(round(a+(b-a)*k) for a, b in zip(p[x, y+j], tinta))


def costa(im, t):
    """I riflessi delle luci iniziano tutti al pelo dell'acqua."""
    y, luci = ORIZZONTE+9, []
    riva, q = terreno()
    dolmen(q, y, t, luci)
    casa(q, 75, y-5, t, luci)
    for x, a in ((49, 10), (54, 8), (58, 7), (62, 5)):    # il sentiero dalla casa alle pietre
        q.line((x, y-a, x+2, y-a), "#5B4C72")
    for x, d in ((4, 9), (20, 10), (38, 9), (55, 8), (86, 7), (97, 5)):
        roccia(q, x, y, d, PIETRA)
    specchio(im, riva, 0, y, 13, t, MARE[1])
    im.paste(riva, (0, 0), riva)
    q = ImageDraw.Draw(im)
    for x, h, colore, r in luci:
        riflesso(q, x, y, t, h, colore, r)
    pontile(q, t, y+14)


def vele(q, t, x, y):
    """Randa e fiocco cazzati, con il lembo di poppa scavato. Albero e punti di scotta restano fermi."""
    for fiocco in (False, True):
        altezza, larghezza = (21, 14) if fiocco else (24, 16)
        for j in range(altezza+1):
            u = j/altezza
            curva = math.sin(math.pi*u)
            pancia = round((3.5 + .55*math.sin(math.tau*(t%72)/72))*curva)
            if fiocco:
                a = x+4+round(3*u) + pancia//2
                b = x+4+round(larghezza*u) + pancia
            else:
                a = x-1-round(larghezza*u) + pancia
                b = x-1+pancia
            v = y-altezza+j + (1 if fiocco else -4)
            for i in range(a, b+1):
                f = (i-a)/max(1, b-a)
                c = RUBINO if f < .17 or f > .89 else ROSSO
                if i == b or f < .09:
                    c = VINO
                elif i == a+1 or .59 < f < .72:
                    c = CORALLO
                if j in (altezza-1, altezza//2) and f < .65:
                    c = RUBINO
                q.point((i, v), c)
    q.line((x-18, y-3, x, y-3), LEGNO)
    q.line((x-17, y-4, x-2, y-4), RAME)
    q.line((x-18, y-3, x-14, y+5), LEGNO)


def posizione(t, livello):
    # La scia esce del tutto prima che la prua rientri.
    campo = LARGA+60
    return (t+GIRO//2) % GIRO * campo // GIRO - 30, livello + (0, -1, 0, 1)[t//12 % 4]


def barca(im, t):
    x, y = posizione(t, ROTTA)
    nave = Image.new("RGBA", (50, 47))
    q = ImageDraw.Draw(nave)
    q.line(((7, 38), (24, 5), (46, 36)), NOTTE)
    q.line((24, 16, 33, 38), LEGNO)
    q.line((24, 0, 24, 41), LEGNO, 2)
    q.line((25, 8, 25, 40), "#CB905A")
    for j in range(11):
        onda = round(math.sin(math.tau*(j/10-(t%24)/24))*j/9)
        alto = max(0, j//5+onda)
        q.line((22-j, alto, 22-j, alto+3-j//3), ORO if j < 5 else MIELE)
    vele(q, t, 24, 32)
    # Bordo e fasciame dello scafo.
    bordo = ((2, 37), (11, 39), (29, 39), (41, 37), (48, 34))
    q.polygon(bordo + ((42, 43), (37, 46), (8, 46)), LEGNO)
    for j, c in ((2, TAVOLA), (4, "#4C2936")):
        q.line(((5+j, 38+j), (13, 39+j), (31, 39+j), (45-j, 36+j)), c)
    q.line(bordo, "#D58247", 2)
    q.line(((3, 37), (11, 39), (22, 39)), ORO)
    q.line((9, 41, 15, 41), RAME)
    q.line((22, 43, 29, 43), RAME)
    q.point(((17, 41), (32, 41), (38, 40)), MIELE)
    q.line((4, 37, 4, 30), LEGNO)
    q.line((3, 30, 7, 30), RAME)
    c = tremolio(t, 6)
    disco(q, 6, 34, 3, RAME)
    q.rectangle((5, 32, 7, 36), c)
    q.line((6, 33, 6, 35), BIANCO)
    q.line((4, 31, 8, 31), NOTTE)
    q.line((4, 37, 8, 37), LEGNO)
    # Il gatto guarda a prua.
    q.ellipse((14, 34, 18, 38), NOTTE)
    q.rectangle((15, 32, 19, 35), NOTTE)
    q.point(((15, 31), (19, 31)), NOTTE)
    q.point((18, 33), LUME)
    q.line((15, 35, 17, 35), MIELE)
    q.line(((14, 38), (12, 38), (12, 36)), NOTTE)
    specchio(im, nave, x-24, y, 19, t, MARE[1])
    im.paste(nave, (x-24, y-46), nave)
    q = ImageDraw.Draw(im)
    riflesso(q, x-18, y+1, t, 17, c)
    q.line((x-24, y, x-15, y), MARE[7])
    for i in range(-29, 22):
        if (i+t//2) % 8 < 4:
            q.point((x+i, y+1+(i%3 == 0)), MARE[6] if i < 13 else BIANCO)
    q.line((x+14, y, x+20, y-3), "#A4CDD1")


def primo_piano(q, t):
    """Scogli, ciuffi d'erba e lucciole davanti allo specchio d'acqua."""
    origine, verso, ampiezza = 239, -1, 56
    caso = random.Random(67)
    pino(q, 232, 153, 43)
    pino(q, 222, 154, 26)
    q.polygon(((origine, 143), (origine+verso*ampiezza, 159), (origine, 159)), PINO)
    for i in range(ampiezza):
        x = origine+verso*i
        y = 142+i//4+caso.randrange(6)
        h = caso.randrange(3, 10)
        dx = -3-round(math.sin(math.tau*((t%48)/48-i/24)))
        q.line(((x, y), (x-1, y-h//2), (x+dx, y-h)), caso.choice((PINO, VERDE, ERBA)))
        if i % 8 == 3:
            q.line((x+dx-1, y-h, x+dx+1, y-h), "#AE6283")
            q.point((x+dx, y-h-1), "#F49F86")
    for i, d, h in ((0, 24, 153), (14, 14, 154), (25, 16, 158), (38, 13, 161), (56, 8, 159)):
        roccia(q, origine+verso*i, h, d, (NOTTE, BLU, MONTI[2]))
    for i in range(9):
        v = (t + 19*i) % 90
        if v < 64:
            x = origine+verso*(7+5*i)+v//8
            y = 127+i%4*5+round(2*math.cos(v/9+i))
            if 12 < v < 51:
                disco(q, x, y, 1, "#638447")
                q.point((x, y), LUME)
            else:
                q.point((x, y), ORO)


def fotogramma(t):
    im = cielo().copy()
    stelle_e_nubi(ImageDraw.Draw(im), t)
    rilievi = montagne()
    im.paste(rilievi, (0, 0), rilievi)
    im.paste(mare(t//2 % FASI_MARE), (0, ORIZZONTE))
    altra_riva(ImageDraw.Draw(im), t)
    nebbia(im, t)
    costa(im, t)
    barca(im, t)
    primo_piano(ImageDraw.Draw(im), t)
    return im


def immagine(g):
    """Una tela a grandezza di schermo."""
    return g.resize((LARGA * K, ALTA * K), Image.NEAREST)


@functools.cache
def filmato(k=K, taglio=None, crf=19):
    """Il salvaschermo in H.264, senza suono e facile da decodificare. Serve ffmpeg.

    Per gli schermi di altra forma: `k` punti per ogni punto del disegno e `taglio` (larga, alta, x, y) in punti dello schermo."""
    ritaglia = "crop=%d:%d:%d:%d," % taglio if taglio else ""
    with tempfile.TemporaryDirectory() as d:
        uscita = Path(d) / "scena.mp4"
        comando = ["ffmpeg", "-v", "error", "-filter_threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LARGA}x{ALTA}", "-r", str(AL_SECONDO), "-i", "-",
                   "-vf", f"scale={LARGA * k}:{ALTA * k}:flags=neighbor:out_color_matrix=bt601:out_range=tv,{ritaglia}format=yuv420p",
                   "-c:v", "libx264", "-profile:v", "main", "-preset", "slow", "-tune", "animation", "-crf", str(crf), "-bf", "0", "-g", "50", "-threads", "2",
                   "-colorspace", "smpte170m", "-color_range", "tv", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact",
                   "-movflags", "+faststart", str(uscita)]
        with subprocess.Popen(comando, stdin=subprocess.PIPE) as f:
            for t in range(GIRO):
                f.stdin.write(fotogramma(t).tobytes())
            f.stdin.close()
            if f.wait():
                raise RuntimeError("ffmpeg non ha finito il salvaschermo")
        return uscita.read_bytes()
