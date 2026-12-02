"""Prova della convalida eIDAS (art. 32 / 32 bis / 40), dell'esito ETSI EN 319 102-1 e del rapporto ETSI TS 119 102-2.
Uso:  python packaging/prova_convalida.py

- Casi sintetici: firme con controlli gia' decisi (qualificata valida, revoca non accertabile, documento alterato,
  certificato revocato con e senza marca, avanzata con certificato qualificato, sigillo, pseudonimo, convalida rigorosa)
  -> indicazione e sotto-indicazione ETSI, qualificazione, articolo e requisiti attesi.
- Firme vere (PAdES e CAdES create qui con un certificato di prova) -> rapporto XML valido secondo lo schema ufficiale
  ETSI (packaging/xsd), firmato XAdES con chiavi RSA ed ECDSA, verificato da P7MReader stesso; una manomissione deve
  essere scoperta; versione PDF firmata PAdES verificata.
Esce con 0 se tutto va come deve. Non usa la rete.
"""
import asyncio
import datetime
import io
import os
import shutil
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["P7MREADER_LANG"] = "it"
sys.path.insert(0, RADICE)
os.chdir(RADICE)
import P7MReader as P  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402
from lxml import etree  # noqa: E402
from cryptography import x509  # noqa: E402
from cryptography.x509.oid import NameOID  # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import ec, rsa  # noqa: E402
from cryptography.hazmat.primitives.serialization import pkcs12  # noqa: E402

app = QApplication(sys.argv[:1])
LAVORO = tempfile.mkdtemp(prefix="p7m-prova-convalida-")
ERRORI = []


def esito(nome, ok, dettaglio=""):
    print(f"[{'OK' if ok else 'KO'}] {nome}" + (f": {dettaglio}" if dettaglio else ""), flush=True)
    if not ok:
        ERRORI.append(nome)


def certificato(chiave, nome, pseudonimo=""):
    attr = [x509.NameAttribute(NameOID.COMMON_NAME, nome), x509.NameAttribute(NameOID.COUNTRY_NAME, "IT"),
            x509.NameAttribute(NameOID.SERIAL_NUMBER, "TINIT-RSSMRA80A01H501U")]
    if pseudonimo:
        attr.append(x509.NameAttribute(NameOID.PSEUDONYM, pseudonimo))
    n = x509.Name(attr)
    ora = datetime.datetime.now(datetime.timezone.utc)
    return (x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(chiave.public_key()).serial_number(1234)
            .not_valid_before(ora - datetime.timedelta(days=1)).not_valid_after(ora + datetime.timedelta(days=60))
            .add_extension(x509.KeyUsage(True, True, False, False, False, False, False, False, False), critical=True)
            .sign(chiave, hashes.SHA256()))


CHIAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
DER = certificato(CHIAVE, "Mario Rossi").public_bytes(serialization.Encoding.DER)
DER_PSEUDO = certificato(CHIAVE, "Lupo Solitario", pseudonimo="Lupo Solitario").public_bytes(serialization.Encoding.DER)


def firma_sintetica(qualifica="QESig", integrita="ok", revoca="ok", catena="ok", validita="ok", marca=None, der=DER,
                    integrita_msg=None):
    T = P.T
    fi = P.FirmaInfo(formato="CAdES", firmatario="Mario Rossi", cert_der=der, valore_firma=b"\x01" * 256)
    fi.marca_valida = marca
    fi.marca_temporale = datetime.datetime.now(datetime.timezone.utc) if marca else None
    msg = integrita_msg or {"ok": T("impronta e firma crittografica verificate: documento integro"),
                            "error": T("l'impronta del contenuto non corrisponde: documento alterato dopo la firma")}.get(integrita, "?")
    fi.controlli = [P.Controllo(T("Integrità del documento"), integrita, msg),
                    P.Controllo(T("Legame firma-certificato"), "ok", T("l'attributo signing-certificate corrisponde al certificato usato")),
                    P.Controllo(T("Marca temporale"), "ok" if marca else "none", "-"),
                    P.Controllo(T("Validità del certificato"), validita, "-"),
                    P.Controllo(T("Catena di fiducia"), catena, "-"),
                    P.Controllo(T("Trusted List AgID"), "ok", "servizio CA/QC attivo", "tl"),
                    P.Controllo(T("Qualificazione eIDAS"), "ok" if qualifica in ("QESig", "QESeal") else "none", qualifica,
                                "qualificazione", qualifica),
                    P.Controllo(T("Revoca"), revoca, "certificato REVOCATO" if revoca == "error" else "-"),
                    P.Controllo(T("Algoritmi"), "ok", "sha256 / rsa"),
                    P.Controllo(T("Uso della chiave"), "ok", "-")]
    P.combina_esito(fi)
    return fi


