"""LCD, OLED e telefoni. Centri e passi dalle viste di fronte."""
from .marchi import L as LG
from .segni import *

LCD = "#A6AF7C"


def arduboy():
    # Fronte di 352 × 556, un quarto dei pixel. Il bordo trasparente scopre il circuito.
    s = scat(88, 139, GRIGIO, 5, 2) + R(1, 1, 86, 137, BIANCO, 4)
    s += cornice(3, 3, 82, 133, ARGENTO, .9, 3)
    for x in (9, 79):
        for y in (9, 130):
            s += C(x, y, 4, GOMMA) + C(x, y, 3, ARGENTO) + C(x, y, 1.8, "#AC8049")
            s += TR(f"M{x-1} {y}h2M{x} {y-1}v2", K, .6)
    s += R(14, 2, 15, 5, K, 1) + R(17, 2, 9, 4, "#C3995E", 1)
    s += R(14, 10, 60, 45, ARGENTO, 1) + R(15, 11, 58, 31, K)
    s += R(16, 12, 56, 28, "#19202A") + P("M15 42H73L58 49H30Z", N) + R(34, 49, 20, 3, K)
    s += R(3, 56, 82, .9, GRIGIO)
    for x in (8, 79):
        for y in (16, 19, 22, 28, 33, 37, 45, 48):
            s += R(x-2.4, y-1, 4.8, 2, ARGENTO) + R(x-1.4, y-1, 2.8, 2, GOMMA)
        s += R(x-2.4, 38, 4.8, 5, K)
    s += colonne(32, 58, 2, 5, 5.3, 4, GOMMA)
    s += LG("arduboy", 63, 70, "#8B683C", l=32, giro=-26)
    s += C(23.5, 85.5, 21, ARGENTO)
    for angolo in range(0, 360, 90):
        def freccia(c):
            return f'<g transform="rotate({angolo} 23.5 85.5)">' + P("M16 70Q16 67 19 67H28Q31 67 31 70V76L24 83H23L16 76Z", c) + '</g>'
        s += estruso(freccia, N, 1.2)
    s += H(59, 91, 10, 74, 84, 10, ARGENTO)
    for x, y in ((59, 91), (74, 84)):
        s += C(x, y, 8.1, CHIARA) + tasto(x, y, 7.3, ROSSO, .6)
    s += P("M65 107L73 115L65 123L57 115Z", K)
    for i in range(8):
        s += f'<g transform="rotate({45*i} 65 115)">' + R(63, 103, 4, 2, GOMMA) + '</g>'
    for x in (19, 22.5, 26, 41, 44.5):
        s += R(x, 117, 2, 9, GRIGIO) + righe(x, 118, 2, 3, 3, 1.6, K)
    s += R(34, 125, 20, 13, GRIGIO, 1) + R(36, 126, 16, 12, "#C3995E", 1)
    s += presa(44, 134, 13, 6, K) + colonne(39, 128, 3, 6, 1.8, 1, N)
    return singola(s, 88, 141)


def gamate():
    q = sagoma(300, 169, (49, 66, 3))
    s = G(0, 10, corpo(lambda f: P(linea(q), f), "#434755", 6))
    s += R(78, 0, 144, 158, K, 11) + cornice(90, 14, 120, 116, ARANCIO, 1.4, 4)
    s += vetro(150, 73, 96, 89, LCD, K, 4) + LG("gamate", 150, 143, GIALLO, l=75)
    s += punti(28, 34, 6, 7, 6, 6, 1.8, N) + C(46, 113, 24, GIALLO) + direzioni(46, 113, 43, 14, "#FFE760")
    for x, y in ((245, 122), (266, 101)):
        s += tasto(x, y, 9, GIALLO, 1.4)
    return singola(s + ovale(242, 51, 15, 6, ARANCIO, -45) + ovale(268, 51, 15, 6, ARANCIO, -45), 300, 185)


def ball():
    s = scat(210, 124, "#88252A", 4, 6) + R(5, 3, 200, 116, BIANCO, 2)
    s += R(48, 13, 114, 75, "#8D2424", 3) + vetro(105, 50.5, 98, 62, "#A09F8B", K, 2)
    s += LG("gameandwatch", 26, 19, K, l=36) + T(184, 21, "BALL", 9, K)
    for x in (24, 186):
        s += tasto(x, 81, 10, ROSSO, 1.4)
    s += C(72, 106, 2.5, K)
    for x in (114, 137, 160):
        s += pil(x, 106, 17, 10, "#842B29", 0) + ovale(x, 106, 12, 6, ARGENTO, sp=1.5)
    return singola(s, 210, 130)


