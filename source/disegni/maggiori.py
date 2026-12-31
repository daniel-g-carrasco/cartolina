"""Game Boy, NES, Super Famicom, PlayStation, Mega Drive e Nintendo 64. Tela 300 × 300."""
from .marchi import L as LG, cubo64
from .segni import *


def gb():
    c="#D3D0C5"; s=corpo(lambda f:P("M76 22H224Q232 22 232 30V236Q232 272 196 272H76Q68 272 68 264V30Q68 22 76 22Z",f),c,6)
    s+=R(68,32,164,1.6,scuro(c,.25))+R(79,22,1.6,10,scuro(c,.25))+R(219,22,1.6,10,scuro(c,.25))
    s+=P("M84 41H216Q221 41 221 46V116Q221 140 197 140H84Q79 140 79 135V46Q79 41 84 41Z","#74737F")+"".join(R(x,46.5,w,1.7,"#A8326A")+R(x,50,w,1.7,"#3C4693") for x,w in ((87,30),(192,20)))+R(121,47.6,67,2.4,"#A9A7B0",1)
    s+=R(108,56,84,76,"#5D5C67",1)+R(110,58,80,72,"#97A63A",1)+C(91,86,2.8,"#D8483C")
    s+=LG("nintendo",79,151,"#38408C",h=7.8,ancora="start")+LG("gameboy",134,149.6,"#38408C",h=11,ancora="start")
    s+=crociera(101,196,42,14.6)+tasto(210,187,11.4,"#A3225A")+tasto(183,200,11.4,"#A3225A")+pil(130,237,21,6.6,"#96938B",-25)+pil(159,237,21,6.6,"#96938B",-25)
    return s+"".join(pil(181+i*8.6,250-i*4,27,3.6,"#6F6C66",65) for i in range(6))

def pad_nes():                                      # 1356 × 586, origine al centro; croce, comandi e tasti poggiano sulla riga y=190
    c="#D9D6D0"; g="#94928F"; n="#1C1C20"; m=64; s=corpo(lambda f:R(-678,-293,1356,586,f,20),c,34)+R(-638,-200,1276,446,K,8)
    s+=P("M-190 -200H190V-154q0 18 -18 18H-172q-18 0 -18 -18Z",g)+R(-190,-116,380,64,g,18)+R(-190,-32,380,64,g,18)+P("M-190 246H190V228q0 -18 -18 -18H-172q-18 0 -18 18Z",g)
    s+=R(-190,52,380,138,c,16)+"".join(R(x-57,97,114,48,K,24) for x in (-88,88))
    x=-638+m+136; y=190-136; s+=croce(x,y,272,120,c)+croce(x,y,244,92,n)+crociera(x,y,216,70,"#4A4A52",8)
    d=638-m-75; e=d-176
    for x in (e,d): s+=R(x-75,40,150,150,c,10)+tasto(x,115,56,ROSSO,8)
    return s+LG("nintendo",(d+e)/2,-76,ROSSO,l=290)
def nes():
    c="#D9D6D0"; s=corpo(lambda f:P("M44 86H256L245 124H55Z",f),"#8E8C8B",4)+R(40,38,220,50,c,3)+R(40,85,220,3,scuro(c,.3))
    s+=R(196,38,45,86,K)+R(196,85,45,2,"#15151A")+TR("M62 40V84H192V40",scuro(c,.25),1.4)+LG("nintendo",70,55,ROSSO,h=9.4,ancora="start")+LG("entertainment",70,68,ROSSO,l=98,ancora="start")
    s+=C(63,105,2.4,ROSSO)+"".join(R(x,98,25,14,"#5E5C5E",1.6)+R(x+1.6,99.6,21.8,9.4,"#77757A",1.2) for x in (70,100))+"".join(R(x,94,12,24,"#77757A",3)+R(x+2,96,8,20,"#15151A",2) for x in (204,221))
    return s+G(150,206,pad_nes(),.1447)

