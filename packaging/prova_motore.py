"""Prova del motore delle firme sui casi in cui un esito sbagliato farebbe piu' danni.
Uso:  python packaging/prova_motore.py   (esce con 0 se tutto va come deve; stesse prove in PostaReader)

- marche temporali di autorita' non attendibili: non danno mai una data certa (certificati revocati e scaduti)
- esiti conservati: non dipendono dall'ordine dei file ne' dalla rete che prima mancava
- PDF certificati (DocMDP): modifiche ammesse e non ammesse dal firmatario
- XML: InclusiveNamespaces PrefixList e marche XAdES di altro tipo
- norme: dati di revoca di non piu' di 24 ore, fine d'uso di RSA sotto i 3000 bit e SHA-224, LOTL firmata dalla Commissione
Certificati, CRL e marche si creano qui; l'unica connessione e' a un server locale.
"""
import asyncio
import os
import shutil
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["P7MREADER_LANG"] = "it"
sys.path.insert(0, RADICE)
os.chdir(RADICE)
import P7MReader as m  # noqa: E402
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox  # noqa: E402

app = QApplication(sys.argv[:1])
m.Impostazioni.salva = lambda self: None          # le impostazioni di chi esegue la prova non si toccano
LAVORO = tempfile.mkdtemp(prefix="p7m-prova-motore-")
PDF = m.pdf_da_html("<p>Documento di prova</p>")
ERRORI = []


def controlla(nome, ok):
    print(f"[{'OK' if ok else 'KO'}] {nome}", flush=True)
    if not ok:
        ERRORI.append(nome)


def verifica(nome, dati):
    percorso = os.path.join(LAVORO, nome)
    with open(percorso, "wb") as f:
        f.write(dati)
    return asyncio.run(m.analizza_file(percorso))


import datetime
import hashlib
import http.server
import io
import base64
import threading
import time
from asn1crypto import keys as a_keys, x509 as a_x509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import AuthorityInformationAccessOID, ExtendedKeyUsageOID, NameOID
from lxml import etree
from pyhanko.pdf_utils import generic
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign import fields, signers, timestamps
from pyhanko_certvalidator.registry import SimpleCertificateStore

DER = serialization.Encoding.DER
ORA = datetime.datetime.now(datetime.timezone.utc)
fra = lambda giorni: ORA + datetime.timedelta(days=giorni)


# ---------- certificati, CRL e marche di prova ----------
def chiave():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def certificato(nome, k, emittente=None, k_em=None, da=-1000, a=1000, ca=False, tsa=False, estensioni=()):
    n = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, nome)])
    b = (x509.CertificateBuilder().subject_name(n).issuer_name(emittente.subject if emittente else n).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(fra(da)).not_valid_after(fra(a))
         .add_extension(x509.BasicConstraints(ca, None), True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(k.public_key()), False)
         .add_extension(x509.KeyUsage(True, not ca, False, False, False, ca, ca, False, False), True))
    if emittente:
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(k_em.public_key()), False)
    if tsa:
        b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.TIME_STAMPING]), True)
    for e in estensioni:
        b = b.add_extension(e, False)
    return b.sign(k_em or k, hashes.SHA256())


def asn(c):
    return a_x509.Certificate.load(c.public_bytes(DER))


def asn_chiave(k):
    return a_keys.PrivateKeyInfo.load(k.private_bytes(DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))


def raccolta(certificati):
    s = SimpleCertificateStore()
    s.register_multiple([asn(c) for c in certificati])
    return s


def firmatario(c, k, altri=()):
    return signers.SimpleSigner(signing_cert=asn(c), signing_key=asn_chiave(k), cert_registry=raccolta(altri))


rete = {"attiva": True}
pagine = {}


