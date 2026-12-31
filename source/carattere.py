"""Lo stesso carattere, più piccolo e più fitto, senza toccare le lettere.

muOS scrive finestre, messaggi e aiuti con il carattere generale del tema alla grandezza degli elenchi (27 punti) e non ha una
chiave per rimpicciolirli: con Jost la finestra «More» era larga 646 punti e usciva dallo schermo. Qui cambiano solo tre misure
del file: quante unità fanno un corpo (le lettere rimpiccioliscono) e quanto stanno alte e basse le righe (le righe si avvicinano).
"""
import struct


def _somma(dati: bytes) -> int:
    dati += b"\0" * (-len(dati) % 4)
    return sum(struct.unpack(f">{len(dati) // 4}I", dati)) & 0xFFFFFFFF


def ritocca(ttf: bytes, resa: float, riga: float) -> bytes:
    """`resa`: grandezza vera rispetto a quella chiesta. `riga`: altezza della riga rispetto a quella chiesta."""
    f = bytearray(ttf)
    tavole = {}
    for i in range(struct.unpack_from(">H", f, 4)[0]):
        nome, _, dove, lunga = struct.unpack_from(">4s3I", f, 12 + 16 * i)
        tavole[nome.decode()] = (12 + 16 * i, dove, lunga)
    testa, righe, os2 = (tavole[x][1] for x in ("head", "hhea", "OS/2"))
    corpo = struct.unpack_from(">H", f, testa + 18)[0]
    sopra, sotto = struct.unpack_from(">2h", f, righe + 4)
    corpo_nuovo = round(corpo / resa)
    tutto = riga * corpo_nuovo
    su = round(tutto * sopra / (sopra - sotto) * 1.065)  # un filo di spazio in più sopra che sotto: le maiuscole restano al centro
    giu = round(tutto) - su
    struct.pack_into(">H", f, testa + 18, corpo_nuovo)
    struct.pack_into(">3h", f, righe + 4, su, -giu, 0)
    struct.pack_into(">3h2H", f, os2 + 68, su, -giu, 0, su, giu)
    struct.pack_into(">I", f, testa + 8, 0)
    for nome in ("head", "hhea", "OS/2"):
        voce, dove, lunga = tavole[nome]
        struct.pack_into(">I", f, voce + 4, _somma(bytes(f[dove:dove + lunga])))
    struct.pack_into(">I", f, testa + 8, (0xB1B0AFBA - _somma(bytes(f))) & 0xFFFFFFFF)
    return bytes(f)
