"""Le due conchiglie aperte e la Vita. Misure in millimetri."""
from .marchi import L as LG
from .maggiori import logo_ps
from .segni import *


def doppio_schermo(tre):
    x=67 if tre else 66.5
    w=2*x
    c="#2C99AD" if tre else BIANCO
    b="#1C7187" if tre else ARGENTO
    f="#196A84" if tre else "#D0D0D3"
    inchiostro="#CDECF0" if tre else GRIGIO
    # Due gusci da circa 74 con 9 mm di cerniera comune. L'asse passa per entrambi i vetri.
    s=corpo(lambda col:R(0,0,w,69,col,6),c,3)+corpo(lambda col:R(0,70,w,69,col,6),c,3)
    s+=R(1.5,1.5,w-3,65,N if tre else LATTE,5)
    s+=vetro(x,34,76.8 if tre else 61.4,46.08,"#8DA7B2",K if tre else ARGENTO,2)
    s+=vetro(x,104,61.4,46.08,"#A7BBC1",b,2)
    s+=R(0,66,w,10,scuro(c,.34),4)+R(0,66,w,8,chiaro(c,.15),3)
    for i in (-1,1):
        a=x+i*(x-15)
        s+=R(a-.6,66,1.2,8,b)
        if tre:
            s+=C(a,34,.76,GOMMA)+punti(a-3,34,2,1,6,0,.76,GOMMA)+punti(a,31,1,2,0,6,.76,GOMMA)
        else:
            s+=punti(a-5,31.5,3,2,5,5,.95,GOMMA)
            for y in (8,60): s+=R(a-2,y-2,4,4,c,1)
    s+=rombo(w-16,95,8.4,3.8,f,inchiostro)
    if tre:
        s+=C(x,6,2.2,GOMMA)+C(x,6,1,CIELO)+R(w-5,30,2,18,GOMMA,1)+pill(w-4,38,7,3,ARGENTO)+R(w-12,44,4,1.5,VERDE)
        s+=leva(16,91,8.6,ARGENTO,b,1.6)+cr(16,116,17.4,6,f)
        s+=cornice(x-34,78,68,59,b,.9,1.5)+casa(x,133,2.8,inchiostro)
        for i,t in ((-1,"SELECT"),(1,"START")): s+=T(x+i*21,134,t,3.6,inchiostro)
        s+=R(w-15,138,4,2,AZZURRO,1)+R(w-29,123,7,6,b,1)+simbolo_power(w-25.5,126,1.9,inchiostro)+C(x,140.5,1.35,N)
    else:
        s+=R(x-28,137,56,2,ARGENTO,1)+cr(16,95,19,6.6,f)+R(x-.7,68,1.4,4,GOMMA,.7)
        for i,t in enumerate(("START","SELECT")):
            y=120+i*8
            s+=C(w-24,y,2.6,ARGENTO)+tasto(w-24,y,2,LATTE,.7)+T(w-20,y+1,t,3.4,GRIGIO,"start")
        s+=R(w-10,66,2,8,VERDE)+R(w-7,66,2,8,ARGENTO)
    return G(150-x*1.83,150-71*1.83,s,1.83)


def nds(): return doppio_schermo(False)
def n3ds(): return doppio_schermo(True)


def psvita():
    # PCH-1000, quote in millimetri dalla foto di fronte: guscio 182 × 83,5, estremità quasi ellittiche.
    c="#292A32"
    q = contorno((91, 0), (47, 0), (29, 1.3), (17, 5), (7, 14), (2, 25),
                 (0, 40.5), (2, 56), (7, 67), (17, 76), (29, 79.7),
                 (47, 81), (91, 81), asse=91)
    s = guscio(q, ARGENTO, 2, (91, 12, 34, 1.2))
    s += '<g transform="translate(1 1) scale(.989 .975)">'+P(q, c)+'</g>'
    for m in ("",'transform="translate(182 0) scale(-1 1)"'):
        t=P("M11 71Q18 79 34 80C29 76 29 73 22 72Z",ARGENTO)
        t+=P("M17 73C24 73 27 74 29 78Q22 77 17 73Z",N)
        s+=f'<g {m}>{t}</g>'
    s+=vetro(91,37.4,110.4,62.1,"#688E9D",N,2)+LG("psvita",91,74.6,BIANCO,l=21)
    s+=LG("sony",24.5,12.4,ARGENTO,l=13)+C(155,15.4,1.9,GOMMA)+C(155,15.4,1,GRIGIO)
    for x,i in ((17.2,1),(164.8,-1)):
        s+=C(x,28,12.4,N)+leva(x+5*i,49.6,6.3,GOMMA,N,1.6,"#6B6C75")
        s+=punti(x-10*i-2.8,49.6,3,2,2.8,2.8,.95,N)
    s+=cr(17.2,28,20,7,GOMMA)+simboli_ps(164.8,28,7.9,3.8,GOMMA,.7,.55)
    s+=pill(20,65.4,12.6,6.2,N)+G(20,64.9,logo_ps(ARGENTO),.25)
    s+=pill(157.4,65.4,7.2,3.9,GOMMA)+pill(167.2,65.4,7.2,3.9,GOMMA)
    return G(150-91*1.5,150-41.15*1.5,s,1.5)
