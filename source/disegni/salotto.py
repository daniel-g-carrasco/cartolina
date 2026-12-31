"""Console e controller per le tavole di casa. Facce ortogonali, tela 300 × 300."""
from .maggiori import logo_ps, pad_ps
from .marchi import L as LG, x_guida
from .segni import *

INDACO, TASTI_WII="#6554AF", "#CED0D6"
LCD_62=(137.6,77.4)  # 6,2 pollici, 16:9 su GamePad e Switch


def sony(s,w,h,k,dual):
    return coppia((s,w,h,k),(G(77,37,pad_ps(dual)),154,91.5,1.14),18)


def ps2():
    # SCPH-50000 orizzontale. Il coperchio è ribaltato sul piano del frontale.
    c="#33343C"
    s=R(0,0,301,112,c,2)
    s+='<linearGradient id="bluPS2" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#55B9F0"/><stop offset="1" stop-color="#757DDE"/></linearGradient>'
    s+=LG("ps2",150.5,33.5,"url(#bluPS2)",l=119)
    s+=R(18,115,265,30,"#25262C")+R(0,67,301,52,N)+righe(0,67,301,5,11,5,c)
    for x in (23,80):
        s+=R(x,73,53,36,N,2)+R(x+3,76,47,10,GOMMA,1)+R(x+6,79,41,3,N)
        s+=R(x+6,94,41,12,"#373840",3)+R(x+9,96,35,8,N,2)+punti(x+13.7,100,9,1,3.2,0,.92,ARGENTO)
    s+=R(140,72,131,36,"#292A31",1)+righe(141,78,129,3,11,5,"#404149")+G(205.5,90,logo_ps(),1.08)
    s+=R(273,73,28,35,N)+LG("sony",294,90,BIANCO,l=26,giro=90)
    s+=R(274,74,12,12,GOMMA,1)+simbolo_power(280,80,3,"#70C993")+R(274,95,12,12,GOMMA,1)+P("M276 102L280 97L284 102Z",CIELO)
    s+=R(33,121,31,21,"#315CA1",1)+righe(39,124,19,2,9,6,ARGENTO)+righe(40,125,17,2,9,3,N)
    s+="".join(righe(76+i*23,123,20,4,5,2.8,"#0E0F12") for i in range(8))
    return sony(s,301,145,.81,2)


def ps3():
    # CECHA: filo cromato sotto il coperchio, sportello sporgente a sinistra e vano lucido del lettore a destra.
    c,lucido="#35363D","#121319"
    s=R(27,130,271,18,N,3)+"".join(colonne(38,y,3.6,42,6,3.6,"#40414B") for y in (136.4,141.6))
    s+=R(3,112,319,24,"#25262D",4)+R(3,112,319,20,"#3C3D46",4)+punti(74,124.5,3,1,5,0,1.2,ARGENTO)
    s+=R(0,0,325,80,c,8)+LG("ps3",162.5,31,"#D8D8DE",l=174)
    s+=R(0,64,325,51,lucido,3)+R(0,64,325,8,lucido)
    # lettore: cornice, fessura e la mensola sotto il marchio
    s+=R(174,73,143,10,GOMMA,1.5)+R(175.3,74.3,140.4,7.4,N,1)+R(183,76.6,125,2.8,"#33343D",1.4)
    s+=P("M160 103H325V112Q325 115 322 115H160Z","#23242C")
    s+=G(245.5,94.5,logo_ps(),.92)+P("M241.9 109L245.5 105.2L249.1 109Z",ARGENTO)+R(241.9,110.2,7.2,1.6,ARGENTO)
    s+=simbolo_power(308,108.5,3.4,ARGENTO)+LG("sony",308,93.5,ARGENTO,l=16)
    # lo sportello sporge: il fianco si vede solo dove comincia il vano
    s+=P("M154 65H171.6L161 115H154Z","#4A4B56")+R(0,64,158,51,"#292A32",3)+R(0,64,158,8,"#292A32")
    s+=R(0,61,325,6,ARGENTO)+R(0,61,325,2,BIANCO)
    return sony(s,325,148,.78,3)


