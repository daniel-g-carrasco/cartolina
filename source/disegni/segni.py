"""Colori, forme piatte e pezzi comuni a tutti i disegni del tema «Catalogo» (SVG), e la loro resa in immagine."""
import atexit
import functools
import html
import math
import os
import tempfile
from pathlib import Path

INCHIOSTRO = "#1B1830"
CARTA, CHIARA, NERO = "#EFE4CB", "#FAF4E4", "#2B2622"
K = "#2B2A30"
SENAPE, MATTONE, PETROLIO, NOTTE, OLIVA, PRUGNA, CIELO = "#DDA62B", "#C5452F", "#1F706C", "#2B3A63", "#7F8A3C", "#74406A", "#86B2C2"
ROSSO, GIALLO, VERDE, BLU, ARANCIO = "#CE3B30", "#E3B52E", "#2F8F5B", "#3D5BB0", "#DD7B30"
N, GOMMA, ARGENTO = "#17181E", "#50515C", "#BCBDC4"
BIANCO, LATTE, GRIGIO = "#E8E7E2", "#FAF9F4", "#8C8D97"
AZZURRO, LIME = "#32A9CF", "#92C739"


# ---------- colori e geometria
def rgb(c): return [int(c[i:i + 2], 16) for i in (1, 3, 5)]
def misto(a, b, t): return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(rgb(a), rgb(b)))
def scuro(c, t): return misto(c, INCHIOSTRO, max(0, min(1, t)))
def chiaro(c, t): return misto(c, "#FFFFFF", max(0, min(1, t)))


def rr(x, y, w, h, r=0):
    raggi = r if isinstance(r, (tuple, list)) else (r,) * 4
    centri = ((x + raggi[0], y + raggi[0], 180), (x + w - raggi[1], y + raggi[1], 270),
              (x + w - raggi[2], y + h - raggi[2], 0), (x + raggi[3], y + h - raggi[3], 90))
    p = []
    for (cx, cy, a), q in zip(centri, raggi):
        n = max(5, int(q ** .5 * 3)) if q >= .3 else 0
        p += [(cx + q * math.cos(math.radians(a + 90 * i / (n or 1))), cy + q * math.sin(math.radians(a + 90 * i / (n or 1)))) for i in range(n + 1)]
    return p

def ce(cx, cy, r, ry=None):
    n = max(28, int(r * 1.8))
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]

def curva(q, passo=7, teso=.5):
    """Una linea chiusa e morbida che passa per tutti i punti (Catmull-Rom)."""
    n, r = len(q), []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        for j in range(passo):
            t = j / passo; h1, h2, h3, h4 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
            r.append(tuple(h1 * b[k] + h2 * (c[k] - a[k]) * teso + h3 * c[k] + h4 * (d[k] - b[k]) * teso for k in (0, 1)))
    return orario(r)

def doppia(asse, *q):
    """Mezzo profilo, dal centro in alto al centro in basso, ripetuto allo specchio attorno a x = asse."""
    return curva([*q, *((2 * asse - x, y) for x, y in reversed(q) if abs(x - asse) > .01)])


def contorno(*punti, asse=None, spigoli=()):
    """Cubiche SVG per il profilo misurato. Per un mezzo profilo gli estremi sono sull'asse.

    La tangente è la bisettrice delle direzioni unitarie, indipendente dalla
    distanza tra i campioni. Ogni maniglia è proporzionata alla propria corda.
    Solo negli spigoli (indici da zero) le due direzioni sono indipendenti.
    """
    p = [complex(x, y) for x, y in punti]
    angoli = set(spigoli)
    if asse is not None:
        if p[0].real != asse or p[-1].real != asse:
            raise ValueError("Il mezzo profilo deve iniziare e finire sull’asse")
        p.extend(2*asse-z.conjugate() for z in p[-2:0:-1])
        angoli.update((-i) % len(p) for i in spigoli)

    corde = [b-a for a, b in zip(p, p[1:]+p[:1])]
    versi = [z/abs(z) for z in corde]
    tangenti = []
    for i, v in enumerate(versi):
        u = versi[i-1]
        # I tratti rettilinei orizzontali e verticali restano esatti.
        t = u+v
        if not u.real or not u.imag:
            t = u
        elif not v.real or not v.imag:
            t = v
        tangenti.append(t/abs(t) if i not in angoli else None)

    def xy(z):
        return f"{z.real:.4f} {z.imag:.4f}"

    d = "M"+xy(p[0])
    for i, corda in enumerate(corde):
        j = (i+1) % len(p)
        h = abs(corda)/3
        a = p[i] + h*(tangenti[i] or versi[i])
        b = p[j] - h*(tangenti[j] or versi[i])
        d += f"C{xy(a)} {xy(b)} {xy(p[j])}"
    return d+"Z"