class Server(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ok = rete["attiva"] and self.path in pagine
        self.send_response(200 if ok else 503)
        self.end_headers()
        if ok:
            self.wfile.write(pagine[self.path])

    def log_message(self, *_):
        pass


os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1"
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
server.daemon_threads = True
threading.Thread(target=server.serve_forever, daemon=True).start()
CRL = x509.CRLDistributionPoints([x509.DistributionPoint(
    [x509.UniformResourceIdentifier(f"http://127.0.0.1:{server.server_port}/ca.crl")], None, None, None)])

k_ca, k_int, k_firma, k_tsa, k_falsa = (chiave() for _ in range(5))
CA = certificato("CA di prova", k_ca, ca=True, da=-3000, a=3000)
INTERMEDIA = certificato("Intermedia di prova", k_int, CA, k_ca, ca=True)
BUONO = certificato("Firmatario di prova", k_firma, CA, k_ca, estensioni=[CRL])
REVOCATO = certificato("Firmatario revocato", k_firma, CA, k_ca, estensioni=[CRL])
SCADUTO = certificato("Firmatario scaduto", k_firma, CA, k_ca, a=-100)
SOTTO = certificato("Firmatario con intermedia", k_firma, INTERMEDIA, k_int)
TSA = certificato("TSA di prova", k_tsa, CA, k_ca, tsa=True, da=-2900, a=2900)
CA_FALSA = certificato("Radice inventata", k_falsa, ca=True, da=-3000, a=3000)
TSA_FALSA = certificato("TSA inventata", k_tsa, CA_FALSA, k_falsa, tsa=True, da=-2900, a=2900)
pagine["/ca.crl"] = (
    x509.CertificateRevocationListBuilder().issuer_name(CA.subject).last_update(fra(-1)).next_update(fra(20))
    .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(k_ca.public_key()), False)
    .add_extension(x509.CRLNumber(1), False)
    .add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(REVOCATO.serial_number)
                             .revocation_date(fra(-100)).build())
    .sign(k_ca, hashes.SHA256())).public_bytes(DER)

file_ca = os.path.join(LAVORO, "ca.cer")
with open(file_ca, "wb") as f:
    f.write(CA.public_bytes(DER))


def prepara(revoca):
    m.IMP.d.update(radici_extra=[file_ca], revoca=revoca)
    m.ARCHIVIO.ricarica()
    m.ARCHIVIO.cache_http.clear()


def p7m(c, altri=(), marca=None, quando=None):
    t = None
    if marca:
        t = timestamps.DummyTimeStamper(asn(marca[0]), asn_chiave(k_tsa), certs_to_embed=raccolta(marca[1:]), fixed_dt=quando)
    return asyncio.run(firmatario(c, k_firma, altri).async_sign_general_data(b"Documento di prova\n", "sha256", detached=False,
                                                                             timestamper=t)).dump()


def firma(dati, nome="prova.txt.p7m"):
    return verifica(nome, dati).firme[0]


# ---------- marche temporali: vale solo una TSA che arriva a una radice attendibile ----------
prepara(revoca=True)
f = firma(p7m(REVOCATO, [CA]))
controlla(f"certificato revocato: non valido ({f.esito})", f.stato == "error")
f = firma(p7m(REVOCATO, [CA], (TSA_FALSA, CA_FALSA), fra(-300)))
controlla(f"revocato, con marca di una TSA inventata: ancora non valido ({f.esito})",
          f.stato == "error" and not f.marca_valida and f.indicazione != "TOTAL-PASSED")
f = firma(p7m(REVOCATO, [CA], (TSA, CA), fra(-300)))
controlla(f"revocato dopo una marca attendibile: valido ({f.esito})", f.stato == "ok" and f.marca_valida is True)
f = firma(p7m(SCADUTO, [CA], (TSA_FALSA, CA_FALSA), fra(-200)))
controlla(f"scaduto, con marca di una TSA inventata: mai valido ({f.esito})", f.stato != "ok" and not f.marca_valida)
f = firma(p7m(BUONO, [CA], (TSA_FALSA, CA_FALSA), fra(-5)))
controlla(f"certificato buono, marca di una TSA inventata: attenzione ({f.esito})", f.stato == "warn" and not f.marca_valida)

