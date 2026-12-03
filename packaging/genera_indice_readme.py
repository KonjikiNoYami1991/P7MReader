"""Indice dei README (README.md e README.en.md) generato dai titoli, con le ancore come le calcola GitHub.
Uso:  python packaging/genera_indice_readme.py              riscrive l'indice in entrambi i README
      python packaging/genera_indice_readme.py --controlla  non modifica nulla: esce con 1 se un indice non e'
                                                            aggiornato o se un link interno (#...) e' rotto

L'indice va subito dopo lo screenshot iniziale, con il titolo "Indice" (italiano) o "Contents" (inglese), e contiene
i titoli di livello 2 (##) e, rientrati, quelli di livello 3 (###). Si puo' rilanciare quante volte si vuole:
l'indice precedente viene sostituito.
"""
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = (("README.md", "Indice", "![Verifica firme](docs/screenshot.png)\n"),
          ("README.en.md", "Contents", "![Signature verification](docs/screenshot-en.png)\n"))
_INDICE = re.compile(r"\n## (?:Indice|Contents)\n.*?(?=\n## )", re.S)


def ancora(titolo: str, usate: set) -> str:
    """Ancora di GitHub: minuscolo, via la punteggiatura (restano lettere anche accentate, cifre, - e _),
    spazi -> trattini; i doppioni prendono -1, -2..."""
    a = re.sub(r"[^\w\- ]", "", titolo.strip().lower()).replace(" ", "-")
    base, n = a, 0
    while a in usate:
        n += 1
        a = f"{base}-{n}"
    usate.add(a)
    return a


def titoli(testo: str):
    """[(livello, titolo)] fuori dai blocchi di codice."""
    out, in_codice = [], False
    for riga in testo.splitlines():
        if riga.startswith("```"):
            in_codice = not in_codice
            continue
        m = None if in_codice else re.match(r"^(#{1,6}) (.+)$", riga)
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
    return out


def con_indice(testo: str, titolo_indice: str, dopo: str) -> str:
    senza = _INDICE.sub("", testo, count=1)
    usate, righe = set(), []
    for livello, t in titoli(senza):
        a = ancora(t, usate)
        if 2 <= livello <= 3:
            righe.append("  " * (livello - 2) + f"- [{t}](#{a})")
    if senza.count(dopo) != 1:
        raise SystemExit(f"[ERRORE] non trovo il punto in cui mettere l'indice: {dopo.strip()}")
    return senza.replace(dopo, dopo + f"\n## {titolo_indice}\n\n" + "\n".join(righe) + "\n", 1)


def link_rotti(testo: str):
    usate = set()
    esistenti = {ancora(t, usate) for _l, t in titoli(testo)}
    senza_codice = re.sub(r"```.*?```", "", testo, flags=re.S)
    return sorted({link for link in re.findall(r"\]\(#([^)]+)\)", senza_codice) if link not in esistenti})


def main() -> int:
    controlla = "--controlla" in sys.argv[1:]
    errori = 0
    for nome, titolo_indice, dopo in README:
        percorso = os.path.join(RADICE, nome)
        with open(percorso, encoding="utf-8") as f:
            testo = f.read()
        nuovo = con_indice(testo, titolo_indice, dopo)
        rotti = link_rotti(nuovo)
        if rotti:
            errori += 1
            print(f"[KO] {nome}: link interni rotti: {', '.join(rotti)}")
        if controlla:
            if nuovo != testo:
                errori += 1
                print(f"[KO] {nome}: indice non aggiornato (python packaging/genera_indice_readme.py)")
            elif not rotti:
                print(f"[OK] {nome}: indice aggiornato, nessun link interno rotto")
        else:
            if nuovo != testo:
                with open(percorso, "w", encoding="utf-8", newline="\n") as f:
                    f.write(nuovo)
            voci = nuovo.split(f"## {titolo_indice}\n", 1)[1].split("\n## ", 1)[0].count("- [")
            print(f"{nome}: indice di {voci} voci" + (" (aggiornato)" if nuovo != testo else " (già aggiornato)"))
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
