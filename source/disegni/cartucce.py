"""Console a cartuccia e tastiere per il gioco."""
from .marchi import L as LG
from .maggiori import comandi_snes
from .segni import *

ORO = "#D3B067"


def gx4000():
    s = corpo(lambda f: P("M0 130Q0 22 71 8Q150 -7 229 8Q300 22 300 130Z", f), BIANCO, 13)
    for x in (56, 203):
        s += R(x, 15, 41, 98, "#D1D1D2", 20) + righe(x+4, 28, 33, 5 if x == 203 else 6, 9, 2, GRIGIO)
    s += presa(150, 77, 95, 14, ARGENTO) + pulsante(223, 82, 12, 27, ROSSO)
    s += LG("gx4000", 150, 108, GOMMA, l=68) + R(0, 130, 300, 20, ARGENTO, 5)
    s += C(53, 139, 5, K) + R(240, 133, 16, 13, N)
    for x, w in ((96, 27), (150, 36), (204, 27)):
        s += presa(x, 139, w, 14)
    p = guscio(contorno((72, 0), (41, 0), (41, 2), (5, 2), (0, 7), (0, 45),
                         (5, 57), (16, 62), (72, 62), asse=72, spigoli=(1, 2)), BIANCO, 3) + P("M41 0H103V24L72 32L41 24Z", ARGENTO)
    p += C(24, 37, 16, GRIGIO) + direzioni(24, 37, 28, 10, ARGENTO, sp=1) + LG("gx4000", 70, 46, GOMMA, l=34)
    p += tasto(98, 44, 7, ROSSO, 1.4) + tasto(118, 44, 7, ROSSO, 1.4)
    return coppia((s, 300, 150, .88), (p, 144, 65, 1.34), 25)


def mark3():
    s = scat(326, 132, CARTA, 3, 10) + R(0, 2, 8, 102, K, 3)
    s += colonne(21, 14, 33, 21, 4, 2, GRIGIO) + LG("mark3", 62, 58, K, l=91)
    s += R(177, 14, 121, 25, N) + R(177, 46, 121, 30, ARGENTO)
    s += R(177, 46, 121, 10, K) + pulsante(195, 51, 20, 7, GIALLO, sp=1)
    s += LG("sega", 280, 66, BLU, l=24) + presa(237, 82, 62, 9, K)
    s += R(16, 105, 293, 10, K) + T(25, 112, "COMPUTER VIDEO GAME", 7, CHIARA, "start")
    for x in (243, 286):
        s += presa(x, 125, 23, 11)
    p = scat(148, 60, CARTA, 7, 2) + R(12, 12, 36, 36, K, 8) + manopola(30, 30, 10)
    p += R(52, 12, 84, 36, GOMMA, 2) + R(55, 14, 78, 13, N) + T(94, 24, "JOYPAD", 10, CARTA)
    p += LG("sega", 69, 38, AZZURRO, l=25)
    for x in (96, 122):
        p += tasto(x, 37, 8, N, 1.4)
    return coppia((s, 326, 142, .81), (p, 148, 62, 1.38), 25)


def multivision():
    r = "#862743"
    s = scat(284, 130, CARTA, 4, 9) + LG("multivision", 46, 19, NOTTE, l=67)
    s += presa(142, 17, 91, 23, K) + colonne(206, 6, 22, 12, 5, 2, GRIGIO)
    s += cornice(31, 40, 220, 67, ARGENTO, 1.6, 2)
    s += tastiera(68, 54, 8, 2, 15, 16, 12, 12, r)
    for x in (52, 189):
        s += pulsante(x, 62, 12, 28, r)
    for x in (92, 152):
        s += pulsante(x, 91, 43, 11, r)
    s += pulsante(224, 52, 28, 9, r) + manopola(224, 82, 15, BLU)
    return singola(s, 284, 139)


def pv1000():
    c = "#275174"
    s = scat(260, 126, c, 4, 11, 0, 27) + R(35, 0, 190, 62, c, 6)
    s += righe(35, 3, 190, 6, 4, 2, N) + righe(0, 29, 260, 4, 4, 2, N)
    s += P("M53 28H207V50C207 107 53 107 53 50Z", "#37648C") + presa(130, 46, 117, 10)
    s += LG("pv1000", 220, 120, AZZURRO, l=55)
    for x in (113, 147):
        s += C(x, 147, 6, N)
    p = corpo(lambda f: P("M0 0H80V91A40 40 0 0 1 0 91Z", f), c, 5)
    p += LG("casio", 26, 10, LATTE, l=35) + R(10, 23, 60, 12, ARGENTO)
    p += tasto(25, 56, 8, K, 1.4) + tasto(55, 56, 8, K, 1.4) + manopola(40, 94, 30, c)
    p += R(31, 76, 18, 19, c) + tasto(40, 76, 9, ROSSO, 1.4)
    return coppia((s, 260, 164, .88), (p, 80, 136, .81))


