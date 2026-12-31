"""Atari 2600 «woody» e joystick CX40 dalle loro misure in millimetri, visti di fronte e dall'alto con una prospettiva sola."""
from .marchi import L as LG
from .segni import *


class Vista:
    """Camera di fronte, inclinata di p gradi, a distanza D dal punto mira=(y, z)."""
    def __init__(s,p,D,mira): a=math.radians(p); s.c,s.s,s.D,s.m=math.cos(a),math.sin(a),D,mira
    def __call__(s,x,y,z): y-=s.m[0]; z-=s.m[1]; k=s.D/(s.D+y*s.c-z*s.s); return x*k,-(y*s.s+z*s.c)*k
    def scala(s,x,y,z): y-=s.m[0]; z-=s.m[1]; return s.D/(s.D+y*s.c-z*s.s)
def poli(p,f,r=0): return f'<path d="{linea(p)}" fill="{f}"'+(f' stroke="{f}" stroke-width="{r}" stroke-linejoin="round"' if r else "")+'/>'
N="#33343A"; SCURO="#26272C"; NERO_="#17171B"; O="#DB8038"
def console(V):
    q=lambda *p:[V(*i) for i in p]; sp=lambda p:[(-x,y,z) for x,y,z in p]; s=""
    z=lambda y:48+10*y/140                                                      # il piano a costole sale appena verso il fondo
    PL,LU,TO="#33343A","#16161A","#5D5E67"                                      # plastica, pannello lucido, facce in luce
    fuori=[(173,0,49),(161,0,20),(159,0,16),(156,0,13),(152.4,0,11.4),(148,0,11)]; dentro=[(164,0,47),(152.5,0,19)]
    s+=poli(q((173,0,49),(173,170,z(170)+1),(-173,170,z(170)+1),(-173,0,49)),NERO_,1.4)
    n=11; passo=(140-9)/n
    for k in range(n): a,b=9+passo*(k+.12),9+passo*(k+.68); s+=poli(q((-165,a,z(a)),(165,a,z(a)),(165,b,z(b)),(-165,b,z(b))),"#3D3E45",.5)
    for m in (list,sp): s+=poli(q(*m([(165,0,49),(173,0,49),(173,170,z(170)+1),(165,170,z(170)+1)])),"#4A4B53",1)
    s+=poli(q(*fuori,*sp(fuori[::-1])),PL,1.4)                                  # fronte: cornice con gli angoli raccordati, legno dentro
    s+=poli(q((-165,0,47),(165,0,47),(165,8,z(8)),(-165,8,z(8))),"#D08A50",.6)+poli(q(*dentro,*sp(dentro[::-1])),"#A9622F",.6)
    for k,l,r in ((.14,-148,30),(.31,-90,112),(.49,-157,84),(.67,-40,108),(.85,-160,-10),(.85,20,112)): u,v=V(l,0,19+28*k),V(r,0,19+28*k); s+=TR(f"M{u[0]:.1f} {u[1]:.1f}H{v[0]:.1f}","#87481F",1.2)
    x,y=V(135,0,33); s+=LG("fuji",x,y-4,"#F0EDE6",h=13.6)+LG("atari",x,y+8,"#F0EDE6",h=6.6)
    # gobba: larga quanto la console, chiude lei le sponde; sale, si stringe e finisce in un dorso stretto
    y0,z0=140,z(140); y1,z1=195,106; F=lambda x,k:(x,y0+(y1-y0)*k,z0+(z1-z0)*k)   # faccia inclinata, k da 0 a 1
    b,t=172,156; s+=poli(inviluppo(q(F(-b,0),F(b,0),F(-t,1),F(t,1),(-t+3,216,z1),(t-3,216,z1))),"#24252A",1)
    s+=poli(q(F(-t,1),F(t,1),(t-3,216,z1),(-t+3,216,z1)),TO,1)+poli(q(F(-b,0),F(b,0),F(t,1),F(-t,1)),PL,1)
    # pannello lucido: una lastra appoggiata sulla faccia, spessa 5 mm, con il filo arancio sul bordo
    c=math.hypot(y1-y0,z1-z0); ny,nz=-(z1-z0)/c,(y1-y0)/c; k0,k1=.12,.965; w=lambda k:163-11*(k-k0)/(k1-k0)
    pan=lambda u,k,h=5:(lambda P:V(P[0],P[1]+ny*h,P[2]+nz*h))(F(u*w(k0+(k1-k0)*k)/163,k0+(k1-k0)*k))   # u in mm alla base, k da 0 a 1 sulla lastra
    bordo=[pan(-163,0),pan(163,0),pan(163,1),pan(-163,1)]
    s+=poli(inviluppo(bordo+[pan(u,k,0) for u in (-163,163) for k in (0,1)]),"#08080A")+poli(bordo,LU)
    s+=f'<path d="{linea([pan(-161.4,.03),pan(161.4,.03),pan(161.4,.97),pan(-161.4,.97)])}" fill="none" stroke="{O}" stroke-width="1.7" stroke-linejoin="round"/>'
    x,y=pan(0,.82); s+=T(x,y+2.5,"VIDEO COMPUTER SYSTEM",8.4,"#F0EDE6",p=600,sp=.03)
    s+=poli([pan(-56,.10),pan(56,.10),pan(56,.64),pan(-56,.64)],"#4A4B53",3)+poli([pan(-54,.12),pan(54,.12),pan(54,.61),pan(-54,.61)],"#060607",2)+poli([pan(-46,.16),pan(46,.16),pan(46,.42),pan(-46,.42)],"#33343A",1)+poli([pan(-45,.24),pan(45,.24),pan(45,.31),pan(-45,.31)],"#0B0B0D")
    for u in (-126,-86,86,126):
        a,e=pan(u,.22),pan(u,.58); tr=lambda c,l:f'<path d="M{a[0]:.1f} {a[1]:.1f}L{e[0]:.1f} {e[1]:.1f}" stroke="{c}" stroke-width="{l}" stroke-linecap="round"/>'
        s+=tr("#4A4B53",11)+tr("#0B0B0D",8.4)
        a,e=pan(u,.42),pan(u,.56,18); s+=f'<path d="M{a[0]:.1f} {a[1]:.1f}L{e[0]:.1f} {e[1]:.1f}" stroke="#8E8D94" stroke-width="6" stroke-linecap="round"/>'+C(round(e[0],2),round(e[1],2),3.2,"#E9E7E3")
        if u<0: s+="".join(poli([pan(u-20,k),pan(u-10,k),pan(u-10,k+.09),pan(u-20,k+.09)],f) for k,f in ((.24,O),(.52,"#D2452F" if u<-100 else O)))
        else: s+="".join(poli([pan(u+10,k),pan(u+18,k),pan(u+18,k+.055),pan(u+10,k+.055)],O) for k in (.36,.48,.60))+poli([pan(u+9,.30),pan(u+19,.30),pan(u+14,.14)],O)
    return s
