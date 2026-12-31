"""Nintendo e adattatori, sui corpi già in Catalogo."""
from .altre import famiglia_fc
from .maggiori import corpo_n64, corpo_snes, pad_n64, comandi_snes
from .marchi import L as LG
from .segni import *


def famicom():
    r, o = "#A3202F", "#E0BC75"
    p = scat(170, 72, r, 7, 4) + R(4, 5, 65, 58, o, 4) + R(5, 32, 161, 31, o, 2)
    p += R(8, 8, 13, 12, K) + T(14.5, 18, "I", 10, LATTE) + direzioni(31, 45, 28, 10, N)
    p += R(57, 48, 47, 13, r, 6)
    for x in (70, 91):
        p += ovale(x, 54.5, 14, 5, K)
    for x, t in ((121, "B"), (144, "A")):
        p += tasto(x, 49, 9, N, 1.4) + T(x, 38, t, 7, K)
    return coppia((G(10, 0, famiglia_fc(False)), 170, 225, .81), (p, 170, 76, .99))


def con_pad(s, w, h, k, usa=False):
    return coppia((s, w, h, k), comandi_snes(usa))


def super_nes():
    c, viola = "#C7C4CC", "#8359A5"
    s = scat(200, 165, c, 6, 8) + R(0, 27, 200, 57, "#ADAAB5", 6)
    s += R(27, 29, 146, 50, c, 3) + presa(100, 50, 119, 13, GRIGIO)
    s += LG("snesna", 62, 70, GOMMA, l=55) + LG("nintendo", 172, 15, GOMMA, l=34)
    s += R(83, 83, 34, 50, GRIGIO) + T(100, 124, "EJECT", 6, LATTE)
    for x in (58, 142):
        s += pulsante(x, 97, 60, 16, viola, 2, 4) + presa(x, 152, 40, 13)
        s += punti(x-15, 152, 7, 1, 5, 0, 1.15, ARGENTO)
    return s


def snesna():
    return con_pad(super_nes(), 200, 173, 1, True)


def satellaview():
    s = scat(168, 48, "#BDBAC0", 10, 5, 0, 151)
    s += cornice(11, 164, 146, 34, GRIGIO, 1.2, 5) + LG("satellaview", 53, 181, K, l=68)
    for x, c in ((109, K), (136, ROSSO)):
        s += R(x-2, 176, 4, 11, c, 2)
    s += G(-66, -14, corpo_snes())
    return con_pad(s, 168, 204, .84)


def sgb():
    s = R(0, 0, 154, 94, "#BAB7C5", 3)
    for x in (0, 130):
        s += righe(x, 14, 24, 6, 15, 1.4, GRIGIO)
        s += C(x+12, 35, 3, K) + C(x+12, 35, 1.7, "#BD965E")
    s += P("M42 3H112V34Q77 46 42 34Z", K) + R(45, 3, 64, 27, ARGENTO, 2)
    s += P("M24 0H43V34Q77 44 111 34V0H130V94H24Z", "#D1CED7")
    s += R(29, 47, 96, 38, BIANCO, 4) + LG("sgb", 77, 66, {"#d32e35": ROSSO, "*": "#494597"}, l=83)
    # La parte sotto l’etichetta entra nello slot del Super NES americano.
    s = G(0, 7, super_nes()) + G(53.8, 0, s, .6)
    return con_pad(s, 200, 180, .96, True)


def sufami():
    c = "#61616B"
    s = scat(150, 57, GOMMA, 4, 6, 25, 68) + presa(100, 94, 89, 11, GRIGIO)
    s += corpo(lambda f: P("M10 0H190L200 49L190 65V76H10V65L0 49Z", f), c, 5)
    for x, t in ((59, "A"), (141, "B")):
        s += R(x-38, 0, 76, 33, K, 6) + R(x-33, 5, 66, 23, GRIGIO, 3) + T(x, 21, t, 12, K)
    s += R(57, 43, 86, 28, GOMMA, 4) + LG("sufami", 100, 57, LATTE, l=72)
    # Il centro del connettore entra nel vano del Super Famicom.
    s = G(-66, -8, corpo_snes()) + G(42, 0, s, .42)
    return con_pad(s, 168, 170, 1)