def scv():
    s = scat(292, 153, BIANCO, 4, 9) + R(9, 23, 274, 126, K)
    s += R(9, 23, 274, 4, LIME) + LG("scv", 80, 37, BIANCO, l=97)
    s += presa(79, 58, 112, 20, ARGENTO) + tastiera(232, 34, 3, 4, 17, 12, 13, 9, ARGENTO)
    s += tastiera(182, 38, 1, 3, 0, 15, 32, 9, GRIGIO) + R(9, 82, 274, 2, N)
    p = scat(83, 125, BIANCO, 2, 5) + righe(15, 6, 53, 6, 5, 2, ARGENTO)
    for x in (0, 72):
        p += pulsante(x+5.5, 21, 11, 37, ARANCIO)
    p += R(5, 42, 73, 16, ROSSO) + LG("scv", 41.5, 50, LATTE, l=59) + manopola(41.5, 86, 21)
    return coppia((s, 292, 162, .86), (p, 83, 130, .87))


def pad_acan():
    # Vista frontale 1000 px. Estremi x 26 e 979, sommità y 97, bordo inferiore y 556.
    c, lilla = "#515158", "#AAA6DF"
    q = contorno((95.3, 0), (79, 2), (65, 8), (56, 12.5), (53, 10.5),
                 (42, 11.6), (30, 16), (18, 23), (7, 34), (1.5, 45),
                 (0, 55), (3, 68), (12, 80), (23, 86.5), (36, 88.8),
                 (54, 84.5), (73, 80), (95.3, 78.7), asse=95.3, spigoli=(3, 4))
    p = guscio(q, c, 3, (95.3, 26, 43, 1.5))
    p += P("M57 13Q95.3 -9 133.6 13Q131 18 123 15Q95 3 67 15Q60 18 57 13Z", GRIGIO)
    p += P("M73 25Q95 14 118 25L115 38Q114 40 111 39Q95 34 79 39Q76 40 75 37Z", "#686873")
    p += LG("supracan", 95.3, 28.5, ARGENTO, l=36)
    p += C(35.6, 56.6, 16.7, K) + C(35.6, 56.6, 12.5, "#7570AA") + direzioni(35.6, 56.6, 28, 9.5, lilla)
    p += P("M66 62Q95 43 125 62Q96 56 66 62Z", "#44444C")
    for x, nome in ((86.3, "SELECT"), (104.3, "START")):
        p += R(x-6.4, 64, 12.8, 5.2, N, 2.6) + ovale(x, 66.6, 10, 3.6, K, sp=.5) + T(x, 74, nome, 3.5, BIANCO)
    for x, y, f, t, dx, dy in ((139, 55.4, "#16C58A", "X", 0, 13), (155, 42.8, ROSSO, "Y", 12, 1),
                               (155, 68, AZZURRO, "A", 0, 13), (171, 55.4, GIALLO, "B", 12, 1)):
        p += C(x, y, 7.6, N) + tasto(x, y, 6.5, f, .75) + T(x+dx, y+dy, t, 4.5, LATTE)
    return p


def supracan():
    # Tre parti in rilievo, davanti il rientro delle due DE-9.
    c, chiaro = "#676871", "#787982"
    s = scat(194, 149, GOMMA, 9, 14, 11, 0)
    s += scat(216, 79, c, 5, 6, 0, 13) + scat(194, 139, c, 9, 8, 11)
    s += P("M24 7Q108 -6 192 7V69Q108 47 24 69Z", chiaro)
    for x in (34, 157):
        s += colonne(x, 3, 5, 6, 4, 2, GOMMA)
    s += P("M35 32Q108 13 181 32Z", ARGENTO)
    s += R(41, 32, 134, 11, GOMMA, 1) + R(44, 34, 128, 9, GRIGIO, 1)
    s += R(38, 69, 140, 37, GOMMA, 2) + R(38, 67, 140, 36, chiaro, 2)
    for x, w, nome in ((62, 27, "POWER"), (108, 48, "EJECT"), (154, 27, "RESET")):
        s += T(x, 76, nome, 4.2, LATTE) + R(x-w/2-1, 79, w+2, 20, K, 1)
        s += pulsante(x, 89, w, 18, GRIGIO, 1, .7)
    s += ovale(62, 89, 26, 4, ARGENTO) + C(31, 90, 2.4, K)
    s += LG("supracan", 160, 122, "#505059", l=38)
    s += scat(144, 37, GOMMA, 3, 4, 36, 138)
    s += P("M48 146H168V168H48Z", K) + P("M48 168L62 161H154L168 168Z", GRIGIO)
    for x in (78, 138):
        s += P(f"M{x-10} 148h20l-2 11h-16Z", N)
        s += punti(x-6, 151, 5, 1, 3, 0, .7, ORO) + punti(x-4.5, 155, 4, 1, 3, 0, .7, ORO)
    return coppia((s, 216, 179, .9), (pad_acan(), 190.6, 91.8, 1.04), 17)