def sagoma(w, h, sopra, sotto=None):
    """Un guscio con gli angoli regolari, senza punti messi a mano: ogni angolo è (larghezza, altezza, ordine) di una
    superellisse, 2 per l'ellisse e di più per un angolo più pieno. Le misure si prendono da una foto di fronte."""
    r = []
    for (a, b, n), y, v in ((sopra, 0, 1), (sotto or sopra, h, -1)):
        arco = [(a * (1 - math.cos(t) ** (2 / n)), y + v * b * (1 - math.sin(t) ** (2 / n))) for t in (math.pi / 2 * i / 60 for i in range(61))]
        r += arco[::-1] if v > 0 else arco
    return orario(r + [(w - x, y) for x, y in reversed(r)])

def gira(p, g, cx, cy):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in p]

def orario(p):
    return p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]

def inviluppo(p):
    p = sorted(set(p)); r = []
    for giro in (p, p[::-1]):
        m = []
        for q in giro:
            while len(m) > 1 and (m[-1][0] - m[-2][0]) * (q[1] - m[-2][1]) <= (m[-1][1] - m[-2][1]) * (q[0] - m[-2][0]): m.pop()
            m.append(q)
        r += m[:-1]
    return r


# ---------- forme
def R(x, y, w, h, f, r=0): return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{f}"/>'
def C(x, y, r, f): return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{f}"/>'
def E(x, y, rx, ry, f, g=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" transform="rotate({g} {x} {y})"/>'
def A(x, y, r, s, w): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{s}" stroke-width="{w}"/>'
def P(d, f): return f'<path d="{d}" fill="{f}"/>'
def TR(d, s, w): return f'<path d="{d}" fill="none" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


@functools.cache
def tracciato(s, p, sp=0):
    """La scritta come tracciato, disegnata grande e senza arrotondare gli avanzamenti: le distanze restano giuste a ogni misura."""
    carattere()
    import cairo
    import gi
    gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo
    c = cairo.Context(cairo.SVGSurface(None, 10, 10)); o = cairo.FontOptions(); o.set_hint_metrics(cairo.HINT_METRICS_OFF); o.set_hint_style(cairo.HINT_STYLE_NONE)
    l = PangoCairo.create_layout(c); PangoCairo.context_set_font_options(l.get_context(), o); f = Pango.FontDescription(f"Jost* {p}"); f.set_absolute_size(100 * Pango.SCALE); l.set_font_description(f)
    l.set_text(html.unescape(s), -1)
    if sp: a = Pango.AttrList(); a.insert(Pango.attr_letter_spacing_new(int(sp * 100 * Pango.SCALE))); l.set_attributes(a)
    PangoCairo.layout_path(c, l); b = l.get_baseline() / Pango.SCALE; d = ""
    for k, q in c.copy_path(): d += "MLCZ"[k] + " ".join(f"{v - (b if i % 2 else 0):.2f}" for i, v in enumerate(q))
    return d, l.get_size()[0] / Pango.SCALE - sp * 100


def T(x, y, s, c, f, a="middle", p=600, giro=0, sp=0):
    d, w = tracciato(s, p, sp); k = c / 100; dx = {"start": 0, "middle": -w * k / 2, "end": -w * k}[a]
    return f'<g transform="translate({x} {y}) rotate({giro}) translate({dx:.3f} 0) scale({k:.5f})"><path d="{d}" fill="{f}"/></g>'
def punti(x, y, nx, ny, px, py, r, f): return "".join(C(x + i * px, y + j * py, r, f) for i in range(nx) for j in range(ny))
def righe(x, y, w, n, passo, h, f): return "".join(R(x, y + i * passo, w, h, f, h / 2) for i in range(n))
def colonne(x, y, h, n, passo, w, f): return "".join(R(x + i * passo, y, w, h, f, w / 2) for i in range(n))
def cornice(x, y, w, h, s, g, r=0, f="none"): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{g}"/>'


# ---------- pezzi delle console
def G(x,y,s,k=1): return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'
def H(x1,y1,r1,x2,y2,r2,f):                       # due cerchi uniti: impugnature e lobi
    return P("M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in inviluppo(ce(x1,y1,r1)+ce(x2,y2,r2)))+"Z",f)
def corpo(f,c,g=5): d=f(scuro(c,.32)); return "".join(f'<g transform="translate(0 {round(g*i/8,2)})">{d}</g>' for i in range(8,0,-1))+f(c)   # fianco pieno, senza gradini ai lati


def dorsali(forma, c, asse, da, a, h):
    """Solo il filo visibile sul fronte, fra le due ascisse della spalla sinistra.

    Il guscio copre la propria copia rialzata. Le due finestre SVG limitano
    la larghezza dei tasti senza introdurre profili o raggi indipendenti.
    """
    dietro = G(0, -h, forma(scuro(c, .32)))
    return "".join(f'<svg x="{x}" y="-100" width="{a-da}" height="150" '
                   f'viewBox="{x} -100 {a-da} 150" overflow="hidden">{dietro}</svg>'
                   for x in (da, 2*asse-a))


def guscio(d, c, g, spalle=None):
    """Corpo di un comando da un unico tracciato, anche per i dorsali."""
    def forma(f):
        return P(d, f)
    return (dorsali(forma, c, *spalle) if spalle else "") + corpo(forma, c, g)


def croce(x,y,l,b,f=K): return R(x-l/2,y-b/2,l,b,f,2)+R(x-b/2,y-l/2,b,l,f,2)

def linea(p): return "M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in p)+"Z"
def pil(x,y,l,h,f,g): return f'<rect x="{x-l/2}" y="{y-h/2}" width="{l}" height="{h}" rx="{h/2}" fill="{f}" transform="rotate({g} {x} {y})"/>'
# I tasti nascono dal centro della loro sede: la base, cioè il fianco scuro, è centrata su (x, y) e il cappello si alza dritto di h
def tasto(x,y,r,f,h=2): d=scuro(f,.45); return R(x-r,y-h,2*r,h,d)+C(x,y,r,d)+C(x,y-h,r,f)
def crociera(x,y,l,b,f=K,h=1.5): d=scuro(f,.45); return R(x-l/2,y-b/2-h,l,b+h,d,2)+R(x-b/2,y-l/2-h,b,l+h,d,2)+croce(x,y-h,l,b,f)+C(x,y-h,b*.27,scuro(f,.35))
def estruso(g,f,h=1.5): d=scuro(f,.45); return "".join(G(0,round(-h*i/6,2),g(d)) for i in range(6))+G(0,-h,g(f))      # lo stesso, per le forme che non sono tonde
def cr(x,y,l,b,f=K,h=1): return crociera(x,y,l,b,f,h*1.15)
def pill(x,y,l,h,f,g=0,s=.7): return estruso(lambda f:pil(x,y,l,h,f,g),f,s*1.1)


def scat(w,h,c,r=4,g=7,x=0,y=0): return corpo(lambda f:R(x,y,w,h,f,r),c,g)
def sopra(w,y,s,k): return G(round(150-w*k/2,2),y,s,k)


def coppia(console, pad, spazio=16):
    """Ogni pezzo parte da (0,0). Centra la coppia tenendo conto anche del fianco inferiore."""
    s,w,h,k=console
    t,l,b,z=pad
    y=(300-h*k-b*z-spazio)/2
    return sopra(w,y,s,k)+sopra(l,y+h*k+spazio,t,z)


def singola(s, w, h, lato=260, dy=0):
    """Ingombro completo, con il fianco, in coordinate locali."""
    k = min(lato/w, lato/h)
    return G(round(150-w*k/2, 2), round(150-h*k/2+dy, 2), s, round(k, 4))


def ovale(x, y, w, h, f, giro=0, sp=1):
    return estruso(lambda c: pil(x, y, w, h, c, giro), f, sp)


def direzioni(x, y, l, b, f=K, giro=0, sp=1.5):
    if not giro:
        return crociera(x, y, l, b, f, sp)
    def forma(c):
        return f'<g transform="rotate({giro} {x} {y})">'+croce(x, y, l, b, c)+'</g>'
    return estruso(forma, f, sp) + C(x, y-sp, b*.27, scuro(f, .35))


def quattro(x, y, passo, w, h, f, r):
    return "".join(pulsante(x+i*passo, y+j*passo, w if j else h, h if j else w, f, r)
                   for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)))