def cx40(V, piano="#3A3B42", fianco=SCURO, tacche=O):
    e=lambda r,z,f:"" .join([poli([V(r*math.cos(i*math.pi/30),r*math.sin(i*math.pi/30),z) for i in range(60)],f)])
    base=[(x-45,y-45) for x,y in rr(0,0,90,90,9)]; su=[V(x,y,34) for x,y in base]; giu=[V(x*1.0,y*1.0,0) for x,y in base]; mez=[V(x*1.02,y*1.02,14) for x,y in base]
    s=poli(inviluppo(giu+mez),NERO_)+poli(inviluppo(mez+su),fianco)+poli(su,piano)
    if tacche:
        s+="".join(f'<path d="M{" L".join("%.2f %.2f"%V(30*math.cos(a),30*math.sin(a),34) for a in (2*math.pi*(i+j/4*.62)/18 for j in range(5)))}" fill="none" stroke="{tacche}" stroke-width="2.2"/>' for i in range(18))
    for r,z,f in ((25,34,NERO_),(24,38,"#2B2C32"),(20,40,NERO_),(19,44,"#2B2C32"),(15,46,NERO_),(14,50,"#2B2C32"),(10,51,NERO_)): s+=e(r,z,f)
    es=lambda r,z:[V(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z) for a in range(0,360,60)]
    a,b=es(7,50),es(9,116); s+=poli(inviluppo(a+b),"#33343A",1); s+=poli([a[4],a[5],b[5],b[4]],"#4A4B53")+poli(b,"#6B6C76",1)
    t=lambda z,f:poli([V(-31+8.2*math.cos(i*math.pi/20),31+8.2*math.sin(i*math.pi/20),z) for i in range(40)],f)
    g=lambda z,r,f:poli([V(-31+r*math.cos(i*math.pi/20),31+r*math.sin(i*math.pi/20),z) for i in range(40)],f)
    return s+g(34,10,NERO_)+poli(inviluppo([V(-31+8*math.cos(i*math.pi/20),31+8*math.sin(i*math.pi/20),z) for i in range(40) for z in (34,38)]),"#8E2C18")+g(38,8,"#DB4527")
def a2600(): return G(150,120,console(Vista(25,560,(0,48))),.74)+G(150,226,cx40(Vista(30,760,(0,20))),.74)