def pad_snes(usa=False):                                     # millimetri, origine al centro: ogni lobo ha un centro solo, a ±42
    c="#D9D6D0"; g="#A9A7AE"; k="#46464E"
    q = contorno((0, -30), (-42, -30), (-57, -26), (-68, -15), (-72, 0),
                 (-68, 15), (-57, 26), (-42, 30), (-31, 28), (-23, 24),
                 (-19, 23), (0, 23), asse=0)
    s=guscio(q, c, 1.5, (0, -57, -27, .85))+C(-42,0,18,scuro(c,.12))+C(-42,0,17,c)+crociera(-42,0,25,8.6,k,1)+C(42,0,25,g); d=11.6; e=d/2
    for x,y in ((-e,-e),(e,e)): s+=pil(42+x,y,d*1.4142+15.6,15.6,c,-45)
    for x,y,f in ((0,-d,BLU),(-d,0,VERDE),(d,0,ROSSO),(0,d,GIALLO)):
        if usa: f="#B4A6DB" if x+y<0 else "#7049A0"
        s+=tasto(42+x,y,5,f,1.1)
    return s+pil(-9,5,12,4.8,k,-45)+pil(5,5,12,4.8,k,-45)+LG("nintendo",-3.5,-15,"#6B6B74",l=31)
def comandi_snes(usa=False, scala=1.22):
    return G(72, 30.85, pad_snes(usa)), 144, 62.35, scala


def corpo_snes():
    c="#D9D6D0"; g="#A9A7AE"; k="#5B5A63"; s=corpo(lambda f:R(66,14,168,156,f,15),c,8)+R(80,24,140,104,scuro(g,.25),9)+R(80,23,140,103,g,9)
    s+=R(94,54,112,16,k,8)+R(104,54,1.6,16,g)+R(194,54,1.6,16,g)+LG("ovali",203,38.5,{26:VERDE,27:GIALLO,28:BLU,29:ROSSO},l=20)
    s+="".join(R(x,86,26,30,c,3)+R(x+2.4,88.4,21.2,25.2,k,2) for x in (90,184))+R(92.4,95,21.2,6,"#8D8B95",1)+R(122,88,56,28,scuro(g,.3),3)+R(122,86,56,27,"#BDBBC2",3)
    return s+LG("nintendo",90,142.6,"#5B5A63",h=6.6,ancora="start")+LG("superfamicom",90,152.6,"#5B5A63",l=74,ancora="start")+R(196,149,11,3,ROSSO,1.5)

def snes(): return corpo_snes()+G(150,232,pad_snes(),1.3)

def corni_ps(c, quarta=False):
    """Le spalle fanno parte del guscio. Sopra si vede solo il bordo di L/R."""
    if quarta:
        q = contorno((0, -24), (-36, -24), (-45, -27), (-52, -27), (-61, -22),
                     (-67, -11), (-73, 7), (-78, 33), (-79, 45), (-77, 56),
                     (-71, 64), (-62, 66), (-54, 64), (-47, 55), (-39, 35),
                     (-36, 32), (0, 32), asse=0)
        return guscio(q, c, 3, (0, -59, -40, 2))
    q = contorno((0, -23), (-32, -23), (-34, -31), (-38, -34), (-46, -35),
                 (-54, -34), (-57, -31), (-60, -21), (-67, -14), (-71, -3),
                 (-76, 26), (-77, 37), (-74, 45), (-68, 50), (-61, 51),
                 (-52, 49), (-45, 41), (-37, 24), (0, 24), asse=0, spigoli=(1, 7, 17))
    return guscio(q, c, 3.5, (0, -55, -37, 2))


def frecce_ps(f, x, y):
    return "".join(f'<path transform="translate({x} {y}) rotate({g})" d="M-5 -17H5V-9L0 -3.6L-5 -9Z" fill="{f}" stroke="{f}" stroke-width="1.4" stroke-linejoin="round"/>' for g in (0,90,180,270))


def pad_frontale(x, y, scala, tinta):
    return G(x, y, estruso(lambda f: frecce_ps(f, 0, 0), tinta, 1.8), scala)