def pulsante(x, y, w, h, f, r=1, sp=1.5):
    return estruso(lambda c: R(x-w/2, y-h/2, w, h, c, r), f, sp)


def tastiera(x, y, nx, ny, dx, dy, w, h, f, r=1):
    """Centro del primo tasto e passi della matrice."""
    return "".join(pulsante(x+i*dx, y+j*dy, w, h, f, r, .9)
                   for j in range(ny) for i in range(nx))


def presa(x, y, l, h, f=GOMMA):
    return R(x-l/2, y-h/2, l, h, f, h/4) + R(x-l*.4, y-h*.28, l*.8, h*.56, N, h/6)


def manopola(x, y, r, f=GOMMA, centro=0):
    h = .11*r
    s = C(x, y, r, N) + A(x, y, .76*r, K, .22*r) + tasto(x, y, .48*r, f, h)
    return s + (C(x, y-h, centro, N) if centro else "")


def simboli_ps(x,y,passo,r,g,h,scala,monocromo=None):
    s=""
    for dx,dy,f,d in ((0,-1,"#58C09C","M0 -4.2l4 6.8h-8Z"),(0,1,"#8FB0EA","M-3 -3l6 6m0 -6l-6 6"),(-1,0,"#E39ACB","M-3 -3h6v6h-6Z"),(1,0,"#EE6A5E","M3.4 0A3.4 3.4 0 1 1 -3.4 0A3.4 3.4 0 1 1 3.4 0Z")):
        a,b=x+dx*passo,y+dy*passo; s+=tasto(a,b,r,g,h)+f'<g transform="translate({a} {b-h}) scale({scala})">{TR(d,monocromo or f,1.6)}</g>'
    return s