# ---------- esiti conservati: ne' l'ordine dei file ne' la rete assente devono restare appiccicati ----------
prepara(revoca=True)
documento = p7m(BUONO, [CA])
rete["attiva"] = False
f = firma(documento)
controlla(f"senza rete: attenzione ({f.esito})", f.stato == "warn")
rete["attiva"] = True
inizio, vero = time.monotonic(), time.monotonic
time.monotonic = lambda: vero() + 60            # passa un minuto
try:
    f = firma(documento)
finally:
    time.monotonic = vero
controlla(f"tornata la rete: valido ({f.esito})", f.stato == "ok")
prepara(revoca=False)
f = firma(p7m(SOTTO))
controlla(f"busta senza il certificato intermedio: non valido ({f.esito})", f.stato == "error")
f = firma(p7m(SOTTO, [INTERMEDIA, CA]))
controlla(f"subito dopo, stesso firmatario con l'intermedio: valido ({f.esito})", f.stato == "ok")

# ---------- norme: dati di revoca di non piu' di 24 ore (Reg. 2025/1945), fine d'uso degli algoritmi (TS 119 312) ----------
def crl(giorni):
    return (x509.CertificateRevocationListBuilder().issuer_name(CA.subject).last_update(fra(giorni)).next_update(fra(20))
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(k_ca.public_key()), False)
            .add_extension(x509.CRLNumber(2), False).sign(k_ca, hashes.SHA256())).public_bytes(DER)


for giorni, vecchia in ((-0.5, False), (-2, True)):
    pagine["/ca.crl"] = crl(giorni)
    prepara(revoca=True)
    f = firma(documento)
    controlla(f"CRL di {-giorni:g} giorni fa: firma valida, esito ETSI {f.indicazione} {f.sotto_indicazione}",
              f.stato == "ok" and (f.sotto_indicazione == "TRY_LATER") is vecchia)
f = firma(p7m(BUONO, [CA], (TSA, CA), fra(-5)))
controlla(f"la stessa CRL, ma piu' recente della marca: va bene ({f.sotto_indicazione or f.indicazione})", f.sotto_indicazione != "TRY_LATER")


def algoritmi(bit, marca=None, dal=None, impronta="sha256"):
    k = k_firma if bit == 2048 else rsa.generate_private_key(public_exponent=65537, key_size=bit)
    fi = m.FirmaInfo(algo_hash=impronta, algo_firma="rsassa_pkcs1v15", marca_valida=bool(marca), marca_temporale=marca, valido_dal=dal)
    return m.controllo_algoritmi(fi, asn(certificato("Algoritmi", k)))


anno = lambda a: datetime.datetime(a, 6, 1, tzinfo=datetime.timezone.utc)
c = algoritmi(2048, anno(2028))
controlla(f"RSA 2048 nel 2028: ammessa, con la scadenza ({c.dettaglio})", c.stato == "ok" and "2028" in c.dettaglio)
c = algoritmi(2048, anno(2029))
controlla(f"RSA 2048 nel 2029: debole ({c.dettaglio})", c.stato == "warn")
c = algoritmi(2048, anno(2028), anno(2027))
controlla(f"RSA 2048, certificato del 2027: segnalato ({c.dettaglio})", c.stato == "ok" and "3000" in c.dettaglio)
controlla("RSA 3072 nel 2029: nessuna nota", algoritmi(3072, anno(2029)).dettaglio == "sha256 / rsassa_pkcs1v15")
controlla("SHA-224: ammesso nel 2028, debole nel 2029", [algoritmi(3072, anno(a), impronta="sha224").stato for a in (2028, 2029)] == ["ok", "warn"])

# ---------- PDF certificato: modifiche ammesse e non ammesse dal firmatario ----------
N = generic.pdf_name
w = IncrementalPdfFileWriter(io.BytesIO(PDF), strict=False)
pagina = w.root["/Pages"]["/Kids"][0]
campo = w.add_object(generic.DictionaryObject({
    N("/Type"): N("/Annot"), N("/Subtype"): N("/Widget"), N("/FT"): N("/Tx"), N("/T"): generic.pdf_string("Importo"),
    N("/V"): generic.pdf_string("100"), N("/F"): generic.NumberObject(4),
    N("/Rect"): generic.ArrayObject([generic.NumberObject(x) for x in (50, 50, 200, 80)])}))
