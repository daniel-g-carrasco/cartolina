"""L'applicazione «Smooth Selection» (.muxapp): chi scarica il tema installa da lì il selettore scorrevole, e da lì lo toglie.

Uso: /usr/bin/python3 -IB scorrimento/applicazione.py <cartella di uscita>      prima serve scorrimento/compila.sh
"""
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parent))
import muxthm

NOME = "Smooth Selection"


def impronte() -> str:
    """I file del menu per cui è fatta la libreria, come li vuole sha256sum -c."""
    righe = [r.split("\t") for r in (QUI / "impronte.tsv").read_text().splitlines() if not r.startswith("#")]
    return "".join(f"{somma}  {file}\n" for file, somma, _ in righe)


def file(libreria: bytes) -> dict[str, bytes]:
    return {"mux_launch.sh": (QUI / "app/mux_launch.sh").read_bytes(), "interruttore.sh": (QUI / "interruttore.sh").read_bytes(),
            "frontend.sh": (QUI / "frontend.sh").read_bytes(), "impronte.sha256": impronte().encode(), "scorrimento.so": libreria,
            "glyph/glide.svg": (QUI / "app/glyph/glide.svg").read_bytes(), "README.txt": (QUI / "app/README.txt").read_bytes(), "LICENSE.txt": (QUI.parent / "GPL-3.0.txt").read_bytes()}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    uscita = Path(sys.argv[1]) / f"{NOME}.muxapp"
    if uscita.exists():
        sys.exit(f"Archivio già presente: {uscita}")
    dentro = file((QUI / "uscita/scorrimento.so").read_bytes())
    muxthm.scrivi([(muxthm.voce(f"{NOME}/{n}", 0o755 if n.endswith((".sh", ".so")) else 0o644), dati) for n, dati in dentro.items()], uscita)
    print(f"{uscita}: {uscita.stat().st_size / 1e3:.0f} kB")
