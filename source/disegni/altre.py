"""Le altre console da casa, il cabinato e i computer. Tela 300 × 300."""
from .atari2600 import a2600
from .maggiori import pad_md
from .marchi import L as LG
from .pixel import avventura, freccia, sparatutto
from .segni import *


# ---------- Famicom Disk System
def famiglia_fc(disco):
    c="#E6E1D6"; r="#A3202F"; o="#C9A45C"; n="#2B2A30"
    s="".join(corpo(lambda f:R(x,12,15,150,f,3),r,5)+R(x+(3 if x<0 else 8),20,4,134,o,1) for x in (-10,145))
    s+=scat(150,218,c,5,7)
    if disco:
        s+=scat(134,100,n,3,4,8,-8)+righe(22,8,106,5,6,2.4,"#17171B")+LG("nintendo",75,50,"#D9D6D0",l=62)+LG("disksystem",75,65,"#D9D6D0",l=70)
    else:
        s+=righe(26,32,98,6,6,2.4,scuro(c,.18))+R(13,77,124,20,r,2)+R(21,83,108,5,scuro(r,.35))
    s+=P("M44 114H106L100 150H50Z",scuro(r,.35))+P("M44 111H106L101 146H49Z",r)+R(16,132,17,15,r,1.6)+R(117,132,17,15,r,1.6)
    s+=R(0,172,150,24,r)+LG("famicom",75,182,"#EBD9A8",l=122)+R(0,192,150,1.2,"#EBD9A8")
    return s


def fds():
    r="#A3202F"; n="#2B2A30"
    s=famiglia_fc(True)
    d=scat(150,72,r,4,6)+R(6,8,138,56,n,2)+righe(6,12,20,9,5.6,2.2,"#17171B")+R(34,16,100,9,"#0B0B0D",1)+R(64,16,40,5,"#4A4A52",1)
    d+=R(94,34,24,10,"#4A4A52",1.4)+R(98,36,16,6,GIALLO,1)+LG("nintendo",34,40,"#D9D6D0",l=50,ancora="start")+R(34,52,30,2,ROSSO)
    return sopra(150,24,s,.8)+sopra(150,216,d,.8)

# ---------- SG-1000
def leva_sg():
    g="#7C7B7A"; s=R(-5,5,9,46,scuro(ARANCIO,.35),2)+R(-5,3,9,46,"#DB4F28",2)+R(51,5,9,46,scuro(ARANCIO,.35),2)+R(51,3,9,46,"#DB4F28",2)
    s+=corpo(lambda f:P("M4 0H51Q55 0 55 4L54 132Q54 136 50 136H5Q1 136 1 132L0 4Q0 0 4 0Z",f),g,5)+R(4,3,47,9.4,K,1)+LG("sega",27.5,7.7,"#58B4DC",h=7)+R(4,12.4,47,3,"#E6E1D6")
    return s+C(27.5,55,18,scuro(g,.2))+C(27.5,55,13,scuro(g,.45))+C(27.5,55,8.6,"#17171B")+P("M22 51.4V58.6L-6 61Q-9 61.4 -11 61.4Q-17 61.4 -17 55T-11 48.6Q-9 48.6 -6 49Z","#3A3A41")+P("M-6 49V61Q-9 61.4 -11 61.4Q-17 61.4 -17 55T-11 48.6Q-9 48.6 -6 49Z","#55565E")
def sg1000():
    c="#E3E0D8"; b="#2458A6"; s=scat(300,166,c,16,8)+R(88,0,124,54,"#7C7B7A",2)+R(102,15,96,24,"#4A4A50",1.6)+R(106,21,88,12,"#1B1B1F",1)
    for x in (16,222): s+=R(x,17,62,34,scuro(c,.14),1)+righe(x+3,20.3,56,5,6,3.4,c)
    s+=P("M8 60H292L298 120H2Z",b)+P("M11 63H289L291.6 90H8.4Z","#F6F4EE")+P("M8.4 90H291.6L292.2 97H7.8Z","#D2552E")+""
    s+=LG("sega",150,76.6,b,h=20)+LG("sg1000",22,108.4,"#EE6A4A",l=76,ancora="start")+T(112,113,"Computer Video Game",13,"#F6F4EE","start",500,sp=.01)
    s+=R(218,130,28,16,scuro(ROSSO,.45),2)+R(218,127,28,15,ROSSO,2)+R(140,131,8,2.4,K,1)
    return sopra(300,28,s,.82)+G(217,208,f'<g transform="rotate(90)">{leva_sg()}</g>',1.04)