def leva(x,y,r,f,sede,h=1.6,anello=None):
    s=C(x,y,r*1.35,sede)+tasto(x,y,r,f,h)
    return s+(A(x,y-h,r*.68,anello,r*.1) if anello else "")


def rombo(x,y,d,r,f,lettere=None):
    s=""
    for i,j,t in ((0,-1,"X"),(-1,0,"Y"),(1,0,"A"),(0,1,"B")):
        a,b=x+i*d,y+j*d
        s+=tasto(a,b,r,f,1)
        if lettere:
            s+=T(a,b-1+.39*r,t,1.12*r,lettere)
    return s


def vetro(x,y,w,h,f,bordo="#17171B",sp=1):
    return R(x-w/2-sp,y-h/2-sp,w+2*sp,h+2*sp,bordo,sp)+R(x-w/2,y-h/2,w,h,f,sp*.5)


def simbolo_power(x,y,r,f):
    return G(x,y,TR("M-3 -4A5 5 0 1 0 3 -4M0 -6V-.5",f,1.7),r/5)


def casa(x,y,r,f):
    return G(x,y,P("M-5 0L0 -5L5 0H3.5V4H1V1H-1V4H-3.5V0Z",f),r/5)


# ---------- resa
def carattere():
    """Jost si prende da questa cartella, non dal sistema. Va detto a fontconfig prima della prima scritta."""
    if "FONTCONFIG_FILE" not in os.environ:
        with tempfile.NamedTemporaryFile("w", suffix=".conf", delete=False) as f:
            f.write(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{Path(__file__).resolve().parent.parent}</dir></fontconfig>')
        os.environ["FONTCONFIG_FILE"] = f.name
        atexit.register(os.unlink, f.name)


def foglio(w, h, s, riquadro=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{riquadro or f"0 0 {w} {h}"}">{s}</svg>'


def png(svg, k=1):
    """SVG → immagine PIL, disegnata al triplo e ridotta."""
    carattere()
    import cairo
    import gi
    gi.require_version("Rsvg", "2.0")
    from gi.repository import Rsvg
    from PIL import Image

    h = Rsvg.Handle.new_from_data(svg.encode())
    _, w, a = h.get_intrinsic_size_in_pixels()
    z = 3 * k
    f = cairo.ImageSurface(cairo.FORMAT_ARGB32, round(w * z), round(a * z))
    c = cairo.Context(f)
    c.scale(z, z)
    r = Rsvg.Rectangle()
    r.x, r.y, r.width, r.height = 0, 0, w, a
    h.render_document(c, r)
    im = Image.frombuffer("RGBA", (f.get_width(), f.get_height()), bytes(f.get_data()), "raw", "BGRa", f.get_stride(), 1)
    return im.resize((round(w * k), round(a * k)), Image.LANCZOS)