# ---------- Microsoft
def tasti_xbox(x, y, d, r, modello):
    s = ""
    for i, j, lettera, colore in ((0, -1, "Y", GIALLO), (-1, 0, "X", BLU), (1, 0, "B", ROSSO), (0, 1, "A", VERDE)):
        a, b = x+d*i, y+d*j
        if modello == "duke":
            # Sul Duke le due coppie sono sfalsate, i tasti hanno sezione ovale.
            a = x+d*(i+j)
            b = y+d*(1.55*j-.55*i)
            s += E(a, b, r*.94, r*1.22, N, -24)
            s += estruso(lambda f: E(a, b, r*.78, r, f, -24), colore, 1)
            alto = b-1
        else:
            s += C(a, b, r+1, N if modello == "one" else GRIGIO)
            s += tasto(a, b, r, N if modello == "one" else colore, .7)
            alto = b-.7
        s += T(a, alto+.42*r, lettera, r*1.2, colore if modello == "one" else scuro(colore, .54))
    return s


def pad_xbox():
    # 509 × 400 di fronte, medaglione (400,267), leva (247,253) e disco (282,362).
    q = contorno((89, 12), (68, 9.5), (48, 4), (40, 2), (36, 0), (28, 7),
                 (16, 21), (8, 37), (2, 64), (0, 92), (2, 122), (6, 131),
                 (13, 135), (22, 136), (49, 105), (68, 114), (89, 117),
                 asse=89, spigoli=(4, 13, 14))
    s = guscio(q, "#393A42", 4, (89, 43, 56, 1))
    s += P("M40 3Q89 28 138 3Q126 17 106 25C122 32 126 60 108 75L129 105Q89 128 49 105L70 75C52 60 56 32 72 25Q52 17 40 3Z", K)
    s += C(89, 51, 26, GOMMA) + C(89, 51, 24, N)
    s += LG("duke", 89, 45, LIME, l=22) + LG("xbox", 89, 60, LIME, l=31)
    s += leva(35, 46, 12, GOMMA, N, 2.4, K) + leva(130, 85, 12, GOMMA, N, 2.4, K)
    s += C(48, 85, 20, N) + tasto(48, 85, 16, K, 2) + croce(48, 85-2, 26, 10, "#43434B")
    s += tasti_xbox(138, 50, 7.3, 5.85, "duke")
    for x, y, color in ((137, 23, BIANCO), (152, 30, N)):
        s += estruso(lambda f: E(x, y, 3.5, 5.3, f, -24), color, 1.4)
    for x, nome in ((77.5, "BACK"), (100.5, "START")):
        s += ovale(x, 99, 13, 7, N) + T(x, 92, nome, 4.5, GRIGIO)
    return s


def xbox():
    # Quattro bracci in rilievo, due campi di feritoie triangolari.
    c="#393B40"
    s=P(linea(rr(0,0,320,183,(0,0,5,5))),"#27292F")
    for i in range(13):
        w=87-6*i
        s+=R(0,5+i*7,w,4,N)+R(320-w,5+i*7,w,4,N)
    s+=P("M0 0H120L160 19L200 0H320L235 53L320 106H200L160 87L120 106H0L85 53Z",c)
    s+=C(160,53,37,N)+C(160,53,32,LIME)+LG("xbox",160,53,LATTE,l=49)
    s+=R(0,106,320,5,N)+R(0,134,320,4,N)+R(127,106,66,77,"#414349")
    s+=LG("xbox",63.5,122,ARGENTO,l=61)+A(160,131,12,LIME,3)+tasto(160,131,8,ARGENTO, 1.4)+tasto(160,161,6,ARGENTO, 1.4)
    for x in (38,88,232,282):
        s+=R(x-14,151,28,17,N,7)+R(x-8,157,16,5,GOMMA,2)
    return coppia((s,320,183,.76),(pad_xbox(),178,140,.89))