# ---------- Master System
def pad_ms():
    s = scat(135, 56, "#303138", 3, 5) + R(7, 2, 50, 52, N, 1) + R(56, 18, 77, 32, N)
    s += cornice(10, 6, 44, 44, ROSSO, .7, 2) + R(16, 3, 32, 6, N) + T(32, 7.5, "CONTROL PAD", 4, BIANCO)
    s += R(12, 9, 40, 39, "#72737D") + TR("M12 9L52 48M12 48L52 9", N, 1.2)
    alto = 1.6                                       # quanto la faccia si alza dalla base, che sta al centro della sede
    s += R(14, 10.5, 36, 36, N, 13) + estruso(lambda f: R(16, 12.5, 32, 32, f, 11), GOMMA, alto)
    s += G(32, 28.5-alto, C(0, 0, 5.4, K) + "".join(f'<g transform="rotate({a})">{R(-.7, -13.1, 1.4, 5, ARGENTO, .7)}</g>' for a in range(0, 360, 90)))
    s += colonne(59, 25, 22, 10, 2.2, .8, GOMMA) + R(58, 31, 22, 10, N) + LG("sega", 69, 36, BIANCO, l=19)
    for x, nome in ((92, "1   START"), (116, "2")):
        s += R(x-11, 20, 22, 4.5, ROSSO) + T(x, 23.6, nome, 3.8, LATTE)
        s += R(x-11, 26, 22, 22, "#72737D") + C(x, 37, 9.4, N) + tasto(x, 37, 7.6, GOMMA, 1.1)
    return s


def schema_ms():
    """Serigrafia del Power Base, in coordinate locali sul pannello da 132 × 60."""
    s = TR("M30 10H12V31H26M19 31V46H40M65 31H94M70 17V31M85 40V31", BIANCO, .95)
    for x, y, verso in ((25, 31, 0), (93, 31, 0), (70, 30, 90), (85, 32, -90)):
        s += G(x, y, f'<g transform="rotate({verso})">{P("M-3 -1.6L0 0L-3 1.6Z", BIANCO)}</g>')
    for x, y, testo in ((28, 10, "CARTRIDGE"), (52, 46, "CARD")):
        s += R(x-12, y-3, 24, 6, BIANCO) + T(x, y+1.4, testo, 4, K)
    for x, y, testo in ((70, 11, "CONTROL 1"), (85, 46, "CONTROL 2"), (106, 31, "TV SYSTEM")):
        tv = testo == "TV SYSTEM"
        s += cornice(x-12, y-6, 24, 12, BIANCO, 1.6 if tv else .85, f=N if tv else "none")
        s += T(x, y+1.5, testo, 3.7, BIANCO)
    s += P("M26 19V43L65 31Z", N) + TR("M26 19V43L65 31Z", BIANCO, 1.8)
    s += T(37.5, 32.4, "POWER ON", 3.6, BIANCO) + P("M48 28L57 31L48 34Z", "#45958E")
    return s + "".join(P(f"M{x} 58l3 -4h1.7l-3 4Z", N) for x in range(3, 126, 3))