def pad_ps(dual=0):
    """0 il primo pad grigio, senza levette; 2 e 3 i DualShock neri di PS2 e PS3. Il guscio è lo stesso per tutti."""
    c,tasti,scritta=("#373840",K,"#DDDDE0") if dual else ("#C2C0BF","#3A3A41","#4A4A50")
    s=corni_ps(c)
    for x in (-46,46): s+=C(x,0,23.8,scuro(c,.16))+C(x,0,22.6,chiaro(c,.18))
    if dual==3: s+=R(-14,-16,28,2.4,"#474854",1.2)
    s+=pad_frontale(-46,0,.84,tasti)+simboli_ps(46,0,12,5.9,tasti,1.6,.85)
    k="#191A21" if dual else tasti
    if not dual:
        # come sul guscio vero: marchio in mezzo, Select e Start sotto
        s+=LG("sony",0,-7.5,scritta,l=25)+G(0,4,logo_ps(scritta),.42)
        return s+pill(-9.5,16.5,9,5,k)+estruso(lambda f:P("M5.5 13L15.5 16.5L5.5 20Z",f),k,1.4)
    s+=LG("sony",0,-6,scritta,l=25)+pill(-12,4,9,5,k)+estruso(lambda f:P("M8 .5L18 4L8 7.5Z",f),k,1.4)
    for x in (-24,24):
        s+=corpo(lambda f:C(x,20,16,f),c,2.5)+leva(x,20,11,"#52535E",k,2.4)
    if dual==2:
        return s+pill(0,16,10,5,k)+R(-3.5,20,7,2,ROSSO,1)
    return s+tasto(0,17,6.4,k,1)+G(0,17-1,logo_ps(scritta),.41)
def logo_ps(tinta=None):
    s=P("M8.985 2.596v17.548l3.915 1.261V6.688c0-.69.304-1.151.794-.991.636.181.76.814.76 1.505v5.876c2.441 1.193 4.362-.002 4.362-3.153 0-3.237-1.126-4.675-4.438-5.827-1.307-.448-3.728-1.186-5.391-1.502Z",tinta or "#D63A2F")
    d="M13.641 18.838l6.296-2.275c.715-.258.826-.625.246-.818-.586-.192-1.637-.139-2.357.123l-4.205 1.499v-2.385l.24-.085s1.201-.42 2.913-.615c1.696-.18 3.785.029 5.437.661 1.848.601 2.041 1.472 1.576 2.072s-1.622 1.036-1.622 1.036l-8.544 3.107v-2.297Z"
    e="M1.808 18.6c-1.9-.545-2.214-1.668-1.352-2.321.801-.585 2.159-1.051 2.159-1.051l5.616-2.013v2.313L4.205 17c-.705.271-.825.632-.239.826.586.195 1.637.15 2.343-.12L8.247 17v2.074c-.12.03-.256.044-.39.073-1.939.331-3.996.196-6.038-.479Z"
    if tinta:
        return G(-12,-12,P(d,tinta)+P(e,tinta)+s)
    sf=lambda n,x1,x2,a,b:f'<linearGradient id="{n}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0"><stop offset=".35" stop-color="{a}"/><stop offset=".75" stop-color="{b}"/></linearGradient>'
    return '<g transform="translate(-12 -12)">'+sf("psa",0,8.3,"#E8B62C","#2FA08F")+sf("psb",13.6,24,"#2FA08F","#2C6FC0")+P(d,"url(#psb)")+P(e,"url(#psa)")+s+"</g>"
def ps():
    c="#C2C0BF"; d=scuro(c,.2); s=corpo(lambda f:R(50,12,200,140,f,5),c,8)+R(98,12,1.8,34,d)+R(200.2,12,1.8,34,d)+R(50,136,200,1.6,d)
    s+=C(150,75,60,scuro(c,.24))+C(150,73,59,"#CDCBCA")+LG("sony",150,35,"#5B5A60",l=34)
    s+=G(150,97,logo_ps(),1.5)
    return s+C(72,95,7.4,d)+C(72,95,6.2,"#D6D4D3")+C(72,120,13.4,d)+C(72,120,12.2,"#D6D4D3")+C(72,120,2.2,"#58B064")+C(228,120,13.4,d)+C(228,120,12.2,"#D6D4D3")+G(150,216,pad_ps(),1.14)

