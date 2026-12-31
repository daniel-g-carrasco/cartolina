"""Sony e Microsoft dopo la settima generazione."""
from .maggiori import corni_ps, logo_ps, pad_frontale
from .marchi import L as LG, x_guida
from .salotto import pad_moderno
from .segni import *


def dual(sense):
    c = BIANCO if sense else "#38383F"
    # Origine fra le due croci. Sul DS4 i centri sulla foto da 600 sono 113 e 487.
    if sense:
        # Il nero continua da una punta all’altra, sotto i due gusci bianchi.
        # Il bordo interno risale dalle punte, aggira gli stick e raggiunge
        # i due lati del touchpad. Lo stesso profilo chiude entrambe le punte.
        interno = ((-66, 73), (-64, 73), (-60, 71), (-54, 57), (-47, 42), (-39, 37), (0, 38))
        q = contorno((0, -23), (-33, -23), (-47, -26), (-57, -25), (-65, -19),
                     (-72, -5), (-78, 19), (-80, 47), (-78, 61), (-73, 70),
                     *interno, asse=0)
        p = guscio(q, c, 4, (0, -65, -37, 2))
        inserto = contorno((0, -23), (-32, -23), (-30, -10), (-31, 1), (-42, 16),
                           (-54, 34), (-62, 55), *interno, asse=0, spigoli=(1, 7))
        p += P(inserto, K)
        p += P("M-31 -23H31L27 0Q26 6 21 6H-21Q-26 6 -27 0Z", AZZURRO)
        p += P("M-31 -23H31L26 -1Q25 4 20 4H-20Q-25 4 -26 -1Z", LATTE)
        p += ovale(0, 31, 10, 3, GRIGIO)
    else:
        p = corni_ps(c, quarta=True)
        p += R(-34, -22, 68, 34, c, 6) + R(-27, -21, 54, 27, N, 4)
        p += R(-25, -21, 50, 1.5, AZZURRO) + punti(-22, -17, 15, 7, 3.14, 3, .46, GOMMA)
        for x in (-50, 50):
            p += C(x, 0, 19, GOMMA)
        for x in (-25.5, 25.5):
            p += corpo(lambda f: C(x, 20, 16.3, f), c, 2.5)
        p += tasto(0, 23, 5, N, .8)
    distanza = 36 if sense else 32
    for x in (-distanza, distanza):
        p += ovale(x, -14, 8, 3.6, GRIGIO, 90)
    for x in (-25.5, 25.5):
        p += leva(x, 23 if sense else 20, 10, GOMMA, N, 1.8, GRIGIO)
    p += pad_frontale(-50, 0, .78, ARGENTO if sense else K)
    p += simboli_ps(50, 0, 11.6, 5.3, LATTE if sense else K, 1, .83, GOMMA if sense else None)
    for i, n in enumerate((5, 4, 3)):
        p += punti(-1.45*(n-1), 10+i*2.7, n, 1, 2.9, 0, .9, N)
    p += G(0, 23 if sense else 22.2, logo_ps(ARGENTO), .39 if sense else .31)
    return G(80 if sense else 79, 29, p)


def ps4():
    s = R(0, 0, 275, 126, K, 2) + R(0, 0, 96, 72, N)
    s += R(96, 0, 2, 74, AZZURRO) + G(48, 20, logo_ps(BIANCO), .92)
    s += R(0, 72, 275, 54, "#3C3D46") + R(0, 92, 275, 12, N)
    s += R(8, 97, 134, 2, GOMMA) + R(96, 72, 2, 54, K)
    s += LG("sony", 24, 82, ARGENTO, l=33) + LG("ps4", 244, 82, BIANCO, l=45)
    for x in (178, 211):
        s += presa(x, 98, 18, 8)
    return coppia((s, 275, 126, .92), (dual(False), 158, 98, 1.24), 22)


def ps5():
    # Modello a disco in verticale, entrambe le ali visibili di fronte.
    # La fascia nera è più stretta in basso. Il lettore allarga la sola ala destra.
    s = E(0, 389, 67, 8, "#21212B")
    s += P("M-43 34Q0 22 43 34L22 386H-22Z", "#101119")
    for lato in (-1, 1):
        for i in range(13):
            y = 35 + (i*i+5*i)*.74
            x = 28-y*.034
            s += TR(f"M{lato*x} {y}l{lato*(10-i*.43)} 8", "#353540", 2)
    s += P("M-27 23Q-27 18 -22 18H22Q27 18 27 23Q21 172 13 386H-13Q-21 172 -27 23Z", "#292A33")
    for lato in (-1, 1):
        s += TR(f"M{lato*27} 30L{lato*23} 131", AZZURRO, 1.9)
    s += P("M-48 0Q-43 0 -29 34L-38 39Q-22 218 -16 386H-30Q-26 216 -48 0Z", BIANCO)
    s += P("M48 0Q43 0 29 34L38 39Q22 218 16 386H54C60 230 27 218 48 0Z", LATTE)
    s += P("M30 245L40 242L37 365L28 368Z", ARGENTO)
    s += P("M30 245L35 244L33 366L28 368Z", N)
    s += R(-3.5, 201, 7, 15, GRIGIO, 1) + R(-2.5, 202, 5, 13, N) + R(0, 203, 1.5, 11, AZZURRO)
    s += R(-2.5, 223, 5, 10, GRIGIO, 2.5) + R(-1.5, 224, 3, 8, N, 1.5)
    for y, h in ((335, 15), (361, 21)):
        s += R(-1.7, y, 3.4, h, GRIGIO, 1.7)
    return coppia((G(67, 0, s), 134, 397, .453), (dual(True), 160, 106, .84), 12)


def xboxone():
    s = R(0, 0, 333, 152, "#383940", 2) + R(163, 0, 170, 152, N)
    s += LG("xboxone", 46, 61, BIANCO, l=64)
    for x in range(165, 375, 5):
        a, b = max(0, (x-331)/.56), min(73, (x-165)/.56)
        if b > a:
            s += TR(f"M{x-a*.56} {74-a}L{x-b*.56} {74-b}", GOMMA, 1.8)
    s += R(0, 76, 333, 4, GOMMA) + R(0, 80, 333, 72, K) + R(163, 80, 170, 72, N)
    s += R(0, 110, 163, 10, ARGENTO) + R(14, 112, 134, 5, N, 2) + C(295, 116, 10, BIANCO)
    s += x_guida(295, 116, 16, N)
    return coppia((s, 333, 152, .79), (pad_moderno(True), 160, 112, 1.12), 21)