def ms():
    # Power Base US. Quote rapportate a 400, vedi la nota del 30 dicembre.
    w, h = 400, 206
    guscio, bordo, fondo = "#303138", "#42434B", "#101116"
    s = R(3, 146, w-6, h-146, N, 3) + R(0, 0, w, 199, guscio, 2)
    s += P("M0 0H400L368 20H39Z", bordo) + R(39, 20, 329, 39, "#3A3B43")
    s += P("M0 0L39 20V59L0 150ZM400 0L368 20V59L400 150Z", "#25262C")
    for x in (0, w-4):
        s += righe(x, 19, 4, 28, 4.4, 2.2, fondo)
    s += "".join(R(42+6*i, 4+5*j, 3.2, 3, N) for i in range(53) for j in range(3))
    s += LG("sega", 46, 77, BIANCO, l=31, ancora="start")
    s += LG("mastersystem", 80, 78, BIANCO, l=64, ancora="start") + T(147, 80.5, "Power Base", 8, BIANCO, "start")

    # Dall'alto in basso, la sede con sportello, i pulsanti alle estremità e lo schema.
    s += R(200, 19, 134, 130, N, 1) + R(202, 21, 130, 5, GOMMA, 1)
    s += R(204, 29, 126, 27, fondo) + P("M208 38H217V35H317V38H326V55H208Z", bordo)
    s += R(201, 59, 132, 12, ROSSO) + T(264, 67, "CARTRIDGE INPUT", 6.5, LATTE)
    s += P("M294 68L298 62L302 68Z", BIANCO)
    for x, tx, bx, nome in ((204, 249, 220, "RESET"), (270, 286, 314, "PAUSE")):
        s += TR(f"M{x} 85l3 -11h60l-3 11Z", ARGENTO, .9) + T(tx, 82, nome, 6, LATTE)
        s += R(bx-12, 75, 24, 9, fondo, 1) + estruso(lambda f: R(bx-10.5, 76.5, 21, 6, f, .6), GOMMA, 2)
    s += R(201, 88, 132, 60, ROSSO) + G(201, 88, schema_ms())

    # Frontale. Il lettore della Card rientra tra le due parti del bordo.
    s += R(0, 151, w, 26, N) + R(0, 153, w, 2, ROSSO)
    s += R(0, 177, w, 22, "#24252C", 1)
    for x, testo in ((45, "POWER"), (177, "CONTROL 1"), (212, "CONTROL 2"), (352, "CARD INPUT")):
        card = testo == "CARD INPUT"
        s += cornice(x-16, 162, 32, 8, BIANCO, 1, f=ROSSO if testo == "POWER" else "none")
        s += T(x, 168, testo, 4.9, LATTE)
        s += G(x, 172, P("M-2 0H2L0 3Z", BIANCO)) if not card else P("M333 163V169L328 166Z", BIANCO)
    s += R(28, 179, 34, 20, fondo, 1) + estruso(lambda f: R(30, 181, 30, 16, f, 1), bordo, 3)
    for x in (177, 212):
        s += R(x-14, 179, 28, 17, bordo, 2) + G(x, 188, P("M-11 -6H11L9 6H-9Z", fondo))
        s += punti(x-7, 186, 5, 1, 3.5, 0, .95, ARGENTO) + punti(x-5.25, 190, 4, 1, 3.5, 0, .95, ARGENTO)
    s += R(254, 158, 64, 41, fondo) + R(257, 161, 58, 24, "#212127") + R(254, 191, 64, 6, bordo)
    scala, pad, spazio = .66, 1.28, 22
    y = (300 - h*scala - spazio - 61*pad) / 2
    return sopra(w, y, s, scala) + sopra(135, y + h*scala + spazio, pad_ms(), pad)

# ---------- Mega Drive 2, 32X, Mega-CD
def md2(sega=True):
    n="#33343B"; k="#17171B"; s=corpo(lambda f:P("M14 0H206Q212 0 213 6L220 198Q220 210 208 210H12Q0 210 0 198L7 6Q8 0 14 0Z",f),n,12)+colonne(24,3,9,43,4,2,k)+"".join(R(x,206,24,12,k,2)+punti(x+5,210.6,5,2,3.5,3.4,1,"#8E8D94") for x in (82,116))
    s+=E(110,66,95,48,scuro(n,.5))+E(110,63,95,48,"#3F4049")+E(110,62,80,37,"#2B2C32")+R(52,52,116,18,k,3)+R(58,57,104,5,"#000")
    s+=P("M34 124Q36 118 44 118H176Q184 118 186 124L196 196H24Z",chiaro(n,.05))+P("M80 121H140L143 146H77Z",k)+LG("sega",110,133.6,"#D9D6D0",l=44)
    return s+R(46,157,128,20,k,10)+pill(65,166,30,11,"#5C5D67",0,1.4)+pill(155,166,30,11,"#5C5D67",0,1.4)+"".join(R(104+i*5,161,2.4,11,ROSSO if i==1 else "#5C5D67") for i in range(3))
