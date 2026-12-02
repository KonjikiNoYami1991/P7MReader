"""Genera gli screenshot del README (docs/screenshot.png, docs/screenshot-en.png) dal programma vero.
Uso:  python packaging/genera_screenshot.py it docs/screenshot.png
      python packaging/genera_screenshot.py en docs/screenshot-en.png

Nessun dato inventato: si verificano davvero tre file, con la rete (Trusted List, LOTL, revoca OCSP/CRL):
  - TSL-IT.xml: la Trusted List AgID, con il sigillo elettronico qualificato di AgID (riga espansa, con la convalida eIDAS)
  - Contratto firmato.pdf: firmato qui con un certificato di prova autofirmato (catena non attendibile)
  - Contratto alterato.pdf: lo stesso PDF modificato dopo la firma (integrita' violata)
Impostazioni e cache in una cartella temporanea: quelle dell'utente non vengono toccate.
Il workflow "Immagini" (.github/workflows/immagini.yml) lo esegue su Windows, con i font e la rete del runner.
"""
import datetime
import io
import os
import shutil
import sys
import tempfile
import time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINGUA = sys.argv[1] if len(sys.argv) > 1 else "it"
USCITA = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(RADICE, "docs", "screenshot.png"))
LAVORO = tempfile.mkdtemp(prefix="p7m-screenshot-")
os.environ["P7MREADER_LANG"] = LINGUA
os.environ["APPDATA"] = os.path.join(LAVORO, "config")          # impostazioni pulite (revoca attiva, tema scuro)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if sys.platform == "win32":
    os.environ.setdefault("QT_QPA_FONTDIR", r"C:\Windows\Fonts")
os.makedirs(os.environ["APPDATA"], exist_ok=True)
sys.path.insert(0, RADICE)
os.chdir(RADICE)

from PyQt6.QtWidgets import QApplication  # noqa: E402
app = QApplication(sys.argv[:1])
import P7MReader as P  # noqa: E402
from cryptography import x509  # noqa: E402
from cryptography.x509.oid import NameOID  # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402
from pyhanko.sign import signers  # noqa: E402
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter  # noqa: E402

P._SELFTEST = True                     # niente controllo degli aggiornamenti durante lo scatto
P.IMP["tema"] = "Dark"
P.applica_tema()


def attendi(condizione, secondi):
    fine = time.time() + secondi
    while time.time() < fine and not condizione():
        app.processEvents()
        time.sleep(0.05)
    return condizione()


# ---- documenti di esempio
docs = os.path.join(LAVORO, "Documenti firmati" if LINGUA == "it" else "Signed documents")
os.makedirs(docs)
shutil.copy(os.path.join(RADICE, "TSL-IT.xml"), os.path.join(docs, "TSL-IT.xml"))
chiave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
nome = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Mario Rossi Test"), x509.NameAttribute(NameOID.COUNTRY_NAME, "IT"),
                  x509.NameAttribute(NameOID.SERIAL_NUMBER, "TINIT-RSSMRA80A01H501U")])
ora = datetime.datetime.now(datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(nome).issuer_name(nome).public_key(chiave.public_key()).serial_number(2026)
        .not_valid_before(ora - datetime.timedelta(days=1)).not_valid_after(ora + datetime.timedelta(days=365))
        .add_extension(x509.KeyUsage(True, True, False, False, False, False, False, False, False), critical=True)
        .sign(chiave, hashes.SHA256()))
k_pem, c_pem = os.path.join(LAVORO, "k.pem"), os.path.join(LAVORO, "c.pem")
with open(k_pem, "wb") as f:
    f.write(chiave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
with open(c_pem, "wb") as f:
    f.write(cert.public_bytes(serialization.Encoding.PEM))
pdf = P.pdf_da_html("<h2>Contratto di prova</h2><p>Documento di esempio per lo screenshot di P7MReader.</p>")
firmato = signers.sign_pdf(IncrementalPdfFileWriter(io.BytesIO(pdf), strict=False),
                           signers.PdfSignatureMetadata(field_name="Firma1"),
                           signer=signers.SimpleSigner.load(k_pem, c_pem)).getvalue()
with open(os.path.join(docs, "Contratto firmato.pdf"), "wb") as f:
    f.write(firmato)
alterato = bytearray(firmato)
riga2 = alterato.index(b"\n") + 2          # un byte del commento binario della seconda riga: dentro l'area firmata
alterato[riga2] ^= 0x01
with open(os.path.join(docs, "Contratto alterato.pdf"), "wb") as f:
    f.write(bytes(alterato))

# ---- finestra: Trusted List aggiornata online (con LOTL), poi verifica dei tre file
f = P.Finestra([])
f.resize(1320, 900)
f.show()
attendi(lambda: P.ARCHIVIO.tsl_meta.get("autenticita") == "ok", 90)
f.aggiorna_info()
f.vai(f.verifica)
f.verifica.carica([os.path.join(docs, n) for n in ("TSL-IT.xml", "Contratto firmato.pdf", "Contratto alterato.pdf")], [], False)
attendi(lambda: f.verifica.risultati and not f.verifica.occupato(), 180)
attendi(lambda: False, 1)
albero = f.verifica.t
for i in range(albero.topLevelItemCount()):
    it = albero.topLevelItem(i)
    if any("TSL-IT.xml" in it.text(c) for c in range(albero.columnCount())):
        albero.setCurrentItem(it)
        it.setExpanded(True)
        albero.scrollToItem(it, albero.ScrollHint.PositionAtTop)
attendi(lambda: False, 1.5)
os.makedirs(os.path.dirname(USCITA), exist_ok=True)
f.grab().save(USCITA)
for r in f.verifica.risultati:
    for fi in r.firme:
        print(f"{r.nome}: {fi.stato} · {fi.esito[:90]} · ETSI {fi.indicazione}/{fi.sotto_indicazione} · art. {fi.articolo}: {fi.conclusione}")
print("Trusted List:", P.ARCHIVIO.tsl_descrizione, "|", P.ARCHIVIO.tsl_dettaglio.replace("\n", " | "))
print("Creato", USCITA)
f.close()
shutil.rmtree(LAVORO, ignore_errors=True)