def gamecom():
    s = scat(218, 120, K, 9, 6) + R(0, 0, 218, 82, "#C6C5BF", 8)
    s += R(51, 11, 112, 67, GRIGIO, 2) + vetro(107, 44.5, 79, 63, "#ADBA9C", GOMMA)
    s += LG("gamecom", 107, 5.5, N, l=34) + punti(13, 13, 10, 5, 3, 3, .9, GOMMA)
    s += C(28, 56, 16, N) + direzioni(28, 56, 25, 9, GOMMA) + tasto(176, 16, 4, AZZURRO, 1.4)
    for y in (40, 58):
        s += pil(189.5, y, 40, 17, GRIGIO, 0)
        for x in (178, 201):
            s += tasto(x, y, 6.5, K, 1)
    for x in (174, 189, 204):
        s += ovale(x, 77, 13, 4, AZZURRO)
    s += ovale(109, 101, 140, 11, N) + ovale(109, 100, 103, 5, GOMMA)
    return singola(s, 218, 126)


def gmaster():
    q = sagoma(246, 134, (12, 20, 3), (33, 25, 2.5))
    s = corpo(lambda f: P(linea(q), f), "#919BA0", 5)
    s += P("M6 4Q123 -4 240 4V14H207Q197 14 194 24L186 99Q183 120 162 120H72Q55 120 51 98L35 25Q33 14 6 14Z", K)
    s += R(68, 11, 112, 102, BIANCO, 11) + cornice(81, 19, 86, 86, ROSSO, 1.2, 2)
    s += R(90, 101, 68, 8, BIANCO)
    s += vetro(124, 63, 59, 63, "#9EA694", GRIGIO) + LG("gmaster", 124, 103, "#A13724", l=62)
    s += punti(10, 37, 5, 4, 5, 5, 1.6, K) + direzioni(28, 106, 30, 11, BIANCO, 18)
    for x, y in ((204, 112), (228, 98)):
        s += tasto(x, y, 8, BIANCO, 1.4)
    return singola(s + tasto(208, 62, 3, BIANCO, 1.4) + tasto(225, 55, 3, BIANCO, 1.4), 246, 139)


def megaduck():
    # Coordinate della foto frontale da 800. Prima le rotelle, poi il guscio
    # che si allarga sotto il vetro e termina con un fondo quasi piatto.
    c = "#11A8B1"
    q = ("M317 120H483Q517 120 518 155L520 234C515 294 527 318 527 339"
         "V462C527 489 500 509 462 512Q400 514 338 512C300 509 273 489 273 462"
         "V339C273 318 285 294 280 234L282 155Q283 120 317 120Z")
    s = E(283, 273, 7, 37, c) + E(517, 273, 7, 37, c)
    s += corpo(lambda f: P(q, f), "#DDDDDC", 7)
    s += R(328, 129, 144, 3, ARGENTO, 1.5)
    s += P("M335 149H465Q495 149 495 179V268Q495 301 474 306Q400 324 326 306Q305 301 305 268V179Q305 149 335 149Z", "#303843")
    s += vetro(400, 231, 126, 116, LCD, N, 2)
    s += T(400, 163, "SUPER STEREO SOUND", 8, "#78D0D1")
    s += T(400, 303, "HIGH RESOLUTION DOT MATRIX LCD", 7, CIELO) + C(488, 232, 3, ROSSO)
    for x in (289, 511):
        s += righe(x-4, 178, 8, 2, 89, 2, ARGENTO)
    s += C(337, 381, 32, "#097F89") + quattro(337, 381, 25, 14, 24, c, 7)
    s += H(429, 367, 24, 481, 360, 24, "#CFD0D0")
    for x, y, t in ((429, 367, "B"), (481, 360, "A")):
        s += tasto(x, y, 17, c, 3.5) + T(x+3, y+33, t, 11, K, giro=-7)
    for x, y, nome in ((430, 420, "SELECT"), (479, 415, "START")):
        s += pil(x, y, 47, 14, ARGENTO, -6) + ovale(x, y, 43, 7, K, -6, 2)
        s += T(x+1, y+14, nome, 7.5, K, giro=-6, sp=.14)
    s += LG("mega", 336, 444, GOMMA, l=64) + LG("duck", 352, 471, GOMMA, l=62)
    for x, y, w in ((405, 468, 19), (422, 481, 48), (448, 478, 48), (474, 475, 48), (492, 486, 19)):
        s += pil(x, y, w, 11, "#C6C7CA", -60)
    return singola(G(-273, -120, s + T(371, 504, "PHONES", 6, K)), 254, 400)


def pokemini():
    q = "M33 1H72Q99 1 101 36L105 119Q106 143 88 136Q71 128 35 126Q0 125 0 94V55Q2 1 33 1Z"
    s = corpo(lambda f: P(q, f), "#7FA4BB", 4) + E(49, 50, 42, 34, K)
    s += LG("nintendo", 49, 24, LATTE, l=22) + vetro(49, 49, 54, 36, "#A4BFBC")
    s += LG("pokemini", 49, 75, LATTE, l=39) + direzioni(23, 98, 28, 9, "#216DA6")
    s += tasto(66, 105, 7, "#216DA6", 1.4) + tasto(84, 92, 7, "#216DA6", 1.4)
    return singola(G(0, -1, s + C(48, 96, 4, GOMMA) + C(48, 112, 2, GOMMA)), 105, 141)