def sega32x():
    n="#33343B"; k="#17171B"; s=md2()
    f=lambda c:P(linea(doppia(110,(110,-22),(60,-21),(26,-15),(8,0),(1,26),(4,54),(16,74),(40,88),(72,97),(110,100))),c)
    s+=G(0,10,f("#1B1C20"))+f("#4A4B54")+P(linea(doppia(110,(110,-14),(70,-13),(44,-6),(34,10),(38,32),(52,50),(76,66),(92,72),(110,74))),"#2B2C32")
    s+=R(50,0,120,17,k,3)+R(56,5,108,5,"#000")+LG("32x",110,40,"#E8E6E0",l=66)+"".join(TR(f"M{a} {16+i*7}l{b} 3",k,2) for a,b in ((14,12),(206,-12)) for i in range(5))
    return sopra(220,40,s,.68)+G(150,241,pad_md(),.84)
def segacd():
    n="#33343B"; k="#17171B"; s=corpo(lambda f:P("M6 20H396Q402 20 402 26V170Q402 236 336 236H8Q0 236 0 228V26Q0 20 6 20Z",f),"#26272C",8)+md2()
    s+=corpo(lambda f:P("M232 -2H384Q392 -2 393 6L400 150Q400 214 336 214H226Q222 214 222 208L226 4Q227 -2 232 -2Z",f),n,7)+colonne(240,1,9,36,4,2,k)
    s+=P("M222 166Q300 176 344 164Q376 154 398 116L400 150Q400 214 336 214H226Q222 214 222 208Z","#85868E")+P("M240 16H372Q382 16 383 26L386 118Q382 150 340 160Q296 168 238 162Q230 161 230 152L232 24Q232 16 240 16Z","#26272C")+P("M242 18H370Q379 18 380 27L383 116Q379 147 338 157Q296 165 240 159Q233 158 233 151L235 25Q235 18 242 18Z","#3F4049")
    s+=LG("megacd",300,50,"#E8E6E0",l=88)+E(322,118,43,20,"#26272C",-30)+E(323,117,30,12,"#5C5D67",-30)+tasto(373,170,9,k,1.6)+R(240,192,10,5,ROSSO,2)
    return sopra(402,34,s,.62)+G(150,240,pad_md(),.82)

# ---------- Dreamcast
def pad_dc():
    c = "#E4E3DF"
    q = contorno((78, 0), (60, 3), (44, 11), (30, 25), (10, 30), (6, 34),
                 (1, 49), (0, 66), (3, 104), (8, 131), (14, 146), (20, 155),
                 (24, 157), (27, 154), (32, 137), (36, 132), (53, 128),
                 (78, 126), asse=78, spigoli=(3,))
    s = guscio(q, c, 4, (78, 8, 29, 1.4))
    s += P("M52 7Q78 -3 104 7V57A26 26 0 0 1 52 57Z", scuro(c,.1))
    s += R(57.6,27,40.8,32,"#8E8D92",4)+R(61.6,30.6,32.8,24.8,"#2C6E70",1)
    s += LG("spirale",78,13,ARANCIO,h=13)
    s += C(20,51,13,scuro(c,.22))+tasto(20,51,10,"#C4C3C4",1)+A(20,50,5.4,"#9C9BA0",1)
    s += cr(33,86,23,8,"#C4C3C4",1.8)
    for x, y, f in ((0,-13,VERDE),(0,13,ROSSO),(-13,0,GIALLO),(13,0,BLU)):
        s += tasto(129+x,65+y,5.8,f,1.4)
    return s + P("M78 108L85 119H71Z","#A9A8AC")


