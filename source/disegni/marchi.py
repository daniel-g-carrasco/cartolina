"""Loghi veri (tracciati di Linear, licenza MIT, e di Wikimedia Commons) ridotti a sole forme, ricolorati e messi in riquadri misurati."""
import re, functools, pathlib, xml.etree.ElementTree as X
from .segni import png
D=pathlib.Path(__file__).resolve().parent/"loghi"; FORME=("path","polygon","polyline","rect","circle","ellipse")
SP="{http://www.w3.org/2000/svg}"
@functools.cache
def leggi(nome):
    r=X.parse(D/f"{nome}.svg").getroot(); stili={}
    for e in r.iter(SP+"style"):
        for c,b in re.findall(r"\.([\w-]+)[^{]*\{([^}]*)\}",e.text or ""): stili.setdefault(c,"") ; stili[c]+=b+";"
    v=[]
    def dentro(e,tr,ere):
        t=e.tag.replace(SP,"")
        if t in ("defs","clipPath","mask","metadata","title"): return
        s=";".join(stili.get(c,"") for c in e.get("class","").split())+";"+e.get("style","")
        p=dict(ere); 
        for k in ("fill","stroke","stroke-width","fill-rule","stroke-linejoin","stroke-linecap"):
            if e.get(k): p[k]=e.get(k)
            m=re.findall(rf"(?:^|;)\s*{k}\s*:\s*([^;]+)",s)
            if m: p[k]=m[-1].strip()
        tr=tr+([e.get("transform")] if e.get("transform") else [])
        if t in FORME: v.append((t,{k:x for k,x in e.attrib.items() if k in ("d","points","x","y","width","height","rx","ry","cx","cy","r")},tr,p))
        for f in e: dentro(f,tr,p)
    dentro(r,[],{}); vb=r.get("viewBox"); w,h=(float(re.sub(r"[a-z%]+","",r.get(k,"0") or "0")) for k in ("width","height"))
    return v,([float(i) for i in re.split(r"[ ,]+",vb.strip())] if vb else [0,0,w,h])
def forme(nome,tinta=None,solo=None):
    """tinta: colore unico, oppure {indice della forma o colore originale: colore}, None = colori suoi. solo: indici delle forme da tenere."""
    s=""
    for i,(t,at,tr,p) in enumerate(leggi(nome)[0]):
        if solo is not None and i not in solo: continue
        q=dict(p); f=q.get("fill","#000")
        if tinta:
            c=lambda x:tinta if isinstance(tinta,str) else tinta.get(i,tinta.get(x.lower(),tinta.get("*",x)))
            if f!="none": q["fill"]=c(f)
            if q.get("stroke","none")!="none": q["stroke"]=c(q["stroke"])
        o="<"+t+"".join(f' {k}="{x}"' for k,x in {**at,**q}.items())+"/>"
        for m in reversed(tr): o=f'<g transform="{m}">{o}</g>'
        s+=o
    return s
