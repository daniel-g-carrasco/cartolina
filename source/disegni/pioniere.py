"""Console con leva, tastierino o comandi alloggiati nel mobile."""
from .atari2600 import Vista, cx40
from .marchi import L as LG
from .segni import *

LEGNO, ORO, CARBONE = "#844C36", "#DFBA78", "#393940"


def atari5200():
    s = scat(320, 166, CARBONE, 4, 9)
    for x in (4, 226):
        s += colonne(x, 39, 26, 18, 5, 3, N)
    s += presa(160, 52, 116, 24) + R(0, 65, 320, 38, ARGENTO)
    s += LG("atari5200", 49, 90, BIANCO, l=51) + colonne(9, 119, 5, 60, 5, 3, N)
    s += pulsante(290, 111, 28, 12, K) + R(284, 108.5, 12, 2, ROSSO)
    s += R(0, 147, 320, 20, K, 2)
    for x in (91, 137, 183, 229):
        s += presa(x, 157, 36, 14)
        for y, n in ((155.5, 8), (158.5, 7)):
            s += punti(x-1.5*(n-1), y, n, 1, 3, 0, .7, ARGENTO)
    p = R(0, 9, 56, 18, ROSSO, 2) + corpo(lambda f: P("M1.5 0H54.5V74L49.5 133H6.5L1.5 74Z", f), K, 3)
    p += tastiera(12, 10, 3, 1, 16, 0, 13, 8, GOMMA) + manopola(28, 39, 21)
    p += R(2, 65, 52, 9, ARGENTO) + LG("fujiatari", 16, 69.5, K, l=20)
    p += tastiera(15, 85, 3, 4, 13, 13, 10, 9, GOMMA)
    for i, t in enumerate("123456789*0#"):
        p += T(15+i%3*13, 86.6+i//3*13, t, 7, CHIARA)
    return coppia((s, 320, 175, .81), (p, 56, 136, .75))


def xegs():
    c = "#C7C4AF"
    s = scat(300, 149, c, 6, 12)
    for i in range(1, 23):
        s += TR(f"M{4+i*6} 4L4 {4+i*4}", scuro(c, .23), 2)
    s += P("M6 97L141 4H208L73 97Z", scuro(c, .12))
    s += G(149, 49, '<g transform="rotate(-35)">' + presa(0, 0, 79, 24, scuro(c, .26)) + '</g>')
    s += tasto(46, 83, 12, "#F2F9B8", 1.4) + R(0, 104, 300, 4, scuro(c, .22))
    s += LG("fujiatari", 59, 128, GOMMA, l=90) + LG("atarixe", 268, 18, GOMMA, l=35)
    for i, col in enumerate(("#BDDC99", "#F8E77E", "#FBC788", "#F2B1B6")):
        s += tasto(165+i*33, 128, 13, col, 1.4)
    p = cx40(Vista(30, 760, (0, 20)), c, "#958E83", None)
    return coppia((s, 300, 161, .86), (G(50, 93, p), 100, 135, .81))


def pad_jaguar(pro):
    # La fila ABC sale verso destra. Sul Pro i tre tasti XYZ stanno sopra, sfalsati.
    q = contorno((90, 4), (58, 4), (40, 8), (24, 17), (11, 33), (3, 54),
                 (0, 80), (4, 110), (11, 132), (16, 137), (21, 138),
                 (36, 138), (40, 136), (90, 136), asse=90, spigoli=(11, 12))
    p = guscio(q, "#35363D", 4, (90, 20, 47, 1.6) if pro else None)
    p += P("M10 55Q13 14 48 7H132Q167 14 170 55Q170 65 156 65H24Q10 65 10 55Z", "#47474E")
    p += P("M50 9H130L106 30Q90 39 74 30Z", K)
    if not pro:
        for i in range(3):
            p += R(58+8*i, 14+6*i, 64-16*i, 5, "#55555A", 2)
    p += R(51, 0, 78, 13, "#56565C", 6) + LG("fujiatari", 90, 6.5, K, l=26)
    p += C(43, 36, 21, GOMMA) + C(43, 36, 16, N) + direzioni(43, 36, 27, 9, "#3A3A41", sp=1.1)
    for x in (77, 90):
        p += ovale(x, 49, 13, 4, ARGENTO if pro else GRIGIO, -55)
    for i, t in enumerate("CBA"):
        x, y = 119+i*12, 53-i*14
        if pro:
            p += tasto(x+4, y, 7, ROSSO, 1.4) + tasto(x-11, y-9, 5, ROSSO, 1.4)
            p += T(x-5, y-13, "ZYX"[i], 4, LATTE)
        else:
            p += ovale(x, y, 21, 14, ROSSO, 30, 2)
        p += T(x+13, y+5, t, 4, LATTE)
    p += P("M23 70Q90 64 157 70Q164 101 146 137H34Q16 101 23 70Z", "#414149")
    if pro:
        for x in (38, 130):
            p += righe(x, 75, 12, 9, 7.4, 4, K)
    else:
        p += R(28, 71, 124, 2.5, GRIGIO, 1)
    p += R(51, 76, 78, 61, K, 3)
    for i, t in enumerate("123456789*0#"):
        x, y = 67+23*(i%3), (84 if pro else 87)+15*(i//3)
        p += pil(x, y, 16, 8, N, 0) + ovale(x, y, 12, 3.8, ARGENTO if pro else GRIGIO)
        p += T(x, y+8 if pro else y-6, t, 4.6, BIANCO)
    return p


def jaguar(cd=False):
    # Dorso incavato tra le feritoie. Il frontale sporge ad arco fra le spalle.
    q = doppia(125, (125, 3), (57, 2), (43, 0), (15, 9), (3, 18), (0, 47),
               (0, 118), (8, 131), (43, 143), (54, 144), (125, 142))
    s = corpo(lambda f: P(linea(q), f), "#424249", 10)
    s += P("M63 3H187V63C187 130 63 130 63 63Z", "#35353D")
    s += E(125, 65, 53, 39, "#3C3D44") + P("M67 13Q125 8 183 13V36Q125 31 67 36Z", N)
    for x in (11, 198):
        for i in range(8):
            y = 6+2.6*(7-i if x == 11 else i)
            s += R(x+i*5.4, y, 3.5, 31, K, 1.6)
    s += LG("atarijaguar", 41, 101, ROSSO, l=61, giro=-15)
    s += corpo(lambda f: P("M49 142C49 98 201 98 201 142Q125 156 49 142Z", f), "#53535B", 11)
    s += LG("fujiatari", 125, 130, BIANCO, l=26) + C(125, 121, 2.4, N)
    s += estruso(lambda f: E(125, 110, 12, 5, f), ROSSO, 2)
    for x in (89, 161):
        s += presa(x, 148, 29, 11)
    if cd:
        s += scat(146, 98, K, 11, 7, 52, -47) + presa(125, -33, 118, 17)
        s += corpo(lambda f: P("M46 -15Q125 -22 204 -15V45C204 112 46 112 46 45Z", f), "#4A4A51", 6)
        s += P("M57 -12Q125 -18 193 -12V43C193 106 57 106 57 43Z", K)
        s += P("M60 -9Q125 -15 190 -9V43C190 102 60 102 60 43Z", GOMMA)
        s += E(125, 51, 51, 31, CARBONE) + LG("atarijaguarcd", 125, 46, ROSSO, l=68)
        s += TR("M93 60Q104 72 122 73", GRIGIO, 5) + ovale(170, 83, 18, 5, K, -15)
    return coppia((G(0, 47 if cd else 0, s), 250, 207 if cd else 160, .8 if cd else .94),
                  (pad_jaguar(cd), 180, 142, .68 if cd else .77))


def jaguarcd():
    return jaguar(True)


def arcadia():
    s = scat(300, 158, LEGNO, 6, 6) + R(0, 0, 300, 145, "#493B39", 4)
    p = R(-2.5, 47, 71, 20, ROSSO, 2) + scat(66, 146, "#3C3030", 4, 4) + R(4, 4, 58, 12, CHIARA)
    p += LG("arcadia", 33, 10, K, l=47) + R(6, 20, 54, 68, ORO)
    for i in range(12):
        x, y = 16+i%3*17, 29+i//3*16
        p += C(x, y, 7, K) + tasto(x, y, 5.7, CHIARA, .9)
    p += C(33, 115, 23, N) + C(33, 115, 20, ORO) + tasto(33, 115, 6, K, 4)
    for x in (9, 221):
        s += R(x, 0, 70, 141, "#302728", 3) + G(x+5, 2, p, .91)
    s += R(87, 0, 126, 144, CARBONE) + presa(150, 21, 107, 22)
    s += R(96, 42, 108, 58, CHIARA) + LG("arcadia", 133, 57, K, l=63) + C(191, 55, 3, ROSSO)
    s += R(100, 76, 100, 20, K) + pulsante(184, 86, 23, 11, ORO)
    for x in (109, 127, 145, 163):
        s += tasto(x, 86, 6, ORO, 1.4)
    return singola(s + colonne(99, 110, 26, 26, 4, 2, N), 300, 164)


def astrocade():
    s = scat(320, 185, LEGNO, 4, 8) + R(5, 0, 310, 168, CHIARA, 2) + R(8, 0, 304, 165, K)
    s += R(9, 0, 302, 34, CARBONE) + R(155, 44, 108, 26, ORO) + LG("astrocade", 209, 57, K, l=98)
    s += R(91, 88, 184, 72, ORO) + R(151, 90, 122, 68, CARBONE)
    s += tastiera(101, 96, 4, 6, 13, 11, 10, 6, K) + presa(212, 119, 102, 27, N)
    s += pulsante(173, 150, 20, 9, GOMMA) + pulsante(205, 150, 29, 9, GOMMA)
    q = contorno((0, 0), (19, 3), (48, 4.5), (68, 7), (94, 14), (116, 19),
                 (122, 24), (121, 39), (110, 55), (95, 64), (85, 57),
                 (70, 52), (40, 53), (3, 58), spigoli=(0, 9, 13))
    p = R(115, 23, 25, 17, LEGNO, 3) + R(69, 49, 24, 12, K, 3)
    p += guscio(q, CARBONE, 4) + LG("astrocade", 101, 32, ORO, l=32)
    return coppia((s, 320, 193, .82), (p, 140, 68, 1.38), 20)


def channelf():
    s = scat(260, 199, LEGNO, 4, 6) + R(5, 0, 250, 180, CARBONE)
    s += R(9, 25, 242, 18, K) + LG("channelf", 65, 34, CHIARA, l=78)
    s += righe(116, 31, 125, 2, 5, 1, ORO)
    s += R(5, 102, 250, 37, GOMMA) + R(141, 107, 108, 65, N, 6)
    s += righe(149, 111, 92, 6, 4, 2, CARBONE) + pulsante(195, 160, 78, 13, K)
    s += R(15, 148, 112, 23, N)
    for i in range(5):
        s += pulsante(29+21*i, 159, 16, 11, CHIARA if i else GIALLO)
    p = scat(126, 44, K, 6, 4) + colonne(9, 4, 34, 22, 5, 2, GOMMA)
    p += R(125, 15, 22, 14, N) + P("M140 14L153 0V44L140 30Z", CARBONE) + E(153, 22, 6, 22, GOMMA)
    return coppia((s, 260, 205, .93), (p, 159, 48, 1.2))


def colecovision():
    p = scat(130, 56, K, 3, 2)
    for y in (0, 53):
        p += R(12, y, 19, 3, GRIGIO, 1)
    p += R(3, 4, 31, 50, CARBONE, 2) + manopola(18, 29, 16, ARGENTO)
    p += tastiera(69, 13, 4, 3, 16, 16, 13, 13, ARGENTO)
    s = scat(316, 153, CARBONE, 4, 8) + R(6, 4, 143, 79, N)
    s += G(13, 12, p)
    s += colonne(156, 5, 14, 31, 5, 3, N) + colonne(7, 88, 24, 24, 5, 3, N)
    s += presa(229, 79, 92, 19, K) + R(175, 88, 108, 20, BIANCO)
    s += pulsante(155, 99, 15, 17, N) + pulsante(294, 99, 15, 17, N)
    s += R(5, 117, 306, 30, N, 2) + R(8, 119, 300, 11, ARGENTO)
    s += LG("colecovision", 36, 138, CHIARA, l=42) + presa(233, 146, 98, 23)
    return coppia((s, 316, 161, .83), (p, 130, 58, 1.37), 21)


def crvision():
    s = scat(320, 151, CARBONE, 3, 9) + colonne(31, 0, 9, 33, 8, 4, N)
    s += R(12, 70, 296, 75, N) + LG("crvision", 162, 46, GRIGIO, l=96)
    s += pulsante(46, 46, 25, 12, K) + pulsante(80, 46, 22, 10, K)
    for i, c in enumerate((ROSSO, GIALLO, AZZURRO)):
        s += R(262+i*8, 42, 7, 10, c)
    p = scat(142, 63, CARBONE, 3, 4) + manopola(120, 35, 18)
    p += tastiera(14, 11, 6, 4, 15, 14, 13, 11, ARANCIO)
    s += G(163, 73, p)
    return coppia((s, 320, 160, .82), ('<g transform="translate(142 0) scale(-1 1)">'+p+'</g>', 142, 67, 1.46), 21)


def intellivision():
    s = scat(330, 128, "#563D32", 6, 8) + R(2, 3, 326, 26, ORO, 3)
    s += R(1, 96, 328, 22, ORO, 3) + LG("intellivision", 68, 107, "#442D24", l=95)
    s += pulsante(276, 107, 65, 11, K) + R(248, 102, 19, 8, GOMMA)
    p = scat(137, 62, "#382823", 5, 3) + R(49, 7, 71, 48, N, 4)
    p += tastiera(61, 15, 4, 3, 16, 16, 13, 13, ORO, 3) + C(26, 31, 21, N) + tasto(26, 31, 17, ORO, 1.4)
    s += G(12, 30, p) + G(318, 30, '<g transform="scale(-1 1)">'+p+'</g>')
    s += colonne(153, 35, 55, 6, 4, 2, N)
    return singola(s, 330, 136)


def odyssey(europa=False):
    c = "#C3BEB1"
    s = scat(262, 177, K, 6, 10) + R(0, 0, 262, 168, c, 5)
    s += LG("videopac" if europa else "odyssey2", 30, 22, K, l=46)
    s += R(60, 8, 192, 34, K, 4) + presa(138, 25, 83, 28, GOMMA)
    if europa:
        s += T(213, 29, "G7000", 12, ROSSO)
    else:
        s += pulsante(215, 25, 12, 15, ROSSO)
    s += R(46, 60, 207, 100, K, 4)
    for j, n in enumerate((10, 10, 10, 9, 9)):
        s += tastiera(149.5-(n-1)*9.5, 70+j*17, n, 1, 19, 0, 16, 9, BIANCO)
    s += R(121, 148, 57, 6, ARGENTO)
    p = scat(80, 103, K, 4, 7) + R(8, 7, 64, 88, CARBONE, 2)
    for y in (10, 77):
        p += righe(11, y, 58, 4, 3, 1.4, N)
    if not europa:
        p += pulsante(17, 16, 15, 13, ROSSO)
    p += manopola(40, 53, 16) + R(36, 34, 8, 20, N) + tasto(40, 34, 6, GOMMA, 1.4)
    return coppia((s, 262, 187, .91), (p, 80, 110, .88))


def videopac():
    return odyssey(True)


def vectrex():
    s = R(7, 0, 136, 232, K, 7) + R(0, 22, 150, 166, CARBONE, 5)
    s += R(4, 8, 142, 14, N) + LG("vectrex", 28, 15, BIANCO, l=39) + R(50, 15, 90, 1, ARGENTO)
    s += R(6, 28, 138, 154, N, 8) + R(21, 34, 108, 142, GOMMA, 16)
    s += G(24, 37, P(linea(sagoma(102, 136, (29, 33, 3))), "#ACB5AD"))
    s += R(14, 188, 122, 44, N) + colonne(43, 194, 27, 14, 4, 2, CARBONE) + C(119, 214, 6, GOMMA)
    p = scat(132, 46, CARBONE, 4, 5) + R(4, 27, 124, 3, ARGENTO)
    p += manopola(32, 23, 14) + LG("vectrex", 98, 8, BIANCO, l=38)
    for i in range(4):
        p += tasto(62+17*i, 23, 6, K, 1.4) + T(62+17*i, 39, str(i+1), 7, BIANCO)
    return coppia((s, 150, 232, .92), (p, 132, 51, 1.04), 12)
