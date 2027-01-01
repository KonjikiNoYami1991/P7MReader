"""Prova dei formati ASiC (ETSI EN 319 162) e JAdES (ETSI TS 119 182-1).
Uso:  python packaging/prova_formati.py   (esce con 0 se tutto va come deve; stesse prove in PostaReader)

- ASiC-S e ASiC-E con firme CAdES, XAdES e marche temporali: validi, alterati, con documenti tolti, aggiunti o scambiati
- JAdES compatta e JSON, contenuto incluso o staccato (sigD), marche e controfirme
- file ostili: ZIP bomb, nomi doppi, percorsi malevoli, entita' XML, algoritmo «none», HMAC, chiavi e indirizzi presi dal file
Certificati, firme e marche si creano qui; nessuna connessione.
"""
import asyncio
import os
import pathlib
import shutil
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["P7MREADER_LANG"] = "it"
sys.path.insert(0, RADICE)
os.chdir(RADICE)
import P7MReader as m  # noqa: E402
from PyQt6.QtWidgets import QApplication, QFileDialog  # noqa: E402

app = QApplication(sys.argv[:1])
m.Impostazioni.salva = lambda self: None          # le impostazioni di chi esegue la prova non si toccano
LAVORO = tempfile.mkdtemp(prefix="p7m-prova-formati-")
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


import base64
import datetime
import hashlib
import io
import json
import struct
import time
import zipfile
from asn1crypto import keys as a_keys, x509 as a_x509
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from lxml import etree
from pyhanko.sign import signers, timestamps
from pyhanko_certvalidator.registry import SimpleCertificateStore

DER = serialization.Encoding.DER
ORA = datetime.datetime.now(datetime.timezone.utc)
DS, EXC = "http://www.w3.org/2000/09/xmldsig#", "http://www.w3.org/2001/10/xml-exc-c14n#"
SHA = "http://www.w3.org/2001/04/xmlenc#sha256"
ASIC = "http://uri.etsi.org/02918/v1.2.1#"


# ---------- certificati, firme e marche di prova ----------
def certificato(nome, k, emittente=None, k_em=None, ca=False, tsa=False):
    n = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, nome)])
    b = (x509.CertificateBuilder().subject_name(n).issuer_name(emittente.subject if emittente else n).public_key(k.public_key())
         .serial_number(x509.random_serial_number()).not_valid_before(ORA - datetime.timedelta(days=900))
         .not_valid_after(ORA + datetime.timedelta(days=900)).add_extension(x509.BasicConstraints(ca, None), True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(k.public_key()), False)
         .add_extension(x509.KeyUsage(True, not ca, False, False, False, ca, ca, False, False), True))
    if emittente:
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(k_em.public_key()), False)
    if tsa:
        b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.TIME_STAMPING]), True)
    return b.sign(k_em or k, hashes.SHA256())