def pad_moderno(one):
    # Stessa costruzione per 360 e One. Profili misurati distinti, asse a 80 su 160.
    c = "#393A42" if one else BIANCO
    if one:
        q = contorno((80, 4), (59, 4), (48, 2.5), (34, 6), (24, 12),
                     (18, 22), (8, 48), (2, 70), (0, 86), (2, 97), (7, 104),
                     (15, 108), (21, 104), (32, 91), (41, 81), (48, 77.5),
                     (56, 77), (80, 77), asse=80)
        guida, stick, croce_x, dx, dy, passo = 15, 38.5, 59, 101.5, 56, 11
    else:
        q = contorno((80, 10), (65, 9.5), (55, 6.5), (46, 3), (38, 2.5),
                     (28, 5), (20, 10), (14, 20), (7, 42), (2, 65),
                     (0, 85), (1.5, 97), (6, 105), (13, 108), (22, 106),
                     (33, 99), (46, 88), (56, 82.5), (68, 80.5), (80, 80), asse=80)
        guida, stick, croce_x, dx, dy, passo = 31, 33, 55.5, 102.5, 58, 12.5
    s = guscio(q, c, 4, (80, 24 if one else 20, 52 if one else 48, 2.4))
    if one:
        s += P("M50 4H110L99 19Q97 22 92 22H68Q63 22 61 19Z", N)
    a, b = (K, N) if one else ("#707779", ARGENTO)
    for x, y in ((stick, 31), (dx, dy)):
        s += leva(x, y, 9.8, a, b, 2.1, GOMMA if one else GRIGIO)
    s += C(croce_x, 58, 14, K if one else ARGENTO)
    s += direzioni(croce_x, 58, 24, 8.5, N if one else "#767C80", sp=1)
    r = 6.5 if one else 9
    s += C(80, guida, r+1, N if one else VERDE) + tasto(80, guida, r, BIANCO if one else ARGENTO, .7)
    s += x_guida(80, guida-.4, r*1.65, N if one else VERDE)
    if one:
        for x in (68, 92):
            s += tasto(x, 31, 3.9, N, 1)
        s += cornice(66, 28, 2.6, 2.6, ARGENTO, .55) + cornice(67.5, 29.5, 2.6, 2.6, ARGENTO, .55, f=N)
        s += righe(90, 28, 4, 3, 1.45, .6, ARGENTO)
    else:
        s += ovale(63, 31, 9, 6, ARGENTO) + ovale(97, 31, 9, 6, ARGENTO)
        s += P("M61 30L65 28V32ZM99 30L95 28V32Z", GOMMA)
    return s + tasti_xbox(160-stick, 31, passo, 5.3, "one" if one else "360")


def xbox360():
    s=corpo(lambda f:P("M4 0Q155 12 306 0Q310 0 310 5V74Q310 79 306 79Q155 67 4 79Q0 79 0 74V5Q0 0 4 0Z",f),BIANCO,5)
    s+=R(13,17,158,17,GRIGIO,8.5)+R(15,18.5,154,14,ARGENTO,7)+R(31,18.5,2,14,GRIGIO)
    s+=LG("xbox360",135,25.5,GOMMA,l=53)+P("M19 28.5L23 22.5L27 28.5Z",GOMMA)
    s+=R(23,51,22,10,N,5)+C(161,56,4.5,GRIGIO)+tasto(161,56,3,BIANCO,1)
    for x in (54,102): s+=cornice(x,51,42,10,GRIGIO,1.2,5)
    s+=cornice(280,10,15,59,GRIGIO,1.2,7)+C(222,39.5,21,ARGENTO)+C(222,39.5,18.5,LIME)
    s+=croce(222,39.5,38,2,ARGENTO)+tasto(222,39.5,14.6,BIANCO,1.5)+simbolo_power(222,39.5-1.5,6,GOMMA)
    return coppia((s,310,84,.84),(pad_moderno(False),160,112,1.18),23)


# ---------- Nintendo