def pad_md():
    n="#3A3B43"; k="#17171B"; b="#676873"
    q = contorno((0, -46), (-24, -43.5), (-48, -36.5), (-65, -27),
                 (-76, -15), (-79.6, -1), (-76, 17), (-67, 32),
                 (-56, 41), (-47, 43), (-38, 40), (-32, 29), (-24, 22),
                 (-13, 18), (0, 16.5), asse=0)
    s=guscio(q, n, 4)
    s+=C(-46,-5,22,k)+C(-46,-5,15.6,"#2B2B31")+crociera(-46,-5,26,8.8,b,1.6)
    s+=f'<path d="M27 4Q40 -8.5 58 -12" fill="none" stroke="{k}" stroke-width="24" stroke-linecap="round"/>'+"".join(tasto(x,y,7.4,b,1.8) for x,y in ((27,4),(41.6,-6.2),(58,-12)))
    return s+R(23.6,-31.6,16.8,7.2,k,3.6)+pil(32,-28,14,4.4,"#D9D6D0",0)+LG("sega",-2,-27.6,"#D9D6D0",l=29)
def md():
    n="#3A3B43"; k="#17171B"; s=corpo(lambda f:P("M52 12H238L256 28V148Q256 154 250 154H50Q44 154 44 148V20Q44 12 52 12Z",f),n,8)+"".join(R(51,20+i*6.4,28,3.2,k,1.6) for i in range(10))
    s+=C(170,72,59,scuro(n,.55))+C(170,69,58,"#45464F")+A(170,69,52,"#2B2B31",1.4)+R(122,36,96,15,k,7.5)+R(130,41,80,5,"#000000",2.5)
    s+=P("M146 62H194L198 108Q170 122 142 108Z","#17171B")+T(170,86,"16-BIT",13,"#D9B14A",p=600,sp=.03)+P("M142.6 101Q170 115 197.4 101L198 108Q170 122 142 108Z","#D9D6D0")+C(170,112.6,1.8,ROSSO)
    s+=R(51,92,46,55,scuro(n,.28),3)+R(57,98,8,42,k,3)+R(55,116,12,8,"#8E8D94",2)+R(74,98,17,9,k,2)+R(76,99.6,6,5.8,ROSSO,1)+R(73,126,19,12,"#8E8D8B",2)+R(73,124,19,11,"#D9D6D0",2)
    return s+LG("megadrive",246,144,"#D0CEC9",l=66,ancora="end")+G(150,224,pad_md(),1)

def pad_n64():
    import math
    c="#C9C8C6"; g="#55565E"
    q = contorno((0, -43), (-16, -41.7), (-30, -37), (-33, -32), (-51, -30),
                 (-63, -26), (-72, -17), (-77, -4), (-80, 26), (-78, 52),
                 (-74, 61), (-66, 68), (-58, 64), (-53, 52), (-49, 37),
                 (-46, 32), (-37, 31), (-29, 32), (-24, 37), (-20, 54),
                 (-15, 80), (-10, 92), (-5, 98), (0, 100), asse=0, spigoli=(3,))
    s=guscio(q, c, 4, (0, -67, -34, 2.5))+cornice(-15,-38,30,7.4,scuro(c,.22),1,3.7)+A(-54,-10,16.6,scuro(c,.14),1)+crociera(-54,-10,25,8.8,g,1)
    s+=C(0,19,18,"#85868E")+P(linea([(13.4*math.cos((22.5+45*i)*math.pi/180),19+13.4*math.sin((22.5+45*i)*math.pi/180)) for i in range(8)]),"#45464E")+C(0,19,9,"#8E8F97")+C(0,19,7.8,"#E4E3E1")+A(0,19,4.2,"#B4B3B4",1)
    s+=tasto(0,-13,6,ROSSO,1.6)+tasto(24,-6,6,VERDE,1.4)+tasto(34,7,6,BLU,1.4)+A(54,-10,16.6,scuro(c,.14),1)
    for x,y in ((0,-9),(0,9),(-9,0),(9,0)): s+=tasto(54+x,-10+y,4.6,GIALLO,1.2)
    return s
