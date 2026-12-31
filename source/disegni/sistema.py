"""Le cinque strisce delle schermate di sistema. muOS aggiunge i testi e la barra di avanzamento."""
import math

from .segni import A, C, P, TR, linea, punti

MARGINE = 40
PASSO = 20
META = 5 * PASSO // 2                            # metà spessore del nastro
RIENTRO = MARGINE + META                         # dal bordo dello schermo all’asse del nastro


def strisce(n):
    """Asse, spessore e colore. Le strisce interne sbordano appena per non lasciare fili di fondo."""
    for i, f in enumerate(n):
        q = (i + .5) * PASSO - META
        w = PASSO if i in (0, len(n) - 1) else PASSO + 1
        yield q, w, f


def nastro(n, percorso):
    return "".join(TR(percorso(q), f, w) for q, w, f in strisce(n))


def punta(n, bordo, vertice):
    """Le cinque strisce convergono nello stesso punto. Sui bordi interni la successiva copre un punto della precedente."""
    s = ""
    for i, f in enumerate(n):
        a = i * PASSO - META
        b = a + PASSO
        s += P(linea([*bordo(a), vertice, *reversed(bordo(b + 1 if b < META else b))]), f)
    return s


def accensione(v, larga, alta):
    """Sole e arco concentrici. Stesso margine sopra l'arco e sotto i due capi."""
    r, curva = 160, 88
    cx, cy = larga / 2, RIENTRO + r
    asse = alta - RIENTRO

    def arco(q):
        a, b, y = r - q, curva + q, asse + q
        return (f"M{-PASSO} {y}H{cx - a - b}a{b} {b} 0 0 0 {b} {-b}V{cy}a{a} {a} 0 0 1 {2 * a} 0"
                f"V{y - b}a{b} {b} 0 0 0 {b} {b}H{larga + PASSO}")

    n = v["nastro"]
    return C(cx, cy, r - META - 28, n[1]) + nastro(n, arco)


def caricamento(v, larga, alta):
    """La serpentina riprende il nastro all'altezza a cui esce nell'accensione."""
    asse = alta - RIENTRO
    r = (asse - alta / 2) / 2
    x = RIENTRO + r

    def serpentina(q):
        a, b = r + q, r - q
        return (f"M{-PASSO} {asse + q}H{larga - x}a{a} {a} 0 0 0 0 {-2 * a}"
                f"H{x}a{b} {b} 0 0 1 0 {-2 * b}H{larga + PASSO}")

    return nastro(v["nastro"], serpentina)


def riavvio(v, larga, alta):
    """Il nastro fa un giro completo su se stesso e riparte: entra dietro, esce davanti."""
    cx, cy = larga / 2, alta / 2
    r = cy - RIENTRO

    def capo(da, a):
        return nastro(v["nastro"], lambda q: f"M{da} {cy + r + q}H{a}")

    return capo(-PASSO, cx) + "".join(A(cx, cy, r + q, f, w) for q, w, f in strisce(v["nastro"])) + capo(cx, larga + PASSO)


def spegnimento(v, larga, alta):
    """Le falci hanno le stesse due punte. I centri stanno sulla retta fra i due dischi estremi."""
    cx, cy = larga / 2, alta / 2
    r = min(cy - MARGINE, larga * 5 / 16)                   # su uno schermo quadrato resta posto per le stelle
    f = r / 200                                             # le altre misure sono prese per uno schermo alto 480
    taglio, dx, dy = 112 * f, 124 * f, -40 * f
    n = v["nastro"]
    s = ""
    for i, colore in enumerate((*reversed(n), v["carta"])):
        t = i / len(n)
        # Interpolando le equazioni dei due cerchi si conservano i punti di intersezione.
        a = math.sqrt((1 - t) * r**2 + t * taglio**2 - t * (1 - t) * (dx**2 + dy**2))
        s += C(cx + t * dx, cy + t * dy, a, colore)
    # la prima sta al centro della falce, le altre attorno
    for x, y, q in ((124, -40, 30), (258, 96, 16), (272, -130, 12), (-246, -122, 18), (-286, 18, 10), (-222, 126, 13)):
        x, y = cx + x * f, cy + y * f
        s += P(f"M{x} {y - q}Q{x} {y} {x + q} {y}Q{x} {y} {x} {y + q}Q{x} {y} {x - q} {y}Q{x} {y} {x} {y - q}Z", n[0])
    return s


def ricarica(v, larga, alta):
    """Il fulmine entra dall'alto e si chiude prima delle due righe della batteria."""
    cx, salto, f = larga / 2, 120, alta / 480

    def bordo(q):
        x, y = cx - salto / 2 + 2 * q, 146 * f - q
        return [(x + .6 * y, 0), (x, y), (x + salto, y)]

    return punta(v["nastro"], bordo, (cx - 80 * f, 340 * f))


def messaggio(v, larga, alta):
    """Tre punti sul nastro dritto, a metà fra la barra di avanzamento e il testo."""
    x, y = larga / 2, (12 + alta * 2 / 3) / 2
    n, carta = v["nastro"], v["carta"]
    passo = 46
    s = nastro(n, lambda q: f"M{-PASSO} {y + q}H{larga + PASSO}")
    return s + C(x, y, 122, carta) + C(x, y, 100, n[1]) + punti(x - passo, y, 3, 1, passo, 0, 14, carta)