def dc():
    c="#E4E3DF"; d=scuro(c,.22); f=lambda c:P("M12 0H178Q184 0 184 6L190 150Q190 190 160 190H30Q0 190 0 150L6 6Q6 0 12 0Z",c)
    s=P("M0 140V178Q0 214 30 214H160Q190 214 190 178V140Z",scuro(c,.3))+f(c)+TR("M12 2L27 36M178 2L163 36",d,1.6)+C(95,89,80.6,d)+C(95,88,79.4,chiaro(c,.25))
    s+=LG("spirale",95,54,ARANCIO,h=28)+LG("dreamcast",95,82,"#6B6C73",l=66)+P("M77 138H113L95 180Z",d)+P("M78.6 138H111.4L99 167H91Z",ARANCIO if 0 else "#C4C3C4")+tasto(17,166,9,"#D2D1CF",1.6)+tasto(170,164,12,"#D2D1CF",1.6)
    s+="".join(R(x,194,21,14,"#55565E",3)+R(x+4,198,13,6,k_,1) for x,k_ in ((35,K),(68,K),(101,K),(134,K)))
    return sopra(190,20,s,.69)+sopra(156,184,pad_dc(),.64)

# ---------- PC Engine
def pad_pce():
    c="#E4E1D8"; g="#4A4B54"; r=ROSSO; q = contorno((66, 0), (47, 0), (46, 3), (10, 6), (4, 6.7), (1, 8), (0, 11),
                 (0, 56), (5, 60), (66, 60), asse=66, spigoli=(1, 2))
    s=guscio(q,c,3)+P("M14 9H39Q43 9 43 13Q43 39 66 39Q89 39 89 13Q89 9 93 9H119Q123 9 123 13V49Q123 53 119 53H40Q36 53 34 50Q30 55 24 55Q12 55 10 44V13Q10 9 14 9Z",g)
    s+=corpo(lambda f:P("M47 0H85V14Q85 35 66 35T47 14Z",f),c,1.6)+C(25,38,16.6,r)+C(25,38,14.6,"#26272B")+C(25,38,12.6,"#77787F")+cr(25,38,21,7,"#C4C2BC",1)
    s+=T(14.6,19.6,"NEC",7.4,"#EE5A4C","start",700)+pill(61,46,11,4.6,c,0,.6)+pill(78,46,11,4.6,c,0,.6)+R(93,31,28,15,r,7.5)+"".join(P(f"M{x-4} 27.6V20.6L{x} 17L{x+4} 20.6V27.6Z",r)+T(x,26.4,t,6.4,"#E4E1D8",p=700)+C(x,38.5,6.2,"#26272B")+tasto(x,38.5,5,"#A9A7A3",.9) for x,t in ((100.4,"II"),(113.6,"I")))
    return s
def corpo_pce():
    c="#E4E1D8"; d=scuro(c,.2); s=R(14,124,25,17,scuro(VERDE,.35),2)+scat(140,130,c,6,8)+R(14,122,25,12,VERDE,2)+colonne(20,124,8,4,4,1.4,scuro(VERDE,.35))
    s+=P("M42 46H98Q102 46 102 50V130H38V50Q38 46 42 46Z",scuro(c,.1))+R(43,54,54,8,"#26272B",1)+P("M52 130V104Q52 86 70 86T88 104V130Z",chiaro(c,.3))+"".join(righe(x,68,22,5,5,2,d) for x in (6,112))
    return s+LG("pce",70,27,ROSSO,l=64)