def pad_gc():
    sopra = (70, 0), (49, 1.6), (26, 7), (15, 12), (7, 21), (3, 34)
    lobo = (27, 63), (31, 70), (37, 77), (46, 80), (56, 78), (63, 71), (65, 61), (62, 52), (55, 45), (55, 43), (60, 42), (70, 41)
    fondo = scuro(INDACO, .16)
    s = guscio(contorno(*sopra, (0, 72), (1, 91), (4.5, 99), (10, 103), (16, 101), (21, 92), (24.5, 70), *lobo, asse=70),
               fondo, 4, (70, 13, 33, 1.6))
    # La piastra dei comandi sta davanti alle impugnature.
    piastra = contorno(*sopra, (4.5, 43), (10, 51), (18, 56.5), *lobo, asse=70)
    s += G(0, 1.3, P(piastra, scuro(INDACO, .32))) + P(piastra, INDACO) + C(26.5, 32, 17, chiaro(INDACO, .08))
    # Sede ottagonale con le tacche sulle otto direzioni. La gonna della leva la riempie, la testa ne esce dal centro.
    for x, y, r, c, gonna in ((26.5, 32, 8.6, BIANCO, scuro(BIANCO, .16)), (92, 65, 6.4, GIALLO, "#D8932B")):
        for o, f in ((12.4, scuro(INDACO, .6)), (11, gonna)):
            s += P(linea([(x+o*math.cos(math.pi*i/4), y+o*math.sin(math.pi*i/4)) for i in range(8)]), f)
        s += tasto(x, y, r, c, 2) + A(x, y-2, r*.62, scuro(c, .2), 1)
    s += C(45.7, 65, 12.2, scuro(INDACO, .15)) + cr(45.7, 65, 19, 6.6, ARGENTO)
    s += LG("gc", 70, 15, BIANCO, l=35) + tasto(70, 35, 3.5, ARGENTO, 1)
    x, y = 113, 33
    s += tasto(x, y, 8.8, "#1FA590", 2) + tasto(97.5, 41.5, 5.7, ROSSO, 1.4)
    # Y e X sono due tratti dello stesso arco intorno ad A, girato di 15 gradi verso sinistra.
    for centro in (-105, -15):
        a, b = ((x+15.2*math.cos(math.radians(centro+g)), y+15.2*math.sin(math.radians(centro+g))) for g in (-15, 15))
        arco = f"M{a[0]:.2f} {a[1]:.2f}A15.2 15.2 0 0 1 {b[0]:.2f} {b[1]:.2f}"
        s += estruso(lambda f: TR(arco, f, 7.4), ARGENTO, 1.5)
    return s


def gc():
    s=R(28,0,94,26,N,13)+scat(150,145,INDACO,4,5,0,6)
    s+=TR("M17 7V42Q17 55 31 55H119Q133 55 133 42V7M1 61H149M1 133H149",scuro(INDACO,.5),1.6)
    s+=E(75,30,39,21,N)+LG("gc",75,30,BIANCO,l=56)
    for x,y,f in ((17,17,BIANCO),(17,49,INDACO),(133,49,INDACO)):
        s+=C(x,y,8,scuro(INDACO,.45))+tasto(x,y,6,f,1.4)
    s+=LG("nintendo",120,14,scuro(INDACO,.55),l=21)+R(13,69,124,64,BIANCO,3)
    for i,x in enumerate((30,60,90,120)):
        s+=punti(x-i*1.6,77,i+1,1,3.2,0,.92,GOMMA)+C(x,93,10.6,ARGENTO)+C(x,93,8.8,N)
        s+=R(x-4,84,8,3,ARGENTO)
    for x in (45,105):
        s+=cornice(x-21,113,42,12,GOMMA,1.2,2,ARGENTO)+R(x-18,115,36,2,GRIGIO,1)+R(75+(x-75)*1.6-4,147,8,9,N)
    return coppia((s,150,156,1.01),(pad_gc(),140,107,1.01),14)


def telecomando():
    s=scat(36.2,148,BIANCO,6,3)
    x=18.1
    s+=tasto(7,8,4,LATTE,1)+simbolo_power(7,8-1,2.3,ROSSO)+cr(x,24,21,7,TASTI_WII)
    s+=C(x,46,8,ARGENTO)+tasto(x,46,6.6,LATTE,1.2)+T(x,47.5,"A",8,GRIGIO)
    for i in (-1,0,1):
        a=x+10*i
        s+=tasto(a,70,3.9,LATTE,.5)
        if i: s+=R(a-2.2,68.9,4.4,1.2,GRIGIO)
        if i>0: s+=R(a-.6,67.3,1.2,4.4,GRIGIO)
        if not i: s+=casa(a,70-.5,2.8,AZZURRO)
    s+=punti(x-3.4,81,3,6,3.4,3.2,.95,GRIGIO)
    for i in range(2):
        y=108+13*i
        s+=tasto(x,y,4.7,LATTE,.7)+T(x,y+1.6,str(1+i),6.6,GRIGIO)
    for i in range(4): s+=R(x-12+7*i,131,3,3,AZZURRO if not i else GRIGIO,.45)
    return s+LG("wii",x,141,GRIGIO,l=15)