pagina["/Annots"] = generic.ArrayObject([campo])
w.update_container(pagina)
w.root["/AcroForm"] = w.add_object(generic.DictionaryObject({
    N("/Fields"): generic.ArrayObject([campo]), N("/DA"): generic.pdf_string("/Helv 0 Tf")}))
w.update_root()
modulo = io.BytesIO()
w.write(modulo)
for permesso, atteso in ((fields.MDPPerm.NO_CHANGES, "error"), (fields.MDPPerm.FILL_FORMS, "warn")):
    pdf = signers.sign_pdf(IncrementalPdfFileWriter(io.BytesIO(modulo.getvalue()), strict=False),
                           signers.PdfSignatureMetadata(field_name="Firma1", certify=True, docmdp_permissions=permesso),
                           signer=firmatario(BUONO, k_firma, [CA])).getvalue()
    f = firma(pdf, "modulo.pdf")
    controlla(f"PDF certificato {permesso.name}, intatto: valido", f.stato == "ok")
    w = IncrementalPdfFileWriter(io.BytesIO(pdf), strict=False)
    for rif in w.root["/AcroForm"]["/Fields"]:
        c = rif.get_object()
        if c.get("/T") == "Importo":
            c[N("/V")] = generic.pdf_string("100000")
            w.update_container(c)
    cambiato = io.BytesIO()
    w.write(cambiato)
    f = firma(cambiato.getvalue(), "modulo.pdf")
    controlla(f"PDF certificato {permesso.name}, importo cambiato dopo la firma: {f.esito}", f.stato == atteso)

# ---------- XML: InclusiveNamespaces PrefixList e marche di altro tipo ----------
DS, EXC = "http://www.w3.org/2000/09/xmldsig#", "http://www.w3.org/2001/10/xml-exc-c14n#"
XADES = "http://uri.etsi.org/01903/v1.3.2#"


def b64(dati):
    return base64.b64encode(dati).decode()