def pce(): return sopra(140,28,corpo_pce(),1.04)+sopra(132,188,pad_pce(),1.34)
def pcecd():
    c="#E4E1D8"; d=scuro(c,.2); n="#34343A"; s=corpo(lambda f:P("M4 30H282V196Q282 200 278 200H196L186 206H86L76 200H4Q0 200 0 196V34Z",f),scuro(c,.12),6)
    s+=scat(286,44,n,3,4,-2,0)+R(98,6,76,34,"#45464E",2)+LG("cdrom2",268,24,"#C9C7C2",l=64,ancora="end")+scat(136,138,c,4,6,2,50)+C(74,112,57,d)+C(74,111,56,c)
    s+=P("M20 104Q74 88 128 104Q112 148 74 148T20 104Z","#1B1C20")+TR("M44 116Q56 134 74 134T104 116","#55565E",2)+TR("M57 114Q63 123 74 123T91 114","#55565E",2)+LG("cdrom2",74,80,"#8E8C89",l=62)+tasto(17,164,7,"#34343A",1.4)+righe(98,172,30,2,6,2.4,d)
    return sopra(282,26,s+G(142,50,corpo_pce(),1.0),.9)+sopra(132,226,pad_pce(),1)

# ---------- Atari
def pad_7800():                                      # il pad europeo: croce e tasti sulla stessa riga
    n="#3A3B42"; s=scat(148,62,n,5,5)+P("M4 3H92L36 59H4Z",scuro(n,.18))+C(27,31,22,"#17171B")+C(27,31,20.6,"#8E8F96")+crociera(27,31,29,10,"#C4C3C6",1)
    return s+tasto(88,31,10.4,"#DB4527",1.6)+tasto(121,31,10.4,"#DB4527",1.6)+LG("fujiatari",104.5,11.4,"#C9C8C6",h=8.4)
def corpo_7800():
    n="#33343A"; k="#17171B"; g="#C9C8C6"; s=scat(312,232,n,8,9)+colonne(36,4,10,49,5,2.6,k)+R(104,34,104,38,k,3)+R(112,42,88,18,"#000",2)+R(0,80,312,56,g)+R(0,134,312,2.4,scuro(g,.3))
    v=("#D9A12E","#D2552E","#B03A5B","#5B4A8E","#2F6FA8","#2F8F5B"); s+="".join(R(i*52,114,52.4,4,f) for i,f in enumerate(v))+LG("fujiatari",30,97.6,"#4A4B53",h=20,ancora="start")+T(30,130.4,"7800 PROSYSTEM",12.4,"#4A4B53","start",500,sp=.04)
    return s+R(0,202,312,2,k)+"".join(R(x,192,26,8,"#4A4B53",1.4) for x in (32,68,218,254))
def a7800(): return sopra(312,26,corpo_7800(),.68)+sopra(148,208,pad_7800(),1.08)

# ---------- sala giochi, PC, avventure
def arcade():                                        # 150 × 276, tutto simmetrico sull'asse x=75
    c="#EADFC4"; o=scuro(c,.2); n="#2B2C33"; k="#131318"; r="#C5452F"; a="#DD7B30"; g=GIALLO; b="#FBF3DC"
    s=R(9,266,132,10,k,1)+R(8,40,134,228,c)+R(8,40,5,228,r)+R(137,40,5,228,r)                                              # mobile e bordi dei fianchi
    s+="".join(P(f"M{75-q} 268V246A{q} {q} 0 0 1 {75+q} 246V268Z",f) for q,f in ((59,r),(51,a),(43,g),(35,c)))            # arco di strisce
    s+=R(52,221,46,42,"#8F8A80",3)+R(53.4,222.4,43.2,39.2,n,2)+"".join(R(x-7.5,227,15,18,k,2)+R(x-5,229.5,10,10,r,1.2)+R(x-1,231,2,7,b,1) for x in (64.5,85.5))+R(61,250,28,6.4,k,1.6)
    s+=P("M13 48H137V150H13Z",k)+P("M13 48H22L18 150H13ZM137 48H128L132 150H137Z","#24252C")                              # vano dello schermo con le pareti
    s+="".join(R(75+m*(29+i*5.4)-1.2,50,2.4,5,"#3A3B44",1.2) for m in (-1,1) for i in range(5))
    s+=R(29.5,58,91,82,"#3A3B44",7)+R(31.5,60,87,78,a,5.6)+R(33,61.5,84,75,"#0F1730",4.6)+'<clipPath id="vetro"><rect x="33" y="61.5" width="84" height="75" rx="4.6"/></clipPath>'+f'<g clip-path="url(#vetro)">{sparatutto().svg(42,60.9,1.2)}</g>'
    s+=R(0,0,150,46,o,5)+R(0,0,150,43,c,5)+R(6,5.5,138,32,n,3)+R(7.6,7.1,134.8,28.8,r,2)+LG("arcade",75,21.5,b,l=112)      # insegna
    s+=P("M13 146H137L152 164H-2Z",n)+R(-2,163.6,154,13,r,1.5)+R(-2,167.6,154,2.2,g)+R(-2,171.4,154,2.2,a)+P("M4 176.6H146L142 183H8Z",scuro(c,.45))   # plancia
    for x,q in ((26,ROSSO),(99,BLU)):
        s+=E(x,157.4,6.4,3.5,k)+R(x-1.5,148,3,9.6,"#C9C8C6",1.5)+tasto(x,147.6,4.9,q,1)+"".join(tasto(x+15+i*11,157-i*2.6,3.8,q,1) for i in range(2))
    return sopra(150,12,s+"".join(tasto(x,151.6,1.9,b,.8) for x in (71.5,78.5)),1)