def n64dd():
    s = scat(216, 77, "#393B42", 18, 5, 0, 103)
    s += R(36, 133, 144, 43, K, 7) + presa(108, 153, 135, 23, GOMMA)
    s += tasto(165, 153, 5, ARGENTO, 1.4) + G(-42, -32, corpo_n64(False))
    s += LG("n64dd", 108, 170, GRIGIO, l=21)
    return coppia((s, 216, 185, .86), (G(80, 43, pad_n64()), 160, 147, .72))


def virtualboy():
    r = "#D51E33"
    # Vista di fronte. La traversa collega le gambe sopra i due piedi.
    s = TR("M26 324L120 168L214 324", K, 7)
    s += TR("M61 266H179", GOMMA, 5)
    for lato in (-1, 1):
        x = 120 + lato*94
        s += TR(f"M{x} 324l{-lato*35} -58", GOMMA, 13) + R(x-19, 318, 38, 13, K, 6)
    s += R(108, 89, 24, 75, K, 6) + R(96, 153, 48, 28, GOMMA, 14)
    s += R(104, 160, 32, 14, K, 7) + R(129, 118, 22, 10, GOMMA, 4)
    s += R(18, 19, 204, 74, N, 19) + R(75, 68, 90, 37, K, 8)
    s += R(89, 0, 62, 16, GOMMA, 6)
    visore = contorno((120, 6), (38, 6), (18, 10), (9, 19), (2, 51), (0, 63),
                       (4, 70), (23, 74), (89, 76), (100, 74), (116, 65),
                       (120, 64), asse=120)
    s += guscio(visore, r, 9) + LG("virtualboy", 56, 38, K, l=69)
    s += ovale(108, 11, 31, 10, GOMMA) + R(129, 6, 14, 7, K, 3)

    # Ponte diritto fra le due calotte, portapile dietro le impugnature.
    q = contorno((73, 14), (52, 14), (36, 3.5), (25, 0), (14, 3), (6, 11),
                 (3.3, 22), (6, 31.5), (10.4, 44), (6, 61), (1.5, 78),
                 (0, 94), (1.6, 111), (4.7, 118), (12, 120.5), (19, 118.5),
                 (22.5, 112), (26, 87), (29.5, 57), (32, 51), (38, 48),
                 (73, 48), asse=73, spigoli=(1,))
    p = R(46, 37, 54, 41.5, K, 3) + R(47, 42, 52, 26, "#35353D", 3)
    p += guscio(q, "#35353D", 3.5)
    p += P("M63 18H83L78 22H68Z", N) + R(68, 18, 10, 3, ARGENTO, 1)
    lobo = contorno((24.5, 0), (35, 3.2), (61, 21), (67, 28), (68, 34), (66.8, 40),
                    (61, 46), (53, 49), (44, 47.5), (18, 41), (8, 34),
                    (4, 22), (6.5, 11), (14, 3.5))
    p += P(lobo, "#414149") + f'<g transform="translate(146 0) scale(-1 1)">{P(lobo, "#414149")}</g>'
    for x in (24.5, 121.5):
        p += direzioni(x, 21, 22, 7, N)
    for x, y, c, nome in ((43, 29, GRIGIO, "SELECT"), (54.5, 34, GRIGIO, "START"),
                          (91.5, 34, ROSSO, "B"), (103, 29, ROSSO, "A")):
        p += tasto(x, y, 4.7, c, 1.2) + T(x, y-7.5, nome, 2.9, ARGENTO, giro=22 if x<73 else -22)
    p += LG("virtualboy", 73, 60, ARGENTO, l=34)
    return coppia((s, 240, 331, .5), (p, 146, 124, .84), 12)