def corpo_n64(cartuccia=True):
    c="#4C4D55"; k="#1F2024"; g="#C9C8C6"; muro="#33343A"; sp=lambda s:s+f'<g transform="matrix(-1 0 0 1 300 0)">{s}</g>'
    # i piedi: due blocchi tondi sotto gli angoli, con il tappo in luce e la fessura
    s=sp(P("M62 92Q42 98 42 120V146Q42 166 64 166H70Q91 166 91 146V104Z","#2A2B30")+P("M62 90Q42 96 42 118V122Q42 139 66 139Q91 139 91 122V100Z","#45464E")+TR("M42.6 146Q45 157 66 157Q88 157 90.6 146","#1B1C20",1.3))
    # la fascia davanti, con le prese e il pannello del logo
    s+=P("M84 110H216V154Q150 160 84 154Z",muro)+TR("M91 148.6Q150 153 209 148.6","#1F2024",1.2)
    s+=sp("".join(C(x,140,8.4,"#8E8D8D")+C(x,140,7.6,g)+P(f"M{x-4.4} 142.6V139.2a4.4 4.4 0 0 1 8.8 0V142.6Q{x+4.4} 143.6 {x+3.4} 143.6H{x-3.4}Q{x-4.4} 143.6 {x-4.4} 142.6Z",k)+"".join(C(x+d,140.2,.95,g) for d in (-2.4,0,2.4)) for x in (100.6,117.6)))
    s+=P("M129 118H171Q174.6 118 174 121.6L171 142Q170.4 145.6 167 145.6H133Q129.6 145.6 129 142L126 121.6Q125.4 118 129 118Z",k)
    # il piano di sopra: rettangolo morbido con il bordo davanti che si alza al centro
    piano="M80 32H220Q236 32 239 47L247 108Q249 129 229 130Q214 130.6 202 126Q176 115 150 115T98 126Q86 130.6 71 130Q51 129 53 108L61 47Q64 32 80 32Z"
    s+=G(0,2.6,P(piano,"#292A2F"))+P(piano,c)+TR("M58 125Q63 129 71 129Q86 129.6 98 125Q124 114 150 114T202 125Q214 129.6 229 129Q237 129 242 125","#686972",1.3)
    # il logo, sotto il bordo
    s+=cubo64(150,133.4,22,"#2F4FB5",VERDE,GIALLO,ROSSO)
    # cartuccia nella sua vasca, con le feritoie
    s+=P("M92 58H208Q209 78 192 82.6Q150 90 108 82.6Q91 78 92 58Z","#3A3B42")+"".join(f'<path d="M{106.6+i*8} {77.4+2.6*(1-((i-5.5)/5.5)**2):.1f}h3.6l-1 5h-3.6Z" fill="{k}"/>' for i in range(12))+R(98,60,104,10,k,4)
    if cartuccia: s+=P("M104 67V24Q104 14 113 13Q150 5 187 13Q196 14 196 24V67Z",g)+P("M104 67V62H196V67Z",scuro(g,.3))+TR("M119 12V62M181 12V62",scuro(g,.28),1.4)+P("M124 58V21Q150 14.6 176 21V58Z",scuro(g,.1))
    # sportello della memoria e i due comandi
    s+=P("M129 89H171Q174.4 89 174.8 92L176 107Q176.2 110 173 110H127Q123.8 110 124 107L125.2 92Q125.6 89 129 89Z",scuro(c,.4))+P("M130 90.2H170Q173.2 90.2 173.6 93L174.8 106.4Q175 109 172 109H128Q125 109 125.2 106.4L126.4 93Q126.8 90.2 130 90.2Z",chiaro(c,.05))+R(143,90.8,14,3.4,k,1.6)
    for x,h in ((84,11),(216,17)): s+=R(x-8,90,16,23,"#2B2C31",8)+R(x-6,92.4+(3 if h>12 else 0),12,h,"#7F808A",5.5)
    return s

def n64(): return corpo_n64()+G(150,211,pad_n64(),.775)
