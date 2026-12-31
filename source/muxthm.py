"""L'archivio di un tema di muOS (.muxthm): legge, scrive e controlla.

L'archivio scritto passa il controllo che muOS fa prima di estrarre (problemi(), da script/var/zip.sh, SAFE_ARCHIVE):
ogni voce con il suo tipo di file, niente percorsi assoluti o con «..», limiti di dimensione.
"""
import json
import stat
import time
import zipfile
from pathlib import Path

# limiti di SAFE_ARCHIVE (script/var/zip.sh di MustardOS/internal) per gli archivi che non sono backup
VOCI_MAX, VOCE_MAX, TOTALE_MAX, RAPPORTO_MAX = 16384, 536870912, 2147483648, 1000

Voci = list[tuple[zipfile.ZipInfo, bytes]]


def voce(nome: str, modo: int = 0o644) -> zipfile.ZipInfo:
    """Una voce nuova come quelle delle release: file normale Unix (senza tipo muOS non la conta)."""
    i = zipfile.ZipInfo(nome, time.localtime()[:6])
    i.create_system, i.external_attr, i.compress_type = 3, (stat.S_IFREG | modo) << 16, zipfile.ZIP_DEFLATED
    return i


def leggi(sorgente: Path) -> Voci:
    """Le voci di un archivio, oppure di un tema già installato (la sua cartella)."""
    if sorgente.is_dir():
        return [(voce(str(f.relative_to(sorgente))), f.read_bytes()) for f in sorted(sorgente.rglob("*"))
                if f.is_file() and not f.is_symlink()]
    with zipfile.ZipFile(sorgente) as z:
        voci = [(i, z.read(i)) for i in z.infolist()]
    for i, _ in voci:
        if i.filename.startswith("/") or ".." in i.filename.split("/") or "\\" in i.filename:
            raise SystemExit(f"percorso non ammesso nell'archivio: {i.filename}")
    return voci


def problemi(archivio: Path) -> list[str]:
    """Ciò per cui muOS rifiuterebbe l'archivio («Archive blocked»): le regole di SAFE_ARCHIVE."""
    trovati, totale = [], 0
    with zipfile.ZipFile(archivio) as z:
        voci = z.infolist()
    if not voci or len(voci) > VOCI_MAX:
        trovati.append(f"{len(voci)} voci")
    for i in voci:
        modo, n = i.external_attr >> 16, i.filename
        totale += i.file_size
        if n.startswith("/") or ".." in n.split("/") or "\\" in n or (len(n) > 1 and n[1] == ":"):
            trovati.append(f"percorso: {n}")
        if not (stat.S_ISREG(modo) or stat.S_ISDIR(modo)):
            trovati.append(f"tipo di file {stat.filemode(modo)}: {n}")
        if i.file_size > VOCE_MAX or (i.file_size and (not i.compress_size
                                                         or i.file_size / i.compress_size > RAPPORTO_MAX)):
            trovati.append(f"dimensione: {n}")
    if totale > TOTALE_MAX:
        trovati.append(f"totale {totale} byte")
    return trovati


def pacco_filmati(tema: Path) -> Path:
    """L'archivio con i filmati del menu di un tema pubblicato, accanto al tema: li mette in `theme/override`, dove un tema non scrive."""
    return tema.with_name(f"{tema.stem} Animated.muxzip")


def imposta(schema: dict, chiavi: dict) -> None:
    """Quei valori nello schema di un theme.json; ogni chiave è il percorso con i punti, per esempio font.list.size."""
    for percorso, valore in chiavi.items():
        nodo = schema
        *rami, foglia = percorso.split(".")
        for ramo in rami:
            nodo = nodo.setdefault(ramo, {})
        nodo[foglia] = valore


def scrivi_json(dati: dict) -> bytes:
    return json.dumps(dati, indent=2, ensure_ascii=False).encode() + b"\n"


def scrivi(voci: Voci, uscita: Path) -> None:
    """L'archivio .muxthm, solo se muOS lo accetterebbe."""
    uscita.parent.mkdir(parents=True, exist_ok=True)
    parziale = uscita.with_name(uscita.name + ".parziale")
    with zipfile.ZipFile(parziale, "w", zipfile.ZIP_DEFLATED) as z:
        for i, dati in voci:
            z.writestr(i, dati)
    trovati = problemi(parziale)
    if trovati:
        parziale.unlink()
        raise SystemExit("muOS rifiuterebbe l'archivio: " + "; ".join(trovati[:5]))
    parziale.replace(uscita)