def uzebox():
    # Versione aperta, senza involucro, con connettori per i pad Super NES.
    s = R(0, 3, 154, 104, "#195546", 4) + R(0, 0, 154, 104, "#297957", 4)
    for x in (10, 144):
        for y in (10, 94):
            s += C(x, y, 4, ORO) + C(x, y, 2, N)
    s += R(24, 20, 106, 20, K, 2) + LG("uzebox", 77, 30, BIANCO, l=50)
    for y in (16, 40):
        s += colonne(27, y, 5, 20, 5, 2.5, ARGENTO)
    s += R(24, 52, 106, 12, ROSSO) + colonne(27, 54, 8, 20, 5, 2, ORO)
    for x in (42, 112):
        s += R(x-29, 77, 58, 37, K, 4) + presa(x, 103, 53, 14)
    return coppia((s, 154, 114, 1.22), comandi_snes(scala=1.42), 22)


def pad_loopy():
    # Comandi asimmetrici, dalla vista superiore. START è sopra B e a sinistra di C.
    q = contorno((80, 0), (54, 1.5), (22, 6), (11, 10), (6, 16), (2, 29),
                 (0, 45), (1.5, 55), (6, 63), (15, 68.5), (25, 70),
                 (42, 67), (63, 62.7), (80, 62), asse=80)
    p = guscio(q, "#B8BCD3", 5)
    p += LG("casio", 80, 11, LATTE, l=21)
    p += C(36, 31, 21, "#888AA6") + C(36, 31, 19.7, "#545890")
    p += estruso(lambda f: P("M32 14H40Q41 26 52 27V35Q42 36 40 48H32Q31 36 20 35V27Q31 26 32 14Z", f), "#7779B7", 1.3)
    for i in range(0, 360, 90):
        p += f'<g transform="rotate({i} 36 29.7)">' + P("M36 16L34 21H38Z", "#51558B") + '</g>'
    p += ovale(109, 17, 11, 5, GIALLO, -28) + T(105, 11, "START", 4, LATTE, giro=-28)
    for i, (x, y) in enumerate(((105, 47), (112, 31), (126, 23), (143, 21.5))):
        p += C(x, y, 7.4, "#9397B6") + tasto(x, y, 6, "#555892", 1) + T(x, y-1+.35*6.7, "ABCD"[i], 6.7, LATTE)
    return p


def loopy():
    c, viola = "#B2B7CF", "#6063A0"
    s = P("M8 106H228V148Q228 163 210 163H52Q8 163 8 148Z", "#858AA5")
    s += presa(96, 154, 23, 8)
    q = "M0 28Q0 0 34 0H204Q236 0 236 28V120C236 146 199 128 161 135C104 146 108 129 53 141Q0 151 0 124Z"
    s += corpo(lambda f: P(q, f), c, 12)
    s += R(17, 34, 100, 11, "#8D92AA", 3) + R(18, 35, 98, 9, "#C2C5D6", 2)
    s += R(32, 54, 18, 15, GOMMA, 3) + pulsante(41, 61.5, 16, 8, GRIGIO, 2)
    s += T(41, 52, "POWER", 4, LATTE)
    for x, y, colore, t in ((37, 105, viola, "EJECT"), (83, 105, GIALLO, "RESET")):
        rx = 22 if t == "EJECT" else 6.5
        s += E(x, y, rx+2, rx*.8+2, "#888EA8")
        s += estruso(lambda f: E(x, y, rx, rx*.8, f), colore, 1.4)
        s += T(x, y if rx > 10 else y-10, t, 4, LATTE)
    s += C(106, 105, 2.4, ROSSO)
    s += cornice(139, 17, 72, 109, "#787C99", 1, 13) + LG("casio", 175, 29, LATTE, l=30)
    s += E(175, 48, 21, 11, GOMMA) + R(161, 50, 28, 5, GRIGIO, 1)
    s += T(175, 87, "MY SEAL COMPUTER", 5, LATTE) + T(175, 93, "SV-100", 4, LATTE)
    s += TR("M140 107Q175 99 210 107", "#787C99", 1) + ovale(175, 115, 21, 9, "#949AB7")
    s += punti(171, 114, 3, 1, 4, 0, .9, ARGENTO) + pulsante(227, 100, 16, 22, "#9298B0", 3)
    s += E(178, 152, 40, 23, "#777E9D") + E(178, 152, 38, 21, K)
    s += R(188, 136, 5, 32, N, 2) + T(201, 160, "SEAL", 3.5, ARGENTO)
    return coppia((s, 236, 175, .93), (pad_loopy(), 160, 75, 1.28), 18)