def wii():
    s=scat(157,44,BIANCO,3,3)+R(10,6,137,12,"#47AFEC",6)+R(13,9,131,6,N,3)
    s+=pill(12,34,14,6,ARGENTO)+C(8,33.5,1.4,VERDE)+simbolo_power(14,33.5,1.65,GOMMA)+pill(32,34,10,5,ARGENTO)
    s+=cornice(48,27,55,14,ARGENTO,1,2)+pill(119,34,12,6,ARGENTO)+P("M117 34L119 31L121 34Z",GOMMA)+LG("wii",141,33,GRIGIO,l=22)
    # Il cavo unisce il Nunchuk di sinistra alla presa sotto il telecomando.
    q = contorno((19, 0), (6, 4), (0, 20), (2, 35), (8, 52), (6, 76),
                 (7, 94), (12, 109), (19, 113), asse=19)
    t=TR("M19 140V152C19 183 88 183 88 157",ARGENTO,4)
    t+=G(0,26,guscio(q, BIANCO, 4, (19, 6, 16, 1))+leva(19,23,12,ARGENTO,GRIGIO,2.4,BIANCO))
    t+=R(78,143,20,16,BIANCO,3)+G(69.9,0,telecomando())
    return coppia((s,157,47,1.46),(t,106.1,178,.99),18)


def wiiu():
    s=scat(172,46,BIANCO,10,4)+R(25,11,122,5,N,2.5)+LG("wiiu",153,32,{"#000":GRIGIO},l=26)
    s+=cornice(41,26,90,14,ARGENTO,1.2,2)+C(32,33,2,ROSSO)
    for y,c in ((13,AZZURRO),(33,GRIGIO)):
        s+=C(12,y,5,ARGENTO)+tasto(12,y,3.7,LATTE,.8)+C(12,y-.8,1.3,c)
    q = contorno((128, 0), (46, 0), (25, 1.7), (12, 8), (4, 17), (0, 37),
                 (0, 95), (3, 111), (12, 123), (23, 129), (47, 133),
                 (128, 133), asse=128)
    p=guscio(q, BIANCO, 3, (128, 9, 36, 1.4))+vetro(128,65,*LCD_62,"#73A3AE",GRIGIO,2.6)
    p+=R(92,5,72,9,N,4.5)+C(128,9.5,3.2,GOMMA)+C(128,9.5,1.5,CIELO)
    for x in (23,233): p+=leva(x,27,11,LATTE,ARGENTO,2,BIANCO)
    p+=cr(32,58,24,8,TASTI_WII)+rombo(224,58,11,5,LATTE,GRIGIO)+cornice(26,86,12,8,GRIGIO,1,1)
    p+=LG("wiiu",68,119,{"#000":GRIGIO},l=23)+C(128,119,7,AZZURRO)+tasto(128,119,5.8,LATTE,1)+casa(128,119-1,3.7,GRIGIO)
    p+=pill(42,119,7,3,GRIGIO)+pill(214,119,7,3,GRIGIO)+tasto(182,119,4,ARGENTO,1)+tasto(196,119,4,ARGENTO,1)
    for y,d in ((85,"M-1.9 0H1.9M0 -1.9V1.9"),(98,"M-1.9 0H1.9")):
        p+=tasto(214,y,3.9,LATTE,1)+G(214,y-1,TR(d,GRIGIO,1.1))
    p+=T(182,119.7,"TV",3.7,GOMMA)+simbolo_power(196,119-1,2.2,ROSSO)
    return coppia((s,172,50,1.14),(G(0,1.4,p),256,137.4,1),20)


