"""Prova dell'archivio delle radici attendibili e delle connessioni HTTPS.
Uso:  python packaging/prova_fiducia.py

- radici di sistema: archivio di Windows, portachiavi di macOS, raccolta CA della distribuzione Linux (o certifi)
- file di CA aggiunti dall'utente: PEM con commenti in testa, piu' certificati nello stesso file, DER
- HTTPS verificato anche quando OpenSSL non trova i certificati del sistema (succede negli eseguibili compilati)
- lucchetti per certificato usati insieme da Verifica ed Estrazione, ognuna nel suo thread
Esce con 0 se tutto va come deve. Non usa la rete.
"""
import asyncio
import os
import ssl
import sys
import tempfile
import threading

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["P7MREADER_LANG"] = "it"
sys.path.insert(0, RADICE)
os.chdir(RADICE)
import P7MReader as P  # noqa: E402
import certifi  # noqa: E402
from asn1crypto import pem  # noqa: E402

ERRORI = []


def esito(nome, ok, dettaglio=""):
    print(f"[{'OK' if ok else 'KO'}] {nome}" + (f": {dettaglio}" if dettaglio else ""), flush=True)
    if not ok:
        ERRORI.append(nome)


# ---------- radici di sistema ----------
if sys.platform == "win32":
    esito("radici attendibili", len(P.ARCHIVIO.radici) > 20, f"{len(P.ARCHIVIO.radici)}, con l'archivio di Windows")
else:
    radici = P.ARCHIVIO._radici_di_sistema()
    esito("radici di sistema", len(radici) > 50, str(len(radici)))
    impronte = P.ARCHIVIO.hash_radici
    esito("radici di sistema presenti nell'archivio", all(P.hashlib.sha256(c.dump()).hexdigest() in impronte for c in radici))
    if sys.platform.startswith("linux"):
        originali = P.FILE_CA_SISTEMA
        P.FILE_CA_SISTEMA = ("/percorso/che/non/esiste",)
        n = len(P.ARCHIVIO._radici_di_sistema())
        P.FILE_CA_SISTEMA = originali
        esito("senza raccolta di sistema si usa certifi", n > 50, str(n))

# ---------- file di CA ----------
with open(certifi.where(), "rb") as f:
    due = [der for _, _, der in pem.unarmor(f.read(), multiple=True)][:2]
with tempfile.TemporaryDirectory(prefix="p7m-prova-fiducia-") as d:
    commento = b"# Autorita' di certificazione interna\n" * 20         # piu' di 200 byte prima di BEGIN
    casi = {"PEM con commenti in testa e due certificati": (commento + b"".join(pem.armor("CERTIFICATE", c) for c in due), 2),
            "DER": (due[0], 1)}
    for nome, (dati, attesi) in casi.items():
        percorso = os.path.join(d, "ca.crt")
        with open(percorso, "wb") as f:
            f.write(dati)
        try:
            letti = [c.dump() for c in P.ArchivioFiducia._carica_file(percorso)]
            esito(f"file di CA: {nome}", letti == due[:attesi], f"{len(letti)} certificati")
        except Exception as e:
            esito(f"file di CA: {nome}", False, f"{type(e).__name__}: {e}")

# ---------- HTTPS ----------
for v in ("SSL_CERT_FILE", "SSL_CERT_DIR"):
    os.environ[v] = os.path.join(RADICE, "percorso-che-non-esiste")
originali, P.FILE_CA_SISTEMA = P.FILE_CA_SISTEMA, ()
ctx = P.contesto_ssl()
P.FILE_CA_SISTEMA = originali
esito("HTTPS: certificati presenti anche senza quelli del sistema", ctx.cert_store_stats()["x509_ca"] > 50, str(ctx.cert_store_stats()))
esito("HTTPS: verifica di certificato e nome attive", ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname)
usati = []
originale = P.urllib.request.urlopen


class Risposta:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, n=-1):
        usati.append(n)
        return b"ok"


P.urllib.request.urlopen = lambda _req, timeout=None, context=None: (usati.append(context), Risposta())[1]
try:
    P._scarica_url("https://esempio.example/lista.xml")
finally:
    P.urllib.request.urlopen = originale
esito("HTTPS: liste e certificati scaricati con quei certificati e con un limite di dimensione",
      isinstance(usati[0], ssl.SSLContext) and usati[1] == 50 * 1024 * 1024)

# ---------- lucchetti ----------
guasti = []


async def _prendi():
    for i in range(300):
        async with P.ARCHIVIO.lock_chiave(i):
            await asyncio.sleep(0)


def _lavora():
    try:
        asyncio.run(_prendi())
    except Exception as e:
        guasti.append(repr(e))


thread = [threading.Thread(target=_lavora) for _ in range(6)]
for t in thread:
    t.start()
for t in thread:
    t.join()
esito("convalide in parallelo da piu' thread", not guasti, "; ".join(guasti[:1]))

print("Tutto bene" if not ERRORI else f"{len(ERRORI)} errori: {', '.join(ERRORI)}")
sys.exit(1 if ERRORI else 0)