def requisito(fi, lettera):
    return next(r for r in fi.requisiti if r.codice == f"art32.{lettera}")


# ---------------------------------------------------------------- casi sintetici
P.ARCHIVIO.tsl_meta["autenticita"] = "ok"
casi = [
    ("firma qualificata valida", firma_sintetica(), ("TOTAL-PASSED", "", "QESig", "32", "ok")),
    ("revoca non accertabile", firma_sintetica(revoca="warn"), ("INDETERMINATE", "TRY_LATER", "indeterminateQESig", "32", "warn")),
    ("revoca disattivata", firma_sintetica(revoca="none"), ("INDETERMINATE", "TRY_LATER", "indeterminateQESig", "32", "warn")),
    ("documento alterato", firma_sintetica(integrita="error"), ("TOTAL-FAILED", "HASH_FAILURE", "notAdESbutQCwithQSCD", "32", "error")),
    ("firma crittografica non valida", firma_sintetica(integrita="error", integrita_msg=P.T(
        "firma crittografica non valida: documento alterato o firma corrotta")),
     ("TOTAL-FAILED", "SIG_CRYPTO_FAILURE", "notAdESbutQCwithQSCD", "32", "error")),
    ("revocato, senza marca", firma_sintetica(revoca="error"), ("INDETERMINATE", "REVOKED_NO_POE", "indeterminateQESig", "32", "error")),
    ("revocato, con marca", firma_sintetica(revoca="error", marca=True), ("TOTAL-FAILED", "REVOKED", "notAdESbutQCwithQSCD", "32", "error")),
    ("catena non attendibile", firma_sintetica(catena="error"), ("INDETERMINATE", "NO_CERTIFICATE_CHAIN_FOUND", "indeterminateQESig", "32", "error")),
    ("avanzata con certificato qualificato", firma_sintetica(qualifica="AdESigQC"), ("TOTAL-PASSED", "", "AdESigQC", "32 bis", "ok")),
    ("sigillo qualificato", firma_sintetica(qualifica="QESeal"), ("TOTAL-PASSED", "", "QESeal", "40", "ok")),
    ("firma avanzata non qualificata", firma_sintetica(qualifica="AdES"), ("TOTAL-PASSED", "", "AdESig", "26", "none")),
    ("pseudonimo (indicato: requisito soddisfatto)", firma_sintetica(der=DER_PSEUDO), ("TOTAL-PASSED", "", "QESig", "32", "ok")),
]
for nome, fi, (ind, sotto, qual, art, concl) in casi:
    trovato = (fi.indicazione, fi.sotto_indicazione, fi.qualifica, fi.articolo, fi.conclusione_stato)
    esito(f"caso «{nome}»", trovato == (ind, sotto, qual, art, concl), f"{trovato} · {fi.conclusione}")
fi = casi[0][1]
esito("requisiti a)-h) e par. 2 presenti", [r.codice for r in fi.requisiti] ==
      [f"art32.{x}" for x in "abcdefgh"] + ["art32.2"], str([r.codice for r in fi.requisiti]))
esito("dati identificativi del firmatario (lett. d)", "TINIT-RSSMRA80A01H501U" in requisito(fi, "d").dettaglio, requisito(fi, "d").dettaglio)
pseudo = casi[-1][1]
esito("pseudonimo indicato chiaramente (lett. e)", requisito(pseudo, "e").stato == "ok" and "Lupo Solitario" in requisito(pseudo, "e").dettaglio
      and pseudo.pseudonimo == "Lupo Solitario" and P.T("pseudonimo") in pseudo.firmatario and pseudo.note,
      f"{requisito(pseudo, 'e').dettaglio} · firmatario «{pseudo.firmatario}» · nota: {pseudo.note[:1]}")
qc = casi[8][1]
esito("QSCD non richiesto per l'art. 32 bis (lett. f)", requisito(qc, "f").stato == "none", requisito(qc, "f").dettaglio)
P.IMP["convalida_rigorosa"] = True
rig = firma_sintetica(revoca="none")
esito("convalida rigorosa: revoca disattivata -> Attenzione", rig.stato == "warn", rig.esito)
P.IMP["convalida_rigorosa"] = False
non_rig = firma_sintetica(revoca="none")
esito("senza convalida rigorosa l'esito resta quello di sempre", non_rig.stato == "ok", non_rig.esito)

