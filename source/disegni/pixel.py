"""Disegni a pixel per gli schermi: una griglia di colori che diventa rettangoli."""
LETTERE=dict(A=".XX.X..XXXXXX..XX..X",E="XXXXX...XXX.X...XXXX",H="X..XX..XXXXXX..XX..X",K="X..XX.X.XX..X.X.X..X",L="X...X...X...X...XXXX",N="X..XXX.XX.XXX..XX..X",O=".XX.X..XX..XX..X.XX.",P="XXX.X..XXXX.X...X...",S=".XXXX....XX....XXXX.",T="XXX..X...X...X...X..",U="X..XX..XX..XX..X.XX.")
FRECCIA="""X
XX
X.X
X..X
X...X
X....X
X.....X
X......X
X.......X
X........X
X.........X
X......XXXXX
X...X..X
X..XX..X
X.X  X..X
XX   X..X
X     X..X
      X..X
       XX""".split("\n")
class Tela:
    def __init__(s,l,h,c): s.l,s.h,s.g=l,h,[[c]*l for _ in range(h)]
    def p(s,x,y,c):
        if c and 0<=x<s.l and 0<=y<s.h: s.g[y][x]=c
    def r(s,x0,y0,x1,y1,c): [s.p(x,y,c) for y in range(y0,y1+1) for x in range(x0,x1+1)]      # estremi compresi
    def disco(s,cx,cy,r,c): [s.p(x,y,c) for y in range(s.h) for x in range(s.l) if (x-cx)**2+(y-cy)**2<=r*r+r*.6]
    def figura(s,x,y,d,c): [s.p(x+i,y+j,c) for j,r in enumerate(d.split()) for i,v in enumerate(r) if v=="X"]
    def testo(s,x,y,t,c):
        for k,ch in enumerate(t): [s.p(x+k*5+i%4,y+i//4,c) for i,v in enumerate(LETTERE[ch]) if v=="X"]
    def svg(s,x,y,k):                                       # strisce dello stesso colore, sbordate di un soffio sotto la successiva
        o=[]
        for j,riga in enumerate(s.g):
            i=0
            while i<s.l:
                f=i
                while f<s.l and riga[f]==riga[i]: f+=1
                if riga[i]: o.append(f'<rect x="{x+i*k:g}" y="{y+j*k:g}" width="{(f-i)*k+.2:g}" height="{k+.2:g}" fill="{riga[i]}"/>')
                i=f
        return "".join(o)
def freccia(x,y,k=1,nero="#101018",bianco="#FFFFFF"):       # la freccia di sistema, pixel per pixel
    t=Tela(12,19,None); [t.p(i,j,{"X":nero,".":bianco}.get(c)) for j,r in enumerate(FRECCIA) for i,c in enumerate(r)]; return t.svg(x,y,k)
def avventura():                                            # 78 × 56: veliero nella notte e i verbi sotto
    A,B,D,M,N,V="#1B2550","#273873","#3B5596","#1D5470","#17425A","#3B8299"; L="#F5E6AE"; t=Tela(78,56,A)
    t.r(0,11,77,20,B); t.r(0,21,77,29,D);
    for x,y in ((5,4),(29,3),(33,12),(26,8),(4,17),(71,5),(75,15),(41,6)): t.p(x,y,L)
    t.disco(16,11,6.4,L); [t.p(x,y,"#DCC98C") for x,y in ((13,9),(14,9),(13,10),(18,13),(19,13),(18,14),(17,7))]
    t.r(0,30,77,35,M); t.r(0,36,77,40,N)
    for x,y,l in ((12,31,9),(14,33,5),(11,35,8),(15,37,4)): t.r(x,y,x+l-1,y,L)
    ox,oy=34,2; r=lambda x0,x1,y,c,y1=None: t.r(ox+x0,oy+y,ox+x1,oy+(y if y1 is None else y1),c)
    legno,scuro,oro,vela,ombra="#7C4527","#4C2817","#D9A441","#F2E8CC","#CDBD93"
    for x,y in ((9,7),(19,2),(29,6)): r(x,x,y,scuro,25)      # alberi, vele gonfie verso prua, bandiera
    for x0,x1,y0,y1 in ((5,11,9,13),(4,12,15,21),(14,22,5,11),(13,23,13,21),(26,31,8,12),(25,33,14,21)):
        for y in range(y0,y1+1): g=0 if y in (y0,y1) else 1; r(x0+g,x1+g,y,vela); r(x0+g,x0+g+1,y,ombra)
        r(x0,x1,y0-1,scuro)
    r(20,24,1,"#C5452F",2); r(20,23,3,"#C5452F")
    for i in range(6): t.p(ox+35+i,oy+24-(i+1)//2,scuro)     # bompresso
    for y,x0,x1 in ((22,1,8),(23,1,9),(24,1,11),(25,1,36),(26,2,36),(27,2,35),(28,3,34),(29,4,33),(30,5,32)): r(x0,x1,y,legno if y<29 else scuro)
    r(30,35,24,legno); r(1,36,25,oro); r(1,9,22,oro)
    for x in (3,6): r(x,x+1,23,oro,24)
    for x in (12,17,22,27): r(x,x+1,27,"#23130C")
    for x,y,l in ((36,32,5),(43,33,12),(60,33,9),(68,31,6),(28,34,5),(48,37,9),(64,38,7),(30,39,8),(3,33,5),(5,39,6)): t.r(x,y,x+l-1,y,V)
    t.r(0,40,77,55,"#0D0D14")
    for i,v in enumerate(("OPEN","LOOK","USE","PUSH","PULL","TALK")): t.testo(6+i%3*23,42+i//3*7,v,L if v=="LOOK" else "#58B774")
    return t
ALIENI=("..X...X.. ...XXX... ..XXXXX.. .XX.X.XX. XXXXXXXXX X.X...X.X ..XX.XX..","...XXX... .XXXXXXX. XX..X..XX XXXXXXXXX ..XX.XX.. .X..X..X. X.......X")
NAVE="....X.... ....X.... ...XXX... ...XXX... .X.XXX.X. XXXXXXXXX XX.XXX.XX"
def alieno(n,c):                                            # uno dei due alieni, da solo
    t=Tela(9,7,None); t.figura(0,0,ALIENI[n],c); return t
def sparatutto():                                           # 55 × 64: schermo verticale, tutto simmetrico sulla colonna 27
    t=Tela(55,64,"#0F1730"); f=t.figura
    for x,y in ((12,38),(49,35),(41,41),(6,47),(51,50),(22,36),(33,45),(17,52),(38,57),(4,60)): t.p(x,y,"#7C8AB8")
    for j,(d,c) in enumerate(((1,"#E0503C"),(0,"#EDBE3A"),(1,"#6CC0C8"))):
        for i in range(4): f(4+i*13-1+(i>1),5+j*9,ALIENI[d],c)
    t.r(27,36,27,39,"#F6F0DC"); t.r(27,43,27,46,"#F6F0DC"); f(23,53,NAVE,"#F6F0DC"); t.r(27,56,27,58,"#E0503C")
    return t
