"""Lettori da salotto e console SNK."""
from .marchi import L as LG
from .segni import *

CARBONIO, ORO = "#32333B", "#D7B26F"
GRAFITE = "#3D3D45"


def fz1():
    s = scat(282, 169, K, 22, 9) + scat(244, 101, GRAFITE, 16, 5, 19, 3)
    s += LG("panasonic", 141, 44, ARGENTO, l=111) + LG("3do", 141, 71, ARGENTO, l=39) + R(65, 111, 152, 31, N, 2)
    s += R(67, 113, 148, 27, CARBONIO) + LG("panasonic", 141, 126, ORO, l=56)
    s += presa(141, 159, 25, 12) + C(66, 153, 3, VERDE)
    for x in (9, 241):
        s += R(x, 119, 32, 7, ORO, 3)
    q = contorno((83, 1), (63, 2), (43, 5), (27, 9), (16, 13), (7, 21),
                 (1.6, 31), (0, 40), (2.6, 51), (10, 61), (21, 67), (32, 69),
                 (44, 66.5), (62, 62), (83, 60.5), asse=83)
    p = guscio(q, GRAFITE, 3, (83, 23, 51, 2))
    p += C(33, 37, 24, K) + C(33, 37, 15, "#AC8E78") + direzioni(33, 37, 25, 8, "#D1B09A")
    p += LG("panasonic", 83, 16, BIANCO, l=42) + ovale(71, 37, 10, 4, ARGENTO) + ovale(95, 37, 10, 4, ARGENTO)
    for x, y in ((116, 43), (132, 34), (149, 30)):
        p += tasto(x, y, 7.5, "#BD9B86", 1.4)
    return coppia((s, 282, 178, .89), (p, 166, 72, 1.14))


def cd32():
    c = "#515258"
    s = scat(300, 146, c, 5, 12) + R(149, 0, 2, 146, K)
    s += E(75, 61, 72, 53, K) + E(75, 58, 71, 52, "#5C5C60")
    s += P("M9 65Q75 40 141 65Q130 105 75 105T9 65Z", N) + T(75, 43, "32bit", 15, BIANCO)
    s += righe(152, 34, 148, 10, 4, 2, K) + LG("amigacd32", 225, 93, BIANCO, l=106)
    s += E(177, 128, 16, 10, K) + E(177, 126, 14, 9, GRIGIO) + R(201, 125, 16, 4, VERDE)
    s += R(224, 124, 44, 5, K, 2) + pulsante(239, 126, 6, 16, K) + C(283, 126, 5, N)
    q = contorno((85, 29), (64, 28.5), (47, 26.5), (52, 11), (52.5, 8),
                 (50, 4), (44, 2), (21, 2), (15, 3.8), (10, 8), (6, 19),
                 (2, 35), (0, 49), (1, 54), (5, 57.5), (15, 61), (44, 67),
                 (65, 69.5), (85, 70.5), asse=85, spigoli=(2,))
    p = guscio(q, GRAFITE, 3, (85, 20, 46, 2)) + C(24, 28, 15, N) + tasto(24, 28, 13, GOMMA, 1.4)
    for dx, dy in ((0, 10), (0, -10), (10, 0), (-10, 0)):
        p += C(24+dx, 26.6+dy, 1.6, N)
    p += LG("amigacd32", 85, 37, ROSSO, l=53) + ovale(85, 47, 74, 4, N)
    for x, y, f in ((137, 21, VERDE), (153, 17, GIALLO), (137, 37, ROSSO), (153, 33, BLU)):
        p += tasto(x, y, 6 if f == ROSSO else 5, f, 1.4)
    return coppia((s, 300, 158, .88), (p, 170, 73.5, 1.25), 22)


def cdi():
    s = scat(351, 133, "#595961", 4, 7) + punti(10, 6, 83, 3, 4, 4, 1.2, K)
    s += punti(329, 19, 4, 7, 4, 4, 1.1, K) + R(1, 52, 349, 43, CARBONIO)
    s += R(10, 55, 131, 37, GOMMA, 3) + LG("cdimono1", 75.5, 73.5, LATTE, l=39)
    s += R(151, 59, 124, 30, N) + tastiera(289, 74, 3, 1, 22, 0, 20, 35, GOMMA)
    for x in (39, 72, 92, 111, 327):
        s += C(x, 114, 5, N)
    s += LG("philips", 294, 115, BIANCO, l=44)
    p = pad_cdi()
    return coppia((s, 351, 140, .77), (p, 164, 74, 1.25), 24)


def pad_cdi():
    # La giunzione è inclinata, i due bordi del ponte sono orizzontali.
    q = contorno((55, 9.5), (132, 9.5), (144, 12), (155, 20), (162, 31),
                 (164, 42), (161, 54), (153, 64), (143, 69.5), (134, 71),
                 (121, 68.5), (110, 61), (32, 61), (20, 59), (9, 52),
                 (2, 42), (0, 31), (2.5, 19), (9, 9), (20, 2.5), (32, 0),
                 (44, 2.5), spigoli=(0, 11))
    s = guscio(q, GOMMA, 3) + P("M105 9.5H106.4L66 61H64.6Z", K)
    s += manopola(32, 31, 21, GRIGIO, 4) + LG("philips", 79, 16, BIANCO, l=24)
    for x, y in ((113, 41), (129, 28), (129, 54), (145, 41)):
        s += C(x, y, 9, GRIGIO) + tasto(x, y, 7, K, 1.4)
    return s