@functools.cache
def riquadro(nome,solo=None):
    x,y,w,h=leggi(nome)[1]; m=max(w,h); k=1200/(3*m)                                # misura il disegno vero, non la tela
    i=png(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="{x-m*.02} {y-m*.02} {m*1.04} {m*1.04}">{forme(nome,"#000",solo)}</svg>',3).getchannel("A").point(lambda a:255*(a>90)).getbbox(); z=m*1.04/1200
    return x-m*.02+i[0]*z,y-m*.02+i[1]*z,(i[2]-i[0])*z,(i[3]-i[1])*z
def marchio(nome,x,y,l=None,h=None,tinta=None,solo=None,ancora="middle",giro=0):
    """Mette il logo largo l (o alto h) con il centro in (x, y); ancora = start o end per appoggiarlo a un lato."""
    a,b,w,k=riquadro(nome,solo); z=l/w if l else h/k; dx={"middle":x-w*z/2,"start":x,"end":x-w*z}[ancora]
    s=f'<g transform="translate({dx-a*z:.3f} {y-k*z/2-b*z:.3f}) scale({z:.5f})">{forme(nome,tinta,solo)}</g>'
    return f'<g transform="rotate({giro} {x} {y})">{s}</g>' if giro else s
_r=lambda a,b:tuple(range(a,b+1))
LOGHI={"nintendo":("lin_nes",_r(1,9)),"entertainment":("lin_nes",_r(10,28)),"ovali":("lin_sfc",_r(26,29)),"superfamicom":("lin_sfc",_r(0,10)+(13,)),
 "gameboy":("lin_gb",None),"advance":("lin_gba",_r(5,8)),"gb di gbc":("lin_gbc",_r(5,9)),"color":("lin_gbc",_r(0,4)),"strisce":("lin_gamegear",_r(8,10)),"game":("lin_gamegear",_r(0,3)),"gear":("lin_gamegear",_r(4,7)),
 "sega":("lin_mastersystem",_r(0,8)),"mastersystem":("lin_mastersystem",_r(9,20)),"megadrive":("lin_megadrive",_r(8,31)),"32x":("lin_sega32x",(0,)),"megacd":("lin_megacd",None),
 "dreamcast":("lin_dreamcast",_r(0,7)),"spirale":("lin_dreamcast",(8,)),"sg1000":("lin_sg-1000",None),"fuji":("lin_atari2600",(5,6,7)),"atari":("lin_atari2600",_r(0,4)),"fujiatari":("lin_atari2600",_r(0,7)),
 "lynx":("lin_atarilynx",None),"psp":("lin_psp",(20,21,22)),"sony":("Sony_logo",None),"ngp":("lin_ngp",None),"ngpc":("lin_ngpc",_r(0,15)+_r(17,20)),"snk":("SNK_logo",(0,1,2)),
 "wonderswan":("lin_wonderswan",_r(0,9)),"wscolor":("lin_wonderswancolor",_r(11,15)),"pce":("lin_pcengine",None),"cdrom2":("lin_pcenginecd",None),"famicom":("lin_famicom",None),"disksystem":("lin_fds",_r(0,9)),
 "ibm":("lin_pc",None),"arcade":("lin_arcade",None),"scummvm":("lin_scummvm",None)}
LOGHI.update({
    "ps2": ("lin_ps2", None), "ps3": ("ps3_2006", None), "psvita": ("lin_psvita", None),
    "xbox": ("lin_xbox", None), "duke": ("duke", None), "xbox360": ("lin_xbox360", None),
    "gc": ("lin_gc", None), "wii": ("lin_wii", None), "wiiu": ("lin_wiiu", None),
    "joy": ("lin_switch", _r(0,2)), "switch": ("lin_switch", _r(3,16)),
    "pianeta": ("lin_saturn", _r(0,2)), "saturn": ("lin_saturn", _r(3,12)),
})


def L(n,x,y,tinta=None,l=None,h=None,ancora="middle",giro=0): f,s=LOGHI[n]; return marchio(f,x,y,l,h,tinta,s,ancora,giro)


def cubo64(x, y, h, destra, sinistra, sopra, taglio):
    """La N di quattro facce del Nintendo 64, costruita come solido: quattro pilastri e, di giro, quattro traverse in discesa.

    `destra` e `sinistra` sono le facce davanti, `sopra` le teste dei pilastri, `taglio` il filo alto delle due traverse davanti.
    """
    w, u, g = .285, .715, .42                           # lato dei pilastri, dove comincia il secondo, altezza delle traverse
    larga, sale, alta = 51.5, 19.8, 63.2
    k = h / (2 * sale + alta)
    facce = []

    def faccia(colore, *punti):                         # a cresce verso destra, b verso sinistra, z verso il basso
        q = "L".join(f"{x + k * larga * (a - b):.2f} {y - h / 2 + k * (sale * (a + b) + alta * z):.2f}" for a, b, z in punti)
        facce.append((sum(a + b for a, b, _ in punti) / len(punti), f'<path d="M{q}Z" fill="{colore}" stroke="{colore}" stroke-width="{k:.3f}" stroke-linejoin="round"/>'))

    for a in (0, u):
        for b in (0, u):
            faccia(sopra, (a, b, 0), (a + w, b, 0), (a + w, b + w, 0), (a, b + w, 0))
            faccia(destra, (a + w, b, 0), (a + w, b + w, 0), (a + w, b + w, 1), (a + w, b, 1))
            faccia(sinistra, (a, b + w, 0), (a + w, b + w, 0), (a + w, b + w, 1), (a, b + w, 1))
    for davanti, colore, filo, posto in ((1, sinistra, taglio, lambda t, m, z: (t, m, z)), (1, destra, taglio, lambda t, m, z: (m, 1 - t, z)),
                                         (w, destra, destra, lambda t, m, z: (1 - t, m, z)), (w, sinistra, sinistra, lambda t, m, z: (m, t, z))):
        faccia(filo, posto(w, davanti - w, 0), posto(u, davanti - w, 1 - g), posto(u, davanti, 1 - g), posto(w, davanti, 0))
        faccia(colore, posto(w, davanti, 0), posto(u, davanti, 1 - g), posto(u, davanti, 1), posto(w, davanti, g))
    return "".join(f for _, f in sorted(facce, key=lambda v: v[0]))


def x_guida(x, y, l, tinta):
    """La X del tasto guida di Xbox: due lame curve che si incrociano, larghe insieme `l`."""
    s = "M0 -6.2Q-4.6 -11 -9.4 -12.2Q-12 -10.4 -12.6 -8.4Q-7.6 -6.6 -3.6 -2.2Q-9.8 4.6 -11.4 11.2Q-10.4 12.6 -9 13.4Q-6.4 6.8 0 1.4"
    m = "Q6.4 6.8 9 13.4Q10.4 12.6 11.4 11.2Q9.8 4.6 3.6 -2.2Q7.6 -6.6 12.6 -8.4Q12 -10.4 9.4 -12.2Q4.6 -11 0 -6.2Z"
    return f'<g transform="translate({x} {y}) scale({l / 25.2:.4f})"><path d="{s}{m}" fill="{tinta}"/></g>'


# Tracciati monocromatici di Linear, con lo stesso nome del sistema.
LOGHI.update({nome: ("lin_" + nome, None) for nome in (
    "atari5200", "atarijaguar", "atarijaguarcd", "atarixe", "arcadia", "astrocade", "channelf",
    "colecovision", "crvision", "intellivision", "odyssey2", "videopac", "vectrex", "3do",
    "amigacd32", "cdimono1", "cdtv", "neogeo", "neogeocd", "pcfx", "supergrafx",
    "tg16", "tg-cd", "gx4000", "mark3", "multivision", "pv1000", "scv",
    "supracan", "uzebox", "vsmile", "n64dd", "satellaview", "sgb", "sufami",
    "snesna", "virtualboy", "arduboy", "gamate", "gameandwatch", "gamecom", "gmaster",
    "ngage", "pokemini", "supervision", "ps4", "xboxone",
)})
LOGHI["dadi"] = ("lin_neogeocd", _r(0, 4))
LOGHI["casio"] = ("Casio_logo", None)
LOGHI["mega"] = ("lin_megaduck", (0, 2, 3, 5))
LOGHI["duck"] = ("lin_megaduck", (1, 4, 6, 7))
LOGHI["nokia"] = ("Nokia_wordmark", None)
LOGHI["philips"] = ("Philips_logo", None)
LOGHI["panasonic"] = ("Panasonic_logo", None)