def switch():
    c="#33343C"
    s=R(4,0,165,104,N,4)+scat(173,91,c,4,4,0,13)
    s+=LG("joy",86.5,50,"#858793",h=36)+LG("switch",86.5,83,"#858793",l=72)+R(0,84,6,3,LIME)
    t=R(31,0,177,101,N,4)+R(35,1,169,99,c,3)+vetro(119.5,51,*LCD_62,"#739DA8",N,5)
    for i,f in ((0,"#27BDD4"),(1,"#EF5148")):
        x=17+205*i
        q = contorno(*((239-u if i else u, v) for u, v in (
            (30, 0), (22, 0), (11, 3), (3, 11), (0, 22), (0, 77), (3, 88),
            (11, 96), (22, 99), (30, 99), (33, 96), (33, 3))))
        t += guscio(q, f, 2, (119.5, 4, 26, 1.1))
        t+=leva(x,29+i*30,8.8,"#36373F",N,1.7,GOMMA)+rombo(x,59-i*30,9,3.9,K,BIANCO if i else None)
    t+=R(43,97,12,1.5,N,1)+R(184,97,12,1.5,N,1)
    t+=pill(24,10,8,2.8,K)+estruso(lambda f:croce(215,10,9,3,f),K,1)
    t+=R(19,75,8,8,K,1)+C(23,79,2.8,N)+C(216,79,5.3,ARGENTO)+tasto(216,79,4.2,K,1)+casa(216,79-1,2.6,GRIGIO)
    return coppia((s,173,108,1.01),(G(0,1.1,t),239,102.1,1.13),18)


# ---------- Saturn europea, secondo modello
def pad_saturn():
    q = contorno((77.5, 4.5), (64, 3.5), (47, 1), (33, 4), (20, 13),
                 (9, 29), (2, 47), (0, 62), (2, 72), (9, 79), (20, 82),
                 (29, 81), (44, 71.5), (61, 63.5), (77.5, 61), asse=77.5)
    s = guscio(q, "#393A42", 4, (77.5, 19, 47, .9))
    interno = contorno((77.5, 8), (41, 10), (21, 19), (10, 43), (17, 63),
                       (35, 73), (53, 65), (77.5, 57), asse=77.5)
    s+=P(interno,"#25262D")+C(33,39,20,N)+tasto(33,39,16,"#42434B",1.8)+cr(33,39,30,10,GOMMA)
    s+=pianeta(77.5,16,13)+LG("saturn",77.5,25,BIANCO,l=26)+pill(77.5,50,14,6,GOMMA)
    for x,y in ((98,34),(112,26),(128,22)):
        for a,b,r in ((x,y,5.1),(x+6,y+19,6.3)):
            s+=C(a,b,r+1.35,N)+tasto(a,b,r,GOMMA,1.3)
    return s


def pianeta(x,y,l):
    return LG("pianeta",x,y,{"#888888":GRIGIO,"*":BIANCO},l=l)


def saturn():
    c="#3C3D45"
    s=scat(260,188,c,12,10)+R(74,5,112,20,N,4)+R(86,10,88,7,GOMMA,2)
    s+=TR("M1 49H27V106Q27 134 61 134H199Q233 134 233 106V49H259",scuro(c,.45),2)
    s+=R(51,29,158,105,N,38)+R(53,30,154,101,"#474851",36)
    s+=P("M60 69Q130 49 200 69Q130 62 60 69Z",N)+pianeta(130,46,24)+LG("saturn",130,85,BIANCO,l=88)
    s+=P("M0 164H260V190Q225 181 174 194H86Q35 181 0 190Z","#292A31")+LG("sega",130,174,BIANCO,l=33)+estruso(lambda f:R(113,143,34,10,f,2),GOMMA,2.5)
    for x in (61,199): s+=C(x,146,12,N)+tasto(x,146,10,GOMMA,1.5)
    for x in (104,156): s+=R(x-17,183,34,11,N,3)+R(x-12,186,24,3,GRIGIO,1)
    return coppia((s+C(86,148,2.4,LIME),260,198,.8),(pad_saturn(),155,86,1.04))