def cdtv():
    s = scat(420, 100, CARBONIO, 3, 8) + R(3, 9, 414, 84, GOMMA)
    s += pulsante(21, 32, 17, 18, K) + C(21, 68, 6, N)
    s += R(36, 17, 164, 40, K) + presa(118, 32, 142, 14, N) + LG("cdtv", 118, 49, BIANCO, l=32)
    s += R(210, 26, 107, 34, N) + tastiera(342, 34, 1, 2, 0, 18, 40, 15, GRIGIO)
    s += tastiera(334, 73, 4, 1, 20, 0, 16, 6, K) + pulsante(389, 43, 42, 33, CARBONIO)
    s += presa(99, 73, 111, 15)
    q = contorno((110, 0), (8, 0), (0, 8), (0, 57), (2, 61), (7, 63), (18, 65), (53, 67),
                 (110, 68), asse=110)
    p = guscio(q, GRAFITE, 3)
    p += direzioni(21, 42, 26, 9, N) + R(43, 6, 130, 57, K, 2) + LG("cdtv", 66, 15, BIANCO, l=29)
    p += tastiera(55, 39, 8, 2, 14, 12, 10, 6, GRIGIO)
    p += tastiera(55, 27, 7, 1, 14, 0, 10, 6, GRIGIO) + pulsante(153, 27, 10, 6, ROSSO, 1, .9)
    for x in (187, 208):
        p += tasto(x, 44, 8, N, 1.4)
    return coppia((s, 420, 108, .64), (p, 220, 71, 1.02), 26)


def aes():
    s = scat(300, 160, CARBONIO, 6, 10) + R(60, 16, 180, 129, GRAFITE, 4)
    s += R(31, 16, 238, 49, GRAFITE, 24) + presa(150, 38, 182, 22, K)
    s += LG("snk", 24, 11, BIANCO, l=32) + LG("neogeo", 150, 111, ORO, l=77)
    s += tasto(51, 87, 11, K, 1.4) + ovale(36, 129, 16, 6, GRIGIO)
    s += R(0, 145, 300, 20, K, 4) + presa(48, 156, 34, 13) + presa(116, 156, 34, 13) + presa(257, 156, 61, 7)
    p = scat(178, 120, GRAFITE, 4, 6) + LG("snk", 17, 9, BIANCO, l=21)
    p += LG("neogeo", 89, 102, ORO, l=39) + manopola(44, 46, 24)
    p += ovale(76, 15, 11, 5, GRIGIO, 10) + ovale(102, 15, 11, 5, GRIGIO, -10)
    for x, y in ((98, 70), (109, 52), (124, 37), (142, 26)):
        p += C(x, y, 10, K) + tasto(x, y, 7.5, GOMMA, 1.4)
    return coppia((s, 300, 170, .83), (p, 178, 126, .92))


def neocd(frontale=False):
    if frontale:
        s = scat(280, 164, K, 16, 8) + scat(208, 91, GRAFITE, 4, 5, 36)
        s += LG("dadi", 140, 46, ORO, l=32) + tasto(40, 111, 9, ARGENTO, 1.4)
        s += R(81, 100, 118, 38, N, 3) + LG("neogeo", 140, 119, ORO, l=70)
    else:
        s = scat(280, 164, CARBONIO, 10, 8) + righe(72, 1, 136, 6, 4, 2, N)
        for x in (3, 252):
            s += righe(x, 24, 25, 11, 8, 4, K)
        s += P("M64 26H216V104Q140 140 64 104Z", GRAFITE)
        s += LG("neogeocd", 140, 66, BIANCO, l=90) + E(34, 116, 15, 9, ARGENTO)
        s += P("M0 128H70Q140 155 210 128H280V166H0Z", K)
    for x in (75, 205):
        s += presa(x, 152, 32, 14)
    q = contorno((85, 6.5), (68, 5.3), (51, 1), (43, 0), (32, 1.5),
                 (22, 6), (13, 15), (5, 30), (0, 52), (2, 62), (9, 71),
                 (19, 78.5), (31, 81.5), (46, 79.5), (65, 76.5), (85, 75.3), asse=85)
    p = guscio(q, GRAFITE, 3)
    p += manopola(43, 37, 25) + LG("snk", 85, 16, BIANCO, l=18) + LG("neogeo", 85, 23, BIANCO, l=25)
    for angolo in range(0, 360, 45):
        p += f'<g transform="rotate({angolo} 43 37)">' + P("M43 14L40.5 19H45.5Z", GRIGIO) + '</g>'
    p += ovale(88, 37, 14, 5, GRIGIO, -28) + ovale(88, 56, 14, 5, GRIGIO, -28)
    for x, y, f in ((115, 30, VERDE), (134, 20, AZZURRO), (145, 38, GIALLO), (127, 48, ROSSO)):
        p += tasto(x, y, 7.7, f, 1.4)
    return coppia((s, 280, 172, .88), (p, 170, 84.5, 1.17))


def neocdjp():
    return neocd(True)
