"""NEC, le HuCard e il lettore verticale del PC-FX."""
from .marchi import L as LG
from .segni import *

PIOMBO = "#42434B"


def pcfx():
    s = scat(120, 229, BIANCO, 4, 5) + R(33, 18, 54, 211, GRIGIO)
    s += R(37, 20, 46, 209, "#D5D4D0") + R(54, 0, 12, 19, ARGENTO)
    s += LG("pcfx", 60, 37, GOMMA, l=31) + punti(51, 65, 3, 10, 9, 8, 1.25, GOMMA)
    s += righe(37, 76, 46, 2, 64, 1.6, GRIGIO)
    for y in (162, 199):
        s += presa(60, y, 25, 30) + punti(57, y-5, 2, 4, 6, 3.5, 1, ARGENTO)
    q = contorno((84, 0), (58, 1.1), (32, 4.7), (17, 7.6), (12, 10.1),
                 (8, 16.3), (3, 30), (0, 48), (1.4, 57), (6, 64), (12, 68),
                 (21, 70.5), (48, 72.5), (52, 72.5), (54.5, 71.9), (57, 69),
                 (61, 66), (69, 64), (84, 63.5), asse=84)
    p = guscio(q, BIANCO, 3)
    p += C(31, 40, 20, GRIGIO) + direzioni(31, 40, 31, 11, ARGENTO) + LG("pcfx", 84, 14, GRIGIO, l=27)
    for y in (29, 42):
        p += ovale(84, y, 11, 4, K) + C(84, y-1, 1.5, LATTE)
    for x in (76, 92):
        p += ovale(x, 56, 12, 4, GRIGIO)
    for x, y in ((118, 36), (132, 30), (146, 26)):
        for dy in (0, 16):
            p += tasto(x, y+dy, 6.2, GRIGIO, 1.3)
    return coppia((s, 120, 234, .72), (p, 168, 75.5, 1.08))


def turbo_pad(supergrafx=False):
    c = AZZURRO if supergrafx else GIALLO
    q = contorno((80.5, 0), (58, 0), (56, 2), (56, 4), (10, 7.6), (4, 8.3),
                 (1, 10), (0, 13), (0, 70), (4, 74), (80.5, 74), asse=80.5, spigoli=(3,))
    p = guscio(q, PIOMBO, 3) + R(5, 16, 151, 56, K, 5)
    p += P("M56 15H105V32A17 17 0 0 1 88 49H73A17 17 0 0 1 56 32Z", PIOMBO)
    p += C(25, 54, 18, GOMMA) + direzioni(25, 54, 30, 10, GRIGIO)
    p += LG("supergrafx" if supergrafx else "tg16", 27, 26, c, l=26 if supergrafx else 31)
    for x in (72, 91):
        p += ovale(x, 59, 13, 5, GRIGIO)
    for x in (120, 139):
        p += R(x-3, 22, 6, 15, GOMMA, 2) + pulsante(x, 27, 5, 7, N, sp=1) + R(x-4, 42, 8, 3, c)
        p += tasto(x, 57, 7, GRIGIO, 1.4)
    return p + punti(126, 24, 3, 3, 3.5, 4, 1, c)


def supergrafx():
    s = scat(300, 137, PIOMBO, 4, 10, 0, 31) + scat(132, 174, GOMMA, 3, 11, 84)
    for x in (0, 216):
        s += scat(84, 30, GOMMA, 3, 10, x, 27)
        for y in (82, 108, 134):
            s += R(x, y-7, 84, 14, K) + R(x, y-5, 84, 9, GOMMA)
            s += tasto(x+(18 if not x else 66), y, 11, PIOMBO, 1.4)
    for x in (96, 178):
        s += colonne(x, 41, 118, 4, 8, 3, K)
        for y in (69, 138):
            s += C(x+12, y, 9, K) + C(x+12, y, 5, GRIGIO) + C(x+12, y, 3, N)
    s += R(125, 40, 50, 120, PIOMBO, 2) + LG("supergrafx", 150, 103, AZZURRO, l=81, giro=-90)
    s += pulsante(54, 40, 20, 9, VERDE) + presa(252, 163, 59, 20)
    return coppia((s, 300, 185, .84), (turbo_pad(True), 161, 77, 1.15))


def turbografx(cd=False):
    s = scat(320, 117, "#34343C", 6, 10, 0, 30)
    s += R(0, 29, 320, 8, N) + LG("tg16", 93, 79, ARANCIO, l=82)
    s += righe(0, 96, 186, 5, 4, 2, N) + righe(264, 96, 56, 5, 4, 2, N)
    s += R(192, 83, 65, 65, K, 4) + presa(224.5, 92, 63, 16, N) + E(224.5, 143, 18, 10, N)
    s += pulsante(155, 141, 13, 16, N) + C(281, 163 if cd else 141, 7, N)
    if cd:
        s = scat(320, 39, K, 4, 6, 0, 134) + s
        s += scat(154, 107, GOMMA, 6, 12, 83, -76) + E(160, -27, 68, 46, K) + E(160, -28, 66, 44, PIOMBO)
        s += LG("tg-cd", 160, -31, BIANCO, l=83)
        for x in (99, 221):
            s += tasto(x, 13, 7, K, 1.4)
    else:
        s += R(0, 0, 320, 31, PIOMBO, 6) + R(74, 0, 172, 31, GOMMA, 3)
    return coppia((G(0, 76 if cd else 0, s), 320, 255 if cd else 157, .72 if cd else .84),
                  (turbo_pad(), 161, 77, .97 if cd else 1.21), 15 if cd else 22)


def turbocd():
    return turbografx(True)