def supervision():
    s = scat(98, 174, GRIGIO, 8, 4) + R(8, 11, 82, 82, K, 5)
    s += vetro(49, 52, 64, 64, LCD) + C(82, 6, 1.4, N)
    for x in (0, 93):
        s += righe(x, 98, 5, 12, 4, 1.5, GOMMA)
    for x in (54, 75):
        s += ovale(x, 103, 12, 3, K)
    s += rombo(27, 129, 10.5, 4.7, K)
    for x, y in ((64, 134), (84, 122)):
        s += tasto(x, y, 7.3, "#35D9C7", 1.4)
    s += LG("supervision", 39, 156, K, l=48)
    return singola(s + righe(71, 150, 16, 3, 4, 1.6, GOMMA), 98, 178)


def ngage():
    # N-Gage originale di fronte. La curva dei tasti segue il bordo del pannello centrale.
    q = doppia(100, (100, 0), (35, 2), (13, 5), (7, 13), (0, 51), (6, 67), (32, 84),
               (60, 93), (100, 96))
    s = corpo(lambda f: P(linea(q), f), "#747B80", 6)
    s += P("M52 2Q100 -1 148 2C171 25 165 82 147 88Q100 103 53 88C35 82 29 25 52 2Z", "#ABB7BA")
    s += P("M73 1H127Q144 32 131 69C127 81 73 81 69 69Q56 32 73 1Z", K)
    s += LG("nokia", 100, 5.5, BIANCO, l=20) + vetro(100, 39, 52, 60, "#657778")
    s += LG("ngage", 100, 73, {"#d32e35": ROSSO, "*": BIANCO}, l=32)
    s += P("M8 42Q11 10 18 10C72 17 70 53 11 46Q8 46 8 42Z", "#50565D")
    s += C(34, 30, 14.5, K) + tasto(34, 30, 13, BIANCO, 1.2)
    for a in range(0, 360, 90):
        s += f'<g transform="rotate({a} 34 28.8)">' + P("M34 18L32 19.8H36Z", ARANCIO) + '</g>'
    s += C(34, 28.8, 1, ARANCIO)

    def fila(x, y, giro, w, h, segni):
        # Una matrice per l’intero telefono. Ruotano i centri e il profilo,
        # mentre il salto dalla base al cappello resta sempre verticale.
        t = ""
        passo = w+1.3
        for i, segno in enumerate(segni):
            u = (i-(len(segni)-1)/2)*passo
            a, b = x+u*math.cos(math.radians(giro)), y+u*math.sin(math.radians(giro))
            raggi = [h*.22]*4
            if i == 0:
                raggi[0] = raggi[3] = h*.48
            if i == len(segni)-1:
                raggi[1] = raggi[2] = h*.39

            def forma(f):
                return G(a, b, f'<g transform="rotate({giro})">'+P(linea(rr(-w/2, -h/2, w, h, raggi)), f)+'</g>')
            t += estruso(forma, LATTE, 1)
            t += G(a, b-1, f'<g transform="rotate({giro})">'+segno+'</g>')
        return t

    for x, giro, f in ((47, 16, VERDE), (153, -16, ROSSO)):
        tel = TR("M-4 0Q0 -3 4 0", f, 1.4) + C(-3, .5, 1, f) + C(3, .5, 1, f)
        s += fila(x, 8.9, giro, 21, 6.7, [tel])
    gruppi = ("", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz", "+", "", "")
    for i, (x, y, angolo) in enumerate(((164, 20, -9), (167, 35, -3), (167, 50, 4), (164, 65, 13))):
        segni = []
        for j in range(3*i, 3*i+3):
            cifra, testo = "123456789*0#"[j], gruppi[j]
            f = "#B55B24" if cifra in "57" else K
            segno = T(-3.3 if testo else 0, 1.9, cifra, 5.6, f)
            if testo:
                segno += T(1.9, 1.2, testo, 2.85, f)
            if cifra in "57":
                segno += TR("M-4.4 -3.8Q-7.3 0 -4.4 3.8M4.4 -3.8Q7.3 0 4.4 3.8", f, .35)
            segni.append(segno)
        s += fila(x, y, angolo, 13, 10.4, segni)
    nota = TR("M-2 2V-3L2 -1V2", K, .9) + E(-2.8, 2, 1.5, .9, K) + E(1.2, 2, 1.5, .9, K)
    radio = R(-3, -1, 6, 4, K, 1) + TR("M2 -1L-1 -3", K, .7) + R(-2, 0, 4, .6, LATTE)
    menu = C(0, -2, 1, K) + C(0, 2, 1, K) + TR("M-2 -2Q-4 0 -2 2M2 -2Q4 0 2 2", K, 1)
    s += fila(29, 58, -12, 14.5, 12, [nota, radio, menu])
    s += fila(45, 78, -13, 11, 8, [T(0, 1.8, "C", 5, K), P("M-3 -1H3L-3 1Z", K)])
    s += fila(155, 78, 13, 11, 8, [P("M3 -1H-3L3 1Z", K), TR("M-2 2L-2 0L1 -2L2 -1L-1 2Z", K, .65)])
    return singola(s, 200, 102)