def xml_firmato(prefissi="", marche=()):
    """marche: [(elemento XAdES che la contiene, TSA)], nell'ordine del documento."""
    radice = etree.fromstring(b'<r xmlns="urn:a" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
                              b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><v xsi:type="xs:string">ciao</v></r>')
    radice.set("Id", "d1")
    elenco = f'<ec:InclusiveNamespaces xmlns:ec="{EXC}" PrefixList="{prefissi}"/>' if prefissi else ""
    impronta = hashlib.sha256(etree.tostring(radice, method="c14n", exclusive=True,
                                             inclusive_ns_prefixes=prefissi.split() or None)).digest()
    firma_xml = etree.fromstring(
        f'<ds:Signature xmlns:ds="{DS}"><ds:SignedInfo><ds:CanonicalizationMethod Algorithm="{EXC}">{elenco}'
        '</ds:CanonicalizationMethod><ds:SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>'
        f'<ds:Reference URI="#d1"><ds:Transforms><ds:Transform Algorithm="{DS}enveloped-signature"/>'
        f'<ds:Transform Algorithm="{EXC}">{elenco}</ds:Transform></ds:Transforms>'
        f'<ds:DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/><ds:DigestValue>{b64(impronta)}</ds:DigestValue>'
        '</ds:Reference></ds:SignedInfo><ds:SignatureValue/><ds:KeyInfo><ds:X509Data><ds:X509Certificate>'
        f'{b64(BUONO.public_bytes(DER))}</ds:X509Certificate></ds:X509Data></ds:KeyInfo></ds:Signature>')
    radice.append(firma_xml)
    c14n = lambda e, p=None: etree.tostring(e, method="c14n", exclusive=True, inclusive_ns_prefixes=p)
    firma_xml[1].text = b64(k_firma.sign(c14n(firma_xml[0], prefissi.split() or None), padding.PKCS1v15(), hashes.SHA256()))
    oggetto = etree.SubElement(firma_xml, f"{{{DS}}}Object")
    for nome, dati in marche:
        t = etree.SubElement(oggetto, f"{{{XADES}}}{nome}")
        etree.SubElement(t, f"{{{DS}}}CanonicalizationMethod").set("Algorithm", EXC)
        dati = c14n(firma_xml[1]) if dati is None else dati
        token = asyncio.run(timestamps.DummyTimeStamper(asn(TSA), asn_chiave(k_tsa), certs_to_embed=raccolta([CA]))
                            .async_timestamp(hashlib.sha256(dati).digest(), "sha256"))
        etree.SubElement(t, f"{{{XADES}}}EncapsulatedTimeStamp").text = b64(token.dump())
    return etree.tostring(radice)


controlla("XML exc-c14n: integro", firma(xml_firmato(), "a.xml").integrita is True)
f = firma(xml_firmato("xs"), "b.xml")
controlla(f"XML exc-c14n con PrefixList: integro ({f.integrita_msg})", f.integrita is True)
f = firma(xml_firmato("xs").replace(b"ciao", b"c1ao"), "c.xml")
controlla(f"XML con PrefixList alterato: scoperto ({f.integrita_msg})", f.integrita is False)
f = firma(xml_firmato(marche=[("AllDataObjectsTimeStamp", b"altro"), ("SignatureTimeStamp", None)]), "d.xml")
controlla(f"XAdES con due marche: si legge quella della firma ({f.marca_valida})", f.marca_valida is True)
server.shutdown()

# ---------- LOTL: vale solo se firmata da un certificato pubblicato dalla Commissione ----------
def lotl(k, c, eu, pivot=()):
    cert = lambda x: f"<X509Certificate>{b64(x.public_bytes(DER))}</X509Certificate>"
    punta = lambda paese, certi: (f"<OtherTSLPointer><SchemeTerritory>{paese}</SchemeTerritory>{''.join(map(cert, certi))}</OtherTSLPointer>")
    radice = etree.fromstring('<TrustServiceStatusList xmlns="http://uri.etsi.org/02231/v2#" Id="l"><SchemeInformationURI>'
                              + "".join(f"<URI>{u}</URI>" for u in pivot) + "</SchemeInformationURI>"
                              + punta("EU", eu) + punta("IT", [BUONO]) + "</TrustServiceStatusList>")
    c14n = lambda e: etree.tostring(e, method="c14n", exclusive=True)
    f = etree.fromstring(
        f'<ds:Signature xmlns:ds="{DS}"><ds:SignedInfo><ds:CanonicalizationMethod Algorithm="{EXC}"/>'
        '<ds:SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/><ds:Reference URI=""><ds:Transforms>'
        f'<ds:Transform Algorithm="{DS}enveloped-signature"/><ds:Transform Algorithm="{EXC}"/></ds:Transforms>'
        '<ds:DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/>'
        f'<ds:DigestValue>{b64(hashlib.sha256(c14n(radice)).digest())}</ds:DigestValue></ds:Reference></ds:SignedInfo>'
        '<ds:SignatureValue/><ds:KeyInfo><ds:X509Data><ds:X509Certificate>'
        f'{b64(c.public_bytes(DER))}</ds:X509Certificate></ds:X509Data></ds:KeyInfo></ds:Signature>')
    radice.append(f)
    f[1].text = b64(k.sign(c14n(f[0]), padding.PKCS1v15(), hashes.SHA256()))
    return etree.tostring(radice)


sha = lambda c: hashlib.sha256(c.public_bytes(DER)).hexdigest()
UE, UE_NUOVO = certificato("Commissione", k_ca), certificato("Commissione, nuovo", k_int)
PIVOT = "https://ec.europa.eu/tools/lotl/eu-lotl-pivot-1.xml"
m.FIRMATARI_LOTL, scarica_vera, scrivi_vera = {sha(UE)}, m._scarica_url, m._scrivi_atomico
m._scrivi_atomico = lambda *a: None
NUOVA = lotl(k_int, UE_NUOVO, [UE_NUOVO], [PIVOT])


def firmatari(pagine_lotl):
    def scarica(url, *_):
        return pagine_lotl[url]
    m._scarica_url = scarica
    vera = m.open if hasattr(m, "open") else None
    m.open = lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError())        # senza la copia di chi esegue la prova
    try:
        return m.carica_lotl(True)
    finally:
        del m.open
        if vera:
            m.open = vera