asn = lambda c: a_x509.Certificate.load(c.public_bytes(DER))
asn_chiave = lambda k: a_keys.PrivateKeyInfo.load(k.private_bytes(DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
b64 = lambda d: base64.b64encode(d).decode()
b64u = lambda d: base64.urlsafe_b64encode(d).rstrip(b"=").decode()
nuova_rsa = lambda: rsa.generate_private_key(public_exponent=65537, key_size=2048)


def raccolta(*certificati):
    s = SimpleCertificateStore()
    s.register_multiple([asn(c) for c in certificati])
    return s


k_ca, k_rsa, k_tsa, k_falsa = (nuova_rsa() for _ in range(4))
k_ec, k_ed = ec.generate_private_key(ec.SECP256R1()), ed25519.Ed25519PrivateKey.generate()
CA = certificato("CA di prova", k_ca, ca=True)
RSA_, EC_, ED_ = (certificato(f"Firmatario {n}", k, CA, k_ca) for n, k in (("RSA", k_rsa), ("EC", k_ec), ("Ed25519", k_ed)))
ALTRO = certificato("Un altro firmatario", k_falsa, CA, k_ca)
FALSO = certificato("Firmatario inventato", k_falsa)
TSA = certificato("TSA di prova", k_tsa, CA, k_ca, tsa=True)
file_ca = os.path.join(LAVORO, "ca.cer")
with open(file_ca, "wb") as f:
    f.write(CA.public_bytes(DER))
m.IMP.d.update(radici_extra=[file_ca], revoca=False, convalida_rigorosa=False, estrai_annidati=True)
m.ARCHIVIO.ricarica()


def cades(dati, staccata=True, c=RSA_, k=k_rsa):
    firmatario = signers.SimpleSigner(signing_cert=asn(c), signing_key=asn_chiave(k), cert_registry=raccolta(CA))
    return asyncio.run(firmatario.async_sign_general_data(dati, "sha256", detached=staccata)).dump()


def marca(dati):
    return asyncio.run(timestamps.DummyTimeStamper(asn(TSA), asn_chiave(k_tsa), certs_to_embed=raccolta(CA))
                       .async_timestamp(hashlib.sha256(dati).digest(), "sha256")).dump()


def contenitore(voci, mime="application/vnd.etsi.asic-e+zip"):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        if mime:
            z.writestr(zipfile.ZipInfo("mimetype"), mime)
        for nome, dati in voci if isinstance(voci, list) else voci.items():
            z.writestr(nome, dati)
    return b.getvalue()


def manifesto(firma, docs):
    righe = "".join(f'<a:DataObjectReference URI="{n}"><ds:DigestMethod Algorithm="{SHA}"/>'
                    f'<ds:DigestValue>{b64(hashlib.sha256(d).digest())}</ds:DigestValue></a:DataObjectReference>' for n, d in docs.items())
    return f'<a:ASiCManifest xmlns:a="{ASIC}" xmlns:ds="{DS}"><a:SigReference URI="{firma}"/>{righe}</a:ASiCManifest>'.encode()


def xades(docs, c=RSA_, k=k_rsa, trasf=""):
    """signatures.xml con una firma staccata. docs: {URI o None (riferimento implicito): dati su cui calcolare l'impronta}"""
    rif = "".join(f'<ds:Reference{"" if u is None else f""" URI="{u}" """}>{trasf}<ds:DigestMethod Algorithm="{SHA}"/>'
                  f'<ds:DigestValue>{b64(hashlib.sha256(d).digest())}</ds:DigestValue></ds:Reference>' for u, d in docs.items())
    radice = etree.fromstring(
        f'<a:XAdESSignatures xmlns:a="{ASIC}"><ds:Signature xmlns:ds="{DS}"><ds:SignedInfo><ds:CanonicalizationMethod Algorithm="{EXC}"/>'
        f'<ds:SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>{rif}</ds:SignedInfo><ds:SignatureValue/>'
        f'<ds:KeyInfo><ds:X509Data><ds:X509Certificate>{b64(c.public_bytes(DER))}</ds:X509Certificate></ds:X509Data></ds:KeyInfo>'
        '</ds:Signature></a:XAdESSignatures>')
    radice[0][1].text = b64(k.sign(etree.tostring(radice[0][0], method="c14n", exclusive=True), padding.PKCS1v15(), hashes.SHA256()))
    return etree.tostring(radice)


def esito(nome, dati, atteso, *parole):
    r = verifica(nome, dati)
    testo = " ".join([r.esito, *r.note, *(c.dettaglio for f in r.firme for c in f.controlli)])
    controlla(f"{nome}: {r.formato}, {r.stato} ({r.esito[:110]})", r.stato == atteso and all(p in testo for p in parole))
    return r


# ---------- ASiC: contenitori buoni ----------
UNO, DUE = b"Primo documento\n", b"%PDF-1.4 secondo documento\n"
DOCS = {"uno.txt": UNO, "atti/due.pdf": DUE}
MAN = manifesto("META-INF/signature001.p7s", DOCS)
E_CADES = {**DOCS, "META-INF/ASiCManifest001.xml": MAN, "META-INF/signature001.p7s": cades(MAN)}
S_MIME = "application/vnd.etsi.asic-s+zip"
r = esito("s-cades.asics", contenitore({"uno.txt": UNO, "META-INF/signature.p7s": cades(UNO)}, S_MIME), "ok")
controlla("ASiC-S CAdES: formato, documento e firmatario", (r.formato, r.nome_contenuto, r.firme[0].firmatario) == ("ASiC-S", "uno.txt", "Firmatario RSA"))
esito("s-xades.asics", contenitore({"uno.txt": UNO, "META-INF/signatures.xml": xades({"uno.txt": UNO})}, S_MIME), "ok")
esito("s-xades-implicito.scs", contenitore({"uno.txt": UNO, "META-INF/signatures.xml": xades({None: UNO})}, S_MIME), "ok")
esito("senza-mimetype.zip", contenitore({"uno.txt": UNO, "META-INF/signature.p7s": cades(UNO)}, None), "ok")
r = esito("s-marca.asics", contenitore({"uno.txt": UNO, "META-INF/timestamp.tst": marca(UNO)}, S_MIME), "ok", "solo una marca temporale")
controlla("ASiC-S con sola marca: non e' una firma", r.firme[0].tipo == "Marca temporale del documento")
r = esito("e-cades.asice", contenitore(E_CADES), "ok", "firmati tutti i documenti")
controlla("ASiC-E CAdES: TRY_LATER senza revoca, mai TOTAL-PASSED", r.formato == "ASiC-E" and r.firme[0].sotto_indicazione == "TRY_LATER")
esito("e-xades.sce", contenitore({**DOCS, "META-INF/signatures0.xml": xades({"uno.txt": UNO, "atti%2Fdue.pdf": DUE})}), "ok")
XML = b'<r  b="2"   a="1"><v/></r>'
c14n = f'<ds:Transforms><ds:Transform Algorithm="{EXC}"/></ds:Transforms>'
esito("e-xades-c14n.asice", contenitore({"d.xml": XML, "META-INF/signatures.xml": xades({"d.xml": b'<r a="1" b="2"><v></v></r>'}, trasf=c14n)}), "ok")
man_t = manifesto("META-INF/timestamp1.tst", {**DOCS, "META-INF/signature001.p7s": E_CADES["META-INF/signature001.p7s"]})
esito("e-archivio.asice", contenitore({**E_CADES, "META-INF/ASiCArchiveManifest.xml": man_t, "META-INF/timestamp1.tst": marca(man_t)}), "ok")
grezzo = contenitore({"perché.txt": UNO, "META-INF/signatures.xml": xades({"perch%C3%A9.txt": UNO})})
b = bytearray(grezzo)                                   # stesso ZIP, ma senza dichiarare che i nomi sono in UTF-8
for segno, posto in ((b"PK\x03\x04", 6), (b"PK\x01\x02", 8)):
    i = b.find(segno)
    while i >= 0:
        b[i + posto + 1] &= ~8
        i = b.find(segno, i + 4)
controlla("la prova toglie davvero l'indicazione UTF-8", bytes(b) != grezzo)
esito("accenti.asice", bytes(b), "ok", "perché.txt")

# ---------- ASiC: documenti cambiati, tolti o aggiunti ----------
r = esito("alterato.asice", contenitore({**E_CADES, "uno.txt": b"Primo documento!"}), "error", "l'impronta di «uno.txt» non corrisponde")
controlla("documento alterato: HASH_FAILURE", r.firme[0].sotto_indicazione == "HASH_FAILURE")
r = esito("tolto.asice", contenitore({k: v for k, v in E_CADES.items() if k != "uno.txt"}), "error", "non trovato nel contenitore")
controlla("documento tolto: SIGNED_DATA_NOT_FOUND", r.firme[0].sotto_indicazione == "SIGNED_DATA_NOT_FOUND")
esito("aggiunto.asice", contenitore({**E_CADES, "aggiunto.pdf": DUE}), "warn", "aggiunto.pdf")
esito("aggiunto-s.asics", contenitore({"uno.txt": UNO, "due.txt": DUE, "META-INF/signatures.xml": xades({"uno.txt": UNO})}, S_MIME), "warn", "due.txt")
esito("s-alterato.asics", contenitore({"uno.txt": DUE, "META-INF/signature.p7s": cades(UNO)}, S_MIME), "error")
esito("s-contenuto-dentro.asics", contenitore({"uno.txt": DUE, "META-INF/signature.p7s": cades(UNO, staccata=False)}, S_MIME), "error")
esito("manifesto-cambiato.asice", contenitore({**E_CADES, "META-INF/ASiCManifest001.xml": manifesto("META-INF/signature001.p7s", {"uno.txt": UNO})}), "error")
esito("marca-d-altro.asics", contenitore({"uno.txt": UNO, "META-INF/timestamp.tst": marca(DUE)}, S_MIME), "error")
esito("firma-di-se-stessa.asice", contenitore({"uno.txt": UNO, "META-INF/signatures.xml": xades({"META-INF/altro.xml": DUE}), "META-INF/altro.xml": DUE}), "warn",
      "nessun documento")
esito("inventato.asics", contenitore({"uno.txt": UNO, "META-INF/signature.p7s": cades(UNO, c=FALSO, k=k_falsa)}, S_MIME), "error")
esito("orfana.asice", contenitore({**DOCS, "META-INF/signature.p7s": cades(UNO)}), "warn", "non indica quali documenti firma")
esito("senza-firma.asice", contenitore(DOCS), "none")
esito("evidence.asice", contenitore({**E_CADES, "META-INF/evidencerecord.ers": b"x"}), "warn", "non verificato")
esito("solo-evidence.asics", contenitore({"uno.txt": UNO, "META-INF/evidencerecord.ers": b"x"}, S_MIME), "warn", "non verificato")
esito("indirizzo.asice", contenitore({"uno.txt": UNO, "META-INF/signatures.xml": xades({"http://127.0.0.1:9/uno.txt": UNO})}), "warn", "riferimento esterno")
esito("fuori.asice", contenitore({"uno.txt": UNO, "META-INF/signatures.xml": xades({"../uno.txt": UNO})}), "error")
odt = contenitore({"content.xml": XML, "META-INF/documentsignatures.xml": xades({"content.xml": XML})}, "application/vnd.oasis.opendocument.text")
controlla("un ODT firmato resta un ODT", m.sniff_contenuto(odt)[1] == ".odt" and m.tipo_asic(io.BytesIO(odt)) == "")

# ---------- ASiC: file costruiti per fare danni ----------
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    esito("doppio.asice", contenitore([*E_CADES.items(), ("uno.txt", DUE)]), "error", "compare più volte")
    esito("doppio-barra.asice", contenitore([*E_CADES.items(), ("/uno.txt", DUE)]), "error", "compare più volte")
b = bytearray(contenitore({"zeri.bin": bytes(60_000_000), "META-INF/signature.p7s": cades(UNO)}, S_MIME))
massimo, m.MAX_ASIC = m.MAX_ASIC, 1_000_000
esito("bomba.asics", bytes(b), "error", "troppo grande")
for segno, posto in ((b"PK\x03\x04", 22), (b"PK\x01\x02", 24)):       # la stessa, ma dichiara 10 byte
    i = b.find(b"zeri.bin", b.find(segno)) if segno == b"PK\x03\x04" else b.rfind(b"zeri.bin")
    i = b.rfind(segno, 0, i)
    b[i + posto:i + posto + 4] = struct.pack("<I", 10)
inizio = time.monotonic()
esito("bomba-bugiarda.asics", bytes(b), "error", "è danneggiato")
controlla("bomba: risposta immediata", time.monotonic() - inizio < 5)
m.MAX_ASIC = massimo
esito("rotto.asice", contenitore(E_CADES)[:-60], "error")
segreto = os.path.join(LAVORO, "segreto.txt")
with open(segreto, "w") as f:
    f.write("SEGRETO")
xxe = f'<!DOCTYPE a [<!ENTITY x SYSTEM "{pathlib.Path(segreto).as_uri()}"><!ENTITY b "{"y" * 1000}"><!ENTITY c "{"&b;" * 1000}"><!ENTITY d "{"&c;" * 1000}">]>'.encode()
esito("entita-gonfiate.asice", contenitore({**DOCS, "META-INF/signatures.xml": xxe + b"<a>&d;</a>"}), "error")
r = esito("xxe.asice", contenitore({**DOCS, "META-INF/signatures.xml": xxe + b"<a>&x;</a>"}), "none")
controlla("entita' esterne: nessuna lettura", "SEGRETO" not in m.report_testuale(r))
for brutto, atteso in (("../../fuori.txt", "fuori.txt"), ("/etc/cron.d/x", "etc/cron.d/x"), ("C:\\Windows\\a.dll", "C_/Windows/a.dll"), ("..", "documento"),
                       ("a/../../b.txt", "a/b.txt"), ("CON.txt", "_CON.txt"), ("fattura\u202efdp.exe", "fattura_fdp.exe"), ("nome. . ", "nome")):
    controlla(f"percorso sicuro: {brutto!r}", m._percorso_sicuro(brutto).replace(os.sep, "/") == atteso)
controlla("nomi lunghissimi accorciati", len(m._percorso_sicuro("è" * 500 + ".pdf").encode()) < 200 and m._percorso_sicuro("è" * 500 + ".pdf").endswith(".pdf"))
try:
    docs = m.documenti_asic(contenitore([("../uno.txt", UNO), ("x/../uno.txt", DUE), ("UNO.txt", DUE)]))
    controlla("estrazione: stessi nomi dopo la pulizia, nessuno perso", sorted(n.replace(os.sep, "/") for n, _d in docs) == ["UNO (2).txt", "uno.txt", "x/uno.txt"])
except Exception as e:
    controlla(f"estrazione: {e}", False)


# ---------- JAdES ----------
def jws(payload=UNO, alg="RS256", c=RSA_, k=k_rsa, forma="compatta", extra=None, togli=(), header=None, staccato=False, firma=None, etsiu=None):
    """Firma JWS con le intestazioni JAdES. payload: byte; staccato: non si include nel file."""
    prot = {"alg": alg, "iat": int(ORA.timestamp()) - 60, "x5t#S256": b64u(hashlib.sha256(c.public_bytes(DER)).digest()),
            "x5c": [b64(x.public_bytes(DER)) for x in (c, CA)], **(extra or {})}
    for t in togli:
        prot.pop(t)
    p = b64u(json.dumps(prot).encode())
    corpo = payload.decode() if prot.get("b64") is False else b64u(payload)
    dati = f"{p}.{corpo}".encode()
    if firma is None:
        h = {"256": hashes.SHA256(), "384": hashes.SHA384(), "512": hashes.SHA512()}.get(alg[-3:])
        if isinstance(k, rsa.RSAPrivateKey):
            firma = k.sign(dati, padding.PSS(padding.MGF1(h), h.digest_size) if alg.startswith("PS") else padding.PKCS1v15(), h or hashes.SHA256())
        elif isinstance(k, ec.EllipticCurvePrivateKey):
            firma = b"".join(x.to_bytes(32, "big") for x in decode_dss_signature(k.sign(dati, ec.ECDSA(h or hashes.SHA256()))))
        else:
            firma = k.sign(dati)
    s = b64u(firma)
    if forma == "compatta":
        return f"{p}.{'' if staccato else corpo}.{s}".encode()
    voce = {"protected": p, "signature": s}
    header = {**(header or {}), **({"etsiU": etsiu(s)} if etsiu else {})}
    if header:
        voce["header"] = header
    corpo = {} if staccato else {"payload": corpo}
    return json.dumps({**corpo, **voce} if forma == "piatta" else {**corpo, "signatures": [voce]}).encode()


r = esito("uno.txt.jws", jws(), "ok")
controlla("JAdES: formato, data, documento contenuto", (r.formato, r.nome_contenuto, r.firme[0].fonte_data) == ("JAdES", "uno.txt", "Parametro iat (JAdES)"))
esito("piatta.json", jws(forma="piatta"), "ok")
r = esito("generale.json", jws(DUE, forma="generale"), "ok")
controlla("JAdES: l'estensione viene dal contenuto", r.nome_contenuto == "generale.pdf")
for alg, c, k in (("PS256", RSA_, k_rsa), ("RS512", RSA_, k_rsa), ("ES256", EC_, k_ec), ("EdDSA", ED_, k_ed), ("Ed25519", ED_, k_ed)):
    esito(f"{alg}.json", jws(alg=alg, c=c, k=k, forma="piatta"), "ok")
esito("sigT.json", jws(extra={"sigT": "2026-12-01T10:00:00Z"}, togli=("iat",)), "ok")
esito("b64-false.json", jws(b"testo in chiaro", forma="piatta", extra={"b64": False, "crit": ["b64"]}), "ok")
controlla("b64=false: contenuto letto com'e'", m.contenuto_jws(jws(b"testo in chiaro", forma="piatta", extra={"b64": False, "crit": ["b64"]})) == b"testo in chiaro")
x5c = [b64(RSA_.public_bytes(DER))]
esito("x5c-non-firmato.json", jws(forma="piatta", togli=("x5c",), header={"x5c": x5c}), "ok")      # Reg. 2026/248, allegato I
r = verifica("senza-riferimento.json", jws(forma="piatta", togli=("x5c", "x5t#S256"), header={"x5c": x5c}))
controlla("certificato non legato alla firma: lo si dice", any("nessun riferimento firmato" in c.dettaglio for c in r.firme[0].controlli))
xvals = lambda s: [b64u(json.dumps({"xVals": [{"x509Cert": {"val": x5c[0]}}]}).encode())]
esito("certificato-in-xVals.json", jws(forma="piatta", togli=("x5c",), etsiu=xvals), "ok")
marcata = jws(forma="piatta", etsiu=lambda s: [{"sigTst": {"tstTokens": [{"val": b64(marca(s.encode()))}]}}])
r = esito("marcata.json", marcata, "ok")
controlla("JAdES con marca temporale valida", r.firme[0].marca_valida is True)
r = esito("marca-d-altro.json", jws(forma="piatta", etsiu=lambda s: [{"sigTst": {"tstTokens": [{"val": b64(marca(b"altro"))}]}}]), "warn")
controlla("marca di un'altra firma: nessuna data certa", r.firme[0].marca_valida is False)
controfirma = lambda s: [{"cSig": jws(base64.urlsafe_b64decode(s + "=="), c=ALTRO, k=k_falsa).decode()}]
r = esito("controfirma.json", jws(forma="piatta", etsiu=controfirma), "ok")
controlla("controfirma riconosciuta", [f.tipo for f in r.firme] == ["Firma", "Controfirma"])
esito("controfirma-d-altro.json", jws(forma="piatta", etsiu=lambda s: [{"cSig": jws(b"altro", c=ALTRO, k=k_falsa).decode()}]), "error", "non riguarda questa firma")

# ---------- JAdES: firme alterate e trucchi noti dei JWS ----------
t = jws().split(b".")
esito("alterata.json", b".".join([t[0], b64u(DUE).encode(), t[2]]), "error", "firma crittografica non valida")
esito("none.json", jws(alg="none", firma=b""), "error", "nessuna firma crittografica")
esito("none-maiuscole.json", jws(alg="NONE"), "warn", "non supportato")
import hmac
p = b64u(json.dumps({"alg": "HS256", "x5c": x5c}).encode()) + "." + b64u(UNO)
pem = RSA_.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
esito("hmac.json", f"{p}.{b64u(hmac.new(pem, p.encode(), 'sha256').digest())}".encode(), "error", "chiave condivisa")
esito("tipo-chiave.json", jws(alg="ES256"), "error", "non è del tipo richiesto")
esito("altra-chiave.json", jws(k=k_falsa), "error")
esito("altro-certificato.json", jws(k=k_falsa, c=ALTRO, extra={"x5c": x5c}), "error")
jwk = k_falsa.public_key().public_numbers()
n = lambda v: b64u(v.to_bytes((v.bit_length() + 7) // 8, "big"))
solo_chiave = jws(k=k_falsa, togli=("x5c", "x5t#S256"), extra={"jwk": {"kty": "RSA", "n": n(jwk.n), "e": n(jwk.e)}, "jku": "http://127.0.0.1:9/k", "x5u": "http://127.0.0.1:9/c"})
esito("solo-jwk.json", solo_chiave, "error", "non presente nella firma")
esito("inventato.json", jws(k=k_falsa, c=FALSO), "error")
esito("crit-ignoto.json", jws(extra={"crit": ["http://x.example/limite"], "http://x.example/limite": 1}), "warn", "parametro critico non supportato")
esito("crit-assente.json", jws(extra={"crit": ["exp"]}), "error")
esito("b64-non-critico.json", jws(b"testo", forma="piatta", extra={"b64": False}), "error", "b64")
esito("nomi-doppi.json", jws(forma="piatta").replace(b'{"payload"', b'{"payload": "QQ", "payload"'), "error", "nomi ripetuti")
esito("contenuto-sporco.json", jws(forma="piatta").replace(b'"payload": "', b'"payload": "@'), "warn", "base64url")
due = [json.loads(jws(forma="piatta", extra=e)) for e in ({}, {"b64": False, "crit": ["b64"]})]
esito("codifiche-miste.json", json.dumps({"payload": due[0]["payload"], "signatures": [{k: d[k] for k in ("protected", "signature")} for d in due]}).encode(),
      "error", "ambigua")
esito("annidato.json", b'{"signature":"a","protected":' + b"[" * 200_000, "error")
esito("dati.json", b'{"nome": "un JSON qualunque", "signature": "a mano"}', "none")
controlla("un testo con due punti non e' un JWS", not m.e_jades(b"nota.del.giorno") and not m.e_jades(b"1.2.3"))

# ---------- JAdES: documento staccato (sigD), mai percorsi o indirizzi presi dal file ----------
def sigd(nomi, docs=None, modo="ObjectIdByURIHash", **altro):
    d = {"mId": "http://uri.etsi.org/19182/" + modo, "pars": nomi}
    if docs:
        d.update(hashM="S256", hashV=[b64u(hashlib.sha256(b64u(x).encode()).digest()) for x in docs])
    return {"sigD": {**d, **altro}, "crit": ["sigD"]}


accanto = {"uno.txt": UNO, "due.pdf": DUE, "staccata.txt": UNO}
for nome, dati in accanto.items():
    with open(os.path.join(LAVORO, nome), "wb") as f:
        f.write(dati)
esito("staccata.txt.json", jws(forma="piatta", staccato=True), "ok", "staccata.txt")
esito("senza-originale.json", jws(forma="piatta", staccato=True), "warn", "documento originale non disponibile")
esito("sigD.json", jws(b"", extra=sigd(["uno.txt", "due.pdf"], [UNO, DUE]), staccato=True, forma="piatta"), "ok", "due.pdf")
esito("sigD-alterato.json", jws(b"", extra=sigd(["uno.txt"], [DUE]), staccato=True, forma="piatta"), "error", "non corrisponde")
esito("sigD-manca.json", jws(b"", extra=sigd(["altro.txt"], [UNO]), staccato=True, forma="piatta"), "warn", "non disponibile accanto")
esito("sigD-uri.json", jws(extra=sigd(["uno.txt"], modo="ObjectIdByURI"), staccato=True, forma="piatta"), "ok")
esito("sigD-http.json", jws(b"", extra=sigd(["host"], modo="HttpHeaders"), staccato=True, forma="piatta"), "warn", "HttpHeaders")
esito("sigD-incluso.json", jws(extra=sigd(["uno.txt"], [UNO]), forma="piatta"), "warn", "non ammessa")
for brutto in (segreto, "../segreto.txt", "file://" + segreto, "http://127.0.0.1:9/uno.txt", "\\\\server\\c$\\uno.txt", "%2e%2e%2fsegreto.txt"):
    esito(f"sigD-percorso-{abs(hash(brutto)) % 1000}.json", jws(b"", extra=sigd([brutto], [b"SEGRETO"]), staccato=True, forma="piatta"), "warn", "non disponibile accanto")

# ---------- lo ZIP o il JSON dentro un .p7m, rapporti ----------
r = verifica("atti.asice.p7m", cades(contenitore(E_CADES), staccata=False))
controlla(f"ASiC dentro un .p7m: {r.nome_contenuto} ({r.tipo_contenuto})", r.stato == "ok" and (r.nome_contenuto, r.tipo_contenuto) == ("atti.asice", "ASiC"))
tutti = [verifica("e-cades.asice", contenitore(E_CADES)), verifica("marcata.json", marcata), verifica("t.asics", contenitore({"u": UNO, "META-INF/timestamp.tst": marca(UNO)}, S_MIME))]
rapporto = etree.fromstring(m.rapporto_etsi(tutti))
controlla("rapporto ETSI: una voce per firma", len(rapporto.findall("{*}SignatureValidationReport")) == 3)
controlla("rapporto HTML e testo", "ASiC-E" in m.report_testuale(tutti[0]) and "marcata.json" in m.html_rapporto(tutti))

# ---------- estrazione su disco e dalla finestra, ricerca nelle cartelle ----------
def albero(cartella):
    return sorted(os.path.relpath(os.path.join(d, f), cartella).replace(os.sep, "/") for d, _s, ff in os.walk(cartella) for f in ff)


fuori = os.path.join(LAVORO, "estratti", "qui")
sorgente = lambda nome, dati: verifica(nome, dati).percorso
stato, dove = m.estrai_p7m_su_disco(sorgente("atti.asice", contenitore(E_CADES)), fuori)
controlla(f"piu' documenti: cartella col nome del contenitore ({stato})", stato == "ok" and albero(fuori) == ["atti/atti/due.pdf", "atti/uno.txt"])
controlla("seconda estrazione: gia' presente", m.estrai_p7m_su_disco(os.path.join(LAVORO, "atti.asice"), fuori)[0] == "duplicato")
stato, dove = m.estrai_p7m_su_disco(sorgente("cattivo.asice", contenitore([("../../evaso.txt", UNO), ("/evaso2.txt", DUE), ("META-INF/signature.p7s", b"x")])), fuori)
controlla("percorsi malevoli: tutto dentro la cartella", stato == "ok" and albero(dove) == ["evaso.txt", "evaso2.txt"] and not os.path.exists(os.path.join(LAVORO, "evaso.txt")))
stato, dove = m.estrai_p7m_su_disco(sorgente("lettera.txt.json", jws()), fuori)
controlla(f"JAdES: documento estratto ({os.path.basename(dove)})", stato == "ok" and os.path.basename(dove) == "lettera.txt" and open(dove, "rb").read() == UNO)
controlla("JAdES staccata: niente da estrarre", m.estrai_p7m_su_disco(os.path.join(LAVORO, "sigD.json"), fuori)[0] == "errore")
controlla("cartelle: dei .json solo quelli firmati", [m.da_elaborare(LAVORO, n, m.ESTENSIONI_VERIFICA) for n in ("dati.json", "piatta.json", "e-cades.asice", "uno.txt")]
          == [False, True, True, False])
pannello, aperti, avvisi = m.Finestra([]).verifica, [], []
m.apri_con_sistema = lambda p: aperti.append(p) or True
m.avviso = lambda _p, _t, testo, *_: avvisi.append(testo)
pannello.apri(verifica("atti.asice", contenitore(E_CADES)))
controlla("apri un contenitore con piu' documenti: si apre la cartella", len(aperti) == 1 and albero(aperti[0]) == ["atti/due.pdf", "uno.txt"])
shutil.rmtree(os.path.dirname(aperti[0]), ignore_errors=True)
pannello.apri(verifica("piatta.json", jws(forma="piatta")))
controlla("apri una JAdES: si apre il documento", len(aperti) == 2 and open(aperti[1], "rb").read() == UNO)
os.remove(aperti[1])
scelta = os.path.join(LAVORO, "scelta")
QFileDialog.getExistingDirectory = staticmethod(lambda *a, **k: scelta)
pannello.estrai_singolo(verifica("atti.asice", contenitore(E_CADES)))
controlla("«Estrai…» con piu' documenti: si sceglie la cartella", albero(scelta) == ["atti/atti/due.pdf", "atti/uno.txt"] and not avvisi)

shutil.rmtree(LAVORO, ignore_errors=True)
print("Tutto bene" if not ERRORI else f"Prove fallite: {', '.join(ERRORI)}")
sys.stdout.flush()
os._exit(1 if ERRORI else 0)          # senza aspettare la distruzione delle finestre