# ---------------------------------------------------------------- firme vere, rapporto ETSI e sua firma
schema = etree.XMLSchema(etree.parse(os.path.join(RADICE, "packaging", "xsd", "1910202xmlSchema.xsd")))
cert_prova = certificato(CHIAVE, "Firmatario di prova")
k_pem, c_pem = os.path.join(LAVORO, "k.pem"), os.path.join(LAVORO, "c.pem")
with open(k_pem, "wb") as f:
    f.write(CHIAVE.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
with open(c_pem, "wb") as f:
    f.write(cert_prova.public_bytes(serialization.Encoding.PEM))
from pyhanko.sign import signers  # noqa: E402
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter  # noqa: E402
firmatario = signers.SimpleSigner.load(k_pem, c_pem)
pdf_base = P.pdf_da_html("<p>Documento di prova</p>")
pdf_firmato = signers.sign_pdf(IncrementalPdfFileWriter(io.BytesIO(pdf_base), strict=False),
                               signers.PdfSignatureMetadata(field_name="Firma1"), signer=firmatario).getvalue()
with open(os.path.join(LAVORO, "documento.pdf"), "wb") as f:
    f.write(pdf_firmato)


async def p7m():
    sd = await firmatario.async_sign_general_data(b"Testo di prova\n", "sha256", detached=False)
    with open(os.path.join(LAVORO, "testo.txt.p7m"), "wb") as f:
        f.write(sd.dump())


asyncio.run(p7m())
risultati = [asyncio.run(P.analizza_file(os.path.join(LAVORO, n))) for n in ("documento.pdf", "testo.txt.p7m")]
esito("firme vere convalidate", all(fi.indicazione and fi.requisiti for r in risultati for fi in r.firme),
      " · ".join(f"{r.nome}: {fi.indicazione}/{fi.sotto_indicazione}" for r in risultati for fi in r.firme))


def valida(xml, nome):
    ok = schema.validate(etree.fromstring(xml))
    esito(f"schema ETSI TS 119 102-2 v1.4.1: {nome}", ok, "" if ok else str(schema.error_log.last_error))


valida(P.rapporto_etsi(risultati), "rapporto non firmato")
for tipo, chiave in (("RSA", rsa.generate_private_key(public_exponent=65537, key_size=3072)),
                     ("ECDSA", ec.generate_private_key(ec.SECP256R1()))):
    p12 = os.path.join(LAVORO, f"validatore_{tipo}.p12")
    with open(p12, "wb") as f:
        f.write(pkcs12.serialize_key_and_certificates(b"v", chiave, certificato(chiave, f"Validatore {tipo}"), None,
                                                      serialization.BestAvailableEncryption(b"segreta")))
    xml = P.rapporto_etsi(risultati, P.carica_pkcs12(p12, "segreta"))
    valida(xml, f"rapporto firmato {tipo}")
    percorso = os.path.join(LAVORO, f"rapporto_{tipo}.xml")
    with open(percorso, "wb") as f:
        f.write(xml)
    integ = next(c for c in asyncio.run(P.analizza_file(percorso)).firme[0].controlli if c.nome == P.T("Integrità del documento"))
    esito(f"firma {tipo} del rapporto verificata da P7MReader", integ.stato == "ok", integ.dettaglio)
    with open(percorso, "wb") as f:
        f.write(xml.replace(b"Firmatario di prova", b"Firmatario di prova!", 1))
    integ = next(c for c in asyncio.run(P.analizza_file(percorso)).firme[0].controlli if c.nome == P.T("Integrità del documento"))
    esito(f"rapporto {tipo} manomesso scoperto", integ.stato == "error", integ.dettaglio)
    try:
        P.carica_pkcs12(p12, "sbagliata")
        esito(f"password errata rifiutata ({tipo})", False)
    except ValueError as e:
        esito(f"password errata rifiutata ({tipo})", True, str(e))
pdf = P.firma_pdf_pkcs12(P.pdf_da_html(P.html_rapporto(risultati)), os.path.join(LAVORO, "validatore_RSA.p12"), "segreta")
percorso = os.path.join(LAVORO, "rapporto.pdf")
with open(percorso, "wb") as f:
    f.write(pdf)
integ = next(c for c in asyncio.run(P.analizza_file(percorso)).firme[0].controlli if c.nome == P.T("Integrità del documento"))
esito("rapporto PDF firmato PAdES e verificato da P7MReader", integ.stato == "ok", integ.dettaglio)

shutil.rmtree(LAVORO, ignore_errors=True)
print("Tutto bene" if not ERRORI else f"Prove fallite: {', '.join(ERRORI)}")
sys.exit(1 if ERRORI else 0)