def dos():
    c="#D8D0BC"; d=scuro(c,.22); k="#2B2C33"; v="#6FDB8C"; s=G(60,0,scat(380,280,c,14,8)+R(22,20,272,236,d,14)+R(34,32,248,212,"#0F1C15",26)+T(58,84,"C:\\&gt;",44,v,"start")+R(166,50,22,36,v)+"".join(R(58,112+i*24,w,9,"#3E8A57",2) for i,w in enumerate((150,96,176,120)))+LG("ibm",337,44,"#6B6455",l=54)+"".join(tasto(337,y,13,k,2.4) for y in (196,234)))
    s+=R(120,288,60,14,d)+R(320,288,60,14,d)+G(0,300,scat(500,142,c,6,8)+LG("ibm",24,34,"#6B6455",l=60,ancora="start")+colonne(24,66,50,14,9,4,d)+"".join(R(x,14,158,112,k,3)+R(x+12,54,134,9,"#0B0B0D",2)+R(x+58,38,42,40,"#4A4B54",3)+R(x+66,56,26,5,"#17171B",2)+C(x+20,104,4.4,ROSSO) for x in (168,332)))
    t=scat(500,118,c,8,9)
    for j in range(4): t+="".join(R(16+i*31.4,12+j*24,27,19,scuro(c,.42) if i in (0,1,14) else "#F3EFE2",3) for i in range(15) if not(j==3 and 3<i<11))
    return sopra(500,18,s+G(0,466,t+R(16+4*31.4,84,27+6*31.4,19,"#F3EFE2",3)),.445)
def scummvm():
    c="#D8D0BC"; d=scuro(c,.22)
    s=P("M66 158H134L146 176H54Z",scuro(c,.35))+R(44,174,112,9,c,4)+R(44,181,112,4,d,2)+scat(200,158,c,10,6)+R(14,12,172,128,d,10)+'<clipPath id="tubo"><rect x="22" y="20" width="156" height="112" rx="9"/></clipPath>'+f'<g clip-path="url(#tubo)">{avventura().svg(22,20,2)}{freccia(78,54)}</g>'+C(182,149,2.4,VERDE)+LG("scummvm",20,149,"#7A725F",h=10,ancora="start")
    t=corpo(lambda f:P("M22 0Q44 0 44 24V46Q44 72 22 72T0 46V24Q0 0 22 0Z",f),c,5)+R(21.1,2,1.8,24,d)+TR("M1.4 27Q22 33 42.6 27",d,1.8)
    return TR("M212 222V206Q212 196 202 196H150",scuro(c,.45),3.2)+sopra(200,22,s,1.0)+G(193,216,t,.86)