controlla("LOTL firmata dalla Commissione: accettata", firmatari({m.URL_LOTL: lotl(k_ca, UE, [UE])}) == {sha(BUONO)})
controlla("LOTL alterata: ignorata", firmatari({m.URL_LOTL: lotl(k_ca, UE, [UE]).replace(b">IT<", b">IT <")}) is None)
controlla("LOTL integra ma firmata da un altro: ignorata", firmatari({m.URL_LOTL: lotl(k_falsa, CA_FALSA, [CA_FALSA])}) is None)
controlla("LOTL con un nuovo firmatario annunciato da una pivot: accettata",
          firmatari({m.URL_LOTL: NUOVA, PIVOT: lotl(k_ca, UE, [UE, UE_NUOVO])}) == {sha(BUONO)})
controlla("LOTL con una pivot falsa: ignorata", firmatari({m.URL_LOTL: NUOVA, PIVOT: lotl(k_falsa, CA_FALSA, [UE_NUOVO])}) is None)
m._scarica_url, m._scrivi_atomico = scarica_vera, scrivi_vera


# ---------- estrazione e apertura dalla finestra ----------
prepara(revoca=False)
pannello = m.Finestra([]).verifica
avvisi, aperti, domande = [], [], []
m.avviso = lambda _p, _t, testo, *_: avvisi.append(testo)
m.apri_con_sistema = lambda p: aperti.append(os.path.basename(p)) or True


def estrai(r, destinazione):
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (destinazione, ""))
    pannello.estrai_singolo(r)
    with open(destinazione, "rb") as f:
        return f.read()


originale = p7m(BUONO, [CA])
r = verifica("contratto.txt.p7m", originale)
controlla("estrazione sopra il .p7m originale: rifiutata, originale intatto", estrai(r, r.percorso) == originale and len(avvisi) == 1)
controlla("estrazione normale", estrai(r, os.path.join(LAVORO, "contratto.txt")) == b"Documento di prova\n" and len(avvisi) == 1)
staccata = asyncio.run(firmatario(BUONO, k_firma, [CA]).async_sign_general_data(b"altro", "sha256", detached=True)).dump()
esistente = os.path.join(LAVORO, "esistente.txt")
with open(esistente, "wb") as f:
    f.write(b"da conservare")
controlla("estrazione non riuscita: il file esistente resta com'era",
          estrai(verifica("staccata.bin.p7m", staccata), esistente) == b"da conservare" and len(avvisi) == 2)
controlla("nessun file provvisorio dimenticato", not [n for n in os.listdir(LAVORO) if n.endswith(".part")])
QMessageBox.warning = staticmethod(lambda *a, **k: domande.append(a) or QMessageBox.StandardButton.No)
pannello.apri(verifica("fattura.pdf.exe.p7m", originale))
controlla("contenuto eseguibile: si chiede conferma e col No non si apre", len(domande) == 1 and not aperti)
pannello.apri(r)
controlla("contenuto normale: si apre senza domande", len(domande) == 1 and len(aperti) == 1)

r.firme[0].firmatario = '=HYPERLINK("http://x.example")'
r.firme[0].organizzazione = "+39 06 0000001"
m.esporta_csv([r], os.path.join(LAVORO, "r.csv"))
with open(os.path.join(LAVORO, "r.csv"), encoding="utf-8-sig") as f:
    testo = f.read()
controlla("CSV: niente formule, telefoni invariati", "\"'=HYPERLINK" in testo and ";+39 06" in testo)

shutil.rmtree(LAVORO, ignore_errors=True)
print("Tutto bene" if not ERRORI else f"Prove fallite: {', '.join(ERRORI)}")
sys.stdout.flush()
os._exit(1 if ERRORI else 0)          # senza aspettare la distruzione delle finestre