def vsmile():
    r = "#BA233C"
    q = doppia(133, (133, 5), (37, 1), (12, 21), (8, 70), (1, 116), (19, 152),
               (82, 150), (133, 154))
    s = corpo(lambda f: P(linea(q), f), r, 7) + R(24, 15, 218, 56, "#89263D", 21)
    s += righe(58, 24, 150, 7, 6, 2, r) + R(80, 87, 106, 64, GIALLO, 13)
    s += presa(133, 114, 89, 20, "#B77D21") + LG("vsmile", 133, 138, K, l=51)
    for x in (13, 190):
        s += R(x, 118, 63, 30, ARGENTO, 10)
    for x in (31, 58):
        s += presa(x, 135, 23, 10)
    s += C(232, 132, 12, K) + tasto(232, 132, 10, LIME, 1.4) + tasto(206, 138, 6, ROSSO, 1.4)
    s += simbolo_power(232, 132-1.4, 5, K)
    q = contorno((87, 47), (91, 43), (89, 29), (94, 16), (111, 10),
                 (124, 3), (145, 2), (159, 2), (172, 11), (187, 16),
                 (196, 29), (190, 46), (196, 69), (191, 92), (177, 108),
                 (160, 117), (141, 120), (118, 115), (101, 105), (89, 98),
                 (76, 105), (62, 113), (45, 115), (22, 109), (6, 92),
                 (0, 70), (6, 48), (22, 32), (45, 25), (65, 29), (78, 40))
    p = guscio(q, GIALLO, 4) + tasto(46, 63, 24, r, 4)
    p += C(141, 66, 53, r) + C(141, 66, 46, BIANCO) + R(109, 43, 64, 46, "#B8D3DB", 4)
    for x, y, f in ((104, 26, ROSSO), (129, 13, GIALLO), (155, 13, BLU), (180, 26, VERDE)):
        p += C(x, y, 12, BIANCO) + tasto(x, y, 9, f, 1.4)
    p += ovale(141, 101, 34, 11, LIME)
    return coppia((s, 266, 162, .87), (p, 197, 124, .92))


def pico():
    b, g = "#202162", "#FFCA27"
    # Libro aperto, anelli reali e linguette delle pagine. Nessuna illustrazione di gioco.
    s = scat(272, 164, b, 21, 9, 4) + R(13, 12, 254, 128, "#131443", 12)
    s += R(135, 14, 133, 129, g, 8) + R(156, 128, 89, 9, "#E4A117", 4)
    for x in (20, 140):
        s += R(x, 20, 119, 104, "#54C4CA", 4)
        for i in range(2):
            for j in range(2):
                px, py = x+10+51*i, 33+40*j
                s += R(px, py, 46, 31, LATTE, 1.5)
                s += R(px+16, py+33, 14, 1.4, PETROLIO, .7)
    for i, f in enumerate((ARANCIO, LIME, CIELO)):
        s += R(258, 37+24*i, 6, 19, f, 2) + pulsante(139.5, 31+41*i, 10, 6, g, 1)
    s += punti(233, 24, 3, 1, 6, 0, 1.5, K) + R(271, 62, 6, 21, ROSSO, 2)
    s += LG("sega", 74, 146, BIANCO, l=30) + scat(244, 19, g, 5, 4, 18, 158)
    s += R(31, 166, 218, 7, "#D69615", 2)
    q = "M0 198Q0 175 20 175H260Q280 175 280 198V296Q280 327 247 327Q225 327 216 319H64Q55 327 33 327Q0 327 0 296Z"
    s += corpo(lambda f: P(q, f), g, 7)
    s += R(61, 190, 166, 112, b, 2) + punti(74, 200, 6, 5, 28, 23, 1.1, GRIGIO)
    s += R(17, 245, 35, 42, "#EEAD14", 17) + tasto(34.5, 228, 14, ROSSO, 2)
    for x, y, f, a in ((24, 266, b, 0), (34.5, 255, LATTE, 90), (34.5, 277, ROSSO, 90), (45, 266, VERDE, 0)):
        s += ovale(x, y, 13, 9, f, a)
    s += R(237, 191, 24, 122, "#CD8913", 12) + R(241, 195, 16, 114, "#9F601C", 8)
    s += ovale(249, 253, 99, 14, b, 90) + R(242, 206, 14, 15, ROSSO, 6) + E(249, 252, 5, 17, AZZURRO)
    s += LG("sega", 249, 252, LATTE, l=20, giro=90)
    s += TR("M249 302C299 314 287 245 284 192L274 93", CHIARA, 2.8)
    return singola(s, 289, 334, 278)
