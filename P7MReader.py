"""
P7MReader 3.4.0 - Verifica firme digitali ed estrazione documenti
Supporto: CAdES (.p7m, .p7s, anche annidati / base64), PAdES (.pdf), XAdES (.xml, fatture elettroniche), JAdES (.json, .jws),
contenitori ASiC-S e ASiC-E (.asics, .asice)

Uso:    python P7MReader.py [file o cartelle...]      python P7MReader.py --selftest
Build:  build_p7mreader.bat  (PyInstaller, P7MReader.spec)
Dipendenze: python -m pip install -r requirements.txt

Changelog
3.4.0 (2027-01-01)
- Nuovo: contenitori ASiC-S e ASiC-E (.asics, .scs, .asice, .sce) con firme CAdES o XAdES e marche temporali. Si verifica ogni
  firma sui documenti del contenitore; un documento aggiunto senza firma da' "Attenzione", uno cambiato o tolto "Non valido"
- Nuovo: firme JAdES (.json, .jws, .jades), con il documento dentro la firma o in un file accanto, piu' firme, controfirme e
  marche temporali
- Nuovo: "Estrai..." ricava i documenti anche da ASiC e JAdES. Nelle cartelle i .json si guardano solo se contengono una firma
- Norme: sono i formati che gli enti pubblici devono riconoscere dal 23/02/2027 (Regolamento di esecuzione (UE) 2026/248)
- Limiti dichiarati: evidence record, intestazioni HTTP firmate e documenti su Internet non si verificano: l'esito e'
  "Attenzione" con il motivo, mai "Verificato". Le marche d'archivio JAdES non si verificano e una nota lo dice. Nessun
  indirizzo scritto in una firma JAdES viene aperto
- Sicurezza: limiti su dimensioni e numero di file dei contenitori, nomi doppi o con percorsi rifiutati
- packaging/prova_formati.py: prova dei nuovi formati nella build

3.3.3 (2027-01-01)
- Sicurezza: una marca temporale vale come data certa solo se il certificato di chi l'ha emessa arriva a una radice
  attendibile. Prima bastava una marca creata da un'autorita' inventata per far risultare "Verificato" un documento
  firmato con un certificato revocato o scaduto; ora la marca e' segnalata e la firma si valuta senza
- Sicurezza: prima di aprire un contenuto che puo' eseguire codice (.exe, .js, .lnk, file di Office con macro...) si chiede
  conferma, come in PostaReader
- Corretto: "Estrai..." non puo' piu' svuotare il .p7m originale scelto per sbaglio come destinazione; se l'estrazione
  non riesce anche un file esistente resta com'era
- Corretto: l'esito non dipende piu' dall'ordine dei file (un .p7m senza certificato intermedio faceva risultare non validi
  anche gli altri dello stesso firmatario); una verifica fatta senza rete si ripete davvero quando la rete torna
- Corretto: in un PDF certificato le modifiche che il firmatario non ha ammesso danno "Non valido" e non "Attenzione"
- Corretto: le firme XML con InclusiveNamespaces PrefixList (exc-c14n) non risultano piu' alterate; delle firme XAdES con piu'
  marche si legge quella della firma e non una marca di altro tipo
- Corretto: nei report CSV i testi che iniziano con = + - @ non diventano formule in Excel
- Sicurezza: pyhanko 0.38.3, la libreria che legge i PDF firmati: corregge alcune vulnerabilita' nel riconoscere le modifiche
  fatte dopo la firma. Qualche PDF costruito male, prima accettato, puo' ora essere segnalato. Aggiornate anche attrs e pycparser
- Norme: la LOTL europea vale solo se la firma un certificato pubblicato dalla Commissione (ETSI TS 119 615), anche quando i
  certificati cambiano ("pivot LOTL"). Prima bastava che la sua firma fosse integra
- Norme: l'esito ETSI e' TOTAL-PASSED solo se i dati di revoca del firmatario non hanno piu' di 24 ore, come chiede il
  Regolamento di esecuzione (UE) 2025/1945; altrimenti INDETERMINATE / TRY_LATER. L'esito "Verificato" non cambia, tranne che
  con la convalida rigorosa
- Norme: per le chiavi RSA e DSA sotto i 3000 bit e per SHA-224 si legge la fine d'uso prevista da ETSI TS 119 312 V2.2.1
  (31/12/2028). Oggi non cambia nessun esito: dopo quella data daranno "Attenzione", salvo marca temporale precedente
- packaging/prova_motore.py: prova di questi casi nella build

3.3.2 (2026-12-26)
- Sicurezza: pyhanko-certvalidator 0.33.2, la libreria che convalida i certificati. La firma delle liste di revoca (CRL)
  si controlla anche quando la lista riguarda il certificato di chi l'ha emessa; una lista firmata da un soggetto non
  autorizzato dalla CA non viene accettata; certificati e liste si distinguono dall'impronta e non dal valore della firma,
  che si puo' copiare; i vincoli della CA sui nomi DNS si applicano anche se vuoti o con il punto iniziale
- Le regole di verifica di P7MReader non cambiano: un esito puo' essere diverso solo nei casi qui sopra. Le altre
  librerie erano gia' le piu' recenti

3.3.1 (2026-12-22)
- Motore delle firme allineato a PostaReader, il programma fratello che usa lo stesso motore: gli esiti si calcolano
  con le stesse regole di prima, cambiano le radici attendibili e i download su macOS e Linux
- Corretto: su macOS e Linux Trusted List AgID, LOTL e certificati intermedi si scaricano anche quando il programma
  compilato non trova i certificati HTTPS del sistema; prima in quel caso restava in uso la copia della lista inclusa
- Aggiunto: su macOS e Linux le radici attendibili sono quelle del sistema (portachiavi di macOS, raccolta CA della
  distribuzione), comprese le CA aggiunte dall'amministratore; prima si usava solo l'elenco di certifi
- Corretto: un file di CA in formato PEM con commenti in testa ora viene letto
- Corretto: Verifica ed Estrazione avviate insieme non si disturbano piu' nella convalida dello stesso certificato
- macOS: la versione minima e' la 14, richiesta da Qt 6.12; il README e l'app indicavano ancora la 12
- Librerie a versione fissa in requirements.txt e requirements-build.txt; pacchetti compilati con Python 3.15
- packaging/prova_fiducia.py: prova di radici di sistema, HTTPS e file PEM nella build

3.3.0 (2026-12-02)
- Aggiunto: convalida secondo l'art. 32 del Regolamento eIDAS (e 32 bis, 40): per ogni firma i requisiti del par. 1,
  lettere a-h, e del par. 2, voce per voce con il motivo; controllo dello pseudonimo (lett. e), mostrato accanto al nome
- Aggiunto: esito secondo ETSI EN 319 102-1 (TOTAL-PASSED / TOTAL-FAILED / INDETERMINATE e sotto-indicazione) e
  qualificazione secondo ETSI TS 119 172-4 (QESig, QESeal, AdESigQC...), con i codici della libreria DSS della Commissione
- Aggiunto: impostazione "Convalida rigorosa": "Verificato" solo con esito ETSI TOTAL-PASSED
- Aggiunto: rapporto di convalida ETSI TS 119 102-2 (XML), valido secondo lo schema ufficiale v1.4.1
- Aggiunto: rapporto firmato con un certificato dell'utente (.p12 / .pfx): firma XAdES racchiusa nell'XML e versione PDF
  con firma PAdES; P7MReader verifica le proprie firme e scopre ogni modifica
- packaging/prova_convalida.py: prove automatiche (casi sintetici, schema ETSI, firme RSA/ECDSA/PAdES) nella build
- README: sezione sulla convalida secondo l'art. 32 e precisazione sull'art. 33 (servizio qualificato)

3.2.1 (2026-12-02)
- Pacchetti compilati con cryptography 51 e lxml 6.2 (le altre librerie erano gia' le piu' recenti);
  verificato che la Trusted List AgID carichi tutte le radici anche con i controlli X.509 piu' severi di cryptography 51
- Nascosto l'avviso "DSA is deprecated" che cryptography 51 emette all'avvio: le firme DSA si verificano ancora
- Le note di ogni release sono la sezione della versione nel changelog del programma, seguita dall'elenco automatico
  di GitHub; il workflow "Note delle release" riscrive il testo di una release gia' pubblicata
- Build: rilanciare la release su un tag che esiste gia' ricompila il commit del tag (non l'ultimo di main)
  e sostituisce pacchetti, impronte e note invece di fallire

3.2.0 (2026-11-26)
- Aggiunto: aggiornatore integrato. All'avvio (al massimo una volta al giorno, disattivabile) e con
  Impostazioni -> Aggiornamenti -> Controlla ora cerca l'ultima release su GitHub, mostra le novita',
  scarica il pacchetto per il sistema in uso, lo confronta con l'SHA-256 di SHA256SUMS.txt e si sostituisce
  da solo con riavvio (exe Windows, AppImage, tar.gz installato, app macOS). Dove non puo' (sorgente,
  cartella protetta, app aperta dal DMG) scarica il pacchetto verificato e lo mostra
- packaging/prova_aggiornamento.py: prova automatica dell'aggiornatore su Windows, macOS e Linux

3.1.2 (2026-11-26)
- Pacchetti compilati con Python 3.14 e le librerie piu' recenti (PyQt6 6.12, pyhanko 0.38, cryptography 50, lxml 6.1)
- La copia della Trusted List AgID inclusa si aggiorna da sola a ogni compilazione (se ne esiste una piu' recente)
- Build: GitHub Actions aggiornate (checkout/setup-python/upload-artifact v7, download-artifact v8,
  action-gh-release v3) e tempo massimo per le prove di avvio, che non restano piu' appese
- README: confronto con i programmi di firma e verifica dei certificatori italiani, con le fonti

3.1.1 (2026-11-17)
- Corretto: su Linux e macOS il programma compilato si chiudeva all'avvio se il sistema non aveva il database
  dei fusi orari (/usr/share/zoneinfo): pyhanko lo legge appena caricato. Ora tzdata e' incluso nel pacchetto
- Linux: l'AppImage non richiede libfuse2 (runtime statico, basta fuse3); istruzioni per distribuzione
- Prove automatiche su Ubuntu 22.04-26.10, Debian 12-13, Fedora 44-45, Arch, openSUSE, RHEL/Alma/Rocky 9-10,
  Windows Server 2025 e macOS 26 (Apple Silicon e Intel)

3.1 (2026-11-17)
- Aggiunto: interfaccia in inglese, usata automaticamente se Windows non e' in italiano (scelta anche in Impostazioni)
- Aggiunto: Trusted List AgID verificata come fonte autentica: firma XAdES della lista controllata e firmatario
  confrontato con i certificati pubblicati dalla Commissione europea nella List of Trusted Lists (LOTL)
- Aggiunto: stato del certificatore alla data della firma (storico ServiceHistory), qualificazioni eIDAS
  (QSCD, firma/sigillo, Qualifications e criteri di policy) e controllo "Qualificazione eIDAS" (QES, AdES/QC...)
- Aggiunto: marche temporali qualificate riconosciute (servizi TSA/QTST); controllo dell'uso della chiave
- Corretto: i servizi TSA/TSS-QC della lista non erano caricati come radici attendibili per le marche temporali
- Corretto: il certificatore si riconosce anche per chiave/SKI (certificati CA rinnovati), non solo per impronta
- Aggiunto: accessibilita' (WCAG 2.1 AA): focus visibile da tastiera, nomi accessibili per lettori di schermo,
  contrasti portati ad almeno 4.5:1, testo che segue la dimensione scelta in Windows, animazioni disattivabili,
  scorciatoie (Ctrl+O, Ctrl+Maiusc+O, Ctrl+F, Ctrl+1..4, Invio/Spazio per espandere, tasto Menu)
- Aggiunto: --selftest per gli automatismi di build

3.0
- Interfaccia a schede (Inizio, Verifica, Estrazione, Impostazioni) in PyQt6, con 3 temi
- Tabella unica per verifica ed estrazione massiva, con dettagli espandibili: per ogni firma l'elenco dei controlli
- Marca temporale verificata davvero (impronta, firma, TSA): se e' valida la firma si valuta a quella data
- XAdES: verifica crittografica reale (riferimenti, trasformazioni, SignedInfo), prima assente
- Controfirme verificate, legame signing-certificate, algoritmi deboli, data di firma fuori validita',
  revoca non determinabile segnalata, certificati qualificati riconosciuti
- Firme .p7s / detached verificate sul file accanto; tipo del file riconosciuto dal contenuto
- Nomi puliti: via i vari ".pdf (1) (1).p7m", ".p7m (2)", " - Copia"; estensione ricavata dal contenuto
"""
from __future__ import annotations

import os
import sys
import re
import io
import ssl
import csv
import json
import html
import logging
import warnings
import math
import time
import base64
import hashlib
import asyncio
import zipfile
import shutil
import tarfile
import tempfile
import datetime
import threading
import subprocess
import traceback
import weakref
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from PyQt6 import sip
from PyQt6.QtCore import Qt, QObject, QThread, QTimer, QSize, QRectF, QPointF, QByteArray, QUrl, pyqtSignal
from PyQt6.QtGui import (QIcon, QPixmap, QPainter, QPen, QColor, QPolygonF, QLinearGradient, QGuiApplication,
                         QKeySequence, QShortcut, QDesktopServices, QTextCursor)
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton,
                             QLabel, QLineEdit, QFrame, QTabWidget, QScrollArea, QStackedWidget, QTreeWidget,
                             QTreeWidgetItem, QStyledItemDelegate, QHeaderView, QAbstractItemView, QProgressBar,
                             QCheckBox, QComboBox, QFileDialog, QMessageBox, QDialog, QPlainTextEdit,
                             QMenu, QButtonGroup, QSizePolicy, QTextBrowser, QProgressDialog)

# cryptography 51 depreca DSA e pyhanko importa il modulo all'avvio: l'avviso non riguarda l'utente (le rare firme DSA
# si verificano ancora). Solo questo avviso, per messaggio: gli altri restano visibili.
warnings.filterwarnings("ignore", message="DSA is deprecated")
from asn1crypto import cms, x509, pem, tsp
from asn1crypto import core as asn1core
from asn1crypto.core import Void
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko_certvalidator import CertificateValidator, ValidationContext
from pyhanko_certvalidator.errors import PathValidationError

try:
    from pyhanko.sign.validation import async_validate_pdf_signature
except ImportError:
    async_validate_pdf_signature = None
try:
    from pyhanko.sign.validation import validate_pdf_signature
except ImportError:
    validate_pdf_signature = None
try:
    from pyhanko.sign.validation import async_validate_pdf_timestamp
except ImportError:
    async_validate_pdf_timestamp = None

try:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding, ec, rsa, ed25519, ed448
    from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
    from cryptography.exceptions import InvalidSignature
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

try:
    from lxml import etree
except ImportError:
    etree = None

for _nome_log in ("pyhanko", "pyhanko_certvalidator"):      # gli esiti li gestisce il programma: niente traceback sul log
    logging.getLogger(_nome_log).setLevel(logging.CRITICAL)

APP_NAME = "P7MReader"
APP_VERSION = "3.4.0"
ESTENSIONI_ASIC = ('.asics', '.scs', '.asice', '.sce')
ESTENSIONI_JADES = ('.json', '.jws', '.jades')
ESTENSIONI_VERIFICA = ('.p7m', '.p7s', '.pdf', '.xml') + ESTENSIONI_ASIC + ESTENSIONI_JADES
ESTENSIONI_ESTRAI = ('.p7m',) + ESTENSIONI_ASIC + ESTENSIONI_JADES
MAX_ANNIDAMENTO = 6
OID_TIMESTAMP_TOKEN = '1.2.840.113549.1.9.16.2.14'
OID_COUNTER_SIGNATURE = '1.2.840.113549.1.9.6'


# ============================================================ IMPOSTAZIONI
def cartella_config() -> str:
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    percorso = os.path.join(base, APP_NAME)
    try:
        os.makedirs(percorso, exist_ok=True)
    except Exception:
        percorso = tempfile.gettempdir()
    return percorso


class Impostazioni:
    DEFAULT = {
        "tema": "System",              # System / Light / Dark
        "revoca": True,                # controllo OCSP/CRL (soft-fail)
        "valida_data_firma": True,     # se il certificato e' scaduto, valida alla data di firma dichiarata
        "estrai_annidati": True,       # scarta le buste p7m annidate
        "elimina_originale": False,    # elimina il .p7m dopo estrazione riuscita
        "sottocartelle": True,         # default scansione sottocartelle
        "cartella_output": "",         # vuoto = accanto all'originale
        "concorrenza": 4,
        "radici_extra": [],            # percorsi di certificati CA aggiuntivi
        "ultima_cartella": "",
        "verifica_in_estrazione": True, # durante l'estrazione verifica anche le firme
        "colonne_verifica": "",        # larghezze colonne salvate
        "colonne_estrai": "",
        "lingua": "auto",              # auto (segue Windows) / it / en
        "animazioni": True,            # animazioni della zona di rilascio (spente anche se Windows le disattiva)
        "convalida_rigorosa": False,
        "p12_rapporto": "",            # ultimo file .p12/.pfx usato per firmare il rapporto (la password non si salva mai)   # esito "Verificato" solo con convalida ETSI TOTAL-PASSED (revoca accertata compresa)
        "aggiornamenti_auto": True,    # all'avvio chiede a GitHub l'ultima versione (al massimo una volta al giorno)
        "agg_ultimo_controllo": 0,     # istante dell'ultimo controllo (secondi)
        "agg_ignorata": "",            # versione per cui l'utente ha scelto "Salta questa versione"
    }

    def __init__(self):
        self.path = os.path.join(cartella_config(), "impostazioni.json")
        self.d = dict(self.DEFAULT)
        self.carica()

    def carica(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                letto = json.load(f)
            for k in self.DEFAULT:
                if k in letto:
                    self.d[k] = letto[k]
        except Exception:
            pass

    def salva(self):
        try:                           # scrittura atomica: un crash a meta' non corrompe le impostazioni
            with open(self.path + ".tmp", "w", encoding="utf-8") as f:
                json.dump(self.d, f, indent=2, ensure_ascii=False)
            os.replace(self.path + ".tmp", self.path)
        except Exception:
            pass

    def __getitem__(self, k):
        return self.d.get(k, self.DEFAULT.get(k))

    def __setitem__(self, k, v):
        self.d[k] = v


IMP = Impostazioni()


# ============================================================ LINGUA
def lingua_sistema() -> str:
    """'it' se l'interfaccia del sistema e' in italiano, altrimenti 'en'."""
    if sys.platform == "win32":
        try:
            import ctypes
            return "it" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x10 else "en"
        except Exception:
            pass
    import locale
    for v in (os.environ.get("LC_ALL"), os.environ.get("LC_MESSAGES"), os.environ.get("LANG")):
        if v and v not in ("C", "POSIX"):
            return "it" if v.lower().startswith("it") else "en"
    try:
        return "it" if (locale.getlocale()[0] or "").lower().startswith("it") else "en"
    except Exception:
        return "en"


LINGUA = os.environ.get("P7MREADER_LANG") or (IMP["lingua"] if IMP["lingua"] in ("it", "en") else lingua_sistema())
if LINGUA not in ("it", "en"):
    LINGUA = "en"
if LINGUA == "en":
    from traduzioni_en import EN as _TRADUZIONI
else:
    _TRADUZIONI = {}


def T(testo: str, **valori) -> str:
    """Testo nella lingua dell'interfaccia. La chiave e' sempre il testo italiano; i {segnaposto} si riempiono con valori."""
    s = _TRADUZIONI.get(testo, testo)
    return s.format(**valori) if valori else s


# ============================================================ UTILITA'
_EST_BUSTA = ('.p7m', '.p7s')
_RE_SEGNO_COPIA = re.compile(r'\s*(?:[\(\[]\s*(\d+)\s*[\)\]]|-\s*cop(?:ia|y))\s*$', re.IGNORECASE)
_RE_ESTENSIONE = re.compile(r'\.[A-Za-z0-9]{1,8}$')


def _estensione_vera(s: str) -> bool:
    m = _RE_ESTENSIONE.search(s)
    return bool(m) and any(c.isalpha() for c in m.group(0))


def _togli_segni_copia(s: str) -> str:
    """Toglie dalla coda i segni di copia ripetuti: " (1)", "(1) (2)", "[1]", " - Copia", " - Copia (3)".
    Un numero di 4+ cifre resta, a meno che non venga dopo un'estensione: "Bilancio (2024)" e' un nome legittimo."""
    while True:
        s = s.rstrip(' .')
        m = _RE_SEGNO_COPIA.search(s)
        if not m or not s[:m.start()].rstrip(' .'):
            return s
        if m.group(1) and len(m.group(1)) > 3 and not _estensione_vera(s[:m.start()].rstrip(' .')):
            return s
        s = s[:m.start()]


def pulisci_nome_file_globale(filename: str) -> str:
    """"doc.pdf (1) (1).p7m", "doc.pdf.p7m (2)", "doc (3).pdf - Copia.p7m.p7m" -> "doc.pdf"."""
    nome = filename.strip()
    while True:
        nome = _togli_segni_copia(nome)
        base, ext = os.path.splitext(nome)
        if ext.lower() in _EST_BUSTA and base:
            nome = base
            continue
        break
    if nome.lower() in _EST_BUSTA:
        return T("documento")
    while _estensione_vera(nome):
        base, ext = os.path.splitext(nome)
        pulita = _togli_segni_copia(base)
        if not pulita:
            break
        if pulita.lower().endswith(ext.lower()):     # "doc.pdf (1).pdf" -> "doc.pdf"
            nome = pulita
            continue
        nome = pulita + ext
        break
    return nome or T("documento")


def tipo_documento(nome: str) -> str:
    """Estensione significativa di un file, ignorando i segni di copia in coda: "x.p7m (1)" -> ".p7m"."""
    n = nome.strip().rstrip(' .')
    while True:
        m = _RE_SEGNO_COPIA.search(n)
        if not m or not n[:m.start()]:
            break
        n = n[:m.start()].rstrip(' .')
    return os.path.splitext(n)[1].lower()


# estensioni che possono eseguire codice: prima di aprirle si chiede conferma (stesso elenco di PostaReader)
ESTENSIONI_PERICOLOSE = {
    '.exe', '.bat', '.cmd', '.com', '.scr', '.pif', '.msi', '.dll', '.cpl', '.lnk',
    '.js', '.jse', '.vbs', '.vbe', '.wsf', '.wsh', '.ps1', '.hta', '.jar', '.reg',
    '.url', '.website', '.chm', '.msc', '.xll', '.jnlp', '.appref-ms', '.application', '.settingcontent-ms', '.gadget',
    '.msp', '.mst', '.msix', '.msixbundle', '.appx', '.appxbundle', '.appinstaller', '.scf', '.library-ms', '.search-ms',
    '.psm1', '.psd1', '.ps1xml', '.ws', '.wsc', '.sct', '.inf', '.iso', '.img', '.vhd', '.vhdx',
    '.docm', '.dotm', '.xlsm', '.xltm', '.xlam', '.pptm', '.ppam', '.ade', '.adp', '.mde', '.accde',   # Office con macro
    '.sh', '.bash', '.zsh', '.run', '.bin', '.appimage', '.desktop', '.deb', '.rpm', '.py', '.pyw', '.pl',  # Linux
    '.app', '.command', '.tool', '.pkg', '.mpkg', '.dmg', '.workflow', '.scpt', '.applescript', '.terminal',  # macOS
}


def e_pericoloso(nome: str) -> bool:
    """Vale il nome con cui il file viene aperto: Windows ignora punti e spazi finali."""
    return os.path.splitext(nome.rstrip(' .').lower())[1] in ESTENSIONI_PERICOLOSE


def supportato(nome: str, estensioni=ESTENSIONI_VERIFICA) -> bool:
    return tipo_documento(nome) in estensioni


def _sembra_der(dati: bytes) -> bool:
    """SEQUENCE DER/BER con lunghezza in forma lunga o indefinita: e' l'inizio di una busta CMS."""
    return len(dati) > 1 and dati[0] == 0x30 and dati[1] >= 0x80


def sniff_contenuto(dati: bytes) -> Tuple[str, str]:
    if _sembra_der(dati):
        return "Busta P7M", ".p7m"
    if b'%PDF-' in dati[:1024]:
        return "PDF", ".pdf"
    testa = dati[:300].lstrip(b'\xef\xbb\xbf \r\n\t')
    minuscolo = testa[:15].lower()
    if minuscolo.startswith((b'<!doctype html', b'<html')):
        return "HTML", ".html"
    if testa.startswith(b'<'):
        return "XML", ".xml"
    if dati[:3] == b'\xff\xd8\xff':
        return "JPEG", ".jpg"
    if dati[:8] == b'\x89PNG\r\n\x1a\n':
        return "PNG", ".png"
    if dati[:4] in (b'II*\x00', b'MM\x00*'):
        return "TIFF", ".tif"
    if dati[:6] in (b'GIF87a', b'GIF89a'):
        return "GIF", ".gif"
    if dati[:5] == b'{\\rtf':
        return "RTF", ".rtf"
    if dati[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
        return "Office 97-2003", ".doc"
    if dati[:6] == b'7z\xbc\xaf\x27\x1c':
        return "7-Zip", ".7z"
    if dati[:4] == b'Rar!':
        return "RAR", ".rar"
    if dati[:2] == b'PK':
        asic = tipo_asic(io.BytesIO(dati))
        if asic:
            return "ASiC", asic
        try:
            with zipfile.ZipFile(io.BytesIO(dati)) as z:
                nomi = set(z.namelist())
                if 'word/document.xml' in nomi:
                    return "Word", ".docx"
                if 'xl/workbook.xml' in nomi:
                    return "Excel", ".xlsx"
                if 'ppt/presentation.xml' in nomi:
                    return "PowerPoint", ".pptx"
                if 'mimetype' in nomi:
                    tipo = z.read('mimetype')
                    for chiave, risultato in ((b'opendocument.text', ("ODF Testo", ".odt")),
                                              (b'opendocument.spreadsheet', ("ODF Foglio", ".ods")),
                                              (b'opendocument.presentation', ("ODF Presentazione", ".odp"))):
                        if chiave in tipo:
                            return risultato
        except Exception:
            pass
        return "ZIP", ".zip"
    return "File", ""


_EST_DI_TIPO = {"PDF": {".pdf"}, "JPEG": {".jpg", ".jpeg", ".jpe", ".jfif"}, "PNG": {".png"}, "TIFF": {".tif", ".tiff"},
                "GIF": {".gif"}, "RTF": {".rtf", ".doc"}}


def nome_per_contenuto(filename: str, dati: bytes) -> str:
    """Nome pulito con l'estensione giusta per il contenuto: "Determina n.123.p7m" con un PDF -> "Determina n.123.pdf"."""
    nome = pulisci_nome_file_globale(filename)
    tipo, ext_reale = sniff_contenuto(dati)
    ext = os.path.splitext(nome)[1].lower() if _estensione_vera(nome) else ""
    if ext_reale and ((tipo in _EST_DI_TIPO and ext not in _EST_DI_TIPO[tipo]) or not ext):
        nome += ext_reale
    return nome


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blocco in iter(lambda: f.read(1 << 20), b''):
            h.update(blocco)
    return h.hexdigest()


def fmt_size(n: int) -> str:
    n = float(n or 0)
    for unita in ("B", "KB", "MB", "GB"):
        if n < 1024 or unita == "GB":
            return f"{n:.0f} {unita}" if unita == "B" else f"{n:.1f} {unita}"
        n /= 1024
    return "-"


def dt_locale(dt):
    if dt is None:
        return None
    try:
        return dt.astimezone()
    except Exception:
        return dt


FORMATO_DATA = "%d/%m/%Y" if LINGUA == "it" else "%Y-%m-%d"


def fmt_data(dt) -> str:
    d = dt_locale(dt)
    return d.strftime(FORMATO_DATA) if d else T("N/D")


def fmt_ora(dt) -> str:
    d = dt_locale(dt)
    if not d:
        return T("N/D")
    off = d.strftime("%z")
    sfx = f" (UTC{off[:3]}:{off[3:]})" if off else ""
    return d.strftime("%H:%M:%S") + sfx


def fmt_dt(dt) -> str:
    return f"{fmt_data(dt)} {fmt_ora(dt)}" if dt else T("N/D")


def tronca(s: str, n: int) -> str:
    return s if len(s) <= n else s[:n - 1] + "…"


def parse_pdf_date(s) -> Optional[datetime.datetime]:
    """Converte una data PDF (D:YYYYMMDDHHmmSS+HH'mm') in datetime consapevole del fuso."""
    if not s:
        return None
    s = str(s).strip()
    if s.startswith("D:"):
        s = s[2:]
    m = re.match(r"(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?(\d{2})?(?:(Z)|([+\-])(\d{2})(?:'?(\d{2})'?)?)?", s)
    if not m:
        return None
    try:
        anno, mese, giorno, ore, minuti, sec = [int(x) if x else d for x, d in
                                                  zip(m.groups()[:6], (0, 1, 1, 0, 0, 0))]
        dt = datetime.datetime(anno, mese, giorno, ore, minuti, sec)
        if m.group(7):
            return dt.replace(tzinfo=datetime.timezone.utc)
        if m.group(8):
            delta = datetime.timedelta(hours=int(m.group(9)), minutes=int(m.group(10) or 0))
            return dt.replace(tzinfo=datetime.timezone(delta if m.group(8) == '+' else -delta))
        return dt.astimezone()          # fuso assente: si assume quello locale
    except Exception:
        return None


def parse_iso(s) -> Optional[datetime.datetime]:
    if not s:
        return None
    try:
        s2 = str(s).strip().replace('Z', '+00:00')
        s2 = re.sub(r'\.(\d+)', lambda m: '.' + (m.group(1) + '000000')[:6], s2)
        dt = datetime.datetime.fromisoformat(s2)
        return dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)
    except Exception:
        return None


def apri_con_sistema(path: str) -> bool:
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
        return True
    except Exception:
        return False


def mostra_in_cartella(path: str):
    try:
        if sys.platform == "win32":
            subprocess.Popen(["explorer", f"/select,{os.path.normpath(path)}"])
        else:
            apri_con_sistema(os.path.dirname(path))
    except Exception:
        pass


def _get(nome_obj, chiave: str) -> str:
    try:
        v = nome_obj.native.get(chiave)
        if isinstance(v, (list, tuple)):
            v = ", ".join(str(x) for x in v)
        return str(v) if v else ""
    except Exception:
        return ""


# ============================================================ MODELLO DATI
ORDINE_STATO = {"ok": 0, "none": 1, "warn": 2, "error": 3}


@dataclass
class Controllo:
    nome: str
    stato: str                        # ok / warn / error / none (solo informativo)
    dettaglio: str = ""
    codice: str = ""                   # identificativo interno (indipendente dalla lingua): tl, qualificazione...
    valore: str = ""                   # dato strutturato (per "qualificazione": QESig, QESeal, AdESigQC... come in ETSI TS 119 172-4)


@dataclass
class FirmaInfo:
    tipo: str = "Firma"               # codice interno (Firma / Controfirma / Marca temporale del documento): si traduce in vista
    formato: str = ""
    livello: int = 0
    firmatario: str = T("Sconosciuto")
    identificativo: str = ""
    organizzazione: str = ""
    emittente: str = ""
    seriale: str = ""
    data_firma: Optional[datetime.datetime] = None
    fonte_data: str = ""
    data_pdf_m: Optional[datetime.datetime] = None
    marca_temporale: Optional[datetime.datetime] = None
    marca_valida: Optional[bool] = None
    marca_tsa: str = ""
    valido_dal: Optional[datetime.datetime] = None
    valido_al: Optional[datetime.datetime] = None
    algo_hash: str = ""
    algo_firma: str = ""
    integrita: Optional[bool] = None
    integrita_msg: str = ""
    stato: str = "none"
    esito: str = ""
    note: List[str] = field(default_factory=list)
    controlli: List[Controllo] = field(default_factory=list)
    cert_der: Optional[bytes] = None
    campo: str = ""
    motivo: str = ""
    luogo: str = ""
    contatto: str = ""
    modifiche: str = ""
    mod_livello: str = ""
    valore_firma: Optional[bytes] = None   # valore crittografico della firma: la identifica nel rapporto ETSI
    # convalida secondo il Regolamento eIDAS (art. 32 / 32 bis / 40) ed ETSI EN 319 102-1 / TS 119 172-4
    articolo: str = ""                 # "32", "32 bis", "40", "40 bis", "26" (avanzata), "" (non applicabile)
    requisiti: List[Controllo] = field(default_factory=list)
    conclusione: str = ""              # esito dei requisiti eIDAS, in una frase
    conclusione_stato: str = "none"    # ok / warn / error
    indicazione: str = ""              # TOTAL-PASSED / TOTAL-FAILED / INDETERMINATE (ETSI EN 319 102-1)
    sotto_indicazione: str = ""        # es. HASH_FAILURE, TRY_LATER, NO_CERTIFICATE_CHAIN_FOUND
    qualifica: str = ""                # QESig, AdESigQC, ... (anche indeterminateQESig, notAdESbutQC... come in DSS)
    pseudonimo: str = ""               # pseudonimo indicato nel certificato (art. 32, par. 1, lett. e)


@dataclass
class RisultatoDoc:
    percorso: str
    nome: str = ""
    formato: str = "?"
    dimensione: int = 0
    sha256: str = ""
    firme: List[FirmaInfo] = field(default_factory=list)
    stato: str = "none"
    esito: str = ""
    errore: str = ""
    nome_contenuto: str = ""
    tipo_contenuto: str = ""
    livelli: int = 0
    estraibile: bool = False          # contiene documenti che si possono estrarre
    avviso: str = ""                  # parte del file non verificabile o non firmata: l'esito non e' mai "Verificato"
    fattura: Optional[dict] = None
    durata: float = 0.0
    verificato: bool = True
    note: List[str] = field(default_factory=list)
    estr_esito: str = ""              # ok / duplicato / permessi / errore
    estr_dettaglio: str = ""          # percorso di destinazione o messaggio di errore
    originale_eliminato: bool = False

    def finalizza(self):
        if self.errore:
            self.stato, self.esito = "error", self.errore
        elif not self.firme:
            self.stato, self.esito = "none", T("Nessuna firma digitale presente")
        elif not self.verificato:
            self.stato, self.esito = "none", T("Verifica non eseguita (solo estrazione)")
        else:
            peggiore = max(self.firme, key=lambda f: ORDINE_STATO.get(f.stato, 0))
            self.stato, self.esito = peggiore.stato, peggiore.esito
        if self.avviso and self.verificato and self.stato in ("ok", "none"):
            self.stato, self.esito = "warn", self.avviso


ETICHETTA = {"ok": T("Verificato"), "warn": T("Attenzione"), "error": T("Non valido"), "none": T("Senza firma")}
ETICHETTA_ESTRAZIONE = {"ok": T("Estratto"), "duplicato": T("Già presente"), "permessi": T("Permessi negati"),
                        "errore": T("Fallito"), "": "—"}


# come lo dice un lettore di schermo (al posto dei simboli colorati)
STATO_CONTROLLO = {"ok": T("superato"), "warn": T("attenzione"), "error": T("non superato"), "none": T("informativo")}


def etichetta_doc(r: RisultatoDoc) -> str:
    return T("Non verificato") if (r.stato == "none" and r.firme) else ETICHETTA[r.stato]


def etichetta_firma(f: FirmaInfo) -> str:
    return T("Non verificata") if f.stato == "none" else ETICHETTA[f.stato]


# ============================================================ ARCHIVIO DI FIDUCIA
# Trusted List italiana (AgID, eIDAS): l'elenco ufficiale dei prestatori qualificati e' la fonte giusta per le radici
# delle firme. Si riscarica a ogni avvio (se c'e' connessione) e si tiene in cache; offline si usa l'ultima copia
# scaricata, altrimenti il TSL-IT.xml distribuito accanto al programma o incluso nell'exe.
# Ogni copia si accetta solo se la sua firma XAdES e' integra; il firmatario si confronta con i certificati che la
# Commissione europea pubblica per l'Italia nella List of Trusted Lists (LOTL): cosi' una lista contraffatta non passa.
URL_TSL = "https://eidas.agid.gov.it/TL/TSL-IT.xml"
URL_LOTL = "https://ec.europa.eu/tools/lotl/eu-lotl.xml"
# Certificati (SHA-256) con cui la Commissione puo' firmare la LOTL: quelli che la LOTL n. 400 del 22/12/2026 indica per se
# stessa (pubblicazione di riferimento: GU C/2026/1944), ritrovati anche risalendo le pivot LOTL dalla n. 282
FIRMATARI_LOTL = {"d2064fdd70f6982dcc516b86d9d5c56aea939417c624b2e478c0b29de54f8474",
                  "e0a620fbb6747362bb933ac44169d676a553444716cf5f31605f12a22b8396b1",
                  "c0641c4f7d56c431b1c924742db7fce9c1eef7d7fd212113a2768486b3abcdc5",
                  "df7e29360c34b2b8d6d5f40325c1d4d12c9922cecd33b7407674a74b2b3ca1e5",
                  "b63d416744e7098bf9ec2caa596a93bc2468e37f8284ba65ecc061711bcbaa18",
                  "236103f03a8031ae8f47f9059bf8de38564cdbfebedde4a597d50f8980aa653b"}
_TSL_TIPI_TSA = {"TSA", "TSA/QTST", "TSA/TSS-QC", "TSA/TSS-AdESQCandQES"}
_TSL_TIPI_FIDUCIA = {"CA/QC", "CA/PKC"} | _TSL_TIPI_TSA
# stati in cui il servizio e' attivo: "granted" con eIDAS (dal 1/7/2016), i vecchi stati della direttiva 1999/93 prima
_STATI_ATTIVI = {"granted", "recognisedatnationallevel", "undersupervision", "accredited", "supervisionincessation"}
_INIZIO_EIDAS = datetime.datetime(2016, 7, 1, tzinfo=datetime.timezone.utc)
_DATA_MINIMA = datetime.datetime(1900, 1, 1, tzinfo=datetime.timezone.utc)
STATI_TL = {"granted": T("qualificato"), "withdrawn": T("ritirato"), "accredited": T("accreditato"),
            "undersupervision": T("sotto vigilanza"), "supervisionincessation": T("vigilanza in cessazione"),
            "supervisionceased": T("vigilanza cessata"), "supervisionrevoked": T("vigilanza revocata"),
            "accreditationceased": T("accreditamento cessato"), "accreditationrevoked": T("accreditamento revocato"),
            "recognisedatnationallevel": T("riconosciuto a livello nazionale"),
            "deprecatedatnationallevel": T("dismesso a livello nazionale")}


def _percorso_cache_tsl() -> str:
    return os.path.join(cartella_config(), "TSL-IT.xml")


def _percorsi_tsl_distribuita() -> List[str]:
    cartella = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))
    return [os.path.join(c, "TSL-IT.xml") for c in (getattr(sys, '_MEIPASS', ''), cartella) if c]


def _tag_locale(tag) -> str:
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else ""


def _figlio_tl(el, nome):
    if el is None:
        return None
    return next((c for c in el if _tag_locale(c.tag) == nome), None)


def _figli_tl(el, nome) -> list:
    return [c for c in el if _tag_locale(c.tag) == nome] if el is not None else []


def _testo_tl(el) -> str:
    return (el.text or "").strip() if el is not None else ""


def _ultimo_pezzo(uri: str) -> str:
    return uri.strip().rstrip("/#").rsplit("/", 1)[-1]


def _primo_nome(el) -> str:
    """Primo <Name> di un elemento multilingue, preferendo la lingua dell'interfaccia."""
    nomi = _figli_tl(el, "Name")
    for c in nomi:
        if c.get("{http://www.w3.org/XML/1998/namespace}lang", "") == LINGUA:
            return _testo_tl(c)
    return _testo_tl(nomi[0]) if nomi else ""


def _impronta_chiave(c) -> str:
    return hashlib.sha256(c['tbs_certificate']['subject_public_key_info'].dump()).hexdigest()


def _identificativi_chiave(c) -> set:
    """SKI dichiarato e SHA-1 della chiave pubblica (RFC 5280, metodo 1): quello che compare negli AKI dei figli."""
    out = set()
    for f in (lambda: c.key_identifier, lambda: c.public_key.sha1):
        try:
            v = f()
            if v:
                out.add(bytes(v))
        except Exception:
            pass
    return out


@dataclass
class IstanzaServizio:
    """Uno stato del servizio nel tempo (ServiceInformation o ServiceHistoryInstance)."""
    inizio: Optional[datetime.datetime]
    stato: str
    tipo: str
    ambito: set = field(default_factory=set)                 # AdditionalServiceInformation: ForeSignatures, ForeSeals...
    qualificazioni: list = field(default_factory=list)       # [(qualificatori, CriteriaList)]


@dataclass
class ServizioTSL:
    tipo: str
    nome: str
    tsp: str
    certificati: list
    ski: set
    chiavi: set
    storia: List[IstanzaServizio]                            # dalla piu' recente

    def istanza_a(self, quando) -> Optional[IstanzaServizio]:
        """Lo stato in vigore a una certa data (None se il servizio non era ancora in lista)."""
        if quando is None:
            return self.storia[0] if self.storia else None
        if quando.tzinfo is None:
            quando = quando.replace(tzinfo=datetime.timezone.utc)
        return next((i for i in self.storia if (i.inizio or _DATA_MINIMA) <= quando), None)

    @property
    def nome_breve(self) -> str:
        m = re.search(r'(?:^|,)\s*CN=([^,]+)', self.nome)
        return (m.group(1) if m else self.nome).strip() or self.tsp


def _leggi_istanza(nodo):
    tipo = _testo_tl(_figlio_tl(nodo, "ServiceTypeIdentifier")).split("/Svctype/")[-1]
    ist = IstanzaServizio(inizio=parse_iso(_testo_tl(_figlio_tl(nodo, "StatusStartingTime"))),
                          stato=_ultimo_pezzo(_testo_tl(_figlio_tl(nodo, "ServiceStatus"))), tipo=tipo)
    certificati, ski = [], set()
    sdi = _figlio_tl(nodo, "ServiceDigitalIdentity")
    for e in (sdi.iter() if sdi is not None else []):
        nome = _tag_locale(e.tag)
        try:
            if nome == "X509Certificate" and e.text:
                certificati.append(x509.Certificate.load(base64.b64decode("".join(e.text.split()))))
            elif nome == "X509SKI" and e.text:
                ski.add(base64.b64decode("".join(e.text.split())))
        except Exception:
            pass
    est = _figlio_tl(nodo, "ServiceInformationExtensions")
    for e in (est.iter() if est is not None else []):
        nome = _tag_locale(e.tag)
        if nome == "AdditionalServiceInformation":
            uri = _testo_tl(_figlio_tl(e, "URI"))
            if uri:
                ist.ambito.add(_ultimo_pezzo(uri))
        elif nome == "QualificationElement":
            qualificatori = {_ultimo_pezzo(q.get("uri", "")) for q in e.iter() if _tag_locale(q.tag) == "Qualifier" and q.get("uri")}
            ist.qualificazioni.append((qualificatori, _figlio_tl(e, "CriteriaList")))
    return tipo, _primo_nome(_figlio_tl(nodo, "ServiceName")), certificati, ski, ist


def leggi_tsl(dati: bytes):
    """Servizi della Trusted List con tutto lo storico, piu' i metadati della lista.
    Solleva un'eccezione se il file non e' una Trusted List con certificati (download troncato, pagina di errore...)."""
    radice = ET.fromstring(dati)
    if _tag_locale(radice.tag) != "TrustServiceStatusList":
        raise ValueError("non e' una Trusted List")
    schema = _figlio_tl(radice, "SchemeInformation")
    meta = {"numero": _testo_tl(_figlio_tl(schema, "TSLSequenceNumber")),
            "emessa": parse_iso(_testo_tl(_figlio_tl(schema, "ListIssueDateTime"))),
            "prossima": parse_iso(_testo_tl(_figlio_tl(_figlio_tl(schema, "NextUpdate"), "dateTime")))}
    servizi = []
    for prestatore in radice.iter():
        if _tag_locale(prestatore.tag) != "TrustServiceProvider":
            continue
        nome_tsp = _primo_nome(_figlio_tl(_figlio_tl(prestatore, "TSPInformation"), "TSPName"))
        for srv in _figli_tl(_figlio_tl(prestatore, "TSPServices"), "TSPService"):
            info = _figlio_tl(srv, "ServiceInformation")
            if info is None:
                continue
            tipo, nome, certificati, ski, ist = _leggi_istanza(info)
            storia = [ist]
            for h in _figli_tl(_figlio_tl(srv, "ServiceHistory"), "ServiceHistoryInstance"):
                _t, _n, c2, s2, ist2 = _leggi_istanza(h)
                certificati += c2
                ski |= s2
                storia.append(ist2)
            storia.sort(key=lambda i: i.inizio or _DATA_MINIMA, reverse=True)
            chiavi = set()
            for c in certificati:
                ski |= _identificativi_chiave(c)
                chiavi.add(_impronta_chiave(c))
            servizi.append(ServizioTSL(tipo, nome, nome_tsp, certificati, ski, chiavi, storia))
    if not any(s.certificati for s in servizi):
        raise ValueError("Trusted List senza certificati")
    return servizi, meta


def _firma_lista_xml(dati: bytes):
    """Verifica la firma XAdES enveloped di una Trusted List o della LOTL. -> (esito, messaggio, certificato firmatario)"""
    if etree is None or not HAS_CRYPTO:
        return None, T("librerie lxml/cryptography non disponibili"), None
    radice = etree.fromstring(dati, _parser_xml())
    firma = next((c for c in radice if isinstance(c.tag, str) and c.tag == _DS + "Signature"), None)
    if firma is None:
        return False, T("la lista non è firmata"), None
    cert = None
    for e in firma.iter(_DS + "X509Certificate"):
        try:
            cert = x509.Certificate.load(base64.b64decode("".join((e.text or "").split())))
            break
        except Exception:
            continue
    if cert is None:
        return None, T("certificato del firmatario assente"), None
    esito, msg, copre = verifica_xmldsig(firma, radice, dati, cert)
    if esito and not copre:
        return False, T("la firma non copre l'intera lista"), cert
    return esito, msg, cert


# Raccolte di certificati delle principali distribuzioni (Debian/Ubuntu, Fedora/RHEL, openSUSE, Arch, Alpine) e macOS
FILE_CA_SISTEMA = ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt",
                   "/etc/ssl/ca-bundle.pem", "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem",
                   "/etc/ca-certificates/extracted/tls-ca-bundle.pem", "/etc/ssl/cert.pem")


def contesto_ssl() -> ssl.SSLContext:
    """HTTPS verificato ovunque: certificati di sistema + quelli di certifi. Negli eseguibili per macOS e Linux
    l'OpenSSL incluso non sa dove il sistema tiene i suoi: senza certifi ogni connessione HTTPS fallirebbe."""
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except Exception:
        pass
    if sys.platform != "win32":
        for f in FILE_CA_SISTEMA:
            if os.path.isfile(f):
                try:
                    ctx.load_verify_locations(f)
                except Exception:
                    pass
                break
    return ctx


_CTX_SSL: List[ssl.SSLContext] = []            # creato al primo uso: serve a ogni certificato intermedio da scaricare


def _scarica_url(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': f'{APP_NAME}/{APP_VERSION}'})
    if not _CTX_SSL:
        _CTX_SSL.append(contesto_ssl())
    with urllib.request.urlopen(req, timeout=timeout, context=_CTX_SSL[0]) as r:
        return r.read(50 * 1024 * 1024)


def _scrivi_atomico(percorso: str, dati: bytes):
    try:
        os.makedirs(os.path.dirname(percorso), exist_ok=True)
        with open(percorso + ".tmp", "wb") as f:
            f.write(dati)
        os.replace(percorso + ".tmp", percorso)
    except Exception:
        pass


def certificati_lotl(dati: bytes, paese: str) -> set:
    """Impronte SHA-256 dei certificati che la LOTL indica per la lista di un paese: "IT" per quella di AgID, "EU" per se stessa."""
    radice = ET.fromstring(dati)
    out = set()
    for ptr in radice.iter():
        if _tag_locale(ptr.tag) != "OtherTSLPointer":
            continue
        territorio = next((_testo_tl(e) for e in ptr.iter() if _tag_locale(e.tag) == "SchemeTerritory"), "")
        if territorio != paese:
            continue
        for e in ptr.iter():
            if _tag_locale(e.tag) == "X509Certificate" and e.text:
                try:
                    out.add(hashlib.sha256(base64.b64decode("".join(e.text.split()))).hexdigest())
                except Exception:
                    pass
    return out


def lotl_autentica(dati: bytes, noti: set, online: bool) -> bool:
    """La LOTL vale solo se la firma uno dei certificati pubblicati nella Gazzetta ufficiale UE (ETSI TS 119 615, 4.1).
    Se la Commissione li ha cambiati dopo l'uscita di questa versione si risale dalle "pivot LOTL": ognuna e' firmata da
    un certificato della precedente e annuncia i nuovi. `noti` si arricchisce dei certificati cosi' accertati."""
    def firmatario(lista):
        esito, _msg, cert = _firma_lista_xml(lista)
        return hashlib.sha256(cert.dump()).hexdigest() if esito and cert is not None else ""

    chi = firmatario(dati)
    if chi and chi not in noti and online:
        indirizzi = [_testo_tl(e) for e in ET.fromstring(dati).iter() if _tag_locale(e.tag) == "URI"]
        pivot = []
        for url in [u for u in indirizzi if u.startswith("https://ec.europa.eu/") and u.endswith(".xml")][:10]:    # dalla piu' recente
            pivot.append(_scarica_url(url))
            if firmatario(pivot[-1]) in noti:
                for lista in reversed(pivot):
                    if firmatario(lista) not in noti:
                        return False
                    noti |= certificati_lotl(lista, "EU")
                break
    if chi not in noti:
        return False
    noti |= certificati_lotl(dati, "EU")
    return True


def carica_lotl(online: bool) -> Optional[set]:
    """Certificati dei firmatari della lista italiana secondo la LOTL UE (scaricata o in cache); None se non disponibile
    o non autentica."""
    cache = os.path.join(cartella_config(), "eu-lotl.xml")
    fonti = []
    if online:
        try:
            fonti.append(("rete", _scarica_url(URL_LOTL)))
        except Exception:
            pass
    try:
        with open(cache, "rb") as f:
            fonti.append(("cache", f.read()))
    except Exception:
        pass
    noti = set(FIRMATARI_LOTL)
    for origine, dati in fonti:
        try:
            if not lotl_autentica(dati, noti, online):  # alterata, o firmata da chi non puo' farlo: si ignora
                continue
            certificati = certificati_lotl(dati, "IT")
            if not certificati:
                continue
            if origine == "rete":
                _scrivi_atomico(cache, dati)
            return certificati
        except Exception:
            continue
    return None


def autenticita_tsl(dati: bytes, firmatari_lotl: Optional[set]) -> Tuple[str, str]:
    """-> (codice, descrizione). codice: ok / non_autenticata (LOTL assente o firma non verificabile) /
    firmatario_ignoto (firma integra ma firmatario non nella LOTL) / alterata (firma non valida)."""
    try:
        esito, msg, firmatario = _firma_lista_xml(dati)
    except Exception as e:
        esito, msg, firmatario = None, type(e).__name__, None
    if esito is False:
        return "alterata", T("firma della lista NON valida: {msg}", msg=msg)
    if esito is None or firmatario is None:
        return "non_autenticata", T("firma della lista non verificabile ({msg})", msg=msg)
    chi = _get(firmatario.subject, 'common_name') or _get(firmatario.subject, 'organization_name')
    if firmatari_lotl is None:
        return "non_autenticata", T("firma integra di «{chi}», non confrontata con la LOTL UE (non disponibile)", chi=chi)
    if hashlib.sha256(firmatario.dump()).hexdigest() in firmatari_lotl:
        return "ok", T("firma verificata: «{chi}», autorizzato dalla LOTL della Commissione UE", chi=chi)
    return "firmatario_ignoto", T("firma integra ma il firmatario «{chi}» non è tra quelli indicati dalla LOTL UE", chi=chi)


def _descrivi_tsl(meta: dict, origine: str) -> str:
    testo = T("Trusted List AgID n. {numero} del {data}", numero=meta.get("numero") or "?",
              data=fmt_data(meta["emessa"]) if meta.get("emessa") else "?")
    prossima = meta.get("prossima")
    if prossima and prossima < datetime.datetime.now(datetime.timezone.utc):
        testo += " · " + T("SCADUTA il {data}", data=fmt_data(prossima))
    return f"{testo} ({origine})"


def carica_tsl(online: bool):
    """Scarica la Trusted List AgID (e aggiorna la cache); senza rete, o con online=False, usa la cache
    o la copia distribuita. -> (servizi, metadati, descrizione breve, dettaglio sull'autenticita')"""
    cache = _percorso_cache_tsl()
    firmatari = carica_lotl(online)
    rifiuti = []
    if online:
        try:
            dati = _scarica_url(URL_TSL)
            servizi, meta = leggi_tsl(dati)
            codice, autenticita = autenticita_tsl(dati, firmatari)
            if codice in ("ok", "non_autenticata"):
                _scrivi_atomico(cache, dati)
                meta["autenticita"] = codice
                return servizi, meta, _descrivi_tsl(meta, T("aggiornata online")), autenticita
            rifiuti.append(T("copia scaricata scartata: {motivo}", motivo=autenticita))
        except Exception:
            pass
    motivo = T("rete non disponibile") if online else T("aggiornamento online in corso")
    for percorso, origine in [(cache, T("copia in cache"))] + [(p, T("copia distribuita")) for p in _percorsi_tsl_distribuita()]:
        try:
            with open(percorso, "rb") as f:
                dati = f.read()
            servizi, meta = leggi_tsl(dati)
            codice, autenticita = autenticita_tsl(dati, firmatari)
            if codice == "alterata":                   # una copia locale manomessa non si usa mai
                rifiuti.append(f"{origine}: {autenticita}")
                continue
            meta["autenticita"] = codice
            return servizi, meta, _descrivi_tsl(meta, f"{origine}, {motivo}"), "\n".join([autenticita] + rifiuti)
        except Exception:
            continue
    return [], {}, T("Trusted List AgID non disponibile (nessuna rete e nessuna copia locale valida)"), "\n".join(rifiuti)


# secondi in cui si riusa un esito che la rete assente puo' aver peggiorato (server muto, certificato non scaricato): basta a
# non ripetere le attese su mille file dello stesso firmatario, ma quando la rete torna la verifica si rifa' davvero
DURATA_ESITI_PROVVISORI = 30


class ArchivioFiducia:
    """Radici attendibili: Trusted List AgID (eIDAS) + archivio di sistema + CA aggiunte dall'utente."""

    def __init__(self):
        self.lock = threading.Lock()
        self.radici: List[x509.Certificate] = []
        self.intermedi: List[x509.Certificate] = []
        self.hash_radici = set()
        self.servizi: List[ServizioTSL] = []
        self.per_chiave, self.per_ski = {}, {}         # indici dei servizi della Trusted List
        self.tsl_meta = {}
        self.tsl_descrizione = ""
        self.tsl_dettaglio = ""
        self._tsl_letta = None
        self._di_sistema = None
        self.cache_http = {}
        self.cache_validazione = {}
        self._lock_chiavi = weakref.WeakKeyDictionary()
        self.ricarica()

    def lock_chiave(self, chiave):
        """Un lock asincrono per certificato: lo stesso firmatario su mille file si valida una volta sola."""
        # per ciclo asyncio (chiave debole): un lock legato a un ciclo chiuso non deve mai finire in uno nuovo
        with self.lock:                  # Verifica ed Estrazione possono lavorare insieme, ognuna nel suo thread
            locks = self._lock_chiavi.setdefault(asyncio.get_running_loop(), {})
            if chiave not in locks:
                locks[chiave] = asyncio.Lock()
            return locks[chiave]

    @staticmethod
    def _carica_file(percorso: str) -> List[x509.Certificate]:
        with open(percorso, 'rb') as f:
            dati = f.read()
        if b'-----BEGIN' in dati:     # PEM, anche con commenti in testa
            return [x509.Certificate.load(der) for _, _, der in pem.unarmor(dati, multiple=True)]
        return [x509.Certificate.load(dati)]

    def _radici_di_sistema(self) -> List[x509.Certificate]:
        """CA attendibili fuori da Windows: portachiavi di macOS, raccolta della distribuzione Linux, in mancanza certifi."""
        radici = []
        if sys.platform == "darwin":
            for portachiavi in ("/System/Library/Keychains/SystemRootCertificates.keychain", "/Library/Keychains/System.keychain"):
                try:
                    r = subprocess.run(["/usr/bin/security", "find-certificate", "-a", "-p", portachiavi],
                                       capture_output=True, timeout=20)
                    if r.returncode == 0 and r.stdout:
                        radici.extend(x509.Certificate.load(der) for _, _, der in pem.unarmor(r.stdout, multiple=True))
                except Exception:
                    pass
        else:
            for f in FILE_CA_SISTEMA:
                if os.path.isfile(f):
                    try:
                        trovate = self._carica_file(f)
                    except Exception:
                        continue
                    if trovate:
                        radici.extend(trovate)
                        break
        if not radici:
            try:
                import certifi
                radici.extend(self._carica_file(certifi.where()))
            except Exception:
                pass
        return radici

    def ricarica(self, scarica_tsl: bool = False):
        """Ricostruisce l'archivio. La Trusted List si scarica solo con scarica_tsl (all'avvio, in sottofondo);
        altrimenti si riusa quella gia' letta o la copia locale, cosi' l'interfaccia non aspetta la rete."""
        radici, intermedi = [], []
        if scarica_tsl or self._tsl_letta is None:
            self._tsl_letta = carica_tsl(online=scarica_tsl)
        servizi, meta, descrizione, dettaglio = self._tsl_letta
        per_chiave, per_ski = {}, {}
        for s in servizi:
            if s.tipo in _TSL_TIPI_FIDUCIA:
                radici.extend(s.certificati)
            for k in s.chiavi:
                per_chiave.setdefault(k, []).append(s)
            for k in s.ski:
                per_ski.setdefault(k, []).append(s)
        if sys.platform == "win32":
            for store, dest in (("ROOT", radici), ("CA", intermedi)):
                try:
                    for cert_bytes, encoding, _trust in ssl.enum_certificates(store):
                        if encoding == "x509_asn":
                            try:
                                dest.append(x509.Certificate.load(cert_bytes))
                            except Exception:
                                pass
                except Exception:
                    pass
        else:
            if self._di_sistema is None:        # una volta per avvio: ricarica() si chiama anche dall'interfaccia
                self._di_sistema = self._radici_di_sistema()
            radici.extend(self._di_sistema)
        for p in IMP["radici_extra"]:
            try:
                radici.extend(self._carica_file(p))
            except Exception:
                pass
        visti, finali = set(), []
        for c in radici:
            h = hashlib.sha256(c.dump()).hexdigest()
            if h not in visti:
                visti.add(h)
                finali.append(c)
        with self.lock:
            self.radici, self.intermedi = finali, intermedi
            self.hash_radici = visti
            self.servizi, self.per_chiave, self.per_ski = servizi, per_chiave, per_ski
            self.tsl_meta, self.tsl_descrizione, self.tsl_dettaglio = meta, descrizione, dettaglio
            self.cache_validazione.clear()

    def _servizi_di(self, c) -> List[ServizioTSL]:
        out = list(self.per_chiave.get(_impronta_chiave(c), []))
        for k in _identificativi_chiave(c):
            out += [s for s in self.per_ski.get(k, []) if s not in out]
        return out

    def trova_servizi(self, cert, extra, includi_se_stesso=False) -> Tuple[List[ServizioTSL], Optional[x509.Certificate]]:
        """Servizi della Trusted List che hanno emesso il certificato: si risale la catena e si confronta la chiave
        (impronta della chiave pubblica o SKI/AKI), cosi' anche un certificato CA rinnovato viene riconosciuto.
        includi_se_stesso: per le TSA, il cui certificato puo' essere direttamente l'identita' del servizio."""
        pool = list(extra) + self.intermedi + self.radici
        if includi_se_stesso:
            trovati = self._servizi_di(cert)
            if trovati:
                return trovati, cert
        corrente = cert
        for _ in range(8):
            emittente = self._cerca_emittente(corrente, pool)
            try:
                aki = corrente.authority_key_identifier
            except Exception:
                aki = None
            if aki and bytes(aki) in self.per_ski:
                return list(self.per_ski[bytes(aki)]), emittente
            if emittente is None:
                return [], None
            trovati = self._servizi_di(emittente)
            if trovati:
                return trovati, emittente
            if emittente.issuer == emittente.subject:
                return [], None
            corrente = emittente
        return [], None

    def scarica(self, url: str) -> Optional[bytes]:
        dati, scade = self.cache_http.get(url, (None, 0))
        if dati is not None or time.monotonic() < scade:
            return dati
        dati = None
        if url.lower().startswith(("http://", "https://")):
            try:
                dati = _scarica_url(url, timeout=6)
            except Exception:
                dati = None
        self.cache_http[url] = (dati, time.monotonic() + DURATA_ESITI_PROVVISORI)
        return dati

    @staticmethod
    def _cerca_emittente(cert, pool):
        aki = None
        try:
            aki = cert.authority_key_identifier
        except Exception:
            pass
        for c in pool:
            try:
                if c.subject != cert.issuer and c.subject.dump() != cert.issuer.dump():
                    continue
                if aki and c.key_identifier and aki != c.key_identifier:
                    continue
                return c
            except Exception:
                continue
        return None

    def completa_catena(self, cert, extra_certs) -> List[x509.Certificate]:
        """Risale la catena usando busta, archivio di sistema e AIA. Restituisce i certificati utili."""
        trovati = list(extra_certs)
        corrente = cert
        for _ in range(6):
            if corrente.issuer == corrente.subject:
                break
            emittente = self._cerca_emittente(corrente, trovati + self.intermedi + self.radici)
            if emittente is not None:
                corrente = emittente
                continue
            nuovo = None
            try:
                aia = corrente.authority_information_access_value
            except Exception:
                aia = None
            for ad in (aia or []):
                try:
                    if ad['access_method'].native != 'ca_issuers':
                        continue
                    dati = self.scarica(ad['access_location'].native)
                    if not dati:
                        continue
                    try:
                        nuovo = x509.Certificate.load(dati)
                    except Exception:
                        sd = cms.ContentInfo.load(dati)['content']
                        cand = [c.chosen for c in sd['certificates'] if c.name == 'certificate']
                        nuovo = self._cerca_emittente(corrente, cand)
                    if nuovo is not None:
                        break
                except Exception:
                    continue
            if nuovo is None:
                break
            trovati.append(nuovo)
            corrente = nuovo
        return trovati

    def radice_catena(self, cert, extra):
        corrente = cert
        for _ in range(8):
            if corrente.issuer == corrente.subject:
                return corrente
            nxt = self._cerca_emittente(corrente, list(extra) + self.intermedi + self.radici)
            if nxt is None:
                return None
            corrente = nxt
        return None



# ============================================================ MOTORE: CMS / CERTIFICATI
def carica_cms(raw: bytes, consenti_b64: bool = False):
    if raw[:1] != b'\x30':
        try:
            testa = raw.lstrip()
            if testa.startswith(b'-----BEGIN'):
                _, _, raw = pem.unarmor(testa)
            elif consenti_b64:
                raw = base64.b64decode(b''.join(raw.split()), validate=True)
        except Exception:
            pass
    return cms.ContentInfo.load(raw)


def e_busta_cms(raw: bytes):
    try:
        info = carica_cms(raw, raw.lstrip()[:1] == b'M')       # le buste base64 iniziano sempre per "M"
        return info if info['content_type'].native == 'signed_data' else None
    except Exception:
        return None


def byte_ottetti(v) -> bytes:
    """Byte di un OCTET STRING, anche costruito o a lunghezza indefinita."""
    try:
        return v.__bytes__()
    except Exception:
        return v.contents


def certificati_da_sd(sd) -> List[x509.Certificate]:
    try:
        campo = sd['certificates']
        if isinstance(campo, Void):
            return []
        return [c.chosen for c in campo if c.name == 'certificate']
    except Exception:
        return []


def _stessi_nomi(a, b) -> bool:
    try:
        return a == b or a.dump() == b.dump()
    except Exception:
        return False


def trova_cert_signer(signer_info, certs):
    try:
        sid = signer_info['sid']
        if sid.name == 'issuer_and_serial_number':
            emittente = sid.chosen['issuer']
            seriale = sid.chosen['serial_number'].native
            for c in certs:
                if c.serial_number == seriale and _stessi_nomi(c.issuer, emittente):
                    return c
            for c in certs:
                if c.serial_number == seriale:
                    return c
        elif sid.name == 'subject_key_identifier':
            ski = sid.chosen.native
            for c in certs:
                if c.key_identifier == ski:
                    return c
    except Exception:
        pass
    return None


def gen_time_da_eci(eci):
    try:
        return tsp.TSTInfo.load(byte_ottetti(eci['content']))['gen_time'].native
    except Exception:
        return None


def estrai_tempi(signer_info):
    """(signing_time dichiarato, gen_time della marca temporale)"""
    st = marca = None
    try:
        sa = signer_info['signed_attrs']
        if not isinstance(sa, Void):
            for a in sa:
                if a['type'].native == 'signing_time':
                    st = a['values'][0].native
                    break
    except Exception:
        pass
    try:
        ua = signer_info['unsigned_attrs']
        if not isinstance(ua, Void):
            for a in ua:
                if a['type'].dotted == OID_TIMESTAMP_TOKEN:
                    tok = a['values'][0]
                    marca = gen_time_da_eci(tok['content']['encap_content_info'])
                    break
    except Exception:
        pass
    return st, marca


def controfirme(signer_info):
    out = []
    try:
        ua = signer_info['unsigned_attrs']
        if not isinstance(ua, Void):
            for a in ua:
                if a['type'].dotted == OID_COUNTER_SIGNATURE:
                    out.extend(list(a['values']))
    except Exception:
        pass
    return out


def algoritmi(signer_info) -> Tuple[str, str]:
    h = s = ""
    try:
        h = signer_info['digest_algorithm']['algorithm'].native
    except Exception:
        pass
    try:
        s = signer_info['signature_algorithm'].signature_algo
    except Exception:
        try:
            s = signer_info['signature_algorithm']['algorithm'].native
        except Exception:
            pass
    return str(h), str(s)


_HASH_CLASSI = ({'sha1': hashes.SHA1, 'sha224': hashes.SHA224, 'sha256': hashes.SHA256, 'sha384': hashes.SHA384,
                 'sha512': hashes.SHA512, 'sha3_224': hashes.SHA3_224, 'sha3_256': hashes.SHA3_256,
                 'sha3_384': hashes.SHA3_384, 'sha3_512': hashes.SHA3_512} if HAS_CRYPTO else {})


def _verifica_firma_grezza(chiave, firma: bytes, dati: bytes, sig_algo, classe_hash):
    tipo = sig_algo.signature_algo
    try:
        classe_h = _HASH_CLASSI.get(sig_algo.hash_algo, classe_hash)
    except Exception:
        classe_h = classe_hash
    if tipo == 'rsassa_pkcs1v15':
        chiave.verify(firma, dati, padding.PKCS1v15(), classe_h())
    elif tipo == 'rsassa_pss':
        p = sig_algo['parameters']
        h_pss = _HASH_CLASSI.get(p['hash_algorithm']['algorithm'].native, classe_h)
        h_mgf = _HASH_CLASSI.get(p['mask_gen_algorithm']['parameters']['algorithm'].native, h_pss)
        chiave.verify(firma, dati, padding.PSS(mgf=padding.MGF1(h_mgf()), salt_length=p['salt_length'].native), h_pss())
    elif tipo == 'ecdsa':
        chiave.verify(firma, dati, ec.ECDSA(classe_h()))
    elif tipo == 'dsa':
        chiave.verify(firma, dati, classe_h())
    elif tipo in ('ed25519', 'ed448'):
        chiave.verify(firma, dati)
    else:
        raise NotImplementedError(tipo)


def verifica_integrita(signer_info, cert, payload: Optional[bytes]) -> Tuple[Optional[bool], str]:
    """Controlla digest del contenuto e firma. (True/False/None, messaggio)"""
    if not HAS_CRYPTO:
        return None, T("libreria 'cryptography' non disponibile")
    if payload is None:
        return None, T("firma detached: documento originale non disponibile")
    try:
        algo = signer_info['digest_algorithm']['algorithm'].native
        classe_hash = _HASH_CLASSI.get(algo)
        if classe_hash is None:
            return None, T("algoritmo di digest '{algo}' non supportato", algo=algo)
        sa = signer_info['signed_attrs']
        if isinstance(sa, Void):
            candidati = [payload]
        else:
            md = None
            for a in sa:
                if a['type'].native == 'message_digest':
                    md = a['values'][0].native
                    break
            if md is None:
                return False, T("attributo message-digest mancante")
            if hashlib.new(algo, payload).digest() != md:
                return False, T("l'impronta del contenuto non corrisponde: documento alterato dopo la firma")
            # prima la codifica originale (alcuni software non ordinano il SET), poi quella DER canonica
            candidati = [b'\x31' + sa.dump()[1:]]
            try:
                canonica = b'\x31' + sa.dump(force=True)[1:]
                if canonica != candidati[0]:
                    candidati.append(canonica)
            except Exception:
                pass                                   # attributo che la libreria non sa riscrivere: vale la codifica originale
        firma = signer_info['signature'].native
        chiave = serialization.load_der_public_key(cert['tbs_certificate']['subject_public_key_info'].dump())
        for dati in candidati:
            try:
                _verifica_firma_grezza(chiave, firma, dati, signer_info['signature_algorithm'], classe_hash)
                return True, T("impronta e firma crittografica verificate: documento integro")
            except InvalidSignature:
                continue
        return False, T("firma crittografica non valida: documento alterato o firma corrotta")
    except NotImplementedError as e:
        return None, T("algoritmo di firma '{algo}' non supportato", algo=e)
    except Exception as e:
        return None, T("verifica non eseguibile ({errore})", errore=type(e).__name__)


def verifica_legame_certificato(signer_info, cert) -> Controllo:
    """Attributo ESS signing-certificate: lega la firma proprio a quel certificato."""
    nome = T("Legame firma-certificato")
    try:
        sa = signer_info['signed_attrs']
        if not isinstance(sa, Void):
            for a in sa:
                t = a['type'].native
                if t in ('signing_certificate', 'signing_certificate_v2'):
                    primo = a['values'][0]['certs'][0]
                    algo = 'sha1' if t == 'signing_certificate' else primo['hash_algorithm']['algorithm'].native
                    if hashlib.new(algo, cert.dump()).digest() == primo['cert_hash'].native:
                        return Controllo(nome, "ok", T("l'attributo signing-certificate corrisponde al certificato usato"))
                    return Controllo(nome, "error", T("l'attributo signing-certificate indica un certificato diverso da quello usato"))
    except Exception as e:
        return Controllo(nome, "none", T("attributo non leggibile ({errore})", errore=type(e).__name__))
    return Controllo(nome, "none", T("attributo signing-certificate assente"))


def token_marca(signer_info):
    try:
        ua = signer_info['unsigned_attrs']
        if not isinstance(ua, Void):
            for a in ua:
                if a['type'].dotted == OID_TIMESTAMP_TOKEN:
                    return a['values'][0]
    except Exception:
        pass
    return None


async def verifica_marca(token, dati_marcati: Optional[bytes]) -> Tuple[Optional[bool], Optional[datetime.datetime], str, str]:
    """Verifica una marca RFC 3161: impronta dei dati marcati, firma del token, certificato TSA (e se e' qualificata).
    -> (valida, istante, TSA, spiegazione)"""
    quando, tsa = None, ""
    try:
        sd = token['content']
        eci = sd['encap_content_info']
        contenuto = byte_ottetti(eci['content'])
        info = tsp.TSTInfo.load(contenuto)
        quando = info['gen_time'].native
        imprint = info['message_imprint']
        algo = imprint['hash_algorithm']['algorithm'].native
        if dati_marcati is not None and hashlib.new(algo, dati_marcati).digest() != imprint['hashed_message'].native:
            return False, quando, tsa, T("l'impronta della marca non corrisponde alla firma: marca non valida")
        si = sd['signer_infos'][0]
        certs = certificati_da_sd(sd)
        cert = trova_cert_signer(si, certs)
        if cert is None:
            return None, quando, tsa, T("certificato della TSA non incluso nella marca")
        tsa = _get(cert.subject, 'common_name') or _get(cert.subject, 'organization_name')
        integra, msg = verifica_integrita(si, cert, contenuto)
        if integra is False:
            return False, quando, tsa, T("firma della marca non valida ({msg})", msg=msg)
        if integra is None:
            return None, quando, tsa, T("firma della marca non verificabile ({msg})", msg=msg)
        controlli = await valida_certificato(cert, certs, quando, tsa=True)
        peggiore = next((c for c in controlli if c.stato == "error"), None)
        if peggiore is not None:
            return False, quando, tsa, T("certificato TSA non attendibile: {motivo}", motivo=peggiore.dettaglio)
        if not any(c.nome == T("Catena di fiducia") and c.stato == "ok" for c in controlli):
            # senza una catena fino a una radice attendibile chiunque potrebbe scrivere la data che vuole: niente data certa
            motivo = next((c.dettaglio for c in controlli if c.stato == "warn"), T("sconosciuto"))
            return None, quando, tsa, T("certificato TSA non attendibile: {motivo}", motivo=motivo)
        if any(c.codice == "qualificazione" and c.stato == "ok" for c in controlli):
            return True, quando, tsa, T("marca temporale qualificata eIDAS emessa da {tsa} il {data}", tsa=tsa or "TSA", data=fmt_dt(quando))
        return True, quando, tsa, T("marca valida emessa da {tsa} il {data}", tsa=tsa or "TSA", data=fmt_dt(quando))
    except Exception as e:
        return None, quando, tsa, T("marca non verificabile ({errore})", errore=type(e).__name__)


def popola_da_cert(fi: FirmaInfo, cert: x509.Certificate):
    fi.cert_der = cert.dump()
    cn = _get(cert.subject, 'common_name')
    nome = " ".join(x for x in (_get(cert.subject, 'given_name'), _get(cert.subject, 'surname')) if x)
    fi.organizzazione = _get(cert.subject, 'organization_name')
    fi.firmatario = cn or nome or fi.organizzazione or T("Sconosciuto")
    fi.identificativo = _get(cert.subject, 'serial_number')
    fi.emittente = _get(cert.issuer, 'common_name') or _get(cert.issuer, 'organization_name')
    fi.seriale = format(cert.serial_number, 'X')
    try:
        fi.valido_dal = cert['tbs_certificate']['validity']['not_before'].native
        fi.valido_al = cert['tbs_certificate']['validity']['not_after'].native
    except Exception:
        pass


# ---- qualificazione eIDAS (ETSI EN 319 412-5 per i QcStatements, ETSI TS 119 612 / 119 615 per la Trusted List)
OID_QC_STATEMENTS = '1.3.6.1.5.5.7.1.3'
_QC_COMPLIANCE, _QC_SSCD, _QC_TYPE = '0.4.0.1862.1.1', '0.4.0.1862.1.4', '0.4.0.1862.1.6'
_QC_TIPI = {'0.4.0.1862.1.6.1': 'esign', '0.4.0.1862.1.6.2': 'eseal', '0.4.0.1862.1.6.3': 'web'}
# policy dei certificati qualificati: EN 319 411-2 (qcp-n, qcp-l, qcp-n-qscd, qcp-l-qscd, qcp-w) e TS 101 456 (QCP+, QCP)
_POLICY_QC = {'0.4.0.194112.1.0': ('esign', False), '0.4.0.194112.1.1': ('eseal', False),
              '0.4.0.194112.1.2': ('esign', True), '0.4.0.194112.1.3': ('eseal', True),
              '0.4.0.194112.1.4': ('web', False), '0.4.0.1456.1.1': ('', True), '0.4.0.1456.1.2': ('', False)}
_AMBITO_TIPO = {"ForeSignatures": "esign", "ForeSeals": "eseal", "ForWebSiteAuthentication": "web"}
_KU_TL = {"digitalSignature": "digital_signature", "nonRepudiation": "non_repudiation", "keyEncipherment": "key_encipherment",
          "dataEncipherment": "data_encipherment", "keyAgreement": "key_agreement", "keyCertSign": "key_cert_sign",
          "crlSign": "crl_sign", "encipherOnly": "encipher_only", "decipherOnly": "decipher_only"}


class _QcStatement(asn1core.Sequence):
    _fields = [('statement_id', asn1core.ObjectIdentifier), ('statement_info', asn1core.Any, {'optional': True})]


class _QcStatements(asn1core.SequenceOf):
    _child_spec = _QcStatement


class _ListaOid(asn1core.SequenceOf):
    _child_spec = asn1core.ObjectIdentifier


def info_qc(cert) -> dict:
    """Cosa dichiara il certificato: qualificato, su QSCD, per firma/sigillo/web, policy e usi della chiave."""
    out = {"qc": False, "qscd": False, "tipi": set(), "policy": set(), "ku": set()}
    try:
        for ext in cert['tbs_certificate']['extensions']:
            if ext['extn_id'].dotted != OID_QC_STATEMENTS:
                continue
            for st in _QcStatements.load(ext['extn_value'].contents):
                oid = st['statement_id'].dotted
                if oid == _QC_COMPLIANCE:
                    out["qc"] = True
                elif oid == _QC_SSCD:
                    out["qscd"] = True
                elif oid == _QC_TYPE and not isinstance(st['statement_info'], Void):
                    out["tipi"] |= {_QC_TIPI.get(t.dotted, "") for t in _ListaOid.load(st['statement_info'].dump())}
    except Exception:
        pass
    try:
        for p in (cert.certificate_policies_value or []):
            oid = p['policy_identifier'].dotted
            out["policy"].add(oid)
            if oid in _POLICY_QC:
                tipo, qscd = _POLICY_QC[oid]
                out["qc"] = True
                out["qscd"] = out["qscd"] or qscd
                if tipo:
                    out["tipi"].add(tipo)
    except Exception:
        pass
    try:
        ku = cert.key_usage_value
        out["ku"] = set(ku.native) if ku is not None else set()
    except Exception:
        pass
    out["tipi"].discard("")
    return out


def _criteri_soddisfatti(criteri, info: dict) -> bool:
    """CriteriaList di una QualificationElement (TS 119 612, 5.5.9.2): KeyUsage, PolicySet e liste annidate.
    Un criterio che non si sa valutare conta come non soddisfatto: meglio non applicare un qualificatore che sbagliarlo."""
    if criteri is None:
        return True
    esiti = []
    for c in criteri:
        nome = _tag_locale(c.tag)
        if nome in ("Description", ""):
            continue
        if nome == "KeyUsage":
            esiti.append(all((_KU_TL.get(b.get("name", ""), "?") in info["ku"]) == (_testo_tl(b).lower() == "true")
                             for b in c if _tag_locale(b.tag) == "KeyUsageBit"))
        elif nome == "PolicySet":
            oid = {_testo_tl(i).replace("urn:oid:", "") for i in c.iter() if _tag_locale(i.tag) == "Identifier"}
            esiti.append(bool(oid) and oid <= info["policy"])
        elif nome == "CriteriaList":
            esiti.append(_criteri_soddisfatti(c, info))
        else:
            esiti.append(False)
    modo = criteri.get("assert", "all")
    if modo == "atLeastOne":
        return any(esiti)
    if modo == "none":
        return not any(esiti)
    return all(esiti)


def controllo_qualificazione(cert, servizi: List[ServizioTSL], quando, tsa=False) -> Controllo:
    """Qualificazione eIDAS alla data della firma (o della marca): QES, sigillo qualificato, AdES/QC, non qualificata."""
    nome, data = T("Qualificazione eIDAS"), fmt_data(quando)

    def esito(stato, testo, valore=""):
        return Controllo(nome, stato, testo, "qualificazione", valore)

    def attivi(tipi):
        return [(s, i) for s in servizi if s.tipo in tipi and (i := s.istanza_a(quando)) is not None and i.stato in _STATI_ATTIVI]

    if tsa:
        if attivi({"TSA/QTST"}):
            return esito("ok", T("servizio di marca temporale qualificato (TSA/QTST) attivo al {data}", data=data), "QTST")
        return esito("none", T("marca temporale non qualificata secondo la Trusted List"), "TST")
    info = info_qc(cert)
    if not any(s.tipo == "CA/QC" for s in servizi):
        if info["qc"]:
            return esito("warn", T("il certificato si dichiara qualificato, ma il certificatore non è tra i servizi "
                                   "qualificati della Trusted List"), "UnknownQC")
        return esito("none", T("certificato non qualificato: firma elettronica avanzata"), "AdES")
    servizio = attivi({"CA/QC"})
    if not servizio:
        return esito("warn", T("al {data} il servizio qualificato del certificatore non era attivo: "
                               "la firma non è qualificata", data=data), "AdES")
    _s, ist = servizio[0]
    qc, qscd, tipi, remota = info["qc"], info["qscd"], set(info["tipi"]), False
    for qualificatori, criteri in ist.qualificazioni:
        if not _criteri_soddisfatti(criteri, info):
            continue
        if "NotQualified" in qualificatori:
            qc = False
        if "QCStatement" in qualificatori:
            qc = True
        if qualificatori & {"QCWithSSCD", "QCWithQSCD"}:
            qscd = True
        if "QCQSCDManagedOnBehalf" in qualificatori:
            qscd = remota = True
        if qualificatori & {"QCNoSSCD", "QCNoQSCD"}:
            qscd = False
        for q, t in (("QCForESig", "esign"), ("QCForESeal", "eseal"), ("QCForWSA", "web")):
            if q in qualificatori:
                tipi = {t}
    ambito = {_AMBITO_TIPO[a] for a in ist.ambito if a in _AMBITO_TIPO}
    if not tipi:                       # tipo non dichiarato: lo dice il campo d'azione del servizio (prima di eIDAS: firma)
        tipi = ambito if len(ambito) == 1 else ({"esign"} if not ambito else set())
    elif ambito and not tipi & ambito:
        qc = False                     # il servizio non e' qualificato per quel tipo di certificato
    if not qc:
        if info["qc"]:
            return esito("warn", T("la Trusted List non conferma la qualificazione dichiarata dal certificato"), "UnknownQC")
        return esito("none", T("certificato non qualificato secondo la Trusted List"), "AdES")
    dispositivo = T("dispositivo qualificato gestito dal prestatore (firma remota)") if remota else T("dispositivo qualificato (QSCD)")
    if "esign" in tipi:
        if qscd:
            return esito("ok", T("firma elettronica qualificata (QES): certificato qualificato su {dispositivo}", dispositivo=dispositivo), "QESig")
        return esito("none", T("firma elettronica avanzata con certificato qualificato (AdES/QC): nessun dispositivo qualificato"), "AdESigQC")
    if "eseal" in tipi:
        if qscd:
            return esito("ok", T("sigillo elettronico qualificato: certificato qualificato su {dispositivo}", dispositivo=dispositivo), "QESeal")
        return esito("none", T("sigillo elettronico avanzato con certificato qualificato (AdES/QC): nessun dispositivo qualificato"), "AdESealQC")
    if "web" in tipi:
        return esito("warn", T("certificato qualificato per siti web (QWAC): non è destinato alla firma di documenti"), "NA")
    return esito("none", T("certificato qualificato di tipo non determinabile dalla Trusted List"), "UnknownQC")


def controlli_trusted_list(cert, extra, quando, tsa=False) -> List[Controllo]:
    """Catena, stato del certificatore nella Trusted List alla data indicata (storico compreso) e qualificazione."""
    servizi, ancora = ARCHIVIO.trova_servizi(cert, extra, includi_se_stesso=tsa)
    rilevanti = [s for s in servizi if (s.tipo in _TSL_TIPI_TSA if tsa else s.tipo.startswith("CA/"))] or servizi
    nome_tl, data = T("Trusted List AgID"), fmt_data(quando)
    out = []
    if not rilevanti:
        out.append(Controllo(T("Catena di fiducia"), "ok", T("verificata sull'archivio di sistema o sulle CA aggiunte")))
        out.append(Controllo(nome_tl, "none", T("certificatore non presente nella lista"), "tl"))
    else:
        nome_ca = ((_get(ancora.subject, 'common_name') or _get(ancora.subject, 'organization_name')) if ancora is not None
                   else "") or rilevanti[0].nome_breve
        out.append(Controllo(T("Catena di fiducia"), "ok", T("verificata fino a «{nome}»", nome=nome_ca)))
        attivi = [(s, i) for s in rilevanti if (i := s.istanza_a(quando)) is not None and i.stato in _STATI_ATTIVI]
        if attivi:
            s, i = attivi[0]
            tl = Controllo(nome_tl, "ok", T("«{tsp}»: servizio {tipo} {stato} al {data}", tsp=s.tsp or s.nome_breve,
                                            tipo=s.tipo, stato=STATI_TL.get(i.stato, i.stato), data=data), "tl")
        else:
            s = rilevanti[0]
            i = s.istanza_a(quando)
            if i is None:
                tl = Controllo(nome_tl, "warn", T("al {data} il servizio «{nome}» non era ancora nella lista",
                                                  data=data, nome=s.nome_breve), "tl")
            else:
                tl = Controllo(nome_tl, "warn", T("«{tsp}»: al {data} il servizio {tipo} risultava {stato} (dal {dal})",
                                                  tsp=s.tsp or s.nome_breve, data=data, tipo=s.tipo,
                                                  stato=STATI_TL.get(i.stato, i.stato), dal=fmt_data(i.inizio)), "tl")
        prossima = ARCHIVIO.tsl_meta.get("prossima")
        if prossima and prossima < datetime.datetime.now(datetime.timezone.utc):
            tl.stato = "warn" if tl.stato == "ok" else tl.stato
            tl.dettaglio += " — " + T("lista scaduta il {data}: aggiornala dalle Impostazioni", data=fmt_data(prossima))
        out.append(tl)
    out.append(controllo_qualificazione(cert, rilevanti, quando, tsa))
    return out


def controllo_uso_chiave(cert) -> Controllo:
    nome = T("Uso della chiave")
    ku = info_qc(cert)["ku"]
    if not ku:
        return Controllo(nome, "none", T("estensione keyUsage assente"))
    if "non_repudiation" in ku:
        return Controllo(nome, "ok", T("chiave abilitata alla firma con non ripudio"))
    if "digital_signature" in ku:
        return Controllo(nome, "ok", T("chiave abilitata alla firma digitale (senza non ripudio)"))
    return Controllo(nome, "error", T("il certificato non è abilitato alla firma (usi: {usi})", usi=", ".join(sorted(ku))))


REVOCA_DATATA = "datata"           # valore del controllo «Revoca»: nessuna revoca, ma da dati vecchi di oltre 24 ore
# ETSI TS 119 312 V2.2.1 (dicembre 2026), 5.1 e 8.4: chiavi RSA e DSA sotto i 3000 bit e SHA-224 non si usano piu' dopo il
# 31/12/2028; nuovi certificati con quelle chiavi solo fino al 31/12/2026
FINE_ALGORITMI = datetime.datetime(2029, 1, 1, tzinfo=datetime.timezone.utc)
FINE_CERTIFICATI = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)


def controllo_algoritmi(fi: FirmaInfo, cert) -> Controllo:
    """Algoritmi e chiavi: deboli gia' oggi, oppure oltre la data di fine uso (che conta a oggi o alla marca valida)."""
    deboli, note = [], []
    quando = fi.marca_temporale if fi.marca_valida and fi.marca_temporale else datetime.datetime.now(datetime.timezone.utc)
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=datetime.timezone.utc)
    if fi.algo_hash.lower() in ('md5', 'md2', 'sha1'):
        deboli.append(T("impronta {algo}", algo=fi.algo_hash.upper()))
    try:
        if cert.public_key.algorithm == 'rsa' and cert.public_key.bit_size < 2048:
            deboli.append(T("chiave RSA a {bit} bit", bit=cert.public_key.bit_size))
        elif cert.public_key.algorithm in ('rsa', 'dsa') and cert.public_key.bit_size < 3000:
            chiave = T("chiave {algo} a {bit} bit", algo=cert.public_key.algorithm.upper(), bit=cert.public_key.bit_size)
            (deboli if quando >= FINE_ALGORITMI else note).append(chiave)
            if quando < FINE_ALGORITMI and fi.valido_dal and fi.valido_dal >= FINE_CERTIFICATI:
                note.append(T("i certificati emessi dal 2027 dovrebbero averne almeno 3000"))
    except Exception:
        pass
    if fi.algo_hash.lower() == 'sha224':
        (deboli if quando >= FINE_ALGORITMI else note).append(T("impronta {algo}", algo=fi.algo_hash.upper()))
    testo = " / ".join(x for x in (fi.algo_hash, fi.algo_firma) if x)
    if deboli:
        return Controllo(T("Algoritmi"), "warn", T("algoritmi oggi considerati deboli: {elenco}", elenco=", ".join(deboli)))
    if note:
        testo += " — " + T("{elenco}: uso previsto fino al 31/12/2028 (ETSI TS 119 312)", elenco=", ".join(note))
    return Controllo(T("Algoritmi"), "ok", testo or T("non indicati"))


def controllo_tempi(fi: FirmaInfo) -> Optional[Controllo]:
    d = fi.data_firma
    if not d or fi.marca_valida:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=datetime.timezone.utc)
    nome = T("Data di firma")
    if d > datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=5):
        return Controllo(nome, "warn", T("la data dichiarata ({data}) è nel futuro", data=fmt_dt(d)))
    if fi.valido_dal and d < fi.valido_dal:
        return Controllo(nome, "warn", T("la data dichiarata ({data}) precede l'inizio di validità del certificato", data=fmt_dt(d)))
    if fi.valido_al and d > fi.valido_al:
        return Controllo(nome, "warn", T("la data dichiarata ({data}) è successiva alla scadenza del certificato", data=fmt_dt(d)))
    return None


def data_dati_revoca(ctx, cert) -> Optional[datetime.datetime]:
    """Data (thisUpdate) dei dati di revoca piu' recenti sul certificato: risposte OCSP e CRL del suo emittente."""
    date = []
    try:
        for r in ctx.ocsps:
            if r['response_status'].native == 'successful':
                date += [s['this_update'].native for s in r.response_data['responses']
                         if s['cert_id']['serial_number'].native == cert.serial_number]
        date += [c['tbs_cert_list']['this_update'].native for c in ctx.crls if c.issuer == cert.issuer]
    except Exception:
        pass
    return max(date, default=None)


async def _valida_cert_reale(cert, certs_busta, momento_firma, moment, marca, tsa):
    """Validazione del percorso (costosa, con rete): -> (controlli prima, controlli dopo, catena estesa, percorso valido)"""
    c: List[Controllo] = []
    ora = datetime.datetime.now(datetime.timezone.utc)
    try:
        nb = cert['tbs_certificate']['validity']['not_before'].native
        na = cert['tbs_certificate']['validity']['not_after'].native
    except Exception:
        nb = na = None
    scaduto = bool(na and na < ora)
    futuro = bool(nb and nb > ora)
    revoca_attiva = bool(IMP["revoca"])
    extra = await asyncio.to_thread(ARCHIVIO.completa_catena, cert, list(certs_busta))
    ctx = ValidationContext(trust_roots=list(ARCHIVIO.radici), other_certs=list(ARCHIVIO.intermedi) + extra,
                            allow_fetching=revoca_attiva, revocation_mode="soft-fail", moment=moment,
                            # a una data passata OCSP/CRL sono per forza successive: vanno accettate lo stesso
                            retroactive_revinfo=bool(moment))
    n_validita, n_catena, n_revoca = T("Validità del certificato"), T("Catena di fiducia"), T("Revoca")
    try:
        validatore = CertificateValidator(cert, validation_context=ctx)
        if tsa:
            await validatore.async_validate_usage(set(), extended_key_usage={'time_stamping'})
        else:
            await validatore.async_validate_usage(set())
    except Exception as e:
        nome_err = type(e).__name__
        msg = (str(e).strip().splitlines() or [nome_err])[0]
        if 'Revoked' in nome_err:
            quando = getattr(e, 'revocation_dt', None)
            motivo = getattr(getattr(e, 'reason', None), 'human_friendly', '')
            c.append(Controllo(n_revoca, "error", T("certificato REVOCATO") + (" " + T("il {data}", data=fmt_dt(quando)) if quando else "")
                               + (f" ({motivo})" if motivo else "")))
        elif futuro:
            c.append(Controllo(n_validita, "error", T("non ancora valido (dal {data})", data=fmt_data(nb))))
        elif 'Expired' in nome_err or (scaduto and not moment):
            c.append(Controllo(n_validita, "error", T("scaduto il {data}, nessuna data utile per valutarlo", data=fmt_data(na))))
        elif 'self-signed' in msg.lower() or 'self signed' in msg.lower():
            c.append(Controllo(n_catena, "error", T("certificato autofirmato: nessuna autorità di certificazione attendibile "
                                                    "ne garantisce l'identità")))
        elif isinstance(e, PathValidationError) or 'PathBuilding' in nome_err or 'Validation' in nome_err:
            radice = ARCHIVIO.radice_catena(cert, extra)
            if radice is not None and hashlib.sha256(radice.dump()).hexdigest() not in ARCHIVIO.hash_radici:
                nome_radice = _get(radice.subject, 'common_name') or _get(radice.subject, 'organization_name')
                c.append(Controllo(n_catena, "warn", T("catena completa fino a «{nome}», radice non presente tra quelle "
                                                       "attendibili (si può aggiungere in Impostazioni)", nome=nome_radice)))
            else:
                emittente = _get(cert.issuer, 'common_name') or _get(cert.issuer, 'organization_name') or T("sconosciuto")
                if 'PathBuilding' in nome_err:
                    c.append(Controllo(n_catena, "error", T("l'emittente «{nome}» non è tra le autorità attendibili "
                                                            "(Trusted List AgID, archivio di sistema, CA aggiunte)", nome=emittente)))
                else:
                    c.append(Controllo(n_catena, "error", T("non verificata: {msg}", msg=msg)))
        else:
            c.append(Controllo(T("Validazione del certificato"), "warn", T("verifica parziale: {msg}", msg=msg)))
        return c, [], extra, False
    finally:
        try:
            await ctx.aclose()
        except Exception:
            pass

    periodo = T("dal {inizio} al {fine}", inizio=fmt_data(nb), fine=fmt_data(na))
    if tsa:
        c.append(Controllo(n_validita, "ok", T("valido al momento della marca ({periodo})", periodo=periodo)))
    elif moment and marca:
        c.append(Controllo(n_validita, "ok", T("valido alla data della marca temporale, {data} ({periodo})",
                                               data=fmt_dt(moment), periodo=periodo)))
    elif moment:
        c.append(Controllo(n_validita, "warn", T("scaduto il {data}: valido solo alla data di firma dichiarata dal firmatario, "
                                                 "senza marca temporale opponibile", data=fmt_data(na))))
    else:
        c.append(Controllo(n_validita, "ok", T("in corso di validità ({periodo})", periodo=periodo)))
    dopo: List[Controllo] = []
    if not revoca_attiva:
        dopo.append(Controllo(n_revoca, "none", T("controllo OCSP/CRL disattivato nelle impostazioni")))
    else:
        try:
            mancate = list(ctx.soft_fail_exceptions)
        except Exception:
            mancate = []
        if mancate:
            dopo.append(Controllo(n_revoca, "warn", T("stato non determinabile: server OCSP/CRL non raggiungibili o senza risposta utile")))
        else:
            dopo.append(Controllo(n_revoca, "ok", T("nessuna revoca risultante da OCSP/CRL")))
            # Regolamento di esecuzione (UE) 2025/1945: per il certificato del firmatario dati di revoca di non piu' di 24 ore
            # rispetto alla data a cui si valuta la firma. Per le marche temporali nessun limite.
            del_ = None if tsa else data_dati_revoca(ctx, cert)
            if del_ is not None and del_ < (moment or ora) - datetime.timedelta(hours=24):
                dopo[-1].valore = REVOCA_DATATA
                dopo[-1].dettaglio += " — " + T("ma i dati sono del {data}: più vecchi delle 24 ore ammesse dalla convalida "
                                                "europea", data=fmt_dt(del_))
    return c, dopo, extra, True


async def valida_certificato(cert, certs_busta, momento_firma, marca=None, tsa=False) -> List[Controllo]:
    """Elenco dei controlli sul certificato. marca: istante di una marca GIA' verificata; tsa: certificato di una TSA."""
    ora = datetime.datetime.now(datetime.timezone.utc)
    try:
        scaduto = cert['tbs_certificate']['validity']['not_after'].native < ora
    except Exception:
        scaduto = False
    if tsa:
        moment = momento_firma
    elif marca:
        moment = marca                      # data certa: revoche e scadenze successive non contano
    elif scaduto and momento_firma and IMP["valida_data_firma"]:
        moment = momento_firma
    else:
        moment = None
    # anche i certificati della busta: la catena puo' dipendere dagli intermedi che un file contiene e un altro no
    busta = frozenset(hashlib.sha256(c.dump()).digest() for c in certs_busta)
    chiave = (hashlib.sha256(cert.dump()).hexdigest(), moment.isoformat() if moment else "", bool(IMP["revoca"]), bool(marca), tsa, busta)
    async with ARCHIVIO.lock_chiave(chiave):
        if chiave in ARCHIVIO.cache_validazione and time.monotonic() < ARCHIVIO.cache_validazione[chiave][4]:
            prima, dopo, extra, valido, _scade = ARCHIVIO.cache_validazione[chiave]
        else:
            prima, dopo, extra, valido = await _valida_cert_reale(cert, certs_busta, momento_firma, moment, marca, tsa)
            if len(ARCHIVIO.cache_validazione) > 3000:
                ARCHIVIO.cache_validazione.clear()
            certo = valido and not any(x.stato == "warn" for x in dopo)      # il resto puo' dipendere dalla rete assente
            ARCHIVIO.cache_validazione[chiave] = (prima, dopo, extra, valido,
                                                  float("inf") if certo else time.monotonic() + DURATA_ESITI_PROVVISORI)
    if not valido:
        return [Controllo(x.nome, x.stato, x.dettaglio, x.codice) for x in prima]
    # la Trusted List si valuta alla data piu' affidabile: marca verificata, poi data dichiarata, poi oggi
    quando = moment or momento_firma or ora
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=datetime.timezone.utc)
    return ([Controllo(x.nome, x.stato, x.dettaglio, x.codice) for x in prima] + controlli_trusted_list(cert, extra, quando, tsa)
            + [Controllo(x.nome, x.stato, x.dettaglio, x.codice, x.valore) for x in dopo])


def controllo_integrita(fi: FirmaInfo) -> Controllo:
    return Controllo(T("Integrità del documento"), {True: "ok", False: "error", None: "warn"}[fi.integrita],
                     fi.integrita_msg or T("non verificata"))


def controllo_marca(fi: FirmaInfo, msg: str) -> Controllo:
    if fi.marca_temporale is None and not msg:
        return Controllo(T("Marca temporale"), "none", T("assente: la data di firma è solo dichiarata"))
    return Controllo(T("Marca temporale"), {True: "ok", False: "warn", None: "warn"}[fi.marca_valida], msg)


def combina_esito(fi: FirmaInfo):
    """L'esito della firma e' il primo controllo peggiore: cosi' la tabella dice sempre il motivo."""
    for s in ("error", "warn"):
        c = next((x for x in fi.controlli if x.stato == s), None)
        if c is not None:
            fi.stato, fi.esito = s, f"{c.nome}: {c.dettaglio}"
            applica_convalida(fi)
            return
    fi.stato = "ok"
    qualificata = any(c.codice == "qualificazione" and c.stato == "ok" for c in fi.controlli)
    fi.esito = (T("Firma valida e qualificata eIDAS: integrità, certificato, catena e qualificazione verificati") if qualificata
                else T("Firma valida: integrità, certificato e catena di fiducia verificati"))
    applica_convalida(fi)


# ============================================================ CONVALIDA eIDAS (art. 32, 32 bis, 40) ed ETSI
# Requisiti dell'art. 32, par. 1 e 2, del Regolamento (UE) 910/2014 (eIDAS) per la convalida delle firme qualificate;
# l'art. 40 li applica ai sigilli, il 32 bis alle firme avanzate con certificato qualificato (senza il dispositivo).
# L'esito tecnico segue le indicazioni di ETSI EN 319 102-1, la qualificazione quelle di ETSI TS 119 172-4 (URI come in
# DSS, la libreria di riferimento della Commissione europea). P7MReader esegue la convalida secondo questi requisiti,
# ma NON e' un servizio di convalida qualificato (art. 33): quello lo offre solo un prestatore qualificato.
OID_PSEUDONIMO = '2.5.4.65'
_QUALIFICATE = {"QESig", "QESeal"}
_CON_QC = {"QESig", "QESeal", "AdESigQC", "AdESealQC"}


def _per_nome():
    """Nome del controllo (nella lingua dell'interfaccia) -> codice stabile."""
    return {T("Integrità del documento"): "integrita", T("Legame firma-certificato"): "legame", T("Marca temporale"): "marca",
            T("Validità del certificato"): "validita", T("Catena di fiducia"): "catena", T("Revoca"): "revoca",
            T("Validazione del certificato"): "validazione", T("Trusted List AgID"): "tl", T("Qualificazione eIDAS"): "qualificazione",
            T("Algoritmi"): "algoritmi", T("Uso della chiave"): "uso_chiave", T("Data di firma"): "data", T("Certificato"): "certificato",
            T("Copertura"): "copertura", T("Modifiche dopo la firma"): "modifiche"}


def controlli_per_codice(fi: FirmaInfo) -> dict:
    nomi = _per_nome()
    out = {}
    for c in fi.controlli:
        out.setdefault(c.codice or nomi.get(c.nome, c.nome), c)
    return out


def dati_soggetto(der: Optional[bytes]) -> dict:
    """Attributi del soggetto del certificato (nome, cognome, CN, codice fiscale, organizzazione, pseudonimo)."""
    out = {}
    if not der:
        return out
    try:
        cert = x509.Certificate.load(der)
        for rdn in cert.subject.chosen:
            for atv in rdn:
                oid = atv['type'].dotted
                try:
                    v = atv['value'].native
                except Exception:
                    v = ""
                v = v if isinstance(v, str) else str(v)
                chiave = {'2.5.4.3': 'cn', '2.5.4.42': 'nome', '2.5.4.4': 'cognome', '2.5.4.5': 'seriale', '2.5.4.10': 'org',
                          '2.5.4.97': 'id_org', OID_PSEUDONIMO: 'pseudonimo', '2.5.4.6': 'paese'}.get(oid)
                if chiave and v:
                    out.setdefault(chiave, v)
    except Exception:
        pass
    return out


def _indicazione_etsi(fi: FirmaInfo, c: dict) -> Tuple[str, str]:
    """Indicazione principale e sotto-indicazione secondo ETSI EN 319 102-1 (convalida di base, con marca se presente)."""
    if not fi.cert_der or ("certificato" in c and c["certificato"].stato == "error"):
        return "INDETERMINATE", "NO_SIGNING_CERTIFICATE_FOUND"
    integ = c.get("integrita")
    if integ is not None and integ.stato == "error":
        msg = integ.dettaglio.lower()
        if T("«{nome}» non trovato nel contenitore", nome="").split("»")[-1].lower() in msg:
            return "INDETERMINATE", "SIGNED_DATA_NOT_FOUND"
        impronta = any(x in msg for x in (T("impronta").lower(), "digest", "message-digest"))
        crypto = T("firma crittografica").lower() in msg
        return "TOTAL-FAILED", ("HASH_FAILURE" if impronta and not crypto else "SIG_CRYPTO_FAILURE")
    if integ is not None and integ.stato == "warn":
        return "INDETERMINATE", ("SIGNED_DATA_NOT_FOUND" if "detached" in integ.dettaglio.lower() else "FORMAT_FAILURE")
    if c.get("legame") is not None and c["legame"].stato == "error":
        return "INDETERMINATE", "NO_SIGNING_CERTIFICATE_FOUND"
    if c.get("modifiche") is not None and c["modifiche"].stato == "error":
        return "INDETERMINATE", "SIG_CONSTRAINTS_FAILURE"
    if c.get("copertura") is not None and c["copertura"].stato == "error":
        return "INDETERMINATE", "SIG_CONSTRAINTS_FAILURE"
    rev = c.get("revoca")
    if rev is not None and rev.stato == "error":
        return ("TOTAL-FAILED", "REVOKED") if fi.marca_valida else ("INDETERMINATE", "REVOKED_NO_POE")
    val = c.get("validita")
    if val is not None and val.stato == "error":
        if T("non ancora valido").lower() in val.dettaglio.lower():
            return ("TOTAL-FAILED", "NOT_YET_VALID") if fi.marca_valida else ("INDETERMINATE", "NOT_YET_VALID")
        return "INDETERMINATE", "OUT_OF_BOUNDS_NO_POE"
    cat = c.get("catena")
    if cat is not None and cat.stato in ("error", "warn"):
        generico = cat.stato == "error" and T("non verificata").lower() in cat.dettaglio.lower()
        return "INDETERMINATE", ("CERTIFICATE_CHAIN_GENERAL_FAILURE" if generico else "NO_CERTIFICATE_CHAIN_FOUND")
    if c.get("validazione") is not None:
        return "INDETERMINATE", "CERTIFICATE_CHAIN_GENERAL_FAILURE"
    if c.get("uso_chiave") is not None and c["uso_chiave"].stato == "error":
        return "INDETERMINATE", "CHAIN_CONSTRAINTS_FAILURE"
    if val is not None and val.stato == "warn":
        return "INDETERMINATE", "OUT_OF_BOUNDS_NO_POE"
    if rev is None or rev.stato in ("warn", "none") or rev.valore == REVOCA_DATATA:
        return "INDETERMINATE", "TRY_LATER"            # revoca non verificata (server muti, controllo disattivato, dati vecchi)
    if c.get("algoritmi") is not None and c["algoritmi"].stato == "warn":
        return "INDETERMINATE", "CRYPTO_CONSTRAINTS_FAILURE_NO_POE"
    return "TOTAL-PASSED", ""


def _qualifica(valore: str, indicazione: str) -> str:
    """Qualificazione della firma come la esprime DSS (ETSI TS 119 172-4), tenendo conto dell'esito tecnico."""
    base = {"QESig": "QESig", "QESeal": "QESeal", "AdESigQC": "AdESigQC", "AdESealQC": "AdESealQC", "UnknownQC": "UnknownQC",
            "AdES": "AdESig", "NA": "notApplicable"}.get(valore, "Unknown")
    if base == "notApplicable" or indicazione == "TOTAL-PASSED":
        return base
    if indicazione == "INDETERMINATE":
        return "indeterminate" + base[0].upper() + base[1:]
    return {"QESig": "notAdESbutQCwithQSCD", "QESeal": "notAdESbutQCwithQSCD", "AdESigQC": "notAdESbutQC",
            "AdESealQC": "notAdESbutQC", "UnknownQC": "notAdESbutQC"}.get(base, "notAdES")


def _requisito(lettera, testo, stato, dettaglio):
    return Controllo(testo, stato, dettaglio, f"art32.{lettera}")


def applica_convalida(fi: FirmaInfo):
    """Requisiti eIDAS voce per voce, indicazione ETSI e qualificazione. Si chiama dopo combina_esito."""
    c = controlli_per_codice(fi)
    fi.indicazione, fi.sotto_indicazione = _indicazione_etsi(fi, c)
    q = c.get("qualificazione")
    valore = q.valore if q is not None else ""
    fi.qualifica = _qualifica(valore, fi.indicazione)
    fi.requisiti = []
    if fi.tipo == "Marca temporale del documento" or not fi.cert_der:
        fi.articolo = ""
        fi.conclusione, fi.conclusione_stato = "", "none"
        return
    sigillo = valore in ("QESeal", "AdESealQC")
    if valore in _QUALIFICATE:
        fi.articolo = "40" if sigillo else "32"
    elif valore in _CON_QC:
        fi.articolo = "40 bis" if sigillo else "32 bis"
    else:
        fi.articolo = "26"
    chi = T("creatore del sigillo") if sigillo else T("firmatario")
    soggetto = dati_soggetto(fi.cert_der)
    fi.pseudonimo = soggetto.get("pseudonimo", "")
    R = fi.requisiti

    def stato_di(*codici):
        stati = [c[k].stato for k in codici if k in c]
        return "error" if "error" in stati else "warn" if "warn" in stati else "ok"

    def dettagli(*codici, solo_problemi=False):
        return " · ".join(f"{c[k].nome}: {c[k].dettaglio}" for k in codici
                          if k in c and (not solo_problemi or c[k].stato in ("error", "warn")))

    # a) certificato qualificato al momento della firma (Allegato I)
    if valore in _CON_QC:
        R.append(_requisito("a", T("Certificato qualificato al momento della firma (Allegato I)"), "ok", q.dettaglio))
    elif valore == "UnknownQC":
        R.append(_requisito("a", T("Certificato qualificato al momento della firma (Allegato I)"), "warn", q.dettaglio))
    else:
        R.append(_requisito("a", T("Certificato qualificato al momento della firma (Allegato I)"), "error",
                            q.dettaglio if q is not None else T("qualificazione non determinata")))
    # b) rilasciato da un prestatore qualificato e valido al momento della firma
    st = stato_di("catena", "validita", "revoca", "validazione")
    tl = c.get("tl")
    if valore in _CON_QC and tl is not None and tl.stato == "warn":
        st = "warn" if st == "ok" else st
    if valore not in _CON_QC and st == "ok":
        st = "error"
    if "revoca" in c and c["revoca"].stato == "none" and st == "ok":
        st = "warn"                                    # revoca non verificata: la validita' non e' dimostrata
    testo_b = dettagli("catena", "validita", "revoca", "validazione", solo_problemi=st != "ok") or dettagli("catena", "validita", "revoca")
    if tl is not None:
        testo_b = f"{tl.dettaglio} · {testo_b}" if testo_b else tl.dettaglio
    R.append(_requisito("b", T("Rilasciato da un prestatore qualificato e valido al momento della firma"), st, testo_b))
    # c) i dati di convalida corrispondono a quelli forniti a chi verifica (valore della firma, certificato, legame)
    st = stato_di("integrita", "legame")
    if "legame" in c and c["legame"].stato == "none" and st == "ok":
        st = "warn"
    R.append(_requisito("c", T("Dati per la convalida corrispondenti a quelli forniti"), st,
                        dettagli("integrita", "legame") or T("non verificati")))
    # d) insieme univoco di dati che rappresenta il firmatario
    nome = " ".join(x for x in (soggetto.get("nome"), soggetto.get("cognome")) if x) or soggetto.get("cn", "")
    parti = [x for x in (nome, soggetto.get("seriale"), soggetto.get("org"), soggetto.get("id_org")) if x]
    if parti:
        R.append(_requisito("d", T("Dati che identificano il {chi} forniti correttamente", chi=chi), "ok", " · ".join(parti)))
    else:
        R.append(_requisito("d", T("Dati che identificano il {chi} forniti correttamente", chi=chi), "error",
                            T("il certificato non riporta dati identificativi del {chi}", chi=chi)))
    # e) uso di uno pseudonimo indicato chiaramente
    if fi.pseudonimo:
        # la norma non vieta lo pseudonimo: chiede che chi verifica lo sappia. Lo si dice qui, accanto al nome e in una nota
        R.append(_requisito("e", T("Uso di uno pseudonimo indicato chiaramente"), "ok",
                            T("PSEUDONIMO «{p}»: il nome mostrato non è quello anagrafico del {chi}", p=fi.pseudonimo, chi=chi)))
        marca_ps = T("pseudonimo")
        if marca_ps not in fi.firmatario:
            fi.firmatario = f"{fi.firmatario} ({marca_ps})"
        nota = T("Il certificato usa uno pseudonimo («{p}»), non il nome anagrafico del {chi}", p=fi.pseudonimo, chi=chi)
        if nota not in fi.note:
            fi.note.append(nota)
    else:
        R.append(_requisito("e", T("Uso di uno pseudonimo indicato chiaramente"), "ok", T("nessuno pseudonimo nel certificato")))
    # f) creata con un dispositivo per la creazione di una firma qualificata (solo art. 32 / 40)
    disp = T("Creata con un dispositivo qualificato (QSCD)")
    if valore in _QUALIFICATE:
        R.append(_requisito("f", disp, "ok", q.dettaglio))
    elif valore in _CON_QC:
        R.append(_requisito("f", disp, "none", T("non richiesto per la firma avanzata con certificato qualificato (art. 32 bis): "
                                                 "il dispositivo non è qualificato, quindi la firma non è qualificata")))
    else:
        R.append(_requisito("f", disp, "error", T("nessun dispositivo qualificato attestato dal certificato o dalla Trusted List")))
    # g) integrita' dei dati firmati
    R.append(_requisito("g", T("Integrità dei dati firmati"), stato_di("integrita", "modifiche", "copertura"),
                        dettagli("integrita", "modifiche", "copertura")))
    # h) requisiti della firma avanzata (art. 26) al momento della firma
    st = stato_di("integrita", "legame", "uso_chiave", "algoritmi")
    R.append(_requisito("h", T("Requisiti della firma avanzata (art. 26) al momento della firma"), st,
                        dettagli("legame", "uso_chiave", "algoritmi", solo_problemi=st != "ok")
                        or T("firma connessa unicamente al {chi} e ai dati, modifiche successive rilevabili", chi=chi)))
    # par. 2: risultato corretto e problemi di sicurezza rilevati
    problemi = []
    if "algoritmi" in c and c["algoritmi"].stato == "warn":
        problemi.append(c["algoritmi"].dettaglio)
    if "revoca" in c and (c["revoca"].stato in ("warn", "none") or c["revoca"].valore == REVOCA_DATATA):
        problemi.append(c["revoca"].dettaglio)
    if "marca" in c and c["marca"].stato == "warn":
        problemi.append(T("marca temporale: {msg}", msg=c["marca"].dettaglio))
    if tl is not None and T("lista scaduta").lower() in tl.dettaglio.lower():
        problemi.append(T("Trusted List AgID scaduta"))
    if ARCHIVIO.tsl_meta.get("autenticita") == "non_autenticata":
        problemi.append(T("Trusted List non confrontata con la LOTL della Commissione europea"))
    R.append(_requisito("2", T("Problemi di sicurezza rilevati (par. 2)"), "warn" if problemi else "ok",
                        " · ".join(problemi) if problemi else T("nessuno")))
    # conclusione
    obbligatori = [r for r in R if not (r.codice == "art32.f" and fi.articolo in ("32 bis", "40 bis"))]
    errore = next((r for r in obbligatori if r.stato == "error"), None)
    dubbio = next((r for r in obbligatori if r.stato == "warn"), None)
    art = T("art. {n}", n=fi.articolo)
    if fi.articolo == "26":
        fi.conclusione_stato = "none" if fi.indicazione == "TOTAL-PASSED" else ("error" if fi.indicazione == "TOTAL-FAILED" else "warn")
        fi.conclusione = T("Firma elettronica non qualificata: i requisiti dell'art. 32 non si applicano (firma avanzata, art. 26)")
    elif errore is not None:
        fi.conclusione_stato = "error"
        fi.conclusione = T("Requisiti dell'{art} non soddisfatti: {motivo}", art=art, motivo=errore.nome)
    elif dubbio is not None or fi.indicazione != "TOTAL-PASSED":
        fi.conclusione_stato = "warn"
        motivo = dubbio.nome if dubbio is not None else f"{fi.indicazione} {fi.sotto_indicazione}".strip()
        fi.conclusione = T("Requisiti dell'{art} non dimostrabili per intero: {motivo}", art=art, motivo=motivo)
    else:
        fi.conclusione_stato = "ok"
        fi.conclusione = {"32": T("Requisiti dell'art. 32 soddisfatti: firma elettronica qualificata convalidata"),
                          "40": T("Requisiti dell'art. 40 soddisfatti: sigillo elettronico qualificato convalidato"),
                          "32 bis": T("Requisiti dell'art. 32 bis soddisfatti: firma avanzata con certificato qualificato convalidata"),
                          "40 bis": T("Requisiti dell'art. 40 bis soddisfatti: sigillo avanzato con certificato qualificato convalidato")
                          }[fi.articolo]
    # convalida rigorosa: l'esito principale non e' mai "Verificato" se la convalida ETSI non e' TOTAL-PASSED
    if IMP["convalida_rigorosa"] and fi.stato == "ok" and fi.indicazione != "TOTAL-PASSED":
        fi.stato = "warn"
        fi.esito = T("Convalida rigorosa: esito {ind} ({sotto})", ind=fi.indicazione, sotto=fi.sotto_indicazione or "-")


# ============================================================ MOTORE: CAdES
async def _controlli_certificato(fi: FirmaInfo, cert, certs, msg_marca: str):
    """Ultima parte della verifica, uguale per CAdES, XAdES e JAdES: marca, certificato, algoritmi, date ed esito."""
    fi.controlli.append(controllo_marca(fi, msg_marca))
    fi.controlli += await valida_certificato(cert, certs, fi.data_firma, fi.marca_temporale if fi.marca_valida else None)
    fi.controlli.append(controllo_algoritmi(fi, cert))
    fi.controlli.append(controllo_uso_chiave(cert))
    t = controllo_tempi(fi)
    if t is not None:
        fi.controlli.append(t)
    combina_esito(fi)


async def _analizza_signer(si, certs, payload, livello, tipo="Firma", formato="CAdES", valida=True,
                           manifesto=None, copertura=None) -> FirmaInfo:
    fi = FirmaInfo(tipo=tipo, formato=formato, livello=livello)
    fi.algo_hash, fi.algo_firma = algoritmi(si)
    st, marca = estrai_tempi(si)
    if st:
        fi.data_firma, fi.fonte_data = st, T("Attributo signing-time della firma")
    fi.marca_temporale = marca
    if marca and not fi.data_firma:
        fi.data_firma, fi.fonte_data = marca, T("Marca temporale (RFC 3161)")
    cert = trova_cert_signer(si, certs)
    if cert is None:
        fi.stato, fi.esito = "error", T("Certificato del firmatario non presente nella busta")
        fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella busta")))
        return fi
    popola_da_cert(fi, cert)
    if not valida:
        fi.esito = T("Verifica non eseguita (solo estrazione)")
        return fi
    fi.valore_firma = si['signature'].native
    fi.integrita, fi.integrita_msg = verifica_integrita(si, cert, payload)
    if fi.integrita and manifesto is not None and manifesto[0] is not True:
        fi.integrita, fi.integrita_msg = manifesto     # ASiC-E: il manifesto e' firmato, ma un documento non gli corrisponde
    fi.controlli.append(controllo_integrita(fi))
    if fi.integrita and copertura is not None:
        fi.controlli.append(copertura)
    fi.controlli.append(verifica_legame_certificato(si, cert))
    msg_marca = ""
    token = token_marca(si)
    if token is not None:
        fi.marca_valida, istante, fi.marca_tsa, msg_marca = await verifica_marca(token, si['signature'].native)
        fi.marca_temporale = istante or fi.marca_temporale
    await _controlli_certificato(fi, cert, certs, msg_marca)
    return fi


async def _firma_con_controfirme(si, certs, payload, livello, tipo, valida, prof=0, manifesto=None, copertura=None) -> List[FirmaInfo]:
    out = [await _analizza_signer(si, certs, payload, livello, tipo=tipo, valida=valida, manifesto=manifesto, copertura=copertura)]
    if prof < 4:
        for ctr in controfirme(si):              # la controfirma firma il valore della firma madre
            out += await _firma_con_controfirme(ctr, certs, si['signature'].native, livello, "Controfirma", valida, prof + 1)
    return out


async def analizza_signed_data(sd, payload, livello, valida=True, manifesto=None, copertura=None) -> List[FirmaInfo]:
    certs = certificati_da_sd(sd)
    out = []
    for si in sd['signer_infos']:
        out += await _firma_con_controfirme(si, certs, payload, livello, "Firma", valida, 0, manifesto, copertura)
    return out


def trova_originale_detached(percorso: str) -> Optional[str]:
    """Per una firma detached cerca accanto il file firmato: "doc.pdf.p7s" -> "doc.pdf"."""
    cartella, nome = os.path.split(percorso)
    candidato = pulisci_nome_file_globale(nome)
    p = os.path.join(cartella, candidato)
    if candidato != nome and os.path.isfile(p):
        return p
    return None


async def analizza_p7m(ris: RisultatoDoc, valida: bool = True):
    with open(ris.percorso, 'rb') as f:
        contenuto = f.read()
    livello = 0
    payload_bytes = None
    while True:
        try:
            info = carica_cms(contenuto, consenti_b64=(contenuto.lstrip()[:1] == b'M'))
        except Exception:
            ris.errore = T("Decodifica fallita: il file non è una busta CMS/PKCS#7 valida")
            return
        if info['content_type'].native != 'signed_data':
            ris.errore = T("Busta corrotta: tipo CMS diverso da SignedData")
            return
        sd = info['content']
        payload = sd['encap_content_info']['content']
        payload_bytes = None if isinstance(payload, Void) else byte_ottetti(payload)
        detached = payload_bytes is None
        if detached:
            originale = trova_originale_detached(ris.percorso)
            if originale:
                with open(originale, 'rb') as f:
                    payload_bytes = f.read()
                ris.note.append(T("Firma detached verificata sul file accanto: {nome}", nome=os.path.basename(originale)))
            else:
                ris.note.append(T("Firma detached: il documento firmato non è incluso e non è stato trovato accanto"))
        ris.firme.extend(await analizza_signed_data(sd, payload_bytes, livello, valida))
        if not detached and payload_bytes and livello < MAX_ANNIDAMENTO and IMP["estrai_annidati"] and e_busta_cms(payload_bytes):
            contenuto = payload_bytes
            livello += 1
            ris.livelli = livello
            continue
        break
    ris.nome_contenuto, ris.estraibile = pulisci_nome_file_globale(ris.nome), True
    if payload_bytes:
        ris.tipo_contenuto = sniff_contenuto(payload_bytes)[0]
        ris.nome_contenuto = nome_per_contenuto(ris.nome, payload_bytes)
        if ris.tipo_contenuto == "XML" and len(payload_bytes) < 30_000_000:
            ris.fattura = riepilogo_fattura(payload_bytes)


def leggi_contenuto_p7m(path: str) -> bytes:
    with open(path, 'rb') as f:
        dati = f.read()
    livello = 0
    while True:
        info = carica_cms(dati, dati.lstrip()[:1] == b'M')
        if info['content_type'].native != 'signed_data':
            raise ValueError(T("busta non valida"))
        payload = info['content']['encap_content_info']['content']
        if isinstance(payload, Void):
            raise ValueError(T("contenuto assente (firma detached)"))
        dati = byte_ottetti(payload)
        if not dati:
            raise ValueError(T("contenuto vuoto"))
        if IMP["estrai_annidati"] and livello < MAX_ANNIDAMENTO and e_busta_cms(dati):
            livello += 1
            continue
        return dati


def documenti_contenuti(path: str) -> List[Tuple[str, bytes]]:
    """Documenti dentro un file firmato: [(nome pulito, contenuto)]. Uno solo per .p7m e JAdES, anche piu' d'uno per ASiC."""
    nome, tipo = os.path.basename(path), _tipo_reale(path)
    if tipo in ESTENSIONI_ASIC + ESTENSIONI_JADES:
        if os.path.getsize(path) > MAX_ASIC:
            raise ValueError(T("file troppo grande"))
        with open(path, 'rb') as f:
            dati = f.read()
        if tipo in ESTENSIONI_ASIC:
            return documenti_asic(dati)
        contenuto = contenuto_jws(dati)
        return [(_nome_da_jades(pulisci_nome_file_globale(nome), contenuto), contenuto)]
    dati = leggi_contenuto_p7m(path)
    return [(nome_per_contenuto(nome, dati), dati)]


_LOCK_ESTRAZIONE = threading.Lock()


def _salva_estratto(dest_dir: str, nome: str, dati: bytes) -> Tuple[str, str]:
    """A parita' di nome pulito: stesso contenuto = gia' presente, contenuto diverso = "doc (2).pdf"."""
    os.makedirs(dest_dir, exist_ok=True)
    impronta = hashlib.sha256(dati).hexdigest()
    base, ext = os.path.splitext(nome)
    with _LOCK_ESTRAZIONE:
        dest, n = os.path.join(dest_dir, nome), 2
        while os.path.exists(dest):
            if os.path.isfile(dest) and os.path.getsize(dest) == len(dati) and sha256_file(dest) == impronta:
                return "duplicato", dest
            dest, n = os.path.join(dest_dir, f"{base} ({n}){ext}"), n + 1
        tmp = dest + ".part"
        with open(tmp, 'wb') as f:
            f.write(dati)
        os.replace(tmp, dest)
    return "ok", dest


def salva_documenti(documenti: List[Tuple[str, bytes]], dest_dir: str, origine: str) -> Tuple[str, str]:
    """Un documento si salva in dest_dir; piu' documenti in una cartella col nome del contenitore, con le loro sottocartelle."""
    if len(documenti) == 1:
        return _salva_estratto(dest_dir, os.path.basename(documenti[0][0]), documenti[0][1])
    cartella = os.path.join(dest_dir, os.path.splitext(pulisci_nome_file_globale(os.path.basename(origine)))[0] or T("documento"))
    if os.path.exists(cartella) and not os.path.isdir(cartella):
        cartella += " - " + T("documenti")
    esiti = [_salva_estratto(os.path.join(cartella, os.path.dirname(n)), os.path.basename(n), d)[0] for n, d in documenti]
    return ("duplicato" if all(e == "duplicato" for e in esiti) else "ok"), cartella


def estrai_p7m_su_disco(path: str, cartella_out: Optional[str] = None) -> Tuple[str, str]:
    """-> ('ok'|'duplicato'|'permessi'|'errore', percorso o messaggio). Vale per tutti i formati da cui si estrae."""
    try:
        return salva_documenti(documenti_contenuti(path), cartella_out or os.path.dirname(path), path)
    except PermissionError as e:
        return "permessi", str(e)
    except Exception as e:
        return "errore", f"{type(e).__name__}: {e}"


# ============================================================ MOTORE: PAdES
def _pdf_val(obj, chiave: str) -> str:
    try:
        v = obj[chiave]
        return str(v) if v is not None else ""
    except Exception:
        return ""


def descrivi_modifiche(status) -> Tuple[str, str]:
    dr = getattr(status, 'diff_result', None)
    cov = getattr(getattr(status, 'coverage', None), 'name', None)
    if dr is not None and type(dr).__name__ == 'SuspiciousModification':
        return "error", T("Il documento risulta MODIFICATO dopo la firma")
    lvl = getattr(getattr(status, 'modification_level', None), 'name', None)
    if cov == 'ENTIRE_FILE':
        return "ok", T("La firma copre l'intero file: documento non modificato dopo la firma")
    if cov == 'ENTIRE_REVISION':
        if lvl in (None, 'NONE'):
            return "ok", T("Documento non modificato dopo la firma")
        if getattr(status, 'docmdp_ok', None) is False:
            return "error", T("Il documento contiene modifiche che il firmatario non ha ammesso")
        if lvl in ('LTA_UPDATES', 'FORM_FILLING', 'ANNOTATIONS'):
            etichette = {'LTA_UPDATES': T("aggiornamenti di validazione a lungo termine"),
                         'FORM_FILLING': T("compilazione di moduli"), 'ANNOTATIONS': T("annotazioni")}
            return "warn", T("Dopo la firma sono state aggiunte modifiche consentite ({tipo})", tipo=etichette[lvl])
        return "error", T("Il documento risulta MODIFICATO dopo la firma")
    if cov:
        return "warn", T("La firma non copre l'intero file (copertura: {copertura})", copertura=cov.lower().replace('_', ' '))
    return "", ""


async def _firma_pdf(sig, valida=True) -> FirmaInfo:
    fi = FirmaInfo(formato="PAdES")
    obj = sig.sig_object
    is_ts = 'DocTimeStamp' in str(getattr(sig, 'sig_object_type', ''))
    fi.tipo = "Marca temporale del documento" if is_ts else "Firma"
    fi.campo = str(getattr(sig, 'field_name', '') or '')
    fi.motivo, fi.luogo = _pdf_val(obj, '/Reason'), _pdf_val(obj, '/Location')
    fi.contatto = _pdf_val(obj, '/ContactInfo')
    sd = sig.signed_data
    certs = certificati_da_sd(sd)
    si = sd['signer_infos'][0]
    fi.valore_firma = si['signature'].native
    fi.algo_hash, fi.algo_firma = algoritmi(si)
    st, marca = estrai_tempi(si)
    if is_ts:
        marca = gen_time_da_eci(sd['encap_content_info']) or marca
    try:
        attr = getattr(sig, 'self_reported_timestamp', None) or st
    except Exception:
        attr = st
    m = parse_pdf_date(_pdf_val(obj, '/M'))
    fi.data_pdf_m, fi.marca_temporale = m, marca
    if is_ts and marca:
        fi.data_firma, fi.fonte_data = marca, T("Marca temporale (RFC 3161)")
    elif attr:
        fi.data_firma, fi.fonte_data = attr, T("Attributo signing-time della firma")
    elif m:
        fi.data_firma, fi.fonte_data = m, T("Data /M del dizionario di firma PDF")
    elif marca:
        fi.data_firma, fi.fonte_data = marca, T("Marca temporale (RFC 3161)")
    if attr and m and abs((attr - m).total_seconds()) > 300:
        fi.note.append(T("La data /M del PDF differisce dall'attributo signing-time di oltre 5 minuti"))
    cert = trova_cert_signer(si, certs)
    if cert is not None:
        popola_da_cert(fi, cert)
    if not valida:
        fi.esito = T("Verifica non eseguita (solo estrazione)")
        return fi

    # integrita' (digest + firma + analisi modifiche) tramite pyHanko; la fiducia si valuta a parte
    ctx_vuoto = ValidationContext(trust_roots=[], allow_fetching=False)
    try:
        if is_ts and async_validate_pdf_timestamp:
            status = await async_validate_pdf_timestamp(sig, validation_context=ctx_vuoto)
        elif async_validate_pdf_signature:
            status = await async_validate_pdf_signature(sig, signer_validation_context=ctx_vuoto)
        elif validate_pdf_signature:
            status = await asyncio.to_thread(validate_pdf_signature, sig)
        else:
            status = None
        if status is not None:
            fi.integrita = bool(status.intact and status.valid)
            fi.integrita_msg = (T("impronta e firma crittografica verificate") if fi.integrita
                                else T("impronta o firma crittografica non valide: documento alterato o firma corrotta"))
            fi.mod_livello, fi.modifiche = descrivi_modifiche(status)
        else:
            fi.integrita_msg = T("motore di verifica PDF non disponibile")
    except Exception as e:
        fi.integrita, fi.integrita_msg = None, T("verifica non eseguibile ({errore})", errore=type(e).__name__)
    fi.controlli.append(controllo_integrita(fi))
    if fi.modifiche and fi.integrita is not False:        # se l'impronta non torna, l'analisi delle revisioni non conta
        fi.controlli.append(Controllo(T("Modifiche dopo la firma"), fi.mod_livello or "none", fi.modifiche))

    if cert is None:
        fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella firma")))
        combina_esito(fi)
        return fi
    msg_marca = ""
    if is_ts:
        fi.marca_valida = fi.integrita
        msg_marca = T("marca del documento: {esito}", esito=fi.integrita_msg)
    else:
        fi.controlli.append(verifica_legame_certificato(si, cert))
        token = token_marca(si)
        if token is not None:
            fi.marca_valida, istante, fi.marca_tsa, msg_marca = await verifica_marca(token, si['signature'].native)
            fi.marca_temporale = istante or fi.marca_temporale
    fi.controlli.append(controllo_marca(fi, msg_marca))
    if is_ts:
        fi.controlli += await valida_certificato(cert, certs, fi.data_firma, tsa=True)
    else:
        fi.controlli += await valida_certificato(cert, certs, fi.data_firma, fi.marca_temporale if fi.marca_valida else None)
    fi.controlli.append(controllo_algoritmi(fi, cert))
    if not is_ts:
        fi.controlli.append(controllo_uso_chiave(cert))
        t = controllo_tempi(fi)
        if t is not None:
            fi.controlli.append(t)
    combina_esito(fi)
    return fi


def _apri_pdf(f):
    """Prima lettura rigorosa, poi tollerante (molti PDF reali hanno piccoli difetti). I PDF cifrati senza password si aprono."""
    ultimo = None
    for rigoroso in (True, False):
        try:
            f.seek(0)
            reader = PdfFileReader(f, strict=rigoroso)
            if reader.encrypted:
                reader.decrypt("")
            return list(reader.embedded_signatures)
        except Exception as e:
            ultimo = e
    raise ultimo


async def analizza_pdf(ris: RisultatoDoc, valida: bool = True):
    with open(ris.percorso, 'rb') as f:
        try:
            sigs = _apri_pdf(f)
        except Exception as e:
            ris.errore = T("PDF non leggibile o protetto da password ({errore})", errore=type(e).__name__)
            return
        for sig in sigs:
            try:
                ris.firme.append(await _firma_pdf(sig, valida))
            except Exception as e:
                ris.firme.append(FirmaInfo(formato="PAdES", stato="error",
                                           esito=T("Errore di lettura della firma ({errore})", errore=f"{type(e).__name__}: {e}")))


# ============================================================ MOTORE: XAdES + FatturaPA
def _loc(tag) -> str:
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else ""


def _figlio(el, nome):
    for c in el:
        if _loc(c.tag) == nome:
            return c
    return None


def _percorso(el, *nomi) -> str:
    cur = el
    for n in nomi:
        cur = _figlio(cur, n) if cur is not None else None
    return (cur.text or "").strip() if cur is not None and cur.text else ""


def riepilogo_fattura(dati: bytes) -> Optional[dict]:
    try:
        root = ET.fromstring(dati)
    except Exception:
        return None
    if _loc(root.tag) != 'FatturaElettronica':
        return None
    h, b = _figlio(root, 'FatturaElettronicaHeader'), _figlio(root, 'FatturaElettronicaBody')
    if h is None:
        return None

    def anagrafica(sezione):
        a = _percorso(h, sezione, 'DatiAnagrafici', 'Anagrafica', 'Denominazione')
        if not a:
            a = (_percorso(h, sezione, 'DatiAnagrafici', 'Anagrafica', 'Nome') + " " +
                 _percorso(h, sezione, 'DatiAnagrafici', 'Anagrafica', 'Cognome')).strip()
        return a

    out = {
        T("Cedente / prestatore"): anagrafica('CedentePrestatore'),
        T("P.IVA cedente"): _percorso(h, 'CedentePrestatore', 'DatiAnagrafici', 'IdFiscaleIVA', 'IdCodice'),
        T("Cessionario / committente"): anagrafica('CessionarioCommittente'),
        T("P.IVA cessionario"): _percorso(h, 'CessionarioCommittente', 'DatiAnagrafici', 'IdFiscaleIVA', 'IdCodice'),
        T("Progressivo invio"): _percorso(h, 'DatiTrasmissione', 'ProgressivoInvio'),
        T("Codice destinatario"): _percorso(h, 'DatiTrasmissione', 'CodiceDestinatario'),
    }
    if b is not None:
        out.update({
            T("Tipo documento"): _percorso(b, 'DatiGenerali', 'DatiGeneraliDocumento', 'TipoDocumento'),
            T("Numero"): _percorso(b, 'DatiGenerali', 'DatiGeneraliDocumento', 'Numero'),
            T("Data"): _percorso(b, 'DatiGenerali', 'DatiGeneraliDocumento', 'Data'),
            T("Importo totale"): (_percorso(b, 'DatiGenerali', 'DatiGeneraliDocumento', 'ImportoTotaleDocumento') + " " +
                               _percorso(b, 'DatiGenerali', 'DatiGeneraliDocumento', 'Divisa')).strip(),
        })
    return {k: v for k, v in out.items() if v}


NS_DS = "http://www.w3.org/2000/09/xmldsig#"
_DS = "{%s}" % NS_DS
_XML_HASH = {"xmldsig#sha1": "sha1", "xmlenc#sha256": "sha256", "xmldsig-more#sha224": "sha224", "xmldsig-more#sha384": "sha384",
             "xmlenc#sha512": "sha512", "xmldsig-more#sha512": "sha512", "xmlenc#sha384": "sha384"}


def _alg_hash_xml(uri: str) -> Optional[str]:
    return next((v for k, v in _XML_HASH.items() if uri.endswith(k)), None)


def _parser_xml():
    return etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True, remove_blank_text=False)


def _prefissi_c14n(metodo) -> Optional[List[str]]:
    """PrefixList di InclusiveNamespaces (exc-c14n): prefissi da trattare come nella forma canonica inclusiva."""
    for e in (metodo if metodo is not None else []):
        if isinstance(e.tag, str) and _loc(e.tag) == "InclusiveNamespaces":
            return e.get("PrefixList", "").split() or None
    return None


def _c14n(nodo, alg: str, prefissi: Optional[List[str]] = None) -> bytes:
    esclusiva = "xml-exc-c14n" in alg
    return etree.tostring(nodo, method="c14n", exclusive=esclusiva, with_comments=alg.endswith("WithComments"),
                          inclusive_ns_prefixes=prefissi if esclusiva else None)


def _togli_nodo(el):
    """Rimuove un elemento lasciando il testo che lo segue (etree.remove lo perderebbe)."""
    padre, coda = el.getparent(), el.tail
    if coda:
        prec = el.getprevious()
        if prec is not None:
            prec.tail = (prec.tail or "") + coda
        else:
            padre.text = (padre.text or "") + coda
    padre.remove(el)


def _mappa_id(radice) -> Tuple[dict, set]:
    ids, doppi = {}, set()
    for e in radice.iter():
        if not isinstance(e.tag, str):
            continue
        for a in ("Id", "ID", "id"):
            v = e.get(a)
            if v:
                if v in ids and ids[v] is not e:
                    doppi.add(v)
                ids[v] = e
    return ids, doppi


def _verifica_riferimento(rif, sig_indice: int, dati: bytes, contenitore=None) -> Tuple[Optional[bool], str, bool]:
    """Ricalcola l'impronta di un ds:Reference su una copia fresca del documento. -> (esito, messaggio, copre l'intero documento)"""
    albero = etree.parse(io.BytesIO(dati), _parser_xml())
    radice = albero.getroot()
    firma = list(radice.iter())[sig_indice]
    uri = rif.get("URI")
    if contenitore is not None and (uri is None or (uri and not uri.startswith("#"))):
        return *contenitore.verifica_riferimento(rif), False
    if uri is None or (uri and not uri.startswith("#")):
        return None, T("riferimento esterno non verificabile ({uri})", uri=uri), False
    if uri in ("", "#xpointer(/)"):
        nodo, copre = albero, True
    else:
        ident = re.sub(r"^#xpointer\(id\('(.*)'\)\)$", r"\1", uri).lstrip("#")
        ids, doppi = _mappa_id(radice)
        if ident in doppi:
            return False, T("Id «{id}» duplicato nel documento: possibile manomissione", id=ident), False
        if ident not in ids:
            return False, T("elemento «{id}» firmato non trovato", id=ident), False
        nodo, copre = ids[ident], ids[ident] is radice
    c14n_alg = "http://www.w3.org/TR/2001/REC-xml-c14n-20010315"
    prefissi = None
    trasf = rif.find(_DS + "Transforms")
    for t in (trasf if trasf is not None else []):
        if not isinstance(t.tag, str):
            continue
        alg = t.get("Algorithm", "")
        if alg.endswith("#enveloped-signature"):
            _togli_nodo(firma)
        elif "c14n" in alg:
            c14n_alg, prefissi = alg, _prefissi_c14n(t)
        elif alg.endswith("REC-xpath-19991116") or alg.endswith("xmldsig-filter2"):
            testo = " ".join((x.text or "") for x in t if isinstance(x.tag, str))
            if "Signature" not in testo or not ("not(" in testo or any(x.get("Filter") == "subtract" for x in t if isinstance(x.tag, str))):
                return None, T("trasformazione XPath non supportata ({testo})", testo=testo.strip()[:60]), False
            for s in list(radice.iter(_DS + "Signature")):
                _togli_nodo(s)
        else:
            return None, T("trasformazione non supportata ({alg})", alg=alg), False
    dm, dv = rif.find(_DS + "DigestMethod"), rif.find(_DS + "DigestValue")
    algo = _alg_hash_xml(dm.get("Algorithm", "")) if dm is not None else None
    if algo is None or dv is None:
        return None, T("algoritmo di impronta non supportato"), False
    calcolata = hashlib.new(algo, _c14n(nodo, c14n_alg, prefissi)).digest()
    if calcolata != base64.b64decode("".join((dv.text or "").split())):
        if "#default" in (prefissi or ()):         # lxml non applica questo prefisso: differenza forse solo di forma
            return None, T("trasformazione non supportata ({alg})", alg="PrefixList #default"), copre
        return False, T("l'impronta del riferimento «{uri}» non corrisponde: documento alterato", uri=uri or T("documento")), copre
    if contenitore is not None and rif.get("Type", "").endswith("xmldsig#Manifest") and nodo is not albero and _loc(nodo.tag) == "Manifest":
        for r in nodo.findall(_DS + "Reference"):      # documenti elencati in un ds:Manifest firmato (EN 319 162-1, 4.4.3.2)
            esito, msg = contenitore.verifica_riferimento(r)
            if esito is not True:
                return esito, msg, False
    return True, "", copre


def verifica_xmldsig(firma, radice, dati: bytes, cert, contenitore=None) -> Tuple[Optional[bool], str, Optional[bool]]:
    """Verifica un ds:Signature: riferimenti + SignedInfo. -> (esito, messaggio, firma copre l'intero documento)"""
    if etree is None or not HAS_CRYPTO:
        return None, T("librerie lxml/cryptography non disponibili"), None
    try:
        si = firma.find(_DS + "SignedInfo")
        sv = firma.find(_DS + "SignatureValue")
        if si is None or sv is None:
            return False, T("struttura ds:Signature incompleta"), None
        indice = list(radice.iter()).index(firma)
        rifs = si.findall(_DS + "Reference")
        if not rifs:
            return False, T("nessun riferimento firmato"), None
        copre = False
        for r in rifs:
            esito, msg, c = _verifica_riferimento(r, indice, dati, contenitore)
            if esito is not True:
                return esito, msg, None
            copre = copre or c
        c14n_alg = si.find(_DS + "CanonicalizationMethod").get("Algorithm", "")
        alg_uri = si.find(_DS + "SignatureMethod").get("Algorithm", "")
        canonico = _c14n(si, c14n_alg, _prefissi_c14n(si.find(_DS + "CanonicalizationMethod")))
        valore = base64.b64decode("".join((sv.text or "").split()))
        chiave = serialization.load_der_public_key(cert['tbs_certificate']['subject_public_key_info'].dump())
        nome_h = next((n for n in ("sha3-256", "sha3-384", "sha3-512", "sha224", "sha256", "sha384", "sha512", "sha1") if n in alg_uri.lower()), None)
        if nome_h is None:
            return None, T("algoritmo di firma non supportato ({alg})", alg=alg_uri), copre
        h = _HASH_CLASSI[nome_h.replace("-", "_")]()
        if "MGF1" in alg_uri or "rsa-pss" in alg_uri.lower():
            chiave.verify(valore, canonico, padding.PSS(mgf=padding.MGF1(h), salt_length=h.digest_size), h)
        elif "ecdsa" in alg_uri.lower():
            meta = len(valore) // 2
            der = encode_dss_signature(int.from_bytes(valore[:meta], "big"), int.from_bytes(valore[meta:], "big"))
            chiave.verify(der, canonico, ec.ECDSA(h))
        elif "rsa" in alg_uri.lower():
            chiave.verify(valore, canonico, padding.PKCS1v15(), h)
        else:
            return None, T("algoritmo di firma non supportato ({alg})", alg=alg_uri), copre
        return True, T("riferimenti e firma crittografica verificati: documento integro"), copre
    except InvalidSignature:
        return False, T("firma crittografica non valida: documento alterato o firma corrotta"), None
    except Exception as e:
        return None, T("verifica non eseguibile ({errore})", errore=f"{type(e).__name__}: {e}"), None


def _certificato_xades(firma, certs) -> Tuple[Optional[x509.Certificate], Optional[Controllo]]:
    """Sceglie il certificato del firmatario: quello indicato da xades:SigningCertificate, se presente."""
    nome = T("Legame firma-certificato")
    non_ca = [c for c in certs if not getattr(c, 'ca', False)]
    scelto = non_ca[0] if non_ca else (certs[0] if certs else None)
    digest_attesi = []
    for e in firma.iter():
        if isinstance(e.tag, str) and _loc(e.tag) in ("SigningCertificate", "SigningCertificateV2"):
            for cd in e.iter():
                if isinstance(cd.tag, str) and _loc(cd.tag) == "CertDigest":
                    dm, dv = cd.find(_DS + "DigestMethod"), cd.find(_DS + "DigestValue")
                    if dm is not None and dv is not None:
                        digest_attesi.append((_alg_hash_xml(dm.get("Algorithm", "")), "".join((dv.text or "").split())))
    if not digest_attesi:
        return scelto, Controllo(nome, "none", T("elemento SigningCertificate assente"))
    for algo, valore in digest_attesi:
        if not algo:
            continue
        for c in certs:
            if base64.b64encode(hashlib.new(algo, c.dump()).digest()).decode() == valore:
                return c, Controllo(nome, "ok", T("SigningCertificate corrisponde al certificato usato"))
    return scelto, Controllo(nome, "error", T("SigningCertificate indica un certificato diverso da quello incluso"))


async def _firma_xml(firma, radice, dati: bytes, valida: bool, contenitore=None) -> FirmaInfo:
    """Una firma ds:Signature. contenitore: il ContenitoreASiC dei documenti firmati, se la firma e' staccata."""
    fi = FirmaInfo(formato="XAdES")
    certs = []
    for e in firma.iter(_DS + "X509Certificate"):
        if e.text:
            try:
                certs.append(x509.Certificate.load(base64.b64decode("".join(e.text.split()))))
            except Exception:
                pass
    for e in firma.iter():
        if isinstance(e.tag, str) and _loc(e.tag) == 'SigningTime' and e.text:
            fi.data_firma = parse_iso(e.text)
            fi.fonte_data = T("Elemento SigningTime (XAdES)")
            break
    if not certs:
        fi.stato, fi.esito = "error", T("Firma XML senza certificato del firmatario")
        fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella firma")))
        return fi
    cert, legame = _certificato_xades(firma, certs)
    popola_da_cert(fi, cert)
    sv = firma.find(_DS + "SignatureValue")
    if sv is not None and sv.text:
        try:
            fi.valore_firma = base64.b64decode("".join(sv.text.split()))
        except Exception:
            pass
    sm = firma.find(_DS + "SignedInfo/" + _DS + "SignatureMethod")
    rm = firma.find(_DS + "SignedInfo/" + _DS + "Reference/" + _DS + "DigestMethod")
    fi.algo_firma = (sm.get("Algorithm", "").rsplit("#", 1)[-1] if sm is not None else "")
    fi.algo_hash = (_alg_hash_xml(rm.get("Algorithm", "")) or "") if rm is not None else ""
    if not valida:
        fi.esito = T("Verifica non eseguita (solo estrazione)")
        return fi
    fi.integrita, fi.integrita_msg, copre = verifica_xmldsig(firma, radice, dati, cert, contenitore)
    fi.controlli.append(controllo_integrita(fi))
    madre = next((e for e in firma.iterancestors(_DS + "Signature")), None) if contenitore is not None else None
    if madre is not None:                              # controfirma: deve riguardare il valore della firma che la contiene
        fi.tipo = "Controfirma"
        valore = madre.find(_DS + "SignatureValue")
        ident = valore.get("Id") if valore is not None else None
        if not ident or not any(x.get("URI") == "#" + ident for x in firma.iterfind(_DS + "SignedInfo/" + _DS + "Reference")):
            fi.controlli.append(Controllo(T("Copertura"), "warn", T("la controfirma non riguarda questa firma")))
    elif contenitore is not None:
        if fi.integrita:
            fi.controlli.append(contenitore.controllo_copertura())
    elif fi.integrita and copre is False:
        fi.controlli.append(Controllo(T("Copertura"), "warn", T("la firma copre solo una parte del documento")))
    fi.controlli.append(legame)
    msg_marca = ""
    for e in firma.iter():
        if isinstance(e.tag, str) and _loc(e.tag) == "EncapsulatedTimeStamp" and e.text and \
                any(_loc(x.tag) == "SignatureTimeStamp" for x in e.iterancestors()):   # non le marche di contenuto o d'archivio
            try:
                token = cms.ContentInfo.load(base64.b64decode("".join(e.text.split())))
                cm = next((x for x in e.getparent() if isinstance(x.tag, str) and _loc(x.tag) == "CanonicalizationMethod"), None)
                alg = cm.get("Algorithm", "") if cm is not None else ""
                sv = firma.find(_DS + "SignatureValue")
                fi.marca_valida, istante, fi.marca_tsa, msg_marca = await verifica_marca(token, _c14n(sv, alg, _prefissi_c14n(cm)))
                fi.marca_temporale = istante
            except Exception as ex:
                fi.marca_valida, msg_marca = None, T("marca non leggibile ({errore})", errore=type(ex).__name__)
            break
    await _controlli_certificato(fi, cert, certs, msg_marca)
    return fi


async def analizza_xml(ris: RisultatoDoc, valida: bool = True):
    try:
        with open(ris.percorso, 'rb') as f:
            dati = f.read()
        if etree is None:
            ris.errore = T("Libreria lxml non disponibile")
            return
        radice = etree.fromstring(dati, _parser_xml())
    except Exception:
        ris.errore = T("XML malformato o non leggibile")
        return
    if ris.dimensione < 30_000_000:
        ris.fattura = riepilogo_fattura(dati)
    for firma in list(radice.iter(_DS + "Signature")):
        ris.firme.append(await _firma_xml(firma, radice, dati, valida))


def _cartella_accanto(ris: RisultatoDoc) -> Optional[str]:
    return os.path.dirname(os.path.abspath(ris.percorso))


# ============================================================ MOTORE: JAdES (ETSI TS 119 182-1)
# Firma JSON (JWS, RFC 7515): compatta "intestazione.contenuto.firma" o JSON, con una o piu' firme. Il file e' dato non fidato:
# - la chiave e' solo quella del certificato incluso: "jwk", "jku" e "x5u" si ignorano e nessun indirizzo viene mai aperto;
# - l'algoritmo si legge solo dall'intestazione firmata e deve essere a chiave pubblica ("none" e HMAC non sono firme);
# - un parametro "crit" sconosciuto rende la firma non verificabile (RFC 7515, 4.1.11).
MAX_JSON = 100_000_000
_JWS_ALG = {"RS256": ("rsa", "sha256"), "RS384": ("rsa", "sha384"), "RS512": ("rsa", "sha512"),
            "PS256": ("pss", "sha256"), "PS384": ("pss", "sha384"), "PS512": ("pss", "sha512"),
            "ES256": ("secp256r1", "sha256"), "ES384": ("secp384r1", "sha384"), "ES512": ("secp521r1", "sha512"),
            "EdDSA": ("eddsa", ""), "Ed25519": ("eddsa", ""), "Ed448": ("eddsa", "")}
_JWS_CRIT = {"b64", "sigT", "iat", "sigD", "sigPId", "sigPl", "srCms", "srAts", "adoTst", "x5t#o", "x5t#S256", "sigX5ts", "x5c",
             "alg", "cty", "typ", "kid", "x5u"}
_JWS_IMPRONTE = {"s256": "sha256", "s384": "sha384", "s512": "sha512", "sha-256": "sha256", "sha-384": "sha384", "sha-512": "sha512",
                 "sha256": "sha256", "sha384": "sha384", "sha512": "sha512", "sha3-256": "sha3_256", "sha3-384": "sha3_384",
                 "sha3-512": "sha3_512"}
_SIGD = "http://uri.etsi.org/19182/"
_RE_B64URL = re.compile(r"[A-Za-z0-9_-]*\Z")


def _da_b64url(s) -> bytes:
    """base64url senza riempimento, come vuole RFC 7515: qualunque altro carattere e' un errore."""
    if not isinstance(s, str) or not _RE_B64URL.match(s):
        raise ValueError("base64url")
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _in_b64url(dati: bytes) -> bytes:
    return base64.urlsafe_b64encode(dati).rstrip(b"=")


def _leggi_json(dati):
    """JSON senza nomi ripetuti: due programmi potrebbero leggerne valori diversi."""
    def oggetto(coppie):
        d = dict(coppie)
        if len(d) != len(coppie):
            raise ValueError(T("nomi ripetuti nel JSON"))
        return d
    try:
        return json.loads(dati, object_pairs_hook=oggetto)
    except RecursionError:
        raise ValueError(T("JSON troppo annidato"))


def leggi_jws(dati) -> Optional[dict]:
    """-> {"payload": testo o None, "firme": [{"protected", "header", "signature"}]}; None se non e' un JWS.
    ValueError se e' un JWS malformato."""
    if isinstance(dati, dict):
        d = dati
    else:
        if len(dati) > MAX_JSON:
            return None
        dati = dati.removeprefix(b"\xef\xbb\xbf").strip()
        if not dati.startswith(b"{"):
            pezzi = dati.split(b".", 3)
            try:
                testa = _da_b64url(pezzi[0].decode("ascii")) if len(pezzi) == 3 else b""
                prot, contenuto, firma = (p.decode("utf-8") for p in pezzi)
            except ValueError:
                return None
            if not testa.startswith(b"{") or b'"alg"' not in testa:
                return None
            _leggi_json(testa)                         # da qui e' un JWS: se e' malformato lo si dice
            return {"payload": contenuto or None, "firme": [{"protected": prot, "header": {}, "signature": firma}]}
        if not re.search(rb'"signatures?"\s*:', dati):
            return None
        try:
            d = _leggi_json(dati)
        except ValueError:
            if re.search(rb'"protected"\s*:', dati):
                raise
            return None
    if "signatures" in d:
        firme = d["signatures"]
        if not isinstance(firme, list) or not any(isinstance(f, dict) and "signature" in f for f in firme):
            return None
        if "signature" in d:
            raise ValueError(T("struttura JWS ambigua"))
    elif "signature" in d and ("protected" in d or "header" in d):
        firme = [d]
    else:
        return None
    out = []
    for f in firme:
        if not isinstance(f, dict) or not isinstance(f.get("signature"), str) or not isinstance(f.get("protected", ""), str) \
                or not isinstance(f.get("header", {}), dict):
            raise ValueError(T("struttura JWS non valida"))
        out.append({"protected": f.get("protected", ""), "header": f.get("header", {}), "signature": f["signature"]})
    if not isinstance(d.get("payload", ""), str):
        raise ValueError(T("struttura JWS non valida"))
    return {"payload": d.get("payload"), "firme": out}


def e_jades(dati: bytes) -> bool:
    try:
        return leggi_jws(dati) is not None
    except ValueError:
        return True                                    # e' un JWS malformato: l'analisi dice perche'


def _certificati_jws(valori) -> List[x509.Certificate]:
    out = []
    for v in valori if isinstance(valori, list) else []:
        try:
            c = x509.Certificate.load(base64.b64decode("".join(v.split())))
            c.subject                                  # lettura effettiva: un DER qualunque non e' un certificato
            out.append(c)
        except Exception:
            pass
    return out


def _elementi_etsiu(header: dict) -> List[dict]:
    """Elementi non firmati di etsiU, in chiaro oppure in base64url."""
    out = []
    for e in header.get("etsiU", []) if isinstance(header.get("etsiU"), list) else []:
        try:
            e = _leggi_json(_da_b64url(e)) if isinstance(e, str) else e
        except ValueError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def _certificato_jws(prot: dict, header: dict, etsiu: List[dict]) -> Tuple[Optional[x509.Certificate], List[x509.Certificate], Controllo]:
    """Certificato del firmatario e legame con la firma: x5t#S256, x5t#o, sigX5ts o x5c nell'intestazione firmata.
    x5c puo' stare anche in quella non firmata (Reg. di esecuzione (UE) 2026/248, allegato I)."""
    nome = T("Legame firma-certificato")
    firmati = _certificati_jws(prot.get("x5c"))
    certs = firmati + _certificati_jws(header.get("x5c"))
    for e in etsiu:
        certs += _certificati_jws([v["x509Cert"].get("val") for v in e.get("xVals", []) if isinstance(v, dict)
                                   and isinstance(v.get("x509Cert"), dict)] if isinstance(e.get("xVals"), list) else [])
    attesi = [("sha256", prot["x5t#S256"])] if "x5t#S256" in prot else []
    rif = [prot["x5t#o"]] if "x5t#o" in prot else []
    if isinstance(prot.get("sigX5ts"), list) and prot["sigX5ts"]:
        rif.append(prot["sigX5ts"][0])                 # il primo riferimento e' il certificato del firmatario
    for r in rif:
        r = r if isinstance(r, dict) else {}
        attesi.append((_JWS_IMPRONTE.get(str(r.get("digAlg")).lower()), r.get("digVal")))
    primo = certs[0] if certs else None
    if not attesi:
        if firmati:
            return firmati[0], certs, Controllo(nome, "ok", T("il certificato (x5c) è nell'intestazione firmata"))
        return primo, certs, Controllo(nome, "none", T("nessun riferimento firmato al certificato"))
    candidati = [firmati[0]] if firmati else certs
    for c in candidati:
        if all(algo and isinstance(v, str) and _in_b64url(hashlib.new(algo, c.dump()).digest()) == v.rstrip("=").encode()
               for algo, v in attesi):
            return c, certs, Controllo(nome, "ok", T("l'impronta firmata corrisponde al certificato usato"))
    return primo, certs, Controllo(nome, "error", T("l'impronta firmata indica un certificato diverso da quello incluso"))


def _leggi_accanto(ris: RisultatoDoc, riferimento: str) -> Optional[Tuple[str, bytes]]:
    """File firmato accanto alla firma. Solo nomi semplici: un percorso o un indirizzo di rete scritto nel file non si apre mai."""
    nome = urllib.parse.unquote(riferimento).removeprefix("./")
    cartella = _cartella_accanto(ris)
    if cartella is None or not nome or nome in (".", "..") or re.search(r'[\\/:*?"<>|\x00-\x1f]', nome):
        return None
    percorso = os.path.join(cartella, nome)
    if not os.path.isfile(percorso) or os.path.getsize(percorso) > MAX_ASIC:
        return None
    with open(percorso, 'rb') as f:
        return nome, f.read()


def _dati_firmati_jws(ris: RisultatoDoc, prot: dict, payload: Optional[str]):
    """Ricostruisce il contenuto che entra nella firma (JWS Payload). -> (byte oppure None, esito, messaggio)
    esito: None = non ricostruibile, False = un documento firmato e' cambiato, True = a posto."""
    codifica = prot.get("b64", True)
    sigd = prot.get("sigD")
    if sigd is None:
        if payload is not None:
            try:
                _da_b64url(payload if codifica else "")
            except ValueError:                         # firmato, ma ognuno potrebbe decodificarlo a modo suo
                return None, None, T("contenuto non leggibile (base64url)")
            return payload.encode("utf-8"), True, ""
        trovato = _leggi_accanto(ris, urllib.parse.quote(os.path.splitext(ris.nome)[0]))
        if trovato is None:
            ris.note.append(T("Firma detached: il documento firmato non è incluso e non è stato trovato accanto"))
            return None, None, T("firma detached: documento originale non disponibile")
        ris.note.append(T("Firma detached verificata sul file accanto: {nome}", nome=trovato[0]))
        return _in_b64url(trovato[1]) if codifica else trovato[1], True, ""
    if payload is not None:
        return None, None, T("contenuto incluso e riferimenti esterni insieme: struttura non ammessa")
    sigd = sigd if isinstance(sigd, dict) else {}
    modo, nomi = str(sigd.get("mId", "")), sigd.get("pars")
    if modo not in (_SIGD + "ObjectIdByURI", _SIGD + "ObjectIdByURIHash"):
        return None, None, T("riferimento ai documenti firmati non supportato ({modo})", modo=tronca(modo.removeprefix(_SIGD) or "?", 60))
    if not isinstance(nomi, list) or not nomi or len(nomi) > 1000 or not all(isinstance(n, str) for n in nomi):
        return None, None, T("struttura JWS non valida")
    impronte = sigd.get("hashV")
    algo = _JWS_IMPRONTE.get(str(sigd.get("hashM")).lower())
    con_impronte = modo.endswith("Hash")
    if con_impronte and (not isinstance(impronte, list) or len(impronte) != len(nomi)):
        return None, None, T("struttura JWS non valida")
    if con_impronte and algo is None:
        return None, None, T("algoritmo di impronta non supportato")
    parti = []
    for i, n in enumerate(nomi):
        trovato = _leggi_accanto(ris, n)
        if trovato is None:
            return None, None, T("firma detached: «{nome}» non disponibile accanto alla firma", nome=tronca(n, 80))
        dati = _in_b64url(trovato[1]) if codifica else trovato[1]
        if con_impronte:
            if _in_b64url(hashlib.new(algo, dati).digest()) != str(impronte[i]).rstrip("=").encode():
                return None, False, T("l'impronta di «{nome}» non corrisponde: documento alterato dopo la firma", nome=trovato[0])
        else:
            parti.append(dati)
    ris.note.append(T("Firma detached verificata sul file accanto: {nome}", nome=", ".join(tronca(n, 80) for n in nomi[:20])))
    return b"".join(parti), True, ""


def verifica_jws(cert, prot_grezza: str, prot: dict, contenuti: List[bytes], firma_b64: str) -> Tuple[Optional[bool], str]:
    """Firma crittografica di un JWS su uno dei contenuti ammessi. -> (True/False/None, messaggio)"""
    alg = prot.get("alg")
    if alg == "none" or not isinstance(alg, str):
        return False, T("nessuna firma crittografica: algoritmo «none» o assente")
    if alg.startswith("HS"):
        return False, T("{alg} usa una chiave condivisa: non è una firma digitale", alg=alg)
    critici = prot.get("crit", [])
    if not isinstance(critici, list) or ("crit" in prot and not critici) or not all(isinstance(c, str) and c in prot for c in critici):
        return False, T("elenco dei parametri critici non valido")
    ignoti = [c for c in critici if c not in _JWS_CRIT]
    if ignoti:
        return None, T("parametro critico non supportato ({nome})", nome=tronca(ignoti[0], 60))
    if not isinstance(prot.get("b64", True), bool) or ("b64" in prot and "b64" not in critici):
        return False, T("parametro b64 non valido")
    if alg not in _JWS_ALG:
        return None, T("algoritmo di firma '{algo}' non supportato", algo=tronca(alg, 40))
    genere, nome_h = _JWS_ALG[alg]
    try:
        firma = _da_b64url(firma_b64)
        chiave = serialization.load_der_public_key(cert['tbs_certificate']['subject_public_key_info'].dump())
        adatta = (isinstance(chiave, rsa.RSAPublicKey) if genere in ("rsa", "pss") else
                  isinstance(chiave, (ed25519.Ed25519PublicKey, ed448.Ed448PublicKey)) if genere == "eddsa" else
                  isinstance(chiave, ec.EllipticCurvePublicKey) and chiave.curve.name == genere)
        if not adatta:
            return False, T("la chiave del certificato non è del tipo richiesto da {alg}", alg=alg)
        h = _HASH_CLASSI[nome_h]() if nome_h else None
        if genere not in ("rsa", "pss", "eddsa"):
            lato = (chiave.curve.key_size + 7) // 8
            if len(firma) != 2 * lato:
                return False, T("firma crittografica non valida: documento alterato o firma corrotta")
            firma = encode_dss_signature(int.from_bytes(firma[:lato], "big"), int.from_bytes(firma[lato:], "big"))
        for contenuto in contenuti:
            dati = prot_grezza.encode("ascii") + b"." + contenuto
            try:
                if genere == "rsa":
                    chiave.verify(firma, dati, padding.PKCS1v15(), h)
                elif genere == "pss":
                    chiave.verify(firma, dati, padding.PSS(mgf=padding.MGF1(h), salt_length=h.digest_size), h)
                elif genere == "eddsa":
                    chiave.verify(firma, dati)
                else:
                    chiave.verify(firma, dati, ec.ECDSA(h))
                return True, T("impronta e firma crittografica verificate: documento integro")
            except InvalidSignature:
                continue
        return False, T("firma crittografica non valida: documento alterato o firma corrotta")
    except Exception as e:
        return None, T("verifica non eseguibile ({errore})", errore=type(e).__name__)


def _data_jws(prot: dict) -> Tuple[Optional[datetime.datetime], str]:
    iat = prot.get("iat")
    if isinstance(iat, (int, float)) and not isinstance(iat, bool):
        try:
            return datetime.datetime.fromtimestamp(iat, datetime.timezone.utc), T("Parametro iat (JAdES)")
        except (OverflowError, OSError, ValueError):
            pass
    if isinstance(prot.get("sigT"), str):
        d = parse_iso(prot["sigT"])
        if d is not None:
            return d, T("Parametro sigT (JAdES)")
    return None, ""


async def _firma_jades(ris: RisultatoDoc, voce: dict, payload: Optional[str], valida: bool, firma_madre: Optional[str] = None,
                       prof: int = 0) -> List[FirmaInfo]:
    """Una firma JAdES con le sue controfirme. firma_madre: valore (base64url) della firma che questa controfirma."""
    fi = FirmaInfo(tipo="Firma" if firma_madre is None else "Controfirma", formato="JAdES")
    try:
        prot = _leggi_json(_da_b64url(voce["protected"]))
        if not isinstance(prot, dict):
            raise ValueError
        fi.valore_firma = _da_b64url(voce["signature"])
    except ValueError:
        fi.stato, fi.esito = "error", T("Intestazione firmata (protected) assente o non leggibile")
        fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella firma")))
        return [fi]
    etsiu = _elementi_etsiu(voce["header"])
    fi.data_firma, fi.fonte_data = _data_jws(prot)
    fi.algo_firma = tronca(str(prot.get("alg", "")), 40)
    fi.algo_hash = _JWS_ALG.get(fi.algo_firma, ("", ""))[1]
    cert, certs, legame = _certificato_jws(prot, voce["header"], etsiu)
    if cert is None:
        fi.stato, fi.esito = "error", T("Firma JSON senza certificato del firmatario")
        fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella firma")))
        return [fi]
    popola_da_cert(fi, cert)
    if not valida:
        fi.esito = T("Verifica non eseguita (solo estrazione)")
        return [fi]
    if firma_madre is None:
        contenuto, esito, msg = await asyncio.to_thread(_dati_firmati_jws, ris, prot, payload)
        contenuti = [] if contenuto is None else [contenuto]
    else:                                              # la controfirma riguarda il valore della firma madre, mai altro
        madre = _da_b64url(firma_madre)
        contenuti, esito, msg = ([firma_madre.encode(), _in_b64url(firma_madre.encode())] if prot.get("b64", True)
                                 else [madre, firma_madre.encode()]), True, ""
        if payload and payload.encode("utf-8") not in contenuti:
            esito, msg = False, T("la controfirma non riguarda questa firma")
    fi.integrita, fi.integrita_msg = esito, msg
    if esito is True or prot.get("alg") == "none" or str(prot.get("alg")).startswith("HS"):
        fi.integrita, fi.integrita_msg = verifica_jws(cert, voce["protected"], prot, contenuti, voce["signature"])
    fi.controlli.append(controllo_integrita(fi))
    fi.controlli.append(legame)
    msg_marca = ""
    gettoni = next((e["sigTst"].get("tstTokens") for e in etsiu if isinstance(e.get("sigTst"), dict)), None)
    if gettoni:
        try:
            token = cms.ContentInfo.load(base64.b64decode("".join(gettoni[0]["val"].split())))
            fi.marca_valida, fi.marca_temporale, fi.marca_tsa, msg_marca = await verifica_marca(token, voce["signature"].encode())
        except Exception as e:
            fi.marca_valida, msg_marca = None, T("marca non leggibile ({errore})", errore=type(e).__name__)
    if any("arcTst" in e for e in etsiu):
        fi.note.append(T("Marca temporale d'archivio presente ma non verificata"))
    await _controlli_certificato(fi, cert, certs, msg_marca)
    out = [fi]
    if prof < 4:
        for e in etsiu:
            if "cSig" not in e:
                continue
            try:
                c = e["cSig"]
                c = leggi_jws(c.encode("utf-8") if isinstance(c, str) else c)
                voci = c["firme"]
            except Exception:
                fi.note.append(T("Controfirma non leggibile"))
                continue
            for v in voci[:50]:
                out += await _firma_jades(ris, v, c["payload"], valida, voce["signature"], prof + 1)
    return out


def _codifiche_jws(j: dict) -> set:
    """Valori di b64 (RFC 7797) dichiarati dalle firme: devono essere uguali per tutte."""
    out = set()
    for f in j["firme"]:
        try:
            out.add(_leggi_json(_da_b64url(f["protected"])).get("b64", True) is not False)
        except (ValueError, AttributeError):
            pass
    return out


def contenuto_jws(dati: bytes) -> bytes:
    """Documento incluso in una firma JAdES (JWS Payload)."""
    j = leggi_jws(dati)
    if j is None:
        raise ValueError(T("busta non valida"))
    if not j["payload"]:
        raise ValueError(T("contenuto assente (firma detached)"))
    return j["payload"].encode("utf-8") if _codifiche_jws(j) == {False} else _da_b64url(j["payload"])


def _nome_da_jades(nome: str, dati: bytes) -> str:
    """"doc.pdf.json" -> "doc.pdf"; "firma.json" con un PDF dentro -> "firma.pdf"."""
    base, ext = os.path.splitext(nome)
    nome = nome_per_contenuto(base if ext.lower() in ESTENSIONI_JADES else nome, dati)
    return nome + ".json" if not _estensione_vera(nome) and dati.lstrip()[:1] in (b"{", b"[") else nome


async def analizza_jades_dati(ris: RisultatoDoc, dati: bytes, valida: bool = True):
    try:
        j = await asyncio.to_thread(leggi_jws, dati)
    except ValueError as e:
        ris.errore = T("Firma JSON non leggibile ({errore})", errore=e)
        return
    if j is None:
        return                                         # un JSON qualunque: nessuna firma
    if len(j["firme"]) > 200:
        ris.errore = T("Firma JSON non leggibile ({errore})", errore=T("troppe firme"))
        return
    if len(_codifiche_jws(j)) > 1:
        ris.errore = T("Firma JSON non leggibile ({errore})", errore=T("struttura JWS ambigua"))
        return
    for voce in j["firme"]:
        ris.firme += await _firma_jades(ris, voce, j["payload"], valida)
    ris.note = list(dict.fromkeys(ris.note))
    if j["payload"]:
        try:
            contenuto = contenuto_jws(dati)
        except ValueError:
            return
        ris.estraibile = True
        ris.tipo_contenuto = sniff_contenuto(contenuto)[0]
        ris.nome_contenuto = _nome_da_jades(ris.nome, contenuto)
        if ris.tipo_contenuto == "XML" and len(contenuto) < 30_000_000:
            ris.fattura = riepilogo_fattura(contenuto)


# ============================================================ MOTORE: ASiC (ETSI EN 319 162-1 e 162-2)
# Contenitore ZIP con i documenti e, in META-INF, le firme staccate: CAdES, XAdES oppure marche temporali.
# ASiC-S = un documento; ASiC-E = piu' documenti, firmati tramite ASiCManifest (CAdES, marche) o i riferimenti XAdES.
# Lo ZIP e' un dato non fidato: limiti di numero e dimensione, niente nomi doppi, niente percorsi che escano dalla cartella.
MAX_ASIC = 500_000_000                 # byte decompressi in tutto
MAX_VOCI_ASIC = 5000
MAX_META_ASIC = 30_000_000             # una firma o un manifesto
_RE_META = re.compile(r"meta-inf/", re.IGNORECASE)
_RE_FIRMA_CADES = re.compile(r"meta-inf/.*signature.*\.(?:p7s|p7m)\Z", re.IGNORECASE)
_RE_FIRMA_XADES = re.compile(r"meta-inf/.*signatures.*\.xml\Z", re.IGNORECASE)
_RE_MARCA = re.compile(r"meta-inf/.*timestamp.*\.tst\Z", re.IGNORECASE)
_RE_MANIFESTO = re.compile(r"meta-inf/.*asic(archive|evidencerecord)?manifest.*\.xml\Z", re.IGNORECASE)
_RE_EVIDENZA = re.compile(r"meta-inf/.*evidencerecord.*\.(?:ers|xml)\Z", re.IGNORECASE)


def _nome_zip(voce: zipfile.ZipInfo) -> str:
    nome = voce.filename
    if not voce.flag_bits & 0x800:                     # molti programmi scrivono UTF-8 senza dichiararlo
        try:
            nome = nome.encode("cp437").decode("utf-8")
        except UnicodeError:
            pass
    return nome.replace("\\", "/").lstrip("/")


def tipo_asic(sorgente) -> str:
    """'.asics' / '.asice' se lo ZIP (percorso o file aperto) e' un contenitore ASiC, altrimenti ''."""
    try:
        with zipfile.ZipFile(sorgente) as z:
            if len(z.infolist()) > MAX_VOCI_ASIC:
                return ""
            nomi = [_nome_zip(v) for v in z.infolist()]
            mime = b""
            if "mimetype" in nomi:
                with z.open("mimetype") as f:
                    mime = f.read(200)
    except Exception:
        return ""
    if b"vnd.etsi.asic-s" in mime:
        return ".asics"
    if b"vnd.etsi.asic-e" in mime:
        return ".asice"
    if b"opendocument" in mime or b"epub" in mime:
        return ""                                      # documenti ODF ed EPUB firmati: altro formato
    meta = [n for n in nomi if _RE_META.match(n)]
    if any(_RE_MANIFESTO.match(n) for n in meta):
        return ".asice"
    if any(r.match(n) for n in meta for r in (_RE_FIRMA_CADES, _RE_FIRMA_XADES, _RE_MARCA, _RE_EVIDENZA)):
        return ".asics" if sum(1 for n in nomi if not _RE_META.match(n) and n != "mimetype" and not n.endswith("/")) == 1 else ".asice"
    return ""


class ContenitoreASiC:
    """Lettura controllata dello ZIP. ValueError se e' pericoloso, ambiguo o rovinato."""

    def __init__(self, dati: bytes):
        try:
            self.zip = zipfile.ZipFile(io.BytesIO(dati))
        except Exception:
            raise ValueError(T("contenitore ZIP non leggibile"))
        voci = [v for v in self.zip.infolist() if not v.filename.endswith(("/", "\\"))]
        if len(voci) > MAX_VOCI_ASIC or sum(v.file_size for v in voci) > MAX_ASIC:
            raise ValueError(T("contenitore troppo grande: possibile file costruito per bloccare il programma"))
        self.voci = {}
        for v in voci:
            nome = _nome_zip(v)
            if nome in self.voci:
                raise ValueError(T("il nome «{nome}» compare più volte nel contenitore: possibile manomissione", nome=tronca(nome, 80)))
            if v.flag_bits & 1:
                raise ValueError(T("contenitore protetto da password"))
            if v.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError(T("compressione non ammessa nei contenitori ASiC"))
            self.voci[nome] = v
        self.documenti = [n for n in self.voci if not _RE_META.match(n) and n != "mimetype"]
        self.coperti: set = set()                      # file verificati dalla firma in esame
        self._impronte = {}

    def leggi(self, nome: str, massimo: int = MAX_ASIC) -> bytes:
        v = self.voci[nome]
        if v.file_size > massimo:
            raise ValueError(T("contenitore troppo grande: possibile file costruito per bloccare il programma"))
        try:
            pezzi = []                                 # a blocchi: una dimensione dichiarata falsa non riempie la memoria
            with self.zip.open(v) as f:
                while pezzo := f.read(1 << 20):
                    pezzi.append(pezzo)
            return b"".join(pezzi)
        except Exception:
            raise ValueError(T("«{nome}» è danneggiato", nome=tronca(nome, 80)))

    def impronta(self, nome: str, algo: str) -> bytes:
        if (nome, algo) not in self._impronte:
            self._impronte[nome, algo] = hashlib.new(algo, self.leggi(nome)).digest()
        return self._impronte[nome, algo]

    def trova(self, uri: Optional[str]) -> Optional[str]:
        """File indicato da un riferimento: relativo alla radice del contenitore (EN 319 162-1, A.6), mai fuori."""
        if uri is None:                                # riferimento implicito: l'unico documento di un ASiC-S
            return self.documenti[0] if len(self.documenti) == 1 else None
        for nome in (urllib.parse.unquote(uri), uri):
            nome = nome.lstrip("/").removeprefix("./")
            if nome in self.voci:
                return nome
        return None

    def leggi_manifesto(self, nome: str) -> Tuple[Optional[str], List[Tuple[str, Optional[str], str]]]:
        """ASiCManifest: -> (file di firma o marca, [(uri, algoritmo, impronta base64)])"""
        try:
            radice = etree.fromstring(self.leggi(nome, MAX_META_ASIC), _parser_xml())
        except etree.XMLSyntaxError:
            raise ValueError(T("«{nome}» è danneggiato", nome=tronca(nome, 80)))
        rif, righe = None, []
        for e in radice:
            if _loc(e.tag) == "SigReference":
                rif = e.get("URI")
            elif _loc(e.tag) == "DataObjectReference":
                dm, dv = e.find(_DS + "DigestMethod"), e.find(_DS + "DigestValue")
                righe.append((e.get("URI") or "", _alg_hash_xml(dm.get("Algorithm", "")) if dm is not None else None,
                              "".join((dv.text or "").split()) if dv is not None else ""))
        return (self.trova(rif) if rif else None), righe

    def verifica_manifesto(self, righe) -> Tuple[Optional[bool], str]:
        """Impronte dei file elencati nel manifesto; quelli che tornano finiscono in self.coperti."""
        if not righe:
            return False, T("il manifesto non elenca alcun documento")
        for uri, algo, attesa in righe:
            nome = self.trova(uri)
            if nome is None:
                return False, T("«{nome}» non trovato nel contenitore", nome=tronca(uri, 80))
            if algo is None:
                return None, T("algoritmo di impronta non supportato")
            if base64.b64encode(self.impronta(nome, algo)).decode() != attesa:
                return False, T("l'impronta di «{nome}» non corrisponde: documento alterato dopo la firma", nome=tronca(nome, 80))
            self.coperti.add(nome)
        return True, ""

    def verifica_riferimento(self, rif) -> Tuple[Optional[bool], str]:
        """ds:Reference di una firma XAdES a un file del contenitore."""
        uri = rif.get("URI")
        nome = self.trova(uri)
        if nome is None:
            if uri is not None and re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", uri):
                return None, T("riferimento esterno non verificabile ({uri})", uri=tronca(uri, 80))
            return False, T("«{nome}» non trovato nel contenitore", nome=tronca(uri or "?", 80))
        c14n = None
        trasf = rif.find(_DS + "Transforms")
        for t in (trasf if trasf is not None else []):
            if not isinstance(t.tag, str):
                continue
            if c14n is not None or "c14n" not in t.get("Algorithm", ""):
                return None, T("trasformazione non supportata ({alg})", alg=tronca(t.get("Algorithm", ""), 80))
            c14n = (t.get("Algorithm"), _prefissi_c14n(t))
        dm, dv = rif.find(_DS + "DigestMethod"), rif.find(_DS + "DigestValue")
        algo = _alg_hash_xml(dm.get("Algorithm", "")) if dm is not None else None
        if algo is None or dv is None:
            return None, T("algoritmo di impronta non supportato")
        if c14n is None:
            calcolata = self.impronta(nome, algo)
        else:
            albero = etree.parse(io.BytesIO(self.leggi(nome)), _parser_xml())
            calcolata = hashlib.new(algo, _c14n(albero, *c14n)).digest()
        if base64.b64encode(calcolata).decode() != "".join((dv.text or "").split()):
            return False, T("l'impronta di «{nome}» non corrisponde: documento alterato dopo la firma", nome=tronca(nome, 80))
        self.coperti.add(nome)
        return True, ""

    def controllo_copertura(self) -> Controllo:
        """Quali documenti del contenitore riguarda la firma appena verificata."""
        dentro = [n for n in self.documenti if n in self.coperti]
        elenco = ", ".join(tronca(n, 80) for n in dentro[:20]) + (" …" if len(dentro) > 20 else "")
        if not dentro and self.coperti:                # firma altre firme o manifesti, come ammette la norma
            return Controllo(T("Copertura"), "warn", T("firmati solo file di servizio del contenitore, nessun documento"))
        if not dentro:
            return Controllo(T("Copertura"), "error", T("la firma non riguarda alcun documento del contenitore"))
        if len(dentro) < len(self.documenti):
            return Controllo(T("Copertura"), "none", T("firmati {n} documenti su {tot}: {elenco}", n=len(dentro), tot=len(self.documenti),
                                                       elenco=elenco))
        return Controllo(T("Copertura"), "ok", T("firmati tutti i documenti del contenitore: {elenco}", elenco=elenco))


async def _marca_contenitore(token_der: bytes, dati: Optional[bytes], manifesto, copertura: Optional[Controllo],
                             valida: bool) -> FirmaInfo:
    """Marca temporale RFC 3161 (.tst) su un documento (ASiC-S) o su un manifesto (ASiC-E)."""
    fi = FirmaInfo(tipo="Marca temporale del documento", formato="RFC 3161")
    try:
        token = cms.ContentInfo.load(token_der)
        sd = token['content']
        eci = sd['encap_content_info']
        if eci['content_type'].native != 'tst_info':
            raise ValueError
        info = tsp.TSTInfo.load(byte_ottetti(eci['content']))
        fi.data_firma = fi.marca_temporale = info['gen_time'].native
        fi.fonte_data = T("Marca temporale (RFC 3161)")
        impronta = info['message_imprint']
        si, certs = sd['signer_infos'][0], certificati_da_sd(sd)
        cert = trova_cert_signer(si, certs)
        fi.algo_hash, fi.algo_firma = algoritmi(si)
        fi.valore_firma = si['signature'].native
        if cert is None:
            fi.stato, fi.esito = "error", T("certificato della TSA non incluso nella marca")
            fi.controlli.append(Controllo(T("Certificato"), "error", T("non presente nella firma")))
            return fi
        popola_da_cert(fi, cert)
        if not valida:
            fi.esito = T("Verifica non eseguita (solo estrazione)")
            return fi
        if dati is None:
            fi.integrita, fi.integrita_msg = None, T("firma detached: documento originale non disponibile")
        elif hashlib.new(impronta['hash_algorithm']['algorithm'].native, dati).digest() != impronta['hashed_message'].native:
            fi.integrita, fi.integrita_msg = False, T("l'impronta del contenuto non corrisponde: documento alterato dopo la firma")
        else:
            fi.integrita, fi.integrita_msg = verifica_integrita(si, cert, byte_ottetti(eci['content']))
            if fi.integrita and manifesto is not None and manifesto[0] is not True:
                fi.integrita, fi.integrita_msg = manifesto
    except Exception as e:
        fi.stato, fi.esito = "error", T("marca non leggibile ({errore})", errore=type(e).__name__)
        fi.controlli.append(Controllo(T("Marca temporale"), "error", fi.esito))
        return fi
    fi.controlli.append(controllo_integrita(fi))
    if fi.integrita and copertura is not None:
        fi.controlli.append(copertura)
    fi.marca_valida, fi.marca_tsa = fi.integrita, fi.firmatario
    fi.controlli.append(controllo_marca(fi, T("marca del documento: {esito}", esito=fi.integrita_msg)))
    fi.controlli += await valida_certificato(cert, certs, fi.data_firma, tsa=True)
    fi.controlli.append(controllo_algoritmi(fi, cert))
    combina_esito(fi)
    return fi


async def analizza_asic_dati(ris: RisultatoDoc, dati: bytes, valida: bool = True):
    """Verifica tutte le firme e le marche del contenitore e controlla che nessun documento sia rimasto senza firma."""
    if etree is None:
        ris.errore = T("Libreria lxml non disponibile")
        return
    ris.formato = {".asics": "ASiC-S", ".asice": "ASiC-E"}.get(tipo_asic(io.BytesIO(dati)), "ASiC")
    try:
        c = await asyncio.to_thread(ContenitoreASiC, dati)
        await _firme_asic(ris, c, valida)
    except ValueError as e:
        ris.errore = T("Contenitore ASiC non valido: {errore}", errore=e)
        return
    ris.estraibile = bool(c.documenti)
    if len(c.documenti) == 1:
        nome = _percorso_sicuro(c.documenti[0])
        ris.nome_contenuto = os.path.basename(nome)
        contenuto = await asyncio.to_thread(c.leggi, c.documenti[0])
        ris.tipo_contenuto = sniff_contenuto(contenuto)[0]
        if ris.tipo_contenuto == "XML" and len(contenuto) < 30_000_000:
            ris.fattura = riepilogo_fattura(contenuto)
    elif c.documenti:
        ris.note.append(T("Documenti nel contenitore: {elenco}", elenco=", ".join(tronca(n, 80) for n in c.documenti[:50])
                          + (" …" if len(c.documenti) > 50 else "")))
    for n in c.documenti[:50]:
        ext = tipo_documento(n)
        if ext in _EST_BUSTA + ESTENSIONI_ASIC or (ext == ".pdf" and b"/ByteRange" in c.leggi(n)):
            ris.note.append(T("«{nome}» ha a sua volta una firma, che qui non è verificata: estrailo e verificalo da solo", nome=tronca(n, 80)))


async def _firme_asic(ris: RisultatoDoc, c: ContenitoreASiC, valida: bool):
    nomi = list(c.voci)
    firmati, marcati, usati, avvisi = set(), set(), set(), []
    firme = [n for n in nomi if _RE_FIRMA_CADES.match(n) or _RE_FIRMA_XADES.match(n) or _RE_MARCA.match(n) or _RE_MANIFESTO.match(n)]
    if len(firme) > 300:
        raise ValueError(T("troppe firme"))

    def aggiungi(nuove: List[FirmaInfo], dove: set):
        if len(firme) > 1:
            for fi in nuove:
                fi.note.append(T("File della firma: {nome}", nome=tronca(origine, 80)))
        ris.firme.extend(nuove)
        if any(fi.integrita for fi in nuove if fi.tipo != "Controfirma"):
            dove.update(c.coperti)

    async def cades(nome, contenuto, manifesto, copertura):
        info = e_busta_cms(c.leggi(nome, MAX_META_ASIC))
        if info is None:
            raise ValueError(T("«{nome}» è danneggiato", nome=tronca(nome, 80)))
        # conta solo il file del contenitore: un eventuale contenuto dentro la busta non viene guardato
        return await analizza_signed_data(info['content'], contenuto, 0, valida, manifesto, copertura)

    for nome in nomi:                                  # ASiC-E con manifesto: la firma o la marca copre il manifesto
        m = _RE_MANIFESTO.match(nome)
        if not m:
            continue
        origine = nome
        if (m.group(1) or "").lower() == "evidencerecord":
            usati.add(nome)
            continue
        c.coperti = set()
        firma, righe = c.leggi_manifesto(nome)
        manifesto = await asyncio.to_thread(c.verifica_manifesto, righe) if valida else None
        if firma is None:
            avvisi.append(T("il manifesto «{nome}» non ha la sua firma", nome=tronca(nome, 80)))
            continue
        usati.add(firma)
        archivio = (m.group(1) or "").lower() == "archive"
        copertura = None if archivio else c.controllo_copertura()
        if _RE_MARCA.match(firma):
            aggiungi([await _marca_contenitore(c.leggi(firma, MAX_META_ASIC), c.leggi(nome, MAX_META_ASIC), manifesto, copertura,
                                               valida)], marcati)
        elif _RE_EVIDENZA.match(firma):
            continue
        else:
            aggiungi(await cades(firma, c.leggi(nome, MAX_META_ASIC), manifesto, copertura), firmati)
    for nome in nomi:
        if nome in usati or _RE_MANIFESTO.match(nome):
            continue
        origine = nome
        c.coperti = set()
        if _RE_FIRMA_CADES.match(nome) or _RE_MARCA.match(nome):
            # senza manifesto vale solo per l'unico documento di un ASiC-S; altrimenti non si sa che cosa e' firmato
            unico = c.documenti[0] if len(c.documenti) == 1 else None
            contenuto = c.leggi(unico) if unico else None
            c.coperti = {unico} if unico else set()
            copertura = c.controllo_copertura()
            if unico is None:
                avvisi.append(T("«{nome}» non indica quali documenti firma", nome=tronca(nome, 80)))
            if _RE_MARCA.match(nome):
                aggiungi([await _marca_contenitore(c.leggi(nome, MAX_META_ASIC), contenuto, None, copertura, valida)], marcati)
            else:
                aggiungi(await cades(nome, contenuto, None, copertura), firmati)
        elif _RE_FIRMA_XADES.match(nome):
            dati = c.leggi(nome, MAX_META_ASIC)
            try:
                radice = etree.fromstring(dati, _parser_xml())
            except etree.XMLSyntaxError:
                raise ValueError(T("«{nome}» è danneggiato", nome=tronca(nome, 80)))
            elenco = list(radice.iter(_DS + "Signature"))
            if len(elenco) > 200:
                raise ValueError(T("troppe firme"))
            for firma in elenco:
                c.coperti = set()
                aggiungi([await _firma_xml(firma, radice, dati, valida, c)], firmati)
    if any(_RE_EVIDENZA.match(n) for n in nomi):
        avvisi.append(T("evidence record presente ma non verificato: questo tipo di prova non è supportato"))
    if valida and ris.firme and all(f.stato != "error" for f in ris.firme):
        scoperti = [n for n in c.documenti if n not in (firmati or marcati)]
        if scoperti:
            avvisi.insert(0, T("documenti senza firma nel contenitore: {elenco}", elenco=", ".join(tronca(n, 80) for n in scoperti[:20])))
    if ris.firme and not firmati and marcati and valida:
        ris.note.append(T("Il contenitore ha solo una marca temporale: prova la data dei documenti, non chi li ha firmati"))
    if avvisi:
        testo = "; ".join(dict.fromkeys(avvisi))
        ris.avviso = testo[:1].upper() + testo[1:]
        ris.note.append(ris.avviso)


_RE_NOME_VIETATO = re.compile(r'[<>:"|?*\x00-\x1f\x7f\u200e\u200f\u202a-\u202e\u2066-\u2069]')
_RE_NOME_RISERVATO = re.compile(r"(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|\Z)", re.IGNORECASE)


def _percorso_sicuro(nome: str) -> str:
    """Nome di un file del contenitore come percorso relativo che non esce mai dalla cartella di destinazione."""
    parti = []
    for p in re.split(r"[\\/]+", nome[-1000:]):
        p = _RE_NOME_VIETATO.sub("_", p).rstrip(" .").strip()
        if not p:
            continue
        if _RE_NOME_RISERVATO.match(p):
            p = "_" + p
        base, ext = os.path.splitext(p)
        if len(ext) > 12:                              # estensione implausibile: fa parte del nome
            base, ext = p, ""
        while len((base + ext).encode("utf-8", "replace")) > 180:       # il limite dei file system e' in byte
            base = base[:-1]
        parti.append(base + ext)
    return os.path.join(*parti[-6:]) if parti else T("documento")


def documenti_asic(dati: bytes) -> List[Tuple[str, bytes]]:
    """Documenti del contenitore (senza firme e manifesti): [(percorso relativo sicuro, contenuto)]."""
    c = ContenitoreASiC(dati)
    if not c.documenti:
        raise ValueError(T("contenuto vuoto"))
    out, visti = [], set()
    for n in c.documenti:
        base, ext = os.path.splitext(_percorso_sicuro(n))
        nome, k = base + ext, 2
        while nome.lower() in visti:
            nome, k = f"{base} ({k}){ext}", k + 1
        visti.add(nome.lower())
        out.append((nome, c.leggi(n)))
    return out


ARCHIVIO = ArchivioFiducia()      # qui: la lettura della Trusted List usa la verifica XAdES definita sopra


# ============================================================ ORCHESTRATORE
def _tipo_reale(path: str) -> str:
    """Il tipo si riconosce dal contenuto; l'estensione conta solo se il contenuto non dice nulla."""
    with open(path, 'rb') as f:
        testa = f.read(2048)
    if _sembra_der(testa):                  # prima la busta: dentro i primi byte puo' esserci il PDF firmato
        return '.p7m'
    if b'%PDF-' in testa[:1024]:
        return '.pdf'
    t = testa.lstrip(b'\xef\xbb\xbf \r\n\t')
    if t[:1] == b'<':
        return '.xml'
    if t[:2] in (b'MI', b'MB', b'MD') or t.startswith(b'-----BEGIN'):
        return '.p7m'
    if t[:2] == b'PK':
        return tipo_asic(path)
    if t[:1] == b'{' or re.match(rb'[A-Za-z0-9_-]+(?:\.|\Z)', t):      # JWS in JSON o compatto: si legge tutto il file
        if os.path.getsize(path) <= MAX_JSON:
            with open(path, 'rb') as f:
                return '.json' if e_jades(f.read()) else ''
    return ''


_FAMIGLIE = (('.p7m', '.p7s'), ESTENSIONI_ASIC, ESTENSIONI_JADES)       # estensioni diverse dello stesso formato


async def analizza_file(path: str, valida: bool = True) -> RisultatoDoc:
    t0 = time.time()
    nome = os.path.basename(path)
    ext = tipo_documento(nome)
    ris = RisultatoDoc(percorso=path, nome=nome, verificato=valida)
    try:
        ris.dimensione = os.path.getsize(path)
        reale = _tipo_reale(path)
        if reale and reale != ext and not any(reale in f and ext in f for f in _FAMIGLIE):
            if ext in ESTENSIONI_VERIFICA:
                ris.note.append(T("L'estensione {ext} non corrisponde al contenuto: analizzato come {reale}", ext=ext, reale=reale))
            ext = reale
        ris.formato = ('ASiC' if ext in ESTENSIONI_ASIC else 'JAdES' if ext in ESTENSIONI_JADES else
                       {'.p7m': 'CAdES', '.p7s': 'CAdES', '.pdf': 'PAdES', '.xml': 'XAdES'}.get(ext, '?'))
        ris.sha256 = await asyncio.to_thread(sha256_file, path)
        if ext in ('.p7m', '.p7s'):
            await analizza_p7m(ris, valida)
        elif ext == '.pdf':
            await analizza_pdf(ris, valida)
        elif ext == '.xml':
            await analizza_xml(ris, valida)
        elif ext in ESTENSIONI_ASIC + ESTENSIONI_JADES:
            if ris.dimensione > MAX_ASIC:
                raise ValueError(T("file troppo grande"))
            with open(path, 'rb') as f:
                dati = f.read()
            await (analizza_asic_dati if ext in ESTENSIONI_ASIC else analizza_jades_dati)(ris, dati, valida)
        else:
            ris.errore = T("Formato non supportato")
    except PermissionError:
        ris.errore = T("Accesso al file negato")
    except Exception as e:
        ris.errore = T("Errore imprevisto: {errore}", errore=f"{type(e).__name__}: {e}")
    ris.durata = time.time() - t0
    ris.finalizza()
    return ris


# ============================================================ REPORT / EXPORT
def report_testuale(r: RisultatoDoc) -> str:
    L = [f"{T('File')}: {r.nome}", f"{T('Percorso')}: {r.percorso}", f"{T('Formato')}: {r.formato}",
         f"{T('Dimensione')}: {fmt_size(r.dimensione)}", f"SHA-256: {r.sha256}",
         f"{T('Esito complessivo')}: {etichetta_doc(r)} - {r.esito}", f"{T('Firme rilevate')}: {len(r.firme)}"]
    if r.nome_contenuto and r.estraibile:
        L.append(f"{T('Documento contenuto')}: {r.nome_contenuto} ({T(r.tipo_contenuto)})")
    if r.estr_esito:
        L.append(f"{T('Estrazione')}: {ETICHETTA_ESTRAZIONE[r.estr_esito]} - {r.estr_dettaglio}")
    L += [f"{T('Nota')}: {n}" for n in r.note]
    for i, f in enumerate(r.firme, 1):
        L += ["", f"--- {T(f.tipo)} {i} ---", f"{T('Firmatario')}: {f.firmatario}"]
        if f.identificativo:
            L.append(f"{T('Identificativo')}: {f.identificativo}")
        if f.organizzazione:
            L.append(f"{T('Organizzazione')}: {f.organizzazione}")
        L.append(f"{T('Data e ora firma')}: {fmt_dt(f.data_firma)}" + (f"  [{f.fonte_data}]" if f.fonte_data else ""))
        if f.data_pdf_m:
            L.append(f"{T('Data /M del PDF')}: {fmt_dt(f.data_pdf_m)}")
        if f.marca_temporale:
            L.append(f"{T('Marca temporale')}: {fmt_dt(f.marca_temporale)}")
        L += [f"{T('Emittente')}: {f.emittente}",
              T("Certificato valido dal {inizio} al {fine}", inizio=fmt_data(f.valido_dal), fine=fmt_data(f.valido_al)),
              f"{T('Esito')}: {etichetta_firma(f)} - {f.esito}", f"{T('Controlli')}:"]
        simboli = {"ok": "[OK]", "warn": "[!!]", "error": "[KO]", "none": "[--]"}
        L += [f"  {simboli[c.stato]} {c.nome}: {c.dettaglio}" for c in f.controlli]
        if f.indicazione:
            L.append(T("Esito ETSI EN 319 102-1: {ind}", ind=f.indicazione) + (f" / {f.sotto_indicazione}" if f.sotto_indicazione else "")
                     + " · " + T("qualificazione: {q}", q=f.qualifica))
        if f.requisiti:
            L.append(T("Convalida eIDAS (art. {n})", n=f.articolo) + f": {f.conclusione}")
            L += [f"  {simboli[r.stato]} {r.codice.replace('art32.', '')}) {r.nome}: {r.dettaglio}" for r in f.requisiti]
        L += [f"{T('Nota')}: {n}" for n in f.note]
    L += ["", T("Verifica eseguita il {data} con {app}", data=fmt_dt(datetime.datetime.now().astimezone()), app=f"{APP_NAME} {APP_VERSION}"),
          f"{ARCHIVIO.tsl_descrizione}", AVVERTENZA_CONVALIDA]
    return "\n".join(L)


def cella_csv(v):
    """Testo di una cella CSV: Excel eseguirebbe come formula quello che inizia con = + - @, e nomi e oggetti li scrive chi
    ha creato il documento. L'apostrofo davanti lo lascia testo; numeri e telefoni ("+39 06...") restano come sono."""
    if isinstance(v, str) and (v[:1] in ("=", "@", "\t", "\r") or v[:1] in ("+", "-") and not re.fullmatch(r"[+-][\d\s().,/-]*", v)):
        return "'" + v
    return v


def esporta_csv(risultati: List[RisultatoDoc], path: str):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow([T(x) for x in ("File", "Percorso", "Formato", "Dimensione", "SHA-256", "Stato documento", "Esito documento",
                                   "Estrazione", "Documento estratto", "N. firme", "Tipo", "Firmatario", "Identificativo",
                                   "Organizzazione", "Data firma", "Ora firma", "Fonte data", "Marca temporale", "Marca valida",
                                   "Cert. valido dal", "Cert. valido al", "Emittente", "Integrità", "Qualificazione eIDAS",
                                   "Esito firma", "Controlli", "Esito ETSI", "Sotto-indicazione ETSI", "Qualificazione ETSI",
                                   "Articolo eIDAS", "Convalida eIDAS", "Requisiti eIDAS")])
        for r in risultati:
            base = [r.nome, r.percorso, r.formato, r.dimensione, r.sha256, etichetta_doc(r), r.esito,
                    ETICHETTA_ESTRAZIONE[r.estr_esito] if r.estr_esito else "", r.estr_dettaglio, len(r.firme)]
            if not r.firme:
                w.writerow([cella_csv(x) for x in base] + [""] * 22)
            for fi in r.firme:
                qualif = next((c.dettaglio for c in fi.controlli if c.codice == "qualificazione"), "")
                w.writerow([cella_csv(x) for x in base + [T(fi.tipo), fi.firmatario, fi.identificativo, fi.organizzazione, fmt_data(fi.data_firma),
                                   fmt_ora(fi.data_firma) if fi.data_firma else "", fi.fonte_data,
                                   fmt_dt(fi.marca_temporale) if fi.marca_temporale else "",
                                   {True: T("sì"), False: T("no"), None: ""}[fi.marca_valida],
                                   fmt_data(fi.valido_dal), fmt_data(fi.valido_al), fi.emittente,
                                   {True: T("verificata"), False: T("NON valida"), None: T("non verificabile")}[fi.integrita],
                                   qualif, f"{etichetta_firma(fi)} - {fi.esito}",
                                   " | ".join(f"{c.nome}: {c.dettaglio}" for c in fi.controlli),
                                   fi.indicazione, fi.sotto_indicazione, fi.qualifica, fi.articolo, fi.conclusione,
                                   " | ".join(f"{r.codice.replace('art32.', '')}) {STATO_CONTROLLO[r.stato]}: {r.nome}" for r in fi.requisiti)]])


AVVERTENZA_CONVALIDA = T("Convalida tecnica eseguita secondo i requisiti dell'art. 32 (e 32 bis, 40) del Regolamento (UE) 910/2014 "
                          "e le norme ETSI EN 319 102-1 / TS 119 172-4. P7MReader non è un servizio di convalida qualificato "
                          "(art. 33): quello può offrirlo solo un prestatore di servizi fiduciari qualificato.")


def _html_convalida(fi, colori_testo, simbolo) -> str:
    if not fi.indicazione:
        return ""
    e = html.escape
    etsi = T("Esito ETSI EN 319 102-1: {ind}", ind=fi.indicazione) + (f" / {fi.sotto_indicazione}" if fi.sotto_indicazione else "") \
        + " · " + T("qualificazione: {q}", q=fi.qualifica)
    if not fi.requisiti:
        return f"<p><small>{e(etsi)}</small></p>"
    voci = "".join(f"<li><span aria-hidden='true' style='color:{colori_testo[r.stato]};font-weight:700'>{simbolo[r.stato]}</span> "
                   f"<span class='sr'>{e(STATO_CONTROLLO[r.stato])}: </span>{e(r.codice.replace('art32.', ''))}) {e(r.nome)}: {e(r.dettaglio)}</li>"
                   for r in fi.requisiti)
    return (f"<p style='margin:8px 0 0'><b style='color:{colori_testo[fi.conclusione_stato]}'>"
            f"{e(T('Convalida eIDAS (art. {n})', n=fi.articolo))}: {e(fi.conclusione)}</b><br><small>{e(etsi)}</small></p><ul>{voci}</ul>")


def html_rapporto(risultati: List[RisultatoDoc]) -> str:
    colori = {"ok": "#11714D", "warn": "#E8A317", "error": "#B92C49", "none": "#5F6376"}
    testo_badge = {"ok": "#fff", "warn": "#101828", "error": "#fff", "none": "#fff"}     # contrasto >= 4.5:1
    colori_testo = {"ok": "#11714D", "warn": "#8A5800", "error": "#B92C49", "none": "#5F6376"}
    e = html.escape
    tot = {k: sum(1 for r in risultati if r.stato == k) for k in colori}
    righe = []
    for r in risultati:
        estr = (f"<br><small>{e(T('Estrazione'))}: {e(ETICHETTA_ESTRAZIONE[r.estr_esito])} · {e(r.estr_dettaglio)}</small>"
                if r.estr_esito else "")
        righe.append(f"<tr class='doc'><td><span class='b' style='background:{colori[r.stato]};color:{testo_badge[r.stato]}'>"
                     f"{e(etichetta_doc(r))}</span></td>"
                     f"<th scope='row'><b>{e(r.nome)}</b><br><small>{e(r.formato)} · {e(fmt_size(r.dimensione))}<br>SHA-256 {e(r.sha256[:32])}…</small>{estr}</th>"
                     f"<td colspan='3'>{e(r.esito)}</td></tr>")
        for fi in r.firme:
            simbolo = {"ok": "✓", "warn": "!", "error": "✕", "none": "–"}
            controlli = "".join(f"<li><span aria-hidden='true' style='color:{colori_testo[c.stato]};font-weight:700'>{simbolo[c.stato]}</span> "
                                f"<span class='sr'>{e(STATO_CONTROLLO[c.stato])}: </span>{e(c.nome)}: {e(c.dettaglio)}</li>" for c in fi.controlli)
            righe.append(f"<tr><td></td><td>↳ {e(T(fi.tipo))}: <b>{e(fi.firmatario)}</b><br><small>{e(fi.identificativo)}</small></td>"
                         f"<td>{e(fmt_dt(fi.data_firma))}<br><small>{e(fi.fonte_data)}</small></td>"
                         f"<td>{e(fi.emittente)}<br><small>{e(T('valido'))} {e(fmt_data(fi.valido_dal))} → {e(fmt_data(fi.valido_al))}</small></td>"
                         f"<td><span class='b' style='background:{colori[fi.stato]};color:{testo_badge[fi.stato]}'>{e(etichetta_firma(fi))}</span> "
                         f"{e(fi.esito)}<ul>{controlli}</ul>{_html_convalida(fi, colori_testo, simbolo)}</td></tr>")
    ora = fmt_dt(datetime.datetime.now().astimezone())
    titolo = T("Report di verifica firme")
    doc = f"""<!doctype html><html lang="{LINGUA}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(titolo)}</title>
<style>body{{font:14px Segoe UI,Arial,sans-serif;margin:32px;color:#101828;background:#f2f4f8}}
h1{{color:#4C57CC;margin:0 0 4px}}table{{border-collapse:collapse;width:100%;background:#fff;border-radius:10px;overflow:hidden}}
td,th{{padding:8px 10px;border-right:1px solid #e3e7ee;vertical-align:top;text-align:left}}th{{background:#13141B;color:#fff}}
tr.doc td{{background:#f6f8fb}}.b{{color:#fff;border-radius:8px;padding:2px 8px;font-size:12px;font-weight:600}}
small{{color:#596173}}ul{{margin:6px 0 0;padding-left:18px;font-size:12px;list-style:none}}.k{{display:inline-block;margin-right:18px;font-weight:600}}
th[scope=row]{{font-weight:400;background:#f6f8fb}}caption{{text-align:left;padding:0 0 8px;color:#596173}}
.sr{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}</style></head><body><main>
<h1>{e(titolo)}</h1><p>{e(T("Generato il {data} con {app}", data=ora, app=f"{APP_NAME} {APP_VERSION}"))} · {e(ARCHIVIO.tsl_descrizione)}</p>
<p><span class='k'>{e(T("Totale"))}: {len(risultati)}</span><span class='k' style='color:{colori_testo["ok"]}'>{e(T("Verificati"))}: {tot['ok']}</span>
<span class='k' style='color:{colori_testo["warn"]}'>{e(T("Attenzione"))}: {tot['warn'] + tot['none']}</span><span class='k' style='color:{colori_testo["error"]}'>{e(T("Non validi"))}: {tot['error']}</span></p>
<table><caption>{e(titolo)}</caption><thead><tr><th scope='col'>{e(T("Stato"))}</th><th scope='col'>{e(T("Documento / firmatario"))}</th>
<th scope='col'>{e(T("Data e ora firma"))}</th><th scope='col'>{e(T("Emittente"))}</th><th scope='col'>{e(T("Esito e controlli"))}</th></tr></thead>
<tbody>{''.join(righe)}</tbody></table><p><small>{e(AVVERTENZA_CONVALIDA)}</small></p></main></body></html>"""
    return doc


def esporta_html(risultati: List[RisultatoDoc], path: str):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html_rapporto(risultati))


# ============================================================ RAPPORTO DI CONVALIDA ETSI (TS 119 102-2) E SUA FIRMA
# Formato XML del rapporto: ETSI TS 119 102-2 v1.4.1 (schema http://uri.etsi.org/19102/v1.4.1#), URI delle indicazioni
# come in ETSI EN 319 102-1 e nella libreria DSS della Commissione europea. Il rapporto si puo' firmare (XAdES, firma XML
# racchiusa nel rapporto, come prevede lo schema) e accompagnare con una versione PDF firmata (PAdES) con un certificato
# dell'utente in un file PKCS#12 (.p12 / .pfx). E' la firma di chi ha eseguito la convalida, non quella di un prestatore
# qualificato: il rapporto resta una convalida tecnica (vedi AVVERTENZA_CONVALIDA).
NS_VR = "http://uri.etsi.org/19102/v1.4.1#"
NS_DS = "http://www.w3.org/2000/09/xmldsig#"
NS_XADES = "http://uri.etsi.org/01903/v1.3.2#"
NS_TSL = "http://uri.etsi.org/02231/v2#"
_URI_SHA256 = "http://www.w3.org/2001/04/xmlenc#sha256"
_URI_EXC_C14N = "http://www.w3.org/2001/10/xml-exc-c14n#"
_URI_ENVELOPED = "http://www.w3.org/2000/09/xmldsig#enveloped-signature"
_URI_INDICAZIONE = {"TOTAL-PASSED": "urn:etsi:019102:mainindication:total-passed",
                    "TOTAL-FAILED": "urn:etsi:019102:mainindication:total-failed",
                    "INDETERMINATE": "urn:etsi:019102:mainindication:indeterminate"}
_URI_ESITO_VINCOLO = {"ok": "urn:etsi:019102:mainindication:passed", "error": "urn:etsi:019102:mainindication:failed",
                      "warn": "urn:etsi:019102:mainindication:indeterminate"}


def _iso(dt: Optional[datetime.datetime]) -> str:
    dt = dt or datetime.datetime.now(datetime.timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _el(padre, ns, nome, testo=None, **attributi):
    e = etree.SubElement(padre, f"{{{ns}}}{nome}", {k: str(v) for k, v in attributi.items()})
    if testo is not None:
        e.text = str(testo)
    return e


def _digest_alg_value(padre, nome, dati: bytes, ns=NS_VR):
    d = _el(padre, ns, nome)
    _el(d, NS_DS, "DigestMethod", Algorithm=_URI_SHA256)
    _el(d, NS_DS, "DigestValue", base64.b64encode(hashlib.sha256(dati).digest()).decode())
    return d


def firme_convalidate(risultati: List[RisultatoDoc]) -> List[Tuple[RisultatoDoc, FirmaInfo]]:
    return [(r, fi) for r in risultati for fi in r.firme if fi.indicazione]


def rapporto_etsi(risultati: List[RisultatoDoc], firma=None) -> bytes:
    """XML del rapporto di convalida ETSI TS 119 102-2 per tutte le firme convalidate.
    firma: (chiave privata, certificato, altri certificati) di cryptography per firmarlo (XAdES racchiusa), oppure None."""
    coppie = firme_convalidate(risultati)
    if not coppie:
        raise ValueError(T("nessuna firma convalidata da mettere nel rapporto"))
    radice = etree.Element(f"{{{NS_VR}}}ValidationReport", nsmap={"vr": NS_VR, "ds": NS_DS, "XAdES": NS_XADES, "tsl": NS_TSL})
    oggetti, ora = {}, _iso(None)

    def oggetto_cert(der: bytes) -> str:
        vid = "C-" + hashlib.sha256(der).hexdigest()[:16]
        oggetti.setdefault(vid, ("urn:etsi:019102:validationObject:certificate", [("base64", base64.b64encode(der).decode())]))
        return vid

    for n, (r, fi) in enumerate(coppie, 1):
        svr = _el(radice, NS_VR, "SignatureValidationReport")
        if fi.valore_firma:
            sid = _el(svr, NS_VR, "SignatureIdentifier", id=f"S-{n}")
            _digest_alg_value(sid, "DigestAlgAndValue", fi.valore_firma)
            _el(sid, NS_VR, "HashOnly", "false")
            _el(sid, NS_VR, "DocHashOnly", "false")
        # ogni controllo e ogni requisito eIDAS come vincolo di convalida valutato
        vcer = _el(svr, NS_VR, "ValidationConstraintsEvaluationReport")
        nomi = _per_nome()
        for c in fi.controlli + fi.requisiti:
            codice = c.codice or nomi.get(c.nome, "altro")
            uri = (f"urn:p7mreader:eidas:{codice.replace('art32.', 'art32:')}" if codice.startswith("art32.")
                   else f"urn:p7mreader:controllo:{codice}")
            vc = _el(vcer, NS_VR, "ValidationConstraint")
            _el(vc, NS_VR, "ValidationConstraintIdentifier", uri)
            par = _el(vc, NS_VR, "ValidationConstraintParameter")
            _el(par, NS_VR, "Type", "urn:p7mreader:dettaglio")
            _el(par, NS_VR, "Value", f"{c.nome}: {c.dettaglio}")
            st = _el(vc, NS_VR, "ConstraintStatus")
            _el(st, NS_VR, "Status", "urn:etsi:019102:constraintStatus:applied")
            if c.stato in _URI_ESITO_VINCOLO:
                vs = _el(vc, NS_VR, "ValidationStatus")
                _el(vs, NS_VR, "MainIndication", _URI_ESITO_VINCOLO[c.stato])
        vti = _el(svr, NS_VR, "ValidationTimeInfo")
        _el(vti, NS_VR, "ValidationTime", ora)
        poe = _el(vti, NS_VR, "BestSignatureTime")
        _el(poe, NS_VR, "POETime", _iso(fi.marca_temporale) if fi.marca_valida and fi.marca_temporale else ora)
        _el(poe, NS_VR, "TypeOfProof", "urn:etsi:019102:poetype:validation")
        if fi.formato in ("PAdES", "XAdES") and r.sha256 and not r.formato.startswith("ASiC"):
            did = f"D-{n}"
            oggetti[did] = ("urn:etsi:019102:validationObject:signedData",
                            [("DigestAlgAndValue", bytes.fromhex(r.sha256)), ("URI", urllib.parse.quote(r.nome))])
            sdoc = _el(svr, NS_VR, "SignersDocument")
            d = _el(sdoc, NS_VR, "DigestAlgAndValue")
            _el(d, NS_DS, "DigestMethod", Algorithm=_URI_SHA256)
            _el(d, NS_DS, "DigestValue", base64.b64encode(bytes.fromhex(r.sha256)).decode())
            _el(sdoc, NS_VR, "SignersDocumentRepresentation", VOReference=did)
        if fi.data_firma and fi.fonte_data != T("Data /M del dizionario di firma PDF"):
            sa = _el(svr, NS_VR, "SignatureAttributes")
            stime = _el(sa, NS_VR, "SigningTime", Signed="true")
            _el(stime, NS_VR, "Time", _iso(fi.data_firma))
        if fi.cert_der:
            si = _el(svr, NS_VR, "SignerInformation", Pseudonym="true" if fi.pseudonimo else "false")
            _el(si, NS_VR, "SignerCertificate", VOReference=oggetto_cert(fi.cert_der))
            _el(si, NS_VR, "Signer", fi.firmatario)
        if fi.qualifica:
            sq = _el(svr, NS_VR, "SignatureQuality")
            _el(sq, NS_VR, "SignatureQualityInformation", f"urn:cef:dss:signatureQualification:{fi.qualifica}")
        proc = _el(svr, NS_VR, "SignatureValidationProcess")
        _el(proc, NS_VR, "SignatureValidationProcessID",
            "urn:etsi:019102:validationprocess:" + ("LTVM" if fi.marca_valida else "Basic"))
        _el(proc, NS_VR, "OtherInformation", f"{APP_NAME} {APP_VERSION} · {ARCHIVIO.tsl_descrizione}")
        stato = _el(svr, NS_VR, "SignatureValidationStatus")
        _el(stato, NS_VR, "MainIndication", _URI_INDICAZIONE[fi.indicazione])
        if fi.sotto_indicazione:
            _el(stato, NS_VR, "SubIndication", f"urn:etsi:019102:subindication:{fi.sotto_indicazione}")
        avrd = _el(stato, NS_VR, "AssociatedValidationReportData")
        if fi.cert_der:
            catena = _el(avrd, NS_VR, "CertificateChain")
            _el(catena, NS_VR, "SigningCertificate", VOReference=oggetto_cert(fi.cert_der))
        extra = _el(avrd, NS_VR, "AdditionalValidationReportData")
        for tipo, valore in (("urn:p7mreader:documento", r.nome), ("urn:p7mreader:esito", f"{etichetta_firma(fi)} - {fi.esito}"),
                             ("urn:p7mreader:eidas:articolo", fi.articolo), ("urn:p7mreader:eidas:conclusione", fi.conclusione)):
            if valore:
                rd = _el(extra, NS_VR, "ReportData")
                _el(rd, NS_VR, "Type", tipo)
                _el(rd, NS_VR, "Value", valore)
    vo_lista = _el(radice, NS_VR, "SignatureValidationObjects")
    for vid, (tipo, rappresentazioni) in oggetti.items():
        vo = _el(vo_lista, NS_VR, "ValidationObject", id=vid)
        _el(vo, NS_VR, "ObjectType", tipo)
        rap = _el(vo, NS_VR, "ValidationObjectRepresentation")
        for genere, valore in rappresentazioni:
            if genere == "DigestAlgAndValue":
                d = _el(rap, NS_VR, "DigestAlgAndValue")
                _el(d, NS_DS, "DigestMethod", Algorithm=_URI_SHA256)
                _el(d, NS_DS, "DigestValue", base64.b64encode(valore).decode())
            else:
                _el(rap, NS_VR, genere, valore)
    validatore = _el(radice, NS_VR, "SignatureValidator")
    did = _el(validatore, NS_VR, "DigitalId")
    if firma is not None:
        _el(did, NS_TSL, "X509Certificate", base64.b64encode(firma[1].public_bytes(serialization.Encoding.DER)).decode())
    else:
        _el(did, NS_TSL, "X509SubjectName", f"CN={APP_NAME} {APP_VERSION}")
    _el(validatore, NS_VR, "OtherInformation", AVVERTENZA_CONVALIDA)
    if firma is not None:
        _firma_xades_racchiusa(radice, *firma)
    return etree.tostring(radice, xml_declaration=True, encoding="UTF-8")


def _c14n_exc(el) -> bytes:
    return etree.tostring(el, method="c14n", exclusive=True, with_comments=False)


def _firma_xades_racchiusa(radice, chiave, cert, altri=()):
    """Firma XAdES-BES racchiusa (enveloped) dell'intero documento: SHA-256, canonicalizzazione esclusiva."""
    from cryptography import x509 as cx509
    from cryptography.hazmat.primitives.asymmetric import rsa, utils as asym_utils
    impronta_doc = hashlib.sha256(_c14n_exc(radice)).digest()     # prima di inserire la firma (= trasformazione enveloped)
    if isinstance(chiave, rsa.RSAPrivateKey):
        alg = "http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"
    elif isinstance(chiave, ec.EllipticCurvePrivateKey):
        alg = "http://www.w3.org/2001/04/xmldsig-more#ecdsa-sha256"
    else:
        raise ValueError(T("tipo di chiave non supportato per la firma del rapporto (servono RSA o ECDSA)"))
    der = cert.public_bytes(serialization.Encoding.DER)
    sig = _el(radice, NS_DS, "Signature", Id="firma-rapporto")
    si = _el(sig, NS_DS, "SignedInfo")
    _el(si, NS_DS, "CanonicalizationMethod", Algorithm=_URI_EXC_C14N)
    _el(si, NS_DS, "SignatureMethod", Algorithm=alg)
    ref = _el(si, NS_DS, "Reference", Id="riferimento-rapporto", URI="")
    tr = _el(ref, NS_DS, "Transforms")
    _el(tr, NS_DS, "Transform", Algorithm=_URI_ENVELOPED)
    _el(tr, NS_DS, "Transform", Algorithm=_URI_EXC_C14N)
    _el(ref, NS_DS, "DigestMethod", Algorithm=_URI_SHA256)
    _el(ref, NS_DS, "DigestValue", base64.b64encode(impronta_doc).decode())
    ref_prop = _el(si, NS_DS, "Reference", Type="http://uri.etsi.org/01903#SignedProperties", URI="#proprieta-firmate")
    tr = _el(ref_prop, NS_DS, "Transforms")
    _el(tr, NS_DS, "Transform", Algorithm=_URI_EXC_C14N)
    _el(ref_prop, NS_DS, "DigestMethod", Algorithm=_URI_SHA256)
    valore_prop = _el(ref_prop, NS_DS, "DigestValue")
    sv = _el(sig, NS_DS, "SignatureValue")
    ki = _el(sig, NS_DS, "KeyInfo")
    xd = _el(ki, NS_DS, "X509Data")
    for c in [cert, *altri]:
        _el(xd, NS_DS, "X509Certificate", base64.b64encode(c.public_bytes(serialization.Encoding.DER)).decode())
    obj = _el(sig, NS_DS, "Object")
    qp = _el(obj, NS_XADES, "QualifyingProperties", Target="#firma-rapporto")
    sp = _el(qp, NS_XADES, "SignedProperties", Id="proprieta-firmate")
    ssp = _el(sp, NS_XADES, "SignedSignatureProperties")
    _el(ssp, NS_XADES, "SigningTime", _iso(None))
    sc = _el(ssp, NS_XADES, "SigningCertificate")
    cid = _el(sc, NS_XADES, "Cert")
    _digest_alg_value(cid, "CertDigest", der, ns=NS_XADES)
    iss = _el(cid, NS_XADES, "IssuerSerial")
    _el(iss, NS_DS, "X509IssuerName", cert.issuer.rfc4514_string())
    _el(iss, NS_DS, "X509SerialNumber", cert.serial_number)
    valore_prop.text = base64.b64encode(hashlib.sha256(_c14n_exc(sp)).digest()).decode()
    firmato = _c14n_exc(si)
    if alg.endswith("rsa-sha256"):
        grezza = chiave.sign(firmato, padding.PKCS1v15(), hashes.SHA256())
    else:
        r_, s_ = asym_utils.decode_dss_signature(chiave.sign(firmato, ec.ECDSA(hashes.SHA256())))
        lung = (chiave.curve.key_size + 7) // 8
        grezza = r_.to_bytes(lung, "big") + s_.to_bytes(lung, "big")     # XML-DSig vuole r||s, non DER
    sv.text = base64.b64encode(grezza).decode()
    del cx509


def carica_pkcs12(percorso: str, password: str):
    """-> (chiave, certificato, altri certificati) da un file .p12 / .pfx."""
    from cryptography.hazmat.primitives.serialization import pkcs12
    with open(percorso, "rb") as f:
        dati = f.read()
    try:
        chiave, cert, altri = pkcs12.load_key_and_certificates(dati, password.encode("utf-8") if password else None)
    except ValueError:
        raise ValueError(T("password errata o file PKCS#12 non valido"))
    if chiave is None or cert is None:
        raise ValueError(T("il file non contiene una chiave privata con il suo certificato"))
    return chiave, cert, list(altri or [])


def pdf_da_html(html_testo: str) -> bytes:
    """Versione PDF (A4) del rapporto HTML, con il motore di stampa di Qt."""
    from PyQt6.QtGui import QTextDocument, QPdfWriter, QPageSize, QPageLayout
    from PyQt6.QtCore import QBuffer, QIODevice, QMarginsF
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    scrittore = QPdfWriter(buf)
    scrittore.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    scrittore.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter)
    scrittore.setResolution(96)
    scrittore.setTitle(T("Rapporto di convalida"))
    scrittore.setCreator(f"{APP_NAME} {APP_VERSION}")
    doc = QTextDocument()
    doc.setHtml(html_testo)
    doc.print(scrittore)
    del scrittore
    buf.close()
    return bytes(buf.data())


def firma_pdf_pkcs12(pdf: bytes, percorso_p12: str, password: str) -> bytes:
    """Firma PAdES (PAdES-B-B) del PDF con il certificato del file PKCS#12."""
    from pyhanko.sign import signers, fields
    from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
    firmatario = signers.SimpleSigner.load_pkcs12(percorso_p12, passphrase=password.encode("utf-8") if password else None)
    if firmatario is None:
        raise ValueError(T("password errata o file PKCS#12 non valido"))
    meta = signers.PdfSignatureMetadata(field_name="P7MReader", reason=T("Rapporto di convalida firme"),
                                        subfilter=fields.SigSeedSubFilter.PADES)
    out = signers.sign_pdf(IncrementalPdfFileWriter(io.BytesIO(pdf), strict=False), meta, signer=firmatario)
    return out.getvalue()


def descrivi_certificato(der: bytes) -> str:
    c = x509.Certificate.load(der)
    def riga(chiave, valore):
        L.append(f"{T(chiave):<16}: {valore}")

    L = [T("SOGGETTO"), "  " + c.subject.human_friendly.replace("; ", "\n  "), "",
         T("EMITTENTE"), "  " + c.issuer.human_friendly.replace("; ", "\n  "), ""]
    riga("Numero di serie", format(c.serial_number, 'X'))
    try:
        v = c['tbs_certificate']['validity']
        riga("Valido dal", fmt_dt(v['not_before'].native))
        riga("Valido fino al", fmt_dt(v['not_after'].native))
    except Exception:
        pass
    try:
        riga("Chiave pubblica", f"{c.public_key.algorithm.upper()} {c.public_key.bit_size} bit")
        riga("Algoritmo firma", f"{c.signature_algo} / {c.hash_algo}")
    except Exception:
        pass
    try:
        riga("CA", T("sì") if c.ca else T("no"))
    except Exception:
        pass
    for chiave, attr in (("Uso chiave", 'key_usage_value'), ("Uso esteso", 'extended_key_usage_value')):
        try:
            val = getattr(c, attr)
            if val is not None:
                riga(chiave, ', '.join(sorted(str(x) for x in val.native)))
        except Exception:
            pass
    try:
        pol = [str(p['policy_identifier']) for p in c.certificate_policies_value.native]
        if pol:
            riga("Policy", ", ".join(pol))
    except Exception:
        pass
    qc = info_qc(c)
    if qc["qc"] or qc["qscd"] or qc["tipi"]:
        tipi = {"esign": T("firma"), "eseal": T("sigillo"), "web": T("siti web")}
        riga("QcStatements", ", ".join([T("qualificato")] * qc["qc"] + ["QSCD"] * qc["qscd"] + [tipi[t] for t in sorted(qc["tipi"])]))
    try:
        if c.ocsp_urls:
            L.append("OCSP            : " + ", ".join(c.ocsp_urls))
    except Exception:
        pass
    try:
        for dp in (c.crl_distribution_points or []):
            L.append(f"CRL             : {dp.native.get('distribution_point')}")
    except Exception:
        pass
    sha1, sha256 = hashlib.sha1(der).hexdigest().upper(), hashlib.sha256(der).hexdigest().upper()
    fp = lambda h: ":".join(h[i:i + 2] for i in range(0, len(h), 2))
    L += ["", T("IMPRONTE"), f"  SHA-1   : {fp(sha1)}", f"  SHA-256 : {fp(sha256)}"]
    return "\n".join(L)


# ============================================================ UI: TEMA
C_SCURO = {"sfondo": "#13141B", "superficie": "#1A1B24", "rilievo": "#22232E", "hover": "#2A2C39", "bordo": "#2E303D",
           "bordo_tenue": "#24252F", "testo": "#E8E9F0", "attenuato": "#A0A3B8", "tenue": "#878A9D", "accento": "#8E9DFF",
           "accento_chiaro": "#A9B5FF", "accento_scuro": "#4C57CC", "accento_medio": "#6B79EE", "su_accento": "#0D0E15",
           "selezione": "#2D3253", "ok": "#5CD3A0", "warn": "#F4C46A", "error": "#F2758F", "none": "#989CB0", "info": "#7CC4F5",
           "riga_hover": "#232533", "carta_hover": "#1D1E29", "carta_bordo_hover": "#3B3E58", "sugg_sfondo": "#1E2033",
           "sugg_bordo": "#343A66", "pericolo_bordo": "#4E2E3A", "pericolo_hover": "#2E1F27", "barra": "#0E0F15",
           "zona_a": "#1E2034", "zona_b": "#181924", "cerchio": "#252842", "dettaglio": "#17181F", "scroll": "#3A3C50", "scroll_hover": "#545873"}
C_CHIARO = {"sfondo": "#F3F4F9", "superficie": "#FFFFFF", "rilievo": "#EEF0F6", "hover": "#E3E6F0", "bordo": "#D5D8E3",
            "bordo_tenue": "#E2E4EC", "testo": "#1B1D29", "attenuato": "#555970", "tenue": "#676B80", "accento": "#4C57CC",
            "accento_chiaro": "#3F49B5", "accento_scuro": "#7C88EE", "accento_medio": "#6B79EE", "su_accento": "#FFFFFF",
            "selezione": "#DDE1FA", "ok": "#11714D", "warn": "#8A5800", "error": "#B92C49", "none": "#5F6376", "info": "#1967A4",
            "riga_hover": "#F0F2F9", "carta_hover": "#FAFAFE", "carta_bordo_hover": "#BFC4DC", "sugg_sfondo": "#EEF0FD",
            "sugg_bordo": "#C7CDF2", "pericolo_bordo": "#EDC3CD", "pericolo_hover": "#FBEDF0", "barra": "#E4E6EF",
            "zona_a": "#F4F5FF", "zona_b": "#FFFFFF", "cerchio": "#E4E7FB", "dettaglio": "#F7F8FC", "scroll": "#C4C7D6", "scroll_hover": "#A0A4B8"}
C = dict(C_SCURO)


# ============================================================ ACCESSIBILITA'
def scala_testo_sistema() -> float:
    """Impostazioni di Windows > Accessibilita' > Dimensioni testo (100-225%): Qt non la applica da solo."""
    if sys.platform != "win32":
        return 1.0
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Accessibility") as k:
            valore = int(winreg.QueryValueEx(k, "TextScaleFactor")[0])
        return min(max(valore, 100), 225) / 100.0
    except Exception:
        return 1.0


def animazioni_di_sistema() -> bool:
    """False se in Windows sono disattivati gli effetti di animazione (Accessibilita' > Effetti visivi)."""
    if sys.platform != "win32":
        return True
    try:
        import ctypes
        attive = ctypes.c_int(1)
        ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(attive), 0)     # SPI_GETCLIENTAREAANIMATION
        return bool(attive.value)
    except Exception:
        return True


SCALA_TESTO = scala_testo_sistema()


def px(n: float) -> int:
    return int(round(n * SCALA_TESTO))


def animazioni_attive() -> bool:
    return bool(IMP["animazioni"]) and animazioni_di_sistema()


def accessibile(w, nome: str, descrizione: str = ""):
    """Nome (e descrizione) letti dai lettori di schermo; restituisce il widget per comodita'."""
    w.setAccessibleName(nome)
    if descrizione:
        w.setAccessibleDescription(descrizione)
    return w


def testo_semplice(html_testo: str) -> str:
    """Versione testuale di un frammento HTML, per i lettori di schermo."""
    t = re.sub(r"<br\s*/?>|</tr>|</li>", ". ", html_testo)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A9B5FF"/><stop offset="1" stop-color="#6B79EE"/></linearGradient></defs>
<rect x="6" y="6" width="116" height="116" rx="28" fill="#1A1B24"/>
<path d="M36 18h38l24 24v30M98 72M60 106H36a8 8 0 0 1-8-8V26a8 8 0 0 1 8-8" fill="none" stroke="url(#g)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M74 18v24h24" fill="none" stroke="url(#g)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M40 76c7-17 12-22 15-17 3 6-6 21-2 22 4 1 8-13 12-11 3 2 0 8 4 8 2 0 4-2 6-3" fill="none" stroke="#E8E9F0" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="90" cy="92" r="23" fill="#13141B" stroke="#5CD3A0" stroke-width="7"/>
<path d="M80 92l7.5 7.5L101 85" fill="none" stroke="#5CD3A0" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

_TRACCIATI = {
    "cartella": "M3 7.5A2.5 2.5 0 0 1 5.5 5H9l2 2h7.5A2.5 2.5 0 0 1 21 9.5v8a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 17.5z",
    "cerca": "M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 1 0 0-13z M15.5 15.5L20 20",
    "scarica": "M12 4v11 M7.5 10.5L12 15l4.5-4.5 M4.5 19.5h15",
    "apri": "M13.5 4.5h6v6 M19.5 4.5l-8.5 8.5 M18 14v5.5H4.5V6H10",
    "scudo": "M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z M8.8 12l2.2 2.2 4.3-4.4",
    "cestino": "M4 7h16 M9.5 7V4.5h5V7 M6 7l1 13h10l1-13 M10 11v5.5 M14 11v5.5",
    "documento": "M6 3h8.5L19 7.5V21H6z M14 3v5h5 M9 13h7 M9 16.5h7",
    "casa": "M3.5 11L12 4l8.5 7 M6 9.5V20h12V9.5 M10 20v-5h4v5",
    "aggiorna": "M19.5 12a7.5 7.5 0 1 1-2.2-5.3 M19.5 4.5v4.5H15",
    "certificato": "M4 4.5h16v11H4z M8 8.5h8 M8 11.5h5 M15 15.5l-1.5 5 2.5-1.5 2.5 1.5-1.5-5",
    "tabella": "M4 5h16v14H4z M4 10h16 M4 14.5h16 M10 5v14",
    "carica": "M12 16V4.5 M7.5 9L12 4.5 16.5 9 M4.5 15.5V19.5h15v-4",
    "copia": "M8.5 8.5h11v11h-11z M5 15.5H4.5V4.5h11V5",
    "chiudi": "M6.5 6.5l11 11 M17.5 6.5l-11 11",
    "pacco": "M12 3l8 4.5v9L12 21l-8-4.5v-9z M4 7.5l8 4.5 8-4.5 M12 12v9",
    "ingranaggio": "M12 8.8a3.2 3.2 0 1 0 0 6.4a3.2 3.2 0 1 0 0-6.4z M12 3v2.5 M12 18.5V21 M3 12h2.5 M18.5 12H21 M5.6 5.6l1.8 1.8 M16.6 16.6l1.8 1.8 M18.4 5.6l-1.8 1.8 M7.4 16.6l-1.8 1.8",
    "luna": "M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z",
    "fattura": "M6 3h12v18l-3-2-3 2-3-2-3 2z M9 8h6 M9 12h6",
    "espandi": "M8 9.5l4-4 4 4 M8 14.5l4 4 4-4",
}
_cache_icone = {}


class _Bus(QObject):
    tema = pyqtSignal()
    tsl = pyqtSignal()
    animazioni = pyqtSignal()


BUS = _Bus()


def icona(nome, colore=None, dimensione=18):
    colore = colore or C["testo"]
    chiave = (nome, colore, dimensione)
    if chiave not in _cache_icone:
        lato = dimensione * 2
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{lato}" height="{lato}">'
               f'<path d="{_TRACCIATI.get(nome, _TRACCIATI["documento"])}" fill="none" stroke="{colore}" '
               f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
        pix = QPixmap()
        pix.loadFromData(svg.encode('utf-8'))
        _cache_icone[chiave] = QIcon(pix)
    return _cache_icone[chiave]


def icona_app() -> QIcon:
    ic = QIcon()
    for lato in (16, 24, 32, 48, 64, 128, 256):
        pix = QPixmap()
        svg = ICON_SVG.replace('viewBox="0 0 128 128"', f'viewBox="0 0 128 128" width="{lato}" height="{lato}"')
        pix.loadFromData(svg.encode('utf-8'))
        ic.addPixmap(pix)
    return ic


def pallino(colore, lato=10) -> QIcon:
    pix = QPixmap(lato * 2, lato * 2)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor(colore))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QRectF(2, 2, lato * 2 - 4, lato * 2 - 4))
    p.end()
    return QIcon(pix)


def pulsante(testo, nome_icona=None, ruolo=None, suggerimento=None, nome_accessibile=None):
    b = QPushButton(testo)
    # focus solo da tastiera: con il mouse l'aspetto resta quello di sempre, con Tab il bordo evidenziato si vede
    b.setFocusPolicy(Qt.FocusPolicy.TabFocus)
    nome = nome_accessibile or testo.replace("…", "").strip() or (suggerimento or "")
    if nome:
        b.setAccessibleName(nome)
    if nome_icona:
        def imposta():
            if sip.isdeleted(b):
                return
            r = ruolo or ""
            colore = C["su_accento"] if "primario" in r else C["error"] if "pericolo" in r else C["accento_chiaro"]
            b.setIcon(icona(nome_icona, colore))
        imposta()
        b.setIconSize(QSize(16, 16))
        BUS.tema.connect(imposta)
    if ruolo:
        b.setProperty("ruolo", ruolo)
    if suggerimento:
        b.setToolTip(suggerimento)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def etichetta(testo, nome=None, a_capo=False):
    l = QLabel(testo)
    if nome:
        l.setObjectName(nome)
    l.setWordWrap(a_capo)
    return l


def foglio_stile() -> str:
    FONT = "'Segoe UI Variable Text', 'Segoe UI', 'Inter', sans-serif"
    return f"""
* {{ outline: 0; }}
QWidget {{ color: {C['testo']}; font-family: {FONT}; font-size: {px(13)}px; }}
QMainWindow, QDialog, QWidget#sfondo, QStackedWidget, QScrollArea {{ background-color: {C['sfondo']}; border: none; }}
QLabel {{ background: transparent; }}
QLabel#titolo {{ font-size: {px(26)}px; font-weight: 700; }}
QLabel#titoloMedio {{ font-size: {px(17)}px; font-weight: 700; }}
QLabel#sottotitolo {{ color: {C['attenuato']}; font-size: {px(14)}px; }}
QLabel#etichetta {{ color: {C['tenue']}; font-size: {px(11)}px; font-weight: 700; letter-spacing: 1px; }}
QLabel#attenuato {{ color: {C['attenuato']}; }}
QLabel#marchio {{ font-size: {px(15)}px; font-weight: 700; }}
QLabel#versione {{ color: {C['tenue']}; font-size: {px(12)}px; }}
QWidget#barraTitolo {{ background-color: {C['superficie']}; border-bottom: 1px solid {C['bordo_tenue']}; }}
QFrame#carta {{ background-color: {C['superficie']}; border: 1px solid {C['bordo_tenue']}; border-radius: 14px; }}
QFrame#carta:hover {{ border-color: {C['carta_bordo_hover']}; background-color: {C['carta_hover']}; }}
QFrame#pannello {{ background-color: {C['superficie']}; border: 1px solid {C['bordo_tenue']}; border-radius: 12px; }}
QFrame#suggerimento {{ background-color: {C['sugg_sfondo']}; border: 1px solid {C['sugg_bordo']}; border-radius: 10px; }}
QFrame#dettaglio {{ background-color: {C['dettaglio']}; border: none; border-left: 2px solid {C['accento']}; }}
QPushButton {{ background-color: {C['rilievo']}; color: {C['testo']}; border: 1px solid {C['bordo']}; border-radius: 8px; padding: 7px 14px; font-weight: 600; }}
QPushButton:hover {{ background-color: {C['hover']}; }}
QPushButton:disabled {{ color: {C['tenue']}; background-color: {C['superficie']}; border-color: {C['bordo_tenue']}; }}
QPushButton[ruolo~="primario"] {{ background-color: {C['accento']}; color: {C['su_accento']}; border: 1px solid {C['accento']}; }}
QPushButton[ruolo~="primario"]:hover {{ background-color: {C['accento_chiaro']}; border-color: {C['accento_chiaro']}; }}
QPushButton[ruolo~="pericolo"] {{ background-color: transparent; color: {C['error']}; border-color: {C['pericolo_bordo']}; }}
QPushButton[ruolo~="pericolo"]:hover {{ background-color: {C['pericolo_hover']}; }}
QPushButton[ruolo~="fantasma"] {{ background-color: transparent; border-color: transparent; color: {C['attenuato']}; }}
QPushButton[ruolo~="fantasma"]:hover {{ background-color: {C['rilievo']}; color: {C['testo']}; }}
QPushButton[ruolo~="piccolo"] {{ padding: 3px 10px; font-size: {px(12)}px; border-radius: 6px; }}
QPushButton[ruolo~="filtro"] {{ background-color: transparent; border: 1px solid transparent; color: {C['attenuato']}; padding: 5px 12px; border-radius: 10px; }}
QPushButton[ruolo~="filtro"]:hover {{ background-color: {C['rilievo']}; color: {C['testo']}; }}
QPushButton[ruolo~="filtro"]:checked {{ background-color: {C['selezione']}; color: {C['testo']}; border-color: {C['accento_scuro']}; }}
QPushButton::menu-indicator {{ width: 0; }}
QAbstractScrollArea::corner {{ background: transparent; border: none; }}
QLineEdit, QComboBox {{ background-color: {C['rilievo']}; border: 1px solid {C['bordo']}; border-radius: 8px; padding: 6px 12px; selection-background-color: {C['accento']}; selection-color: {C['su_accento']}; }}
QLineEdit:focus, QComboBox:focus {{ border-color: {C['accento']}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background-color: {C['rilievo']}; border: 1px solid {C['bordo']}; selection-background-color: {C['selezione']}; selection-color: {C['testo']}; }}
QPlainTextEdit, QTextBrowser {{ background-color: {C['superficie']}; border: 1px solid {C['bordo_tenue']}; border-radius: 10px; padding: 6px; }}
QTreeWidget {{ background-color: {C['superficie']}; border: 1px solid {C['bordo_tenue']}; border-radius: 12px; }}
QTreeWidget::item {{ padding: 0 8px; border: none; }}
QTreeWidget::item:hover {{ background-color: {C['riga_hover']}; }}
QTreeWidget::item:selected {{ background-color: {C['selezione']}; color: {C['testo']}; }}
QHeaderView {{ background-color: transparent; }}
QHeaderView::section {{ background-color: {C['superficie']}; color: {C['tenue']}; border: none; border-right: 1px solid {C['bordo']}; border-bottom: 1px solid {C['bordo']}; padding: 8px 10px; font-weight: 700; font-size: {px(12)}px; }}
QHeaderView::section:last {{ border-right: none; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 15px; height: 15px; border-radius: 4px; border: 1px solid {C['bordo']}; background-color: {C['rilievo']}; }}
QCheckBox::indicator:checked {{ background-color: {C['accento']}; border-color: {C['accento']}; }}
QTabWidget::pane {{ border: none; top: 0px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; color: {C['attenuato']}; padding: 10px 18px; margin: 0 2px 0 0; border: none; border-bottom: 2px solid transparent; font-weight: 600; }}
QTabBar::tab:hover {{ color: {C['testo']}; background-color: {C['rilievo']}; border-top-left-radius: 8px; border-top-right-radius: 8px; }}
QTabBar::tab:selected {{ color: {C['testo']}; border-bottom: 2px solid {C['accento']}; }}
QScrollBar:vertical {{ background: transparent; width: 11px; margin: 3px; }}
QScrollBar::handle:vertical {{ background-color: {C['scroll']}; border-radius: 4px; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background-color: {C['scroll_hover']}; }}
QScrollBar:horizontal {{ background: transparent; height: 11px; margin: 3px; }}
QScrollBar::handle:horizontal {{ background-color: {C['scroll']}; border-radius: 4px; min-width: 32px; }}
QScrollBar::handle:horizontal:hover {{ background-color: {C['scroll_hover']}; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ width: 0; height: 0; background: none; }}
QMenu {{ background-color: {C['rilievo']}; border: 1px solid {C['bordo']}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 24px 7px 12px; border-radius: 6px; }}
QMenu::item:selected {{ background-color: {C['selezione']}; }}
QMenu::separator {{ height: 1px; background-color: {C['bordo']}; margin: 5px 8px; }}
QProgressBar {{ background-color: {C['barra']}; border: 1px solid {C['bordo']}; border-radius: 8px; text-align: center; color: {C['testo']}; font-weight: 700; min-height: 18px; }}
QProgressBar::chunk {{ border-radius: 7px; background-color: {C['accento_medio']}; }}
QStatusBar {{ background-color: {C['superficie']}; color: {C['attenuato']}; border-top: 1px solid {C['bordo_tenue']}; }}
QStatusBar::item {{ border: none; }}
QToolTip {{ background-color: {C['rilievo']}; color: {C['testo']}; border: 1px solid {C['bordo']}; padding: 4px; }}
/* focus da tastiera (WCAG 2.4.7): solo il colore del bordo cambia, nessuno spostamento del layout */
QPushButton:focus, QPushButton[ruolo~="primario"]:focus, QPushButton[ruolo~="pericolo"]:focus, QPushButton[ruolo~="fantasma"]:focus,
QPushButton[ruolo~="filtro"]:focus, QPushButton[ruolo~="filtro"]:checked:focus {{ border-color: {C['testo']}; }}
QCheckBox:focus {{ color: {C['accento_chiaro']}; }}
QCheckBox::indicator:focus {{ border-color: {C['testo']}; }}
QTreeWidget:focus, QPlainTextEdit:focus, QTextBrowser:focus {{ border-color: {C['accento']}; }}
QTabBar:focus {{ background-color: transparent; }}
QTabBar::tab:focus {{ color: {C['testo']}; background-color: {C['rilievo']}; border-top-left-radius: 8px; border-top-right-radius: 8px; }}
QLabel[leggibile="true"]:focus {{ background-color: {C['rilievo']}; border-radius: 4px; }}
"""


def applica_tema():
    tema = IMP["tema"]
    if tema not in ("Light", "Dark"):
        try:
            tema = "Light" if QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Light else "Dark"
        except Exception:
            tema = "Dark"
    C.clear()
    C.update(C_CHIARO if tema == "Light" else C_SCURO)
    _cache_icone.clear()
    QApplication.instance().setStyleSheet(foglio_stile())
    BUS.tema.emit()


def log_errore(testo):
    try:
        with open(os.path.join(cartella_config(), "errori.log"), "a", encoding="utf-8") as f:
            f.write(f"[{datetime.datetime.now()}] {testo}\n")
    except Exception:
        pass


def avviso(parent, titolo, testo, tipo="info"):
    {"info": QMessageBox.information, "warn": QMessageBox.warning, "error": QMessageBox.critical}[tipo](parent, T(titolo), testo)


def conferma(parent, titolo, testo) -> bool:
    return QMessageBox.question(parent, T(titolo), testo) == QMessageBox.StandardButton.Yes


# ============================================================ UI: DIALOGHI
class DialogoCertificato(QDialog):
    def __init__(self, parent, fi: FirmaInfo):
        super().__init__(parent)
        self.fi = fi
        self.setWindowTitle(T("Certificato · {nome}", nome=fi.firmatario))
        self.resize(720, 620)
        lay = QVBoxLayout(self)
        lay.addWidget(etichetta(T("Dettagli del certificato"), "titoloMedio"))
        try:
            self.testo = descrivi_certificato(fi.cert_der)
        except Exception as e:
            self.testo = T("Impossibile decodificare il certificato: {errore}", errore=e)
        box = QPlainTextEdit(self.testo)
        box.setReadOnly(True)
        box.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByKeyboard | Qt.TextInteractionFlag.TextSelectableByMouse)
        box.setStyleSheet(f"font-family: Consolas, 'Courier New'; font-size: {px(12)}px;")
        accessibile(box, T("Dettagli del certificato"))
        lay.addWidget(box, 1)
        riga = QHBoxLayout()
        for testo, ic, fn in ((T("Copia"), "copia", self.copia), (T("Esporta .cer / .pem…"), "scarica", self.esporta),
                              (T("Apri con il sistema"), "apri", self.apri)):
            b = pulsante(testo, ic)
            b.clicked.connect(fn)
            riga.addWidget(b)
        riga.addStretch()
        chiudi = pulsante(T("Chiudi"), None, "primario")
        chiudi.setDefault(True)
        chiudi.clicked.connect(self.accept)
        riga.addWidget(chiudi)
        lay.addLayout(riga)

    def _base(self):
        return re.sub(r'[^a-zA-Z0-9_\-]', '_', self.fi.firmatario)

    def copia(self):
        QApplication.clipboard().setText(self.testo)

    def esporta(self):
        p, _ = QFileDialog.getSaveFileName(self, T("Esporta certificato"), f"{T('Certificato')}_{self._base()}.cer",
                                           T("Certificato X.509 DER (*.cer);;Certificato PEM (*.pem)"))
        if p:
            try:
                with open(p, 'wb') as f:
                    f.write(pem.armor('CERTIFICATE', self.fi.cert_der) if p.lower().endswith('.pem') else self.fi.cert_der)
            except OSError as e:
                avviso(self, "Errore", T("Impossibile salvare: {errore}", errore=e), "error")

    def apri(self):
        p = os.path.join(tempfile.gettempdir(), f"cert_{self._base()}.cer")
        try:
            with open(p, 'wb') as f:
                f.write(self.fi.cert_der)
            apri_con_sistema(p)
        except OSError as e:
            avviso(self, "Errore", T("Impossibile aprire: {errore}", errore=e), "error")


class DialogoFattura(QDialog):
    def __init__(self, parent, nome, dati: dict):
        super().__init__(parent)
        self.setWindowTitle(T("Riepilogo fattura elettronica"))
        self.resize(560, 460)
        lay = QVBoxLayout(self)
        lay.addWidget(etichetta(T("Fattura elettronica (FatturaPA)"), "titoloMedio"))
        lay.addWidget(etichetta(nome, "attenuato", True))
        righe = "".join(f"<tr><td style='color:{C['attenuato']};padding:4px 14px 4px 0'>{html.escape(k)}</td>"
                        f"<td style='padding:4px 0'><b>{html.escape(v)}</b></td></tr>" for k, v in dati.items())
        t = QTextBrowser()
        t.setHtml(f"<table>{righe}</table>")
        accessibile(t, T("Fattura elettronica (FatturaPA)"), "; ".join(f"{k}: {v}" for k, v in dati.items()))
        lay.addWidget(t, 1)
        b = pulsante(T("Chiudi"), None, "primario")
        b.setDefault(True)
        b.clicked.connect(self.accept)
        lay.addWidget(b, 0, Qt.AlignmentFlag.AlignRight)


class DialogoAzione(QDialog):
    def __init__(self, parent, n, ci_sono_cartelle):
        super().__init__(parent)
        self.setWindowTitle(T("Che cosa vuoi fare?"))
        self.setFixedWidth(500)
        self.azione = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(12)
        testo = (T("Cartelle e file rilasciati") if ci_sono_cartelle else
                 T("1 documento") if n == 1 else T("{n} documenti", n=n))
        lay.addWidget(etichetta(testo, "titoloMedio"))
        lay.addWidget(etichetta(T("Scegli l'operazione. In entrambi i casi vedrai la tabella con firmatari ed esiti."), "attenuato", True))
        self.sotto = QCheckBox(T("Includi le sottocartelle"))
        self.sotto.setChecked(bool(IMP["sottocartelle"]))
        self.sotto.setVisible(ci_sono_cartelle)
        lay.addWidget(self.sotto)
        riga = QHBoxLayout()
        v = pulsante(T("Verifica firme"), "scudo", "primario")
        e = pulsante(T("Estrai documenti"), "pacco")
        v.setAutoDefault(True)
        v.setDefault(True)          # Invio = verifica, Esc = annulla
        v.clicked.connect(lambda: self._scegli("verifica"))
        e.clicked.connect(lambda: self._scegli("estrai"))
        riga.addWidget(v)
        riga.addWidget(e)
        lay.addLayout(riga)

    def _scegli(self, a):
        self.azione = a
        self.accept()


# ============================================================ UI: LAVORI IN SOTTOFONDO
def da_elaborare(cartella: str, nome: str, estensioni) -> bool:
    """File da prendere cercando in una cartella: i .json sono ovunque, quindi solo quelli che contengono una firma."""
    if not supportato(nome, estensioni):
        return False
    if tipo_documento(nome) != ".json":
        return True
    try:
        return _tipo_reale(os.path.join(cartella, nome)) == ".json"
    except OSError:
        return False


class Scansione(QThread):
    avanzamento = pyqtSignal(str, int)
    fine = pyqtSignal(list)

    def __init__(self, cartelle, ricorsiva, estensioni, parent=None):
        super().__init__(parent)
        self.cartelle, self.ricorsiva, self.estensioni = cartelle, ricorsiva, estensioni
        self.stop = threading.Event()

    def run(self):
        trovati = []
        for cartella in self.cartelle:
            try:
                if self.ricorsiva:
                    for radice, _d, nomi in os.walk(cartella):
                        if self.stop.is_set():
                            break
                        self.avanzamento.emit(radice, len(trovati))
                        trovati += [os.path.join(radice, n) for n in nomi if da_elaborare(radice, n, self.estensioni)]
                else:
                    trovati += [os.path.join(cartella, n) for n in os.listdir(cartella)
                                if os.path.isfile(os.path.join(cartella, n)) and da_elaborare(cartella, n, self.estensioni)]
            except OSError:
                pass
        self.fine.emit([] if self.stop.is_set() else trovati)


class Elaborazione(QThread):
    corrente = pyqtSignal(str)
    risultato = pyqtSignal(object)
    errore = pyqtSignal(str)

    def __init__(self, percorsi, estrai=False, verifica=True, cartella_out=None, elimina=False, parent=None):
        super().__init__(parent)
        self.percorsi, self.estrai, self.verifica, self.cartella_out, self.elimina = percorsi, estrai, verifica, cartella_out, elimina
        self.stop = threading.Event()

    def run(self):
        try:
            asyncio.run(self._tutti())
        except Exception:
            testo = traceback.format_exc()
            log_errore(testo)
            self.errore.emit(T("Errore interno durante l'analisi (dettagli in errori.log)"))

    async def _tutti(self):
        sem = asyncio.Semaphore(max(1, int(IMP["concorrenza"])))

        async def uno(path):
            async with sem:
                if self.stop.is_set():
                    return
                self.corrente.emit(os.path.basename(path))
                ris = await analizza_file(path, valida=self.verifica)
                if self.estrai:
                    ris.estr_esito, ris.estr_dettaglio = await asyncio.to_thread(estrai_p7m_su_disco, path, self.cartella_out)
                    # un originale con firma non valida non si cancella mai
                    if self.elimina and ris.estr_esito in ("ok", "duplicato") and ris.stato != "error":
                        try:
                            os.remove(path)
                            ris.originale_eliminato = True
                        except OSError:
                            pass
                self.risultato.emit(ris)

        await asyncio.gather(*(uno(p) for p in self.percorsi))


# ============================================================ UI: ZONA DI RILASCIO
class ZonaRilascio(QWidget):
    scegli_file = pyqtSignal()
    scegli_cartella = pyqtSignal()

    def __init__(self, titolo, sottotitolo, altezza=250, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(altezza)
        self._fase = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._passo)
        BUS.animazioni.connect(self.aggiorna_animazione)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(30, 104, 30, 26)
        lay.setSpacing(6)
        t = etichetta(titolo, "titoloMedio")
        s = etichetta(sottotitolo, "attenuato", True)
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        accessibile(self, titolo, sottotitolo)
        riga = QHBoxLayout()
        riga.addStretch()
        b1 = pulsante(T("Scegli i file…"), "documento", "primario", T("Scegli uno o più documenti (Ctrl+O)"))
        b2 = pulsante(T("Scegli una cartella…"), "cartella", None, T("Scegli una cartella intera (Ctrl+Maiusc+O)"))
        b1.clicked.connect(self.scegli_file)
        b2.clicked.connect(self.scegli_cartella)
        riga.addWidget(b1)
        riga.addWidget(b2)
        riga.addStretch()
        lay.addWidget(t)
        lay.addWidget(s)
        lay.addSpacing(10)
        lay.addLayout(riga)
        lay.addStretch()

    def _passo(self):
        self._fase = (self._fase + 0.033) % 3600.0
        self.update()

    def showEvent(self, e):
        self.aggiorna_animazione()
        super().showEvent(e)

    def aggiorna_animazione(self):
        """Animazione continua solo se l'utente non l'ha disattivata (qui o in Windows): WCAG 2.2.2."""
        if animazioni_attive() and self.isVisible():
            self._timer.start()
        else:
            self._timer.stop()
            self._fase = 0.0
            self.update()

    def hideEvent(self, e):
        self._timer.stop()
        super().hideEvent(e)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor(C["zona_a"]))
        g.setColorAt(1, QColor(C["zona_b"]))
        p.setBrush(g)
        penna = QPen(QColor(C["accento"]), 1.6)
        penna.setStyle(Qt.PenStyle.CustomDashLine)
        penna.setDashPattern([6, 5])
        penna.setDashOffset(-self._fase * 14)
        p.setPen(penna)
        p.drawRoundedRect(r, 18, 18)
        cx, cy = r.center().x(), r.top() + 56
        alone = 0.5 + 0.5 * math.sin(self._fase * 3.0)
        p.setPen(Qt.PenStyle.NoPen)
        col = QColor(C["accento"])
        col.setAlpha(int(25 + 35 * alone))
        p.setBrush(col)
        p.drawEllipse(QPointF(cx, cy), 34 + 6 * alone, 34 + 6 * alone)
        p.setBrush(QColor(C["cerchio"]))
        p.drawEllipse(QPointF(cx, cy), 30, 30)
        dy = 3.5 * math.sin(self._fase * 2.2)
        p.drawPixmap(QPointF(cx - 22, cy - 22 + dy), icona("carica", C["accento_chiaro"], 30).pixmap(44, 44))
        p.end()


class OverlayRilascio(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.testo = ""
        self.hide()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        fondo = QColor(C["sfondo"])
        fondo.setAlpha(225)
        p.fillRect(self.rect(), fondo)
        p.setPen(QPen(QColor(C["accento"]), 2, Qt.PenStyle.DashLine))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(20, 20, -20, -20), 18, 18)
        f = p.font()
        f.setPointSize(px(18))
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(C["testo"]))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.testo)
        p.end()


# ============================================================ UI: TABELLA ESITI
class DelegatoCelle(QStyledItemDelegate):
    """Solo i bordi di colonna: tra una riga e l'altra nessuna linea."""
    ALTEZZA = 34

    def sizeHint(self, opt, idx):
        s = super().sizeHint(opt, idx)
        if not idx.parent().isValid():
            s.setHeight(self.ALTEZZA)
        return s

    def paint(self, p, opt, idx):
        super().paint(p, opt, idx)
        if idx.parent().isValid() or idx.column() == idx.model().columnCount() - 1:
            return
        p.save()
        p.setPen(QColor(C["bordo"]))
        x = opt.rect.right()
        p.drawLine(x, opt.rect.top(), x, opt.rect.bottom())
        p.restore()


class AlberoEsiti(QTreeWidget):
    def drawBranches(self, p, rect, idx):
        if self.selectionModel().isSelected(idx):
            p.fillRect(rect, QColor(C["selezione"]))
        if not idx.parent().isValid() and self.model().hasChildren(idx):
            cx, cy = rect.right() - 11, rect.center().y()
            if self.isExpanded(idx):
                pol = QPolygonF([QPointF(cx - 4, cy - 2), QPointF(cx + 4, cy - 2), QPointF(cx, cy + 3)])
            else:
                pol = QPolygonF([QPointF(cx - 2, cy - 4), QPointF(cx + 3, cy), QPointF(cx - 2, cy + 4)])
            p.save()
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(C["attenuato"]))
            p.drawPolygon(pol)
            p.restore()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.parent() is not None and hasattr(self, "su_resize"):
            self.su_resize()

    def keyPressEvent(self, e):
        it = self.currentItem()
        if it is not None and it.parent() is None and e.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            it.setExpanded(not it.isExpanded())
            return
        super().keyPressEvent(e)


SIMBOLO = {"ok": "✓", "warn": "!", "error": "✕", "none": "–"}


class PannelloDettaglio(QWidget):
    """Riga espansa: il perche' dell'esito, controllo per controllo, piu' dati completi e azioni."""

    def __init__(self, ris: RisultatoDoc, fi: Optional[FirmaInfo], lotto):
        super().__init__()
        self.interno = QFrame(self)
        self.interno.setObjectName("dettaglio")
        lay = QVBoxLayout(self.interno)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(10)
        colonne = QHBoxLayout()
        colonne.setSpacing(24)
        self._blocchi = []
        colonne.addLayout(self._blocco(T("CONTROLLI ESEGUITI"), self._html_controlli(ris, fi), self._testo_controlli(ris, fi)), 5)
        if fi is not None:
            colonne.addLayout(self._blocco(T("FIRMATARIO E CERTIFICATO"), self._html_firma(fi)), 4)
        colonne.addLayout(self._blocco(T("DOCUMENTO"), self._html_doc(ris)), 4)
        lay.addLayout(colonne)
        if fi is not None and fi.requisiti:
            lay.addLayout(self._blocco(T("CONVALIDA eIDAS (ART. {n})", n=fi.articolo), self._html_requisiti(fi),
                                       self._testo_requisiti(fi)))
        azioni = QHBoxLayout()
        azioni.setSpacing(6)

        def agg(testo, ic, fn):
            b = pulsante(testo, ic, "piccolo")
            b.clicked.connect(fn)
            azioni.addWidget(b)

        agg(T("Apri documento"), "apri", lambda: lotto.apri(ris))
        agg(T("Mostra nella cartella"), "cartella", lambda: mostra_in_cartella(ris.percorso))
        if ris.estraibile and not ris.errore:
            agg(T("Estrai…"), "scarica", lambda: lotto.estrai_singolo(ris))
        if fi is not None and fi.cert_der:
            agg(T("Certificato"), "certificato", lambda: DialogoCertificato(lotto, fi).exec())
        if ris.fattura:
            agg(T("Fattura"), "fattura", lambda: DialogoFattura(lotto, ris.nome_contenuto or ris.nome, ris.fattura).exec())
        agg(T("Copia report"), "copia", lambda: lotto.copia(report_testuale(ris), T("Report copiato negli appunti")))
        azioni.addStretch()
        lay.addLayout(azioni)

    def _blocco(self, titolo, corpo, descrizione=None):
        v = QVBoxLayout()
        v.setSpacing(4)
        v.addWidget(etichetta(titolo, "etichetta"))
        l = QLabel(corpo)
        l.setTextFormat(Qt.TextFormat.RichText)
        l.setWordWrap(True)
        # raggiungibile con Tab e letto per intero dai lettori di schermo (i simboli colorati diventano parole)
        l.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard)
        l.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        l.setProperty("leggibile", True)
        accessibile(l, titolo.capitalize(), descrizione or testo_semplice(corpo))
        l.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        l.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        v.addWidget(l)
        v.addStretch()
        return v

    @staticmethod
    def _testo_controlli(ris, fi):
        if fi is None or not fi.controlli:
            return (fi.esito if fi else ris.esito) or T("Nessun controllo eseguito")
        return ". ".join(f"{STATO_CONTROLLO[c.stato]}: {c.nome}, {c.dettaglio}" for c in fi.controlli)

    @staticmethod
    def _html_controlli(ris, fi):
        if fi is None or not fi.controlli:
            motivo = html.escape((fi.esito if fi else ris.esito) or T("Nessun controllo eseguito"))
            return f"<span style='color:{C[(fi.stato if fi else ris.stato)]}'>{motivo}</span>"
        r = "".join(f"<tr><td style='color:{C[c.stato]};font-weight:700;padding:1px 8px 3px 0'>{SIMBOLO[c.stato]}</td>"
                    f"<td style='padding:1px 0 3px 0'><b>{html.escape(c.nome)}</b> "
                    f"<span style='color:{C['attenuato']}'>{html.escape(c.dettaglio)}</span></td></tr>" for c in fi.controlli)
        return f"<table cellspacing='0' cellpadding='0'>{r}</table>"

    @staticmethod
    def _riga_etsi(fi):
        return T("Esito ETSI EN 319 102-1: {ind}", ind=fi.indicazione) + (f" / {fi.sotto_indicazione}" if fi.sotto_indicazione else "") \
            + " · " + T("qualificazione: {q}", q=fi.qualifica)

    @staticmethod
    def _testo_requisiti(fi):
        return ". ".join([fi.conclusione, PannelloDettaglio._riga_etsi(fi)]
                         + [f"{STATO_CONTROLLO[r.stato]}: {r.nome}, {r.dettaglio}" for r in fi.requisiti])

    @staticmethod
    def _html_requisiti(fi):
        lettere = {f"art32.{x}": f"{x})" for x in "abcdefgh"} | {"art32.2": T("par. 2")}
        r = "".join(f"<tr><td style='color:{C[q.stato]};font-weight:700;padding:1px 8px 3px 0'>{SIMBOLO[q.stato]}</td>"
                    f"<td style='color:{C['tenue']};padding:1px 8px 3px 0;white-space:nowrap'>{html.escape(lettere.get(q.codice, ''))}</td>"
                    f"<td style='padding:1px 0 3px 0'><b>{html.escape(q.nome)}</b> "
                    f"<span style='color:{C['attenuato']}'>{html.escape(q.dettaglio)}</span></td></tr>" for q in fi.requisiti)
        return (f"<p style='margin:0 0 4px 0'><b style='color:{C[fi.conclusione_stato]}'>{html.escape(fi.conclusione)}</b><br>"
                f"<span style='color:{C['attenuato']}'>{html.escape(PannelloDettaglio._riga_etsi(fi))}</span></p>"
                f"<table cellspacing='0' cellpadding='0'>{r}</table>")

    @staticmethod
    def _kv(coppie):
        r = "".join(f"<tr><td style='color:{C['tenue']};padding:1px 10px 3px 0;white-space:nowrap'>{html.escape(k)}</td>"
                    f"<td style='padding:1px 0 3px 0'>{html.escape(str(v))}</td></tr>" for k, v in coppie if v)
        return f"<table cellspacing='0' cellpadding='0'>{r}</table>"

    def _html_firma(self, f):
        return self._kv([(T("Tipo"), T(f.tipo) + (" · " + T("busta livello {n}", n=f.livello + 1) if f.livello else "")),
                         (T("Firmatario"), f.firmatario), (T("Pseudonimo"), f.pseudonimo),
                         (T("Identificativo"), f.identificativo), (T("Organizzazione"), f.organizzazione),
                         (T("Data di firma"), fmt_dt(f.data_firma) if f.data_firma else T("non presente")), (T("Fonte della data"), f.fonte_data),
                         (T("Data /M del PDF"), fmt_dt(f.data_pdf_m) if f.data_pdf_m else ""),
                         (T("Marca temporale"), fmt_dt(f.marca_temporale) if f.marca_temporale else ""), ("TSA", f.marca_tsa),
                         (T("Emesso da"), f.emittente), (T("Seriale"), f.seriale),
                         (T("Validità"), f"{fmt_data(f.valido_dal)} → {fmt_data(f.valido_al)}" if f.valido_dal else ""),
                         (T("Motivo"), f.motivo), (T("Luogo"), f.luogo), (T("Contatto"), f.contatto), (T("Campo PDF"), f.campo)]
                        + [(T("Nota"), n) for n in f.note])

    def _html_doc(self, r):
        return self._kv([(T("Percorso"), r.percorso.replace("\\", "\\\u200b")), (T("Formato"), r.formato),
                         (T("Dimensione"), fmt_size(r.dimensione)),
                         (T("Contiene"), f"{r.nome_contenuto} ({T(r.tipo_contenuto)})" if r.nome_contenuto and r.tipo_contenuto else r.nome_contenuto),
                         (T("Buste annidate"), r.livelli + 1 if r.livelli else ""), ("SHA-256", f"{r.sha256[:32]} {r.sha256[32:]}"),
                         (T("Estrazione"), f"{ETICHETTA_ESTRAZIONE[r.estr_esito]}: {r.estr_dettaglio}" if r.estr_esito else ""),
                         (T("Originale"), T("eliminato dopo l'estrazione") if r.originale_eliminato else "")] + [(T("Nota"), n) for n in r.note])

    def adatta(self, larghezza) -> int:
        self.interno.setFixedWidth(larghezza)
        h = self.interno.layout().totalHeightForWidth(larghezza)
        self.interno.setFixedHeight(h)
        self.setFixedSize(larghezza, h)
        return h


COLONNE_CHI = [("firmatario", T("Firmatario"), 170), ("id", T("Codice fiscale / ID"), 170), ("data", T("Data e ora firma"), 150)]
COLONNE_CERT = [("marca", T("Marca temporale"), 150), ("scad", T("Certificato fino al"), 120), ("ca", T("Certificatore"), 230),
                ("org", T("Organizzazione"), 160)]
COLONNE_VERIFICA = ([("esito", T("Esito"), 135), ("doc", T("Documento"), 230)] + COLONNE_CHI + [("motivo", T("Perché"), 480)]
                    + COLONNE_CERT + [("fmt", T("Formato"), 70)])
COLONNE_ESTRAI = [("esito", T("Estrazione"), 145), ("doc", T("File originale"), 210), ("estratto", T("Estratto come"), 170)] + COLONNE_CHI + \
                 [("verifica", T("Verifica firma"), 105), ("motivo", T("Perché"), 420)] + COLONNE_CERT


class PannelloLotto(QWidget):
    """Scheda Verifica o Estrazione: una tabella unica, filtri compatti, dettaglio espandibile riga per riga."""
    richiesta_estrazione = pyqtSignal(list)
    messaggio = pyqtSignal(str)

    def __init__(self, modalita):
        super().__init__()
        self.modalita = modalita
        self.estrai = modalita == "estrai"
        self.colonne = COLONNE_ESTRAI if self.estrai else COLONNE_VERIFICA
        self.chiavi = [c[0] for c in self.colonne]
        self.risultati: List[RisultatoDoc] = []
        self.filtro, self.ordine, self.ordine_desc = "all", None, False
        self.tutti_aperti = False
        self.lavoro, self.scan = None, None
        self.totale, self.t0 = 0, 0.0
        self._attesa = []
        self._pannelli = {}
        self.dest = IMP["cartella_output"] or ""
        self._timer_f = QTimer(self)
        self._timer_f.setSingleShot(True)
        self._timer_f.setInterval(200)
        self._timer_f.timeout.connect(self.ripopola)
        self._timer_r = QTimer(self)
        self._timer_r.setSingleShot(True)
        self._timer_r.setInterval(120)
        self._timer_r.timeout.connect(self._adatta_pannelli)
        self._costruisci()
        BUS.tema.connect(self.ripopola)

    # ---- costruzione
    def _costruisci(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 12)
        lay.setSpacing(10)
        testa = QHBoxLayout()
        self.ico_testa = QLabel()
        self._ico_nome = "pacco" if self.estrai else "scudo"
        BUS.tema.connect(self._aggiorna_ico)
        self._aggiorna_ico()
        titoli = QVBoxLayout()
        titoli.setSpacing(0)
        titoli.addWidget(etichetta(T("Estrazione documenti") if self.estrai else T("Verifica firme digitali"), "titoloMedio"))
        titoli.addWidget(etichetta(T("Estrae i documenti da .p7m, ASiC e JAdES con il nome pulito e mostra chi ha firmato") if self.estrai
                                   else T("CAdES (.p7m, .p7s), PAdES (.pdf), XAdES (.xml), JAdES (.json), ASiC (.asics, .asice) e fatture elettroniche"), "attenuato"))
        testa.addWidget(self.ico_testa)
        testa.addSpacing(6)
        testa.addLayout(titoli, 1)
        b_file = pulsante(T("Apri file…"), "documento", "primario", T("Scegli uno o più documenti (Ctrl+O)"))
        b_cart = pulsante(T("Apri cartella…"), "cartella", None, T("Scegli una cartella intera (Ctrl+Maiusc+O)"))
        b_file.clicked.connect(self.scegli_file)
        b_cart.clicked.connect(self.scegli_cartella)
        self.b_report = pulsante(T("Report"), "tabella", None,
                                 T("Esporta i risultati in CSV (Excel), HTML o nel rapporto di convalida ETSI, anche firmato"))
        m = QMenu(self)
        m.addAction(T("Esporta CSV…"), lambda: self._salva_report(".csv"))
        m.addAction(T("Esporta HTML…"), lambda: self._salva_report(".html"))
        m.addSeparator()
        m.addAction(T("Rapporto di convalida ETSI (XML)…"), lambda: self._salva_etsi(False))
        m.addAction(T("Rapporto di convalida firmato (XML + PDF)…"), lambda: self._salva_etsi(True))
        self.b_report.setMenu(m)
        self.b_svuota = pulsante(T("Svuota"), "cestino", "pericolo", T("Toglie tutte le righe dalla tabella (i file non vengono toccati)"))
        self.b_svuota.clicked.connect(self.svuota)
        testa.addWidget(b_file)
        testa.addWidget(b_cart)
        if not self.estrai:
            self.b_estrai = pulsante(T("Estrai documenti"), "scarica", suggerimento=T("Estrae i documenti dai file selezionati, o da tutti se non ne selezioni"))
            self.b_estrai.clicked.connect(self._estrai_da_verifica)
            testa.addWidget(self.b_estrai)
        testa.addWidget(self.b_report)
        testa.addWidget(self.b_svuota)
        lay.addLayout(testa)

        if self.estrai:
            opz = QHBoxLayout()
            lbl = etichetta(T("Destinazione:"), "attenuato")
            opz.addWidget(lbl)
            self.lbl_dest = etichetta("", None)
            lbl.setBuddy(self.lbl_dest)
            opz.addWidget(self.lbl_dest)
            b1 = pulsante(T("Scegli cartella…"), "cartella", "piccolo", T("Cartella in cui salvare i documenti estratti"))
            b2 = pulsante(T("Accanto agli originali"), None, "piccolo fantasma", T("Salva ogni documento nella cartella del suo .p7m"))
            b1.clicked.connect(self._scegli_dest)
            b2.clicked.connect(lambda: self._imposta_dest(""))
            opz.addWidget(b1)
            opz.addWidget(b2)
            opz.addStretch()
            self.chk_verifica = QCheckBox(T("Verifica anche le firme"))
            self.chk_verifica.setToolTip(T("Se la togli, l'estrazione è più veloce: restano i dati del firmatario ma senza esito"))
            self.chk_verifica.setFocusPolicy(Qt.FocusPolicy.TabFocus)
            self.chk_verifica.setChecked(bool(IMP["verifica_in_estrazione"]))
            self.chk_verifica.toggled.connect(self._salva_verifica)
            opz.addWidget(self.chk_verifica)
            lay.addLayout(opz)
            self._imposta_dest(self.dest)

        filtri = QHBoxLayout()
        filtri.setSpacing(4)
        self.gruppo = QButtonGroup(self)
        self.gruppo.setExclusive(True)
        self.chip = {}
        voci = ([("all", T("Tutti")), ("ok", T("Estratti")), ("duplicato", T("Già presenti")), ("errore", T("Falliti"))] if self.estrai else
                [("all", T("Tutti")), ("ok", T("Verificati")), ("warn", T("Attenzione")), ("error", T("Non validi")), ("none", T("Senza firma"))])
        self.voci = dict(voci)
        for k, t in voci:
            b = pulsante(f"{t}  0", None, "filtro")
            b.setCheckable(True)
            b.setChecked(k == "all")
            b.clicked.connect(lambda _c=False, kk=k: self._imposta_filtro(kk))
            self.gruppo.addButton(b)
            self.chip[k] = b
            filtri.addWidget(b)
        filtri.addSpacing(10)
        self.cerca = QLineEdit()
        self.cerca.setPlaceholderText(T("Filtra per file, firmatario o codice fiscale…"))
        accessibile(self.cerca, T("Filtra la tabella"), T("Filtra per file, firmatario o codice fiscale (Ctrl+F)"))
        self.cerca.setClearButtonEnabled(True)
        self.cerca.setAcceptDrops(False)
        self.cerca.textChanged.connect(lambda: self._timer_f.start())
        filtri.addWidget(self.cerca, 1)
        b = pulsante(T("Espandi / comprimi"), "espandi", "fantasma", T("Apre o chiude i dettagli di tutte le righe (su una riga: Invio)"))
        b.clicked.connect(self.alterna_tutti)
        filtri.addWidget(b)
        lay.addLayout(filtri)

        self.riga_av = QWidget()
        av = QHBoxLayout(self.riga_av)
        av.setContentsMargins(0, 0, 0, 0)
        self.lbl_stato = etichetta("", "attenuato")
        self.barra = QProgressBar()
        self.barra.setFixedWidth(240)
        accessibile(self.barra, T("Avanzamento"))
        self.b_annulla = pulsante(T("Annulla"), "chiudi", "piccolo pericolo", T("Interrompe l'operazione in corso (Esc)"))
        self.b_annulla.clicked.connect(self.annulla)
        av.addWidget(self.lbl_stato, 1)
        av.addWidget(self.barra)
        av.addWidget(self.b_annulla)
        self.riga_av.hide()
        lay.addWidget(self.riga_av)

        self.pila = QStackedWidget()
        self.zona = ZonaRilascio(T("Trascina qui i .p7m, ASiC o JAdES da estrarre") if self.estrai else T("Trascina qui i documenti firmati"),
                                 T("File o cartelle intere: la tabella si riempie mentre lavoro."))
        self.zona.scegli_file.connect(self.scegli_file)
        self.zona.scegli_cartella.connect(self.scegli_cartella)
        self.pila.addWidget(self.zona)
        self.t = AlberoEsiti()
        accessibile(self.t, T("Risultati"), T("Una riga per firma. Invio o Spazio aprono i dettagli, il tasto Menu apre le azioni."))
        self.t.setColumnCount(len(self.colonne))
        self.t.setHeaderLabels([c[1] for c in self.colonne])
        h = self.t.header()
        h.setStretchLastSection(True)
        h.setSectionsMovable(True)
        h.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        h.setSectionsClickable(True)
        h.setHighlightSections(False)
        h.sectionClicked.connect(self._ordina)
        for i, c in enumerate(self.colonne):
            self.t.setColumnWidth(i, c[2])
        salvate = IMP["colonne_estrai" if self.estrai else "colonne_verifica"]
        if salvate:
            try:
                h.restoreState(QByteArray.fromHex(salvate.encode()))
            except Exception:
                pass
        self.t.setItemDelegate(DelegatoCelle(self.t))
        self.t.setIndentation(22)
        self.t.setUniformRowHeights(False)
        self.t.setAllColumnsShowFocus(True)
        self.t.setExpandsOnDoubleClick(False)
        self.t.setIconSize(QSize(10, 10))
        self.t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.t.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.t.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.t.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.t.customContextMenuRequested.connect(self._menu)
        self.t.itemExpanded.connect(self._su_espansa)
        self.t.itemCollapsed.connect(self._su_chiusa)
        self.t.itemDoubleClicked.connect(lambda it, _c: it.setExpanded(not it.isExpanded()) if it.parent() is None else None)
        self.t.su_resize = lambda: self._timer_r.start()
        self.pila.addWidget(self.t)
        lay.addWidget(self.pila, 1)
        self._aggiorna_azioni()

    def _aggiorna_ico(self):
        self.ico_testa.setPixmap(icona(self._ico_nome, C["ok"], 26).pixmap(30, 30))

    def _salva_verifica(self, v):
        IMP["verifica_in_estrazione"] = bool(v)
        IMP.salva()

    def _imposta_dest(self, c):
        self.dest = c
        self.lbl_dest.setText(c or T("accanto ai file originali"))

    def _scegli_dest(self):
        c = QFileDialog.getExistingDirectory(self, T("Cartella di destinazione"), self.dest or IMP["ultima_cartella"] or "")
        if c:
            self._imposta_dest(c)

    def salva_colonne(self):
        IMP["colonne_estrai" if self.estrai else "colonne_verifica"] = bytes(self.t.header().saveState().toHex()).decode()

    # ---- ingresso dei file
    @property
    def _estensioni(self):
        return ESTENSIONI_ESTRAI if self.estrai else ESTENSIONI_VERIFICA

    def scegli_file(self):
        filtro = T("Buste P7M, ASiC e JAdES (*.p7m *.P7M *.p7m* *.asics *.scs *.asice *.sce *.json *.jws *.jades)") if self.estrai else T("Documenti firmati (*.p7m *.p7s *.pdf *.xml *.p7m* *.asics *.scs *.asice *.sce *.json *.jws *.jades)")
        percorsi, _ = QFileDialog.getOpenFileNames(self, T("Scegli i documenti"), IMP["ultima_cartella"] or "", filtro + ";;" + T("Tutti i file (*)"))
        if percorsi:
            IMP["ultima_cartella"] = os.path.dirname(percorsi[0])
            IMP.salva()
            self.carica(percorsi, [], True)

    def scegli_cartella(self):
        c = QFileDialog.getExistingDirectory(self, T("Scegli una cartella"), IMP["ultima_cartella"] or "")
        if c:
            IMP["ultima_cartella"] = c
            IMP.salva()
            self.carica([], [c], bool(IMP["sottocartelle"]))

    def occupato(self):
        return bool((self.lavoro and self.lavoro.isRunning()) or (self.scan and self.scan.isRunning()))

    def carica(self, files, cartelle, ricorsiva):
        if self.occupato():
            avviso(self, "Attendi", T("C'è già un'operazione in corso in questa scheda."), "warn")
            return
        files = [f for f in files if supportato(os.path.basename(f), self._estensioni) or not self.estrai]
        if cartelle:
            self._attesa = files
            self.scan = Scansione(cartelle, ricorsiva, self._estensioni, self)
            self.scan.avanzamento.connect(lambda p, n: self.lbl_stato.setText(T("Cerco i file… {n} trovati · {cartella}", n=n, cartella=tronca(p, 80))))
            self.scan.fine.connect(self._fine_scansione)
            self.lbl_stato.setText(T("Cerco i file…"))
            self.barra.setRange(0, 0)
            self.riga_av.show()
            self.scan.start()
        else:
            self.avvia(files)

    def _fine_scansione(self, trovati):
        self.barra.setRange(0, 100)
        self.riga_av.hide()
        tutti = list(dict.fromkeys(self._attesa + trovati))
        if not tutti:
            if not self.scan.stop.is_set():
                avviso(self, "Nessun file", T("Nessun documento supportato trovato."), "warn")
            return
        self.avvia(tutti)

    def avvia(self, percorsi):
        gia = {r.percorso for r in self.risultati}
        percorsi = [p for p in percorsi if p not in gia]
        if not percorsi:
            avviso(self, "Nessun file da elaborare", T("I documenti scelti non sono supportati o sono già in tabella."), "warn")
            return
        elimina = False
        if self.estrai and IMP["elimina_originale"]:
            elimina = conferma(self, "Eliminare gli originali?", T("Dopo ogni estrazione riuscita il file firmato originale verrà ELIMINATO "
                                                                   "definitivamente (mai se la firma risulta non valida). Confermi?"))
        self.totale, self.fatti, self.t0 = len(percorsi), 0, time.time()
        self.lavoro = Elaborazione(percorsi, estrai=self.estrai, verifica=(not self.estrai) or self.chk_verifica.isChecked(),
                                   cartella_out=(self.dest or None) if self.estrai else None, elimina=elimina, parent=self)
        self.lavoro.corrente.connect(lambda n: self.lbl_stato.setText(T("In corso: {nome}", nome=tronca(n, 80))))
        self.lavoro.risultato.connect(self._su_risultato)
        self.lavoro.errore.connect(lambda m: avviso(self, "Errore", m, "error"))
        self.lavoro.finished.connect(self._fine)
        self.barra.setRange(0, self.totale)
        self.barra.setValue(0)
        self.barra.setFormat(f"%v / {self.totale}")
        self.riga_av.show()
        self.b_annulla.setEnabled(True)
        self.pila.setCurrentWidget(self.t)
        self._aggiorna_azioni()
        self.lavoro.start()

    def annulla(self):
        if self.scan and self.scan.isRunning():
            self.scan.stop.set()
        if self.lavoro and self.lavoro.isRunning():
            self.lavoro.stop.set()
        self.b_annulla.setEnabled(False)

    def ferma_e_attendi(self):
        for w in (self.scan, self.lavoro):
            if w and w.isRunning():
                w.stop.set()
                w.wait(4000)

    def _su_risultato(self, ris):
        self.risultati.append(ris)
        self.fatti += 1
        self.barra.setValue(self.fatti)
        self._aggiorna_conteggi()
        if self.ordine is None:
            if self._passa_filtro(ris):
                self._aggiungi_righe(ris)
        else:
            self._timer_f.start()

    def _fine(self):
        trascorso = time.time() - self.t0
        annullato = self.lavoro.stop.is_set()
        self.riga_av.hide()
        self._aggiorna_azioni()
        self.ripopola()
        testo = T("Annullato: {n} documenti in {s} s") if annullato else T("Completato: {n} documenti in {s} s")
        self.messaggio.emit(testo.format(n=self.fatti, s=f"{trascorso:.1f}"))
        self.barra.setAccessibleName(testo.format(n=self.fatti, s=f"{trascorso:.1f}"))
        if len(self.risultati) == 1 and self.t.topLevelItemCount():
            self.t.topLevelItem(0).setExpanded(True)

    def svuota(self):
        if self.occupato():
            return
        self.risultati = []
        self.ripopola()
        self._aggiorna_conteggi()
        self._aggiorna_azioni()

    def _aggiorna_azioni(self):
        attivo = bool(self.risultati) and not self.occupato()
        self.b_report.setEnabled(attivo)
        self.b_svuota.setEnabled(attivo)
        if not self.estrai:
            self.b_estrai.setEnabled(attivo and any(r.estraibile and not r.errore for r in self.risultati))
        self.pila.setCurrentWidget(self.t if (self.risultati or self.occupato()) else self.zona)

    # ---- filtri / ordinamento
    def _chiave_filtro(self, r):
        if self.estrai:
            return "errore" if r.estr_esito == "permessi" else r.estr_esito
        return r.stato

    def _aggiorna_conteggi(self):
        n = {k: 0 for k in self.chip}
        n["all"] = len(self.risultati)
        for r in self.risultati:
            k = self._chiave_filtro(r)
            if k in n:
                n[k] += 1
        for k, b in self.chip.items():
            b.setText(f"{self.voci[k]}  {n[k]}")

    def _imposta_filtro(self, k):
        self.filtro = k
        self.ripopola()

    def _passa_filtro(self, r):
        if self.filtro != "all" and self._chiave_filtro(r) != self.filtro:
            return False
        q = self.cerca.text().strip().lower()
        if q:
            mucchio = (r.nome + " " + r.nome_contenuto + " " + " ".join(f"{f.firmatario} {f.identificativo} {f.organizzazione}" for f in r.firme)).lower()
            return q in mucchio
        return True

    def _ordina(self, indice):
        chiave = self.chiavi[indice]
        if self.ordine == chiave:
            self.ordine_desc = not self.ordine_desc
        else:
            self.ordine, self.ordine_desc = chiave, False
        h = self.t.header()
        h.setSortIndicatorShown(True)
        h.setSortIndicator(indice, Qt.SortOrder.DescendingOrder if self.ordine_desc else Qt.SortOrder.AscendingOrder)
        self.ripopola()

    def _valore_ordine(self, r):
        f = r.firme[0] if r.firme else None
        k = self.ordine

        def ts(d):
            try:
                return d.timestamp() if d else 0
            except Exception:
                return 0
        if k == "esito":
            return (r.estr_esito if self.estrai else -ORDINE_STATO[r.stato])
        if k == "doc":
            return r.nome.lower()
        if k == "estratto":
            return os.path.basename(r.estr_dettaglio).lower()
        if k == "fmt":
            return r.formato
        if k == "verifica":
            return ORDINE_STATO[r.stato]
        if k == "motivo":
            return (f.esito if f else r.esito).lower()
        if f is None:
            return 0 if k in ("data", "marca", "scad") else ""
        return {"firmatario": f.firmatario.lower(), "id": f.identificativo, "org": f.organizzazione.lower(), "data": ts(f.data_firma),
                "marca": ts(f.marca_temporale), "scad": ts(f.valido_al), "ca": f.emittente.lower()}[k]

    # ---- righe
    def ripopola(self):
        aperti = set()
        for i in range(self.t.topLevelItemCount()):
            it = self.t.topLevelItem(i)
            if it.isExpanded():
                aperti.add(self._id_riga(it))
        for _f, p in self._pannelli.values():
            p.hide()
        self._pannelli.clear()
        self.t.setUpdatesEnabled(False)
        self.t.clear()
        lista = [r for r in self.risultati if self._passa_filtro(r)]
        if self.ordine:
            lista.sort(key=self._valore_ordine, reverse=self.ordine_desc)
        for r in lista:
            self._aggiungi_righe(r, aperti)
        self.t.setUpdatesEnabled(True)
        self._aggiorna_azioni()

    @staticmethod
    def _id_riga(it):
        r, f = it.data(0, Qt.ItemDataRole.UserRole)
        return (r.percorso, id(f))

    @staticmethod
    def _breve(d):
        return dt_locale(d).strftime(FORMATO_DATA + " %H:%M:%S")

    def _testi(self, r, f, primo):
        v = {"doc": r.nome if primo else "↳", "fmt": r.formato if primo else "", "motivo": (f.esito if f else r.esito)}
        if f is not None:
            v.update(firmatario=(f.firmatario + (" (" + T("controfirma") + ")" if f.tipo == "Controfirma" else "")), org=f.organizzazione,
                     id=re.sub(r"^TINIT-", "", f.identificativo), ca=f.emittente,
                     data=self._breve(f.data_firma) if f.data_firma else T("non presente"),
                     marca=(self._breve(f.marca_temporale) if f.marca_temporale else "—"), scad=fmt_data(f.valido_al) if f.valido_al else "")
        if self.estrai:
            if primo:
                v["estratto"] = os.path.basename(r.estr_dettaglio) if r.estr_esito in ("ok", "duplicato") else ""
            v["esito"] = ETICHETTA_ESTRAZIONE[r.estr_esito] if primo else ""
            v["verifica"] = etichetta_firma(f) if f else etichetta_doc(r)
            if r.estr_esito in ("errore", "permessi") and primo:
                v["motivo"] = r.estr_dettaglio
        else:
            v["esito"] = etichetta_firma(f) if f else etichetta_doc(r)
        return v

    def _colore_esito(self, r, f, primo):
        if self.estrai:
            if not primo:
                return None
            return {"ok": C["ok"], "duplicato": C["info"]}.get(r.estr_esito, C["error"])
        return C[f.stato if f else r.stato]

    def _aggiungi_righe(self, r, aperti=()):
        for i, f in enumerate(r.firme or [None]):
            primo = i == 0
            it = QTreeWidgetItem()
            it.setData(0, Qt.ItemDataRole.UserRole, (r, f))
            testi = self._testi(r, f, primo)
            for c, k in enumerate(self.chiavi):
                t = testi.get(k, "")
                it.setText(c, t)
                if t and k in ("doc", "motivo", "firmatario", "ca", "org", "estratto"):
                    it.setToolTip(c, r.percorso if k == "doc" else (r.estr_dettaglio if k == "estratto" else t))
            colore = self._colore_esito(r, f, primo)
            if colore:
                it.setIcon(0, pallino(colore))
                it.setForeground(0, QColor(colore))
            if "verifica" in self.chiavi:
                it.setForeground(self.chiavi.index("verifica"), QColor(C[f.stato if f else r.stato]))
            if not primo:
                it.setForeground(1, QColor(C["tenue"]))
                it.setData(1, Qt.ItemDataRole.AccessibleTextRole, T("altra firma dello stesso documento"))
            self.t.addTopLevelItem(it)
            figlio = QTreeWidgetItem(it)
            figlio.setFlags(Qt.ItemFlag.ItemIsEnabled)
            figlio.setFirstColumnSpanned(True)
            if (r.percorso, id(f)) in aperti or (self.tutti_aperti and self.t.topLevelItemCount() <= 300):
                it.setExpanded(True)

    def _larghezza_dettaglio(self):
        return max(self.t.viewport().width() - self.t.indentation() - 8, 620)

    def _su_espansa(self, it):
        if it.parent() is not None or it.childCount() == 0:
            return
        r, f = it.data(0, Qt.ItemDataRole.UserRole)
        figlio = it.child(0)
        p = PannelloDettaglio(r, f, self)
        figlio.setSizeHint(0, QSize(0, p.adatta(self._larghezza_dettaglio())))
        self.t.setItemWidget(figlio, 0, p)
        self._pannelli[id(figlio)] = (figlio, p)

    def _su_chiusa(self, it):
        if it.parent() is None and it.childCount():
            figlio = it.child(0)
            w = self.t.itemWidget(figlio, 0)
            if w is not None:
                w.hide()             # deleteLater agisce solo al giro dopo: intanto non deve restare visibile
            self.t.removeItemWidget(figlio, 0)
            self._pannelli.pop(id(figlio), None)

    def _adatta_pannelli(self):
        l = self._larghezza_dettaglio()
        for figlio, p in self._pannelli.values():
            figlio.setSizeHint(0, QSize(0, p.adatta(l)))

    def alterna_tutti(self):
        self.tutti_aperti = not self.tutti_aperti
        n = min(self.t.topLevelItemCount(), 300) if self.tutti_aperti else self.t.topLevelItemCount()
        for i in range(n):
            self.t.topLevelItem(i).setExpanded(self.tutti_aperti)
        if self.tutti_aperti and self.t.topLevelItemCount() > 300:
            self.messaggio.emit(T("Espanse le prime 300 righe"))

    def _selezionati(self):
        visti, out = set(), []
        for it in self.t.selectedItems():
            if it.parent() is None:
                r, _f = it.data(0, Qt.ItemDataRole.UserRole)
                if r.percorso not in visti:
                    visti.add(r.percorso)
                    out.append(r)
        return out

    def _menu(self, pos):
        it = self.t.itemAt(pos)
        if it is None:                     # da tastiera (tasto Menu, Maiusc+F10): la riga corrente
            it = self.t.currentItem()
            if it is not None:
                pos = self.t.visualItemRect(it).center()
        if it is None or it.parent() is not None:
            return
        r, f = it.data(0, Qt.ItemDataRole.UserRole)
        m = QMenu(self)
        m.addAction(T("Mostra dettagli"), lambda: it.setExpanded(True))
        m.addAction(T("Apri documento"), lambda: self.apri(r))
        m.addAction(T("Mostra nella cartella"), lambda: mostra_in_cartella(r.percorso))
        if r.estraibile and not r.errore:
            m.addAction(T("Estrai…"), lambda: self.estrai_singolo(r))
        m.addSeparator()
        if f is not None and f.cert_der:
            m.addAction(T("Certificato…"), lambda: DialogoCertificato(self, f).exec())
            m.addAction(T("Copia impronta del certificato"), lambda: self.copia(hashlib.sha256(f.cert_der).hexdigest().upper()))
        if f is not None:
            m.addAction(T("Copia firmatario"), lambda: self.copia(f.firmatario))
        m.addAction(T("Copia report"), lambda: self.copia(report_testuale(r), T("Report copiato negli appunti")))
        m.exec(self.t.viewport().mapToGlobal(pos))

    # ---- azioni
    def copia(self, testo, msg=None):
        QApplication.clipboard().setText(testo)
        self.messaggio.emit(msg or T("Copiato negli appunti"))

    def apri(self, r: RisultatoDoc):
        try:
            if r.estraibile and not r.errore and not (r.estr_esito in ("ok", "duplicato") and r.originale_eliminato):
                documenti = documenti_contenuti(r.percorso)
                if len(documenti) > 1:                 # piu' documenti: si apre la cartella, poi sceglie chi usa il programma
                    apri_con_sistema(salva_documenti(documenti, tempfile.mkdtemp(prefix="p7m_"), r.percorso)[1])
                    return
                dati = documenti[0][1]
                tmp = os.path.join(tempfile.gettempdir(), f"p7m_{r.sha256[:8]}_{r.nome_contenuto or T('documento')}")
                if not self._conferma_apertura(tmp):
                    return
                with open(tmp, 'wb') as f:
                    f.write(dati)
                apri_con_sistema(tmp)
            elif r.estr_esito in ("ok", "duplicato"):
                if self._conferma_apertura(r.estr_dettaglio):
                    apri_con_sistema(r.estr_dettaglio)
            else:
                apri_con_sistema(r.percorso)
        except Exception as e:
            avviso(self, "Errore", T("Impossibile aprire il file: {errore}", errore=e), "error")

    def _conferma_apertura(self, percorso: str) -> bool:
        if not e_pericoloso(percorso):
            return True
        si, no = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No
        return QMessageBox.warning(self, T("Contenuto potenzialmente pericoloso"),
                                   T("«{nome}» può eseguire codice sul tuo computer. Lo apro comunque?", nome=os.path.basename(percorso)),
                                   si | no, no) == si

    def estrai_singolo(self, r: RisultatoDoc):
        if r.formato.startswith("ASiC") and not r.nome_contenuto:          # piu' documenti: si sceglie la cartella
            c = QFileDialog.getExistingDirectory(self, T("Dove salvo i documenti estratti?"), os.path.dirname(r.percorso))
            if c:
                esito, dettaglio = estrai_p7m_su_disco(r.percorso, c)
                if esito in ("ok", "duplicato"):
                    self.messaggio.emit(T("Documenti estratti in {cartella}", cartella=dettaglio))
                else:
                    avviso(self, "Errore", T("Estrazione non riuscita: {errore}", errore=dettaglio), "error")
            return
        iniziale = os.path.join(os.path.dirname(r.percorso), r.nome_contenuto or pulisci_nome_file_globale(r.nome))
        p, _ = QFileDialog.getSaveFileName(self, T("Salva documento estratto"), iniziale)
        if not p:
            return
        try:
            if os.path.exists(p) and os.path.samefile(p, r.percorso):
                raise ValueError(T("la destinazione è il file firmato originale: scegli un altro nome"))
            dati = documenti_contenuti(r.percorso)[0][1]      # prima si legge, poi si scrive: un errore non tocca la destinazione
            tmp = p + ".part"
            try:
                with open(tmp, 'wb') as f:
                    f.write(dati)
                os.replace(tmp, p)
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
            self.messaggio.emit(T("Documento estratto"))
        except PermissionError:
            avviso(self, "Errore permessi", T("Non hai i permessi per scrivere in questa posizione."), "error")
        except Exception as e:
            avviso(self, "Errore", T("Estrazione non riuscita: {errore}", errore=e), "error")

    def _estrai_da_verifica(self):
        lista = [r.percorso for r in (self._selezionati() or self.risultati) if r.estraibile and not r.errore]
        if lista:
            self.richiesta_estrazione.emit(lista)

    def _salva_report(self, ext):
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filtro = T("CSV (Excel) (*.csv)") if ext == ".csv" else T("Pagina HTML (*.html)")
        nome_modo = T("estrazione") if self.estrai else T("verifica")
        p, _ = QFileDialog.getSaveFileName(self, T("Salva report"), f"Report_{nome_modo}_{ts}{ext}", filtro)
        if not p:
            return
        try:
            (esporta_csv if ext == ".csv" else esporta_html)(self.risultati, p)
            self.messaggio.emit(T("Report salvato"))
            if ext == ".html":
                apri_con_sistema(p)
        except PermissionError:
            avviso(self, "Errore permessi", T("Non hai i permessi per scrivere in questa posizione."), "error")
        except Exception as e:
            avviso(self, "Errore", T("Salvataggio non riuscito: {errore}", errore=e), "error")


    def _salva_etsi(self, firmato: bool):
        if not firme_convalidate(self.risultati):
            avviso(self, "Rapporto di convalida", T("Nessuna firma convalidata: verifica prima i documenti."), "info")
            return
        credenziali = None
        if firmato:
            d = DialogoFirmaRapporto(self)
            if d.exec() != QDialog.DialogCode.Accepted:
                return
            credenziali = d.credenziali
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        p, _ = QFileDialog.getSaveFileName(self, T("Salva rapporto di convalida"), f"Rapporto_convalida_{ts}.xml",
                                           T("Rapporto ETSI TS 119 102-2 (*.xml)"))
        if not p:
            return
        if not p.lower().endswith(".xml"):
            p += ".xml"
        try:
            firma = carica_pkcs12(*credenziali) if credenziali else None
            with open(p, "wb") as f:
                f.write(rapporto_etsi(self.risultati, firma))
            salvati = [p]
            if credenziali:
                pdf = os.path.splitext(p)[0] + ".pdf"
                with open(pdf, "wb") as f:
                    f.write(firma_pdf_pkcs12(pdf_da_html(html_rapporto(self.risultati)), *credenziali))
                salvati.append(pdf)
            self.messaggio.emit(T("Rapporto di convalida salvato"))
            mostra_in_cartella(p)
            if credenziali:
                avviso(self, "Rapporto di convalida", T("Rapporto firmato salvato:\n{file}\n\nLa firma è la tua (convalida tecnica), "
                                                        "non quella di un prestatore qualificato.", file="\n".join(salvati)), "info")
        except PermissionError:
            avviso(self, "Errore permessi", T("Non hai i permessi per scrivere in questa posizione."), "error")
        except Exception as e:
            log_errore("rapporto ETSI\n" + traceback.format_exc())
            avviso(self, "Errore", T("Salvataggio non riuscito: {errore}", errore=e), "error")


class DialogoFirmaRapporto(QDialog):
    """Certificato con cui firmare il rapporto: file PKCS#12 (.p12 / .pfx) e sua password (mai salvata)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(T("Firma del rapporto di convalida"))
        self.setMinimumWidth(560)
        self.credenziali = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(etichetta(T("Firma del rapporto di convalida"), "titoloMedio"))
        lay.addWidget(etichetta(T("Il rapporto XML (ETSI TS 119 102-2) riceve una firma XAdES e la sua versione PDF una firma PAdES, "
                                  "con il certificato del file scelto. Chiunque potrà verificare che il rapporto non è stato "
                                  "modificato. È la tua firma: il rapporto resta una convalida tecnica, non quella di un "
                                  "servizio qualificato (art. 33 eIDAS)."), "attenuato", True))
        r = QHBoxLayout()
        self.file = QLineEdit(IMP["p12_rapporto"])
        self.file.setPlaceholderText(T("File del certificato (.p12 / .pfx)"))
        accessibile(self.file, T("File del certificato (.p12 / .pfx)"))
        b = pulsante(T("Sfoglia…"), "cartella", None, nome_accessibile=T("Sfoglia file del certificato"))
        b.clicked.connect(self._sfoglia)
        r.addWidget(self.file, 1)
        r.addWidget(b)
        lay.addLayout(r)
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText(T("Password del file (non viene salvata)"))
        accessibile(self.password, T("Password del file del certificato"), T("Non viene salvata"))
        lay.addWidget(self.password)
        self.errore = etichetta("", None, True)
        self.errore.setStyleSheet(f"color:{C['error']}")
        lay.addWidget(self.errore)
        riga = QHBoxLayout()
        riga.addStretch()
        ann = pulsante(T("Annulla"), None, "fantasma")
        ann.clicked.connect(self.reject)
        ok = pulsante(T("Firma e salva…"), "certificato", "primario")
        ok.setAutoDefault(True)
        ok.setDefault(True)
        ok.clicked.connect(self._conferma)
        riga.addWidget(ann)
        riga.addWidget(ok)
        lay.addLayout(riga)
        (self.password if self.file.text() else self.file).setFocus()

    def _sfoglia(self):
        p, _ = QFileDialog.getOpenFileName(self, T("File del certificato"), os.path.dirname(self.file.text()),
                                           T("Certificato con chiave privata (*.p12 *.pfx)"))
        if p:
            self.file.setText(p)
            self.password.setFocus()

    def _conferma(self):
        percorso, password = self.file.text().strip(), self.password.text()
        try:
            chiave, cert, _altri = carica_pkcs12(percorso, password)
        except FileNotFoundError:
            self.errore.setText(T("File non trovato."))
            return
        except Exception as e:
            self.errore.setText(str(e))
            return
        IMP["p12_rapporto"] = percorso
        IMP.salva()
        self.credenziali = (percorso, password)
        self.accept()


# ============================================================ UI: SCHERMATA INIZIO
class CartaAzione(QFrame):
    def __init__(self, nome_icona, titolo, formato, passi, bottoni):
        super().__init__()
        self.setObjectName("carta")
        self.nome_icona, self.passi = nome_icona, passi
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(8)
        testa = QHBoxLayout()
        self.ico = QLabel()
        testa.addWidget(self.ico)
        testa.addSpacing(4)
        testa.addWidget(etichetta(titolo, "titoloMedio"), 1)
        accessibile(self, titolo, formato + ". " + " ".join(f"{i}. {p}" for i, p in enumerate(passi, 1)))
        self.fmt = etichetta(formato, None, True)
        self.istr = QLabel()
        self.istr.setWordWrap(True)
        self.istr.setTextFormat(Qt.TextFormat.RichText)
        lay.addLayout(testa)
        lay.addWidget(self.fmt)
        lay.addWidget(self.istr, 1)
        riga = QHBoxLayout()
        for t, ic, fn in bottoni:
            b = pulsante(t, ic, "piccolo", nome_accessibile=f"{t.replace('…', '')} · {titolo}")
            b.clicked.connect(fn)
            riga.addWidget(b)
        riga.addStretch()
        lay.addLayout(riga)
        BUS.tema.connect(self.aggiorna)
        self.aggiorna()

    def aggiorna(self):
        self.ico.setPixmap(icona(self.nome_icona, C["accento"], 22).pixmap(26, 26))
        self.fmt.setStyleSheet(f"color:{C['accento_chiaro']};font-weight:600;font-size:12px")
        righe = "".join(f"<tr><td style='color:{C['accento']};font-weight:700;padding:0 8px 4px 0'>{i}</td>"
                        f"<td style='color:{C['attenuato']};padding:0 0 4px 0'>{html.escape(t)}</td></tr>" for i, t in enumerate(self.passi, 1))
        self.istr.setText(f"<table cellspacing='0' cellpadding='0'>{righe}</table>")


class SchedaInizio(QScrollArea):
    def __init__(self, app):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        contenuto = QWidget()
        contenuto.setObjectName("sfondo")
        self.setWidget(contenuto)
        esterno = QHBoxLayout(contenuto)
        esterno.setContentsMargins(24, 22, 24, 26)
        colonna = QWidget()
        colonna.setMaximumWidth(1120)
        esterno.addStretch()
        esterno.addWidget(colonna, 100)
        esterno.addStretch()
        lay = QVBoxLayout(colonna)
        lay.setSpacing(16)
        lay.addWidget(etichetta(T("Benvenuto"), "titolo"))
        lay.addWidget(etichetta(T("Verifica le firme digitali ed estrai i documenti dalle buste .p7m, uno alla volta o a migliaia. "
                                  "I file restano sul tuo computer."), "sottotitolo", True))
        zona = ZonaRilascio(T("Trascina qui i documenti firmati"),
                            T("File o cartelle: .p7m, .p7s, PDF firmati, XML, fatture elettroniche, ASiC e JAdES. Poi scegli se verificare o estrarre."))
        zona.scegli_file.connect(app.scegli_file_inizio)
        zona.scegli_cartella.connect(app.scegli_cartella_inizio)
        lay.addWidget(zona)
        lay.addSpacing(4)
        lay.addWidget(etichetta(T("COSA VUOI FARE?"), "etichetta"))
        v, e = app.verifica, app.estrazione
        carte = [
            ("scudo", T("Verifica firme"), ".p7m · .p7s · .pdf · .xml · .asice · .json",
             [T("Scegli i file o un'intera cartella."), T("Integrità, catena, revoca, marca temporale e qualificazione eIDAS per ogni firma."),
              T("Espandi una riga per sapere il perché dell'esito.")],
             [(T("File…"), "documento", lambda: (app.vai(v), v.scegli_file())), (T("Cartella…"), "cartella", lambda: (app.vai(v), v.scegli_cartella()))]),
            ("pacco", T("Estrai documenti"), T("Buste .p7m (anche annidate o in base64), ASiC e JAdES"),
             [T("Scegli i .p7m o una cartella."), T("Ogni documento esce con il nome pulito: niente più «.pdf (1) (1).p7m»."),
              T("In tabella vedi chi ha firmato e l'esito della verifica.")],
             [(T("File…"), "documento", lambda: (app.vai(e), e.scegli_file())), (T("Cartella…"), "cartella", lambda: (app.vai(e), e.scegli_cartella()))]),
            ("fattura", T("Fatture elettroniche"), T("FatturaPA .xml e .xml.p7m"),
             [T("Apri la fattura nella verifica."), T("Espandi la riga e premi «Fattura»."), T("Cedente, numero, data e importo in un colpo d'occhio.")],
             [(T("Apri fattura…"), "documento", lambda: (app.vai(v), v.scegli_file()))]),
            ("certificato", T("Certificati e fiducia"), T("Trusted List AgID firmata · LOTL UE · archivio di sistema"),
             [T("La Trusted List si aggiorna a ogni avvio e se ne verifica la firma."), T("Dal dettaglio apri o esporti ogni certificato."),
              T("Le CA private si aggiungono nelle Impostazioni.")],
             [(T("Impostazioni"), "ingranaggio", lambda: app.vai(app.impostazioni))]),
        ]
        griglia = QGridLayout()
        griglia.setSpacing(12)
        for i, (ic, t, f, p, b) in enumerate(carte):
            griglia.addWidget(CartaAzione(ic, t, f, p, b), i // 2, i % 2)
        lay.addLayout(griglia)
        lay.addStretch()


# ============================================================ UI: SCHEDA IMPOSTAZIONI
class SchedaImpostazioni(QScrollArea):
    TEMI = {T("Sistema"): "System", T("Chiaro"): "Light", T("Scuro"): "Dark"}
    LINGUE = {T("Automatica (come il sistema)"): "auto", "Italiano": "it", "English": "en"}
    cambiate = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        cont = QWidget()
        cont.setObjectName("sfondo")
        self.setWidget(cont)
        est = QHBoxLayout(cont)
        est.setContentsMargins(24, 22, 24, 26)
        col = QWidget()
        col.setMaximumWidth(820)
        est.addStretch()
        est.addWidget(col, 100)
        est.addStretch()
        self.lay = QVBoxLayout(col)
        self.lay.setSpacing(10)
        self.lay.addWidget(etichetta(T("Impostazioni"), "titolo"))
        self.lay.addWidget(etichetta(T("Le modifiche si salvano da sole."), "attenuato"))

        self._sezione(T("ASPETTO"))
        self.tema = QComboBox()
        self.tema.addItems(self.TEMI)
        inv = {v: k for k, v in self.TEMI.items()}
        self.tema.setCurrentText(inv.get(IMP["tema"], T("Sistema")))
        self.tema.currentTextChanged.connect(self._cambia_tema)
        self._riga(T("Tema"), self.tema)
        self.lingua = QComboBox()
        self.lingua.addItems(self.LINGUE)
        inv = {v: k for k, v in self.LINGUE.items()}
        self.lingua.setCurrentText(inv.get(IMP["lingua"], T("Automatica (come il sistema)")))
        self.lingua.currentTextChanged.connect(self._cambia_lingua)
        self._riga(T("Lingua"), self.lingua, T("La nuova lingua si applica al prossimo avvio."))
        self._opzione("animazioni", T("Animazioni"), T("Animazione della zona di rilascio. Resta comunque spenta se in Windows sono "
                                                       "disattivati gli effetti di animazione."))

        self._sezione(T("VERIFICA"))
        self._opzione("revoca", T("Controllo revoca OCSP / CRL"), T("Interroga online lo stato dei certificati. Se i server non rispondono "
                                                                    "l'esito diventa «Attenzione» e il motivo è indicato."))
        self._opzione("valida_data_firma", T("Valuta i certificati scaduti alla data di firma dichiarata"),
                      T("Senza marca temporale il risultato resta «Attenzione»: la data dichiarata non è opponibile."))
        self._opzione("convalida_rigorosa", T("Convalida rigorosa (ETSI EN 319 102-1)"),
                      T("«Verificato» solo se la convalida ETSI dà TOTAL-PASSED: per esempio, se la revoca non si può accertare "
                        "o è disattivata, l'esito è «Attenzione». Vale dalla verifica successiva."))
        self.conc = QComboBox()
        self.conc.addItems([str(n) for n in range(1, 9)])
        self.conc.setCurrentText(str(int(IMP["concorrenza"])))
        self.conc.currentTextChanged.connect(lambda v: self._salva("concorrenza", int(v)))
        self._riga(T("File elaborati in parallelo"), self.conc)

        self._sezione(T("ESTRAZIONE"))
        self._opzione("estrai_annidati", T("Apri le buste annidate"),
                      T("Se un .p7m contiene un altro .p7m (doppia firma) estrae direttamente il documento finale."))
        self._opzione("elimina_originale", T("Elimina il file firmato dopo l'estrazione riuscita"),
                      T("Viene chiesta conferma a ogni lotto. Gli originali con firma non valida non vengono mai eliminati."))
        self._opzione("sottocartelle", T("Includi le sottocartelle quando scegli una cartella"), "")
        r = QHBoxLayout()
        self.out = QLineEdit(IMP["cartella_output"])
        self.out.setPlaceholderText(T("Vuoto = accanto ai file originali"))
        accessibile(self.out, T("Cartella di destinazione predefinita"), T("Vuoto = accanto ai file originali"))
        self.out.editingFinished.connect(lambda: self._salva("cartella_output", self.out.text().strip()))
        b = pulsante(T("Sfoglia…"), "cartella", None, nome_accessibile=T("Sfoglia cartella di destinazione"))
        b.clicked.connect(self._sfoglia)
        r.addWidget(self.out, 1)
        r.addWidget(b)
        self._blocco(T("Cartella di destinazione predefinita"), r)

        self._sezione(T("RADICI ATTENDIBILI"))
        r = QHBoxLayout()
        self.lbl_radici = etichetta("", "attenuato", True)
        self.lbl_radici.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard)
        self.lbl_radici.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.lbl_radici.setProperty("leggibile", True)
        ba = pulsante(T("Aggiungi CA…"), "certificato", None, T("Aggiunge certificati di CA private (.cer, .crt, .pem, .der) alle radici attendibili"))
        br = pulsante(T("Rimuovi aggiunte"), None, "pericolo", T("Toglie tutte le CA aggiunte da te"))
        bt = pulsante(T("Aggiorna Trusted List"), "aggiorna", None, T("Scarica di nuovo la Trusted List AgID e la LOTL europea"))
        ba.clicked.connect(self._aggiungi)
        br.clicked.connect(self._azzera)
        bt.clicked.connect(self._aggiorna_tsl)
        r.addWidget(ba)
        r.addWidget(br)
        r.addWidget(bt)
        r.addStretch()
        self._blocco("", r, self.lbl_radici)

        self._sezione(T("AGGIORNAMENTI"))
        self._opzione("aggiornamenti_auto", T("Controlla gli aggiornamenti all'avvio"),
                      T("Al massimo una volta al giorno chiede a GitHub qual è l'ultima versione pubblicata. "
                        "Non invia documenti né dati personali."))
        r = QHBoxLayout()
        self.lbl_agg = etichetta(T("Versione installata: {versione}.", versione=APP_VERSION), "attenuato", True)
        self.lbl_agg.setProperty("leggibile", True)
        self.b_agg = pulsante(T("Controlla ora"), "aggiorna", None, T("Cerca subito una nuova versione di P7MReader"))
        r.addWidget(self.b_agg)
        r.addStretch()
        self._blocco("", r, self.lbl_agg)
        self.lay.addStretch()
        BUS.tsl.connect(self.aggiorna_radici)
        self.aggiorna_radici()

    def _sezione(self, t):
        self.lay.addSpacing(8)
        self.lay.addWidget(etichetta(t, "etichetta"))

    def _carta(self):
        f = QFrame()
        f.setObjectName("pannello")
        self.lay.addWidget(f)
        return f

    def _riga(self, testo, w, nota=""):
        carta = self._carta()
        esterno = QVBoxLayout(carta)
        esterno.setContentsMargins(14, 10, 14, 10)
        esterno.setSpacing(2)
        l = QHBoxLayout()
        lbl = etichetta(testo)
        lbl.setBuddy(w)
        accessibile(w, testo, nota)
        l.addWidget(lbl, 1)
        l.addWidget(w)
        esterno.addLayout(l)
        if nota:
            esterno.addWidget(etichetta(nota, "attenuato", True))

    def _opzione(self, chiave, titolo, descr):
        l = QVBoxLayout(self._carta())
        l.setContentsMargins(14, 10, 14, 10)
        l.setSpacing(2)
        c = QCheckBox(titolo)
        c.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        if descr:
            c.setAccessibleDescription(descr)
        c.setChecked(bool(IMP[chiave]))
        c.toggled.connect(lambda v, k=chiave: self._salva(k, bool(v)))
        l.addWidget(c)
        if descr:
            l.addWidget(etichetta(descr, "attenuato", True))

    def _blocco(self, titolo, riga, extra=None):
        l = QVBoxLayout(self._carta())
        l.setContentsMargins(14, 10, 14, 10)
        if titolo:
            l.addWidget(etichetta(titolo))
        if extra is not None:
            l.addWidget(extra)
        l.addLayout(riga)

    def _salva(self, k, v):
        IMP[k] = v
        IMP.salva()
        ARCHIVIO.cache_validazione.clear()
        if k == "animazioni":
            BUS.animazioni.emit()
        self.cambiate.emit()

    def _cambia_lingua(self, t):
        IMP["lingua"] = self.LINGUE[t]
        IMP.salva()
        avviso(self, "Lingua", T("La nuova lingua si applica al prossimo avvio di P7MReader."), "info")

    def _cambia_tema(self, t):
        IMP["tema"] = self.TEMI[t]
        IMP.salva()
        applica_tema()

    def _sfoglia(self):
        c = QFileDialog.getExistingDirectory(self, T("Cartella di destinazione"), self.out.text())
        if c:
            self.out.setText(c)
            self._salva("cartella_output", c)

    def aggiorna_radici(self):
        testo = "\n".join(x for x in (
            T("{n} radici attendibili, di cui {m} file di CA aggiunti da te.", n=len(ARCHIVIO.radici), m=len(IMP['radici_extra'])),
            ARCHIVIO.tsl_descrizione or T("Trusted List AgID non disponibile"), ARCHIVIO.tsl_dettaglio) if x)
        self.lbl_radici.setText(testo)
        self.lbl_radici.setAccessibleName(testo)

    def _aggiungi(self):
        percorsi, _ = QFileDialog.getOpenFileNames(self, T("Certificati CA"), "", T("Certificati (*.cer *.crt *.pem *.der)"))
        extra = list(IMP["radici_extra"])
        for p in percorsi:
            try:
                ArchivioFiducia._carica_file(p)
                if p not in extra:
                    extra.append(p)
            except Exception:
                avviso(self, "File non valido", T("{nome} non è un certificato X.509 valido.", nome=os.path.basename(p)), "error")
        if extra != IMP["radici_extra"]:
            IMP["radici_extra"] = extra
            IMP.salva()
            ARCHIVIO.ricarica()
            self.aggiorna_radici()
            self.cambiate.emit()

    def _azzera(self):
        if IMP["radici_extra"]:
            IMP["radici_extra"] = []
            IMP.salva()
            ARCHIVIO.ricarica()
            self.aggiorna_radici()
            self.cambiate.emit()

    def _aggiorna_tsl(self):
        scarica_tsl_in_sottofondo()

    def stato_aggiornamenti(self, testo):
        testo = T("Versione installata: {versione}.", versione=APP_VERSION) + " " + testo
        self.lbl_agg.setText(testo)
        self.lbl_agg.setAccessibleName(testo)


def scarica_tsl_in_sottofondo():
    def lavoro():
        try:
            ARCHIVIO.ricarica(True)
            BUS.tsl.emit()
        except Exception:                # rete assente o finestra gia' chiusa: si resta sulla copia locale
            log_errore(traceback.format_exc())
    threading.Thread(target=lavoro, daemon=True).start()


# ============================================================ AGGIORNAMENTI
# Ultima release pubblicata su GitHub -> pacchetto adatto a questo sistema -> SHA-256 confrontato con SHA256SUMS.txt
# della stessa release -> sostituzione del programma e riavvio. Dove non si puo' sostituire (sorgente, cartella senza
# permessi di scrittura, app aperta dal DMG) il pacchetto si scarica soltanto e viene mostrato nella cartella.
REPO_GITHUB = "KonjikiNoYami1991/P7MReader"
URL_ULTIMA_RELEASE = f"https://api.github.com/repos/{REPO_GITHUB}/releases/latest"
URL_RELEASES = f"https://github.com/{REPO_GITHUB}/releases/latest"
INTERVALLO_CONTROLLO = 24 * 3600          # controllo automatico al massimo una volta al giorno
_SELFTEST = False


def numeri_versione(v: str) -> Tuple[int, ...]:
    """'v3.1.2' -> (3, 1, 2); il confronto ignora il prefisso e gli zeri finali."""
    n = [int(x) for x in re.findall(r"\d+", v or "")[:4]]
    while n and n[-1] == 0:
        n.pop()
    return tuple(n)


def tipo_installazione() -> Tuple[str, str]:
    """(modo, percorso da sostituire). modo: exe (Windows, un file), appimage, cartella (Linux tar.gz), app (macOS),
    sorgente (python P7MReader.py) o manuale (pacchetto riconosciuto ma da sostituire a mano)."""
    if not getattr(sys, "frozen", False):
        return "sorgente", os.path.abspath(__file__)
    exe = os.path.abspath(sys.executable)
    if sys.platform == "win32":
        # onefile: i file del programma stanno nella cartella temporanea _MEIxxxx, non accanto all'exe
        interno = os.path.normcase(os.path.abspath(getattr(sys, "_MEIPASS", "")))
        return ("exe", exe) if interno != os.path.normcase(os.path.dirname(exe)) and \
            not os.path.isdir(os.path.join(os.path.dirname(exe), "_internal")) else ("manuale", exe)
    if sys.platform == "darwin":
        app = exe
        while app != os.path.dirname(app) and not app.endswith(".app"):
            app = os.path.dirname(app)
        if not app.endswith(".app"):
            return "manuale", exe
        if "/AppTranslocation/" in app or app.startswith("/Volumes/"):
            return "manuale", app          # app avviata dal DMG o "spostata" da Gatekeeper: si aggiorna a mano
        return "app", app
    if os.environ.get("APPIMAGE") and os.path.isfile(os.environ["APPIMAGE"]):
        return "appimage", os.path.abspath(os.environ["APPIMAGE"])
    return "cartella", os.path.dirname(exe)


def suffisso_pacchetto() -> Optional[str]:
    """Fine del nome del file della release adatto a questo sistema (None: nessun pacchetto, es. Linux non x86_64)."""
    import platform
    arch = platform.machine().lower()
    if sys.platform == "win32":
        return "-windows-x64.exe"
    if sys.platform == "darwin":
        return "-macOS-arm64.dmg" if arch in ("arm64", "aarch64") else "-macOS-x86_64.dmg"
    if arch not in ("x86_64", "amd64"):
        return None
    return "-x86_64.AppImage" if tipo_installazione()[0] == "appimage" else "-linux-x86_64.tar.gz"


def _scrivibile(cartella: str) -> bool:
    try:
        fd, p = tempfile.mkstemp(prefix=".p7mreader-prova-", dir=cartella)
        os.close(fd)
        os.remove(p)
        return True
    except Exception:
        return False


def puo_sostituirsi() -> bool:
    modo, percorso = tipo_installazione()
    if modo in ("sorgente", "manuale"):
        return False
    # il nuovo pacchetto si prepara accanto al vecchio (stesso disco: lo scambio finale e' un semplice rename)
    return _scrivibile(os.path.dirname(percorso))


def controlla_aggiornamenti(timeout: int = 15) -> dict:
    """Interroga GitHub. Restituisce versione, se e' nuova, note, pagina e (se c'e') il pacchetto per questo sistema."""
    req = urllib.request.Request(URL_ULTIMA_RELEASE, headers={
        "User-Agent": f"{APP_NAME}/{APP_VERSION}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout, context=contesto_ssl()) as r:
        dati = json.loads(r.read(2 * 1024 * 1024).decode("utf-8"))
    tag = str(dati.get("tag_name") or "")
    risorse = {a.get("name", ""): a for a in dati.get("assets") or []}
    suff = suffisso_pacchetto()
    pacchetto = next((a for n, a in risorse.items() if suff and n.endswith(suff)), None)
    impronte = risorse.get("SHA256SUMS.txt")
    return {
        "versione": tag.lstrip("vV"),
        "tag": tag,
        "nuova": numeri_versione(tag) > numeri_versione(APP_VERSION),
        "note": str(dati.get("body") or "").strip(),
        "pagina": dati.get("html_url") or URL_RELEASES,
        "pacchetto": None if pacchetto is None else {
            "nome": pacchetto["name"], "url": pacchetto["browser_download_url"], "dimensione": int(pacchetto.get("size") or 0)},
        "impronte": impronte["browser_download_url"] if impronte else None,
    }


def impronta_attesa(url_impronte: str, nome: str) -> str:
    """SHA-256 del file 'nome' secondo il SHA256SUMS.txt della release (formato di sha256sum)."""
    req = urllib.request.Request(url_impronte, headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"})
    with urllib.request.urlopen(req, timeout=20, context=contesto_ssl()) as r:
        testo = r.read(1024 * 1024).decode("utf-8", "replace")
    for riga in testo.splitlines():
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", riga)
        if m and m.group(2) == nome:
            return m.group(1).lower()
    raise ValueError(T("impronta di {nome} assente in SHA256SUMS.txt", nome=nome))


def scarica_verificato(info: dict, destinazione: str, avanzamento=None, fermo=None) -> str:
    """Scarica il pacchetto in 'destinazione' (cartella) e ne controlla l'SHA-256. Restituisce il percorso del file."""
    p = info["pacchetto"]
    if not info.get("impronte"):
        raise ValueError(T("la release non pubblica SHA256SUMS.txt: aggiornamento non verificabile"))
    attesa = impronta_attesa(info["impronte"], p["nome"])
    finale = os.path.join(destinazione, p["nome"])
    if os.path.normcase(os.path.abspath(finale)) == os.path.normcase(tipo_installazione()[1]):
        finale += ".nuovo"            # stesso nome del programma in uso: non lo si sovrascrive mentre gira
    parziale = finale + ".download"
    h = hashlib.sha256()
    req = urllib.request.Request(p["url"], headers={"User-Agent": f"{APP_NAME}/{APP_VERSION}"})
    try:
        with urllib.request.urlopen(req, timeout=30, context=contesto_ssl()) as r, open(parziale, "wb") as f:
            totale = int(r.headers.get("Content-Length") or p["dimensione"] or 0)
            fatti = 0
            while True:
                if fermo is not None and fermo.is_set():
                    raise InterruptedError(T("download annullato"))
                blocco = r.read(256 * 1024)
                if not blocco:
                    break
                f.write(blocco)
                h.update(blocco)
                fatti += len(blocco)
                if avanzamento:
                    avanzamento(fatti, totale)
        if h.hexdigest() != attesa:
            raise ValueError(T("l'impronta SHA-256 del file scaricato non corrisponde a quella della release"))
        os.replace(parziale, finale)
    finally:
        if os.path.exists(parziale):
            try:
                os.remove(parziale)
            except OSError:
                pass
    return finale


def _ambiente_pulito() -> dict:
    """Ambiente per avviare la nuova versione: senza le variabili che PyInstaller e l'AppImage impostano per se'."""
    env = dict(os.environ)
    for k in list(env):
        if k.startswith(("_PYI", "_MEI")) or k in ("APPDIR", "APPIMAGE", "ARGV0", "OWD"):
            env.pop(k, None)
    for k in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
        if k + "_ORIG" in env:
            env[k] = env.pop(k + "_ORIG")
        else:
            env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"   # il nuovo eseguibile parte da zero, non come figlio di questo
    return env


def _avvia_staccato(comando: List[str]):
    opzioni = {"env": _ambiente_pulito(), "close_fds": True,
               "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        opzioni["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000   # DETACHED, NEW_PROCESS_GROUP, NO_WINDOW
    else:
        opzioni["start_new_session"] = True
    subprocess.Popen(comando, **opzioni)


def prepara_installazione(scaricato: str) -> List[str]:
    """Prepara la sostituzione e restituisce il comando da avviare dopo la chiusura del programma.
    Lo scambio vero avviene solo dopo l'uscita di questo processo (lo script aspetta il PID)."""
    import shlex
    modo, percorso = tipo_installazione()
    pid = os.getpid()
    if modo == "exe":
        def q(s):
            return s.replace("%", "%%")
        script = os.path.join(tempfile.gettempdir(), f"p7mreader-aggiorna-{pid}.cmd")
        righe = ["@echo off", "chcp 65001 >nul", "set /a n=0", ":attendi",
                 f'tasklist /FI "PID eq {pid}" /NH | find "{pid}" >nul',
                 "if not errorlevel 1 (ping -n 2 127.0.0.1 >nul & goto attendi)",
                 ":sposta", f'move /y "{q(scaricato)}" "{q(percorso)}" >nul 2>&1',
                 "if not errorlevel 1 goto avvia", "set /a n+=1", "if %n% geq 30 goto fallito",
                 "ping -n 2 127.0.0.1 >nul", "goto sposta",
                 ":avvia", f'start "" "{q(percorso)}"', "goto fine",
                 ":fallito", f'explorer /select,"{q(scaricato)}"',
                 ":fine", '(goto) 2>nul & del "%~f0"']
        with open(script, "w", encoding="utf-8", newline="\r\n") as f:
            f.write("\n".join(righe) + "\n")
        return ["cmd.exe", "/d", "/c", script]
    attendi = f"while kill -0 {pid} 2>/dev/null; do sleep 0.5; done\n"
    if modo == "appimage":
        os.chmod(scaricato, 0o755)
        corpo = f"mv -f {shlex.quote(scaricato)} {shlex.quote(percorso)}\nexec {shlex.quote(percorso)}\n"
    elif modo == "cartella":
        nuova = percorso.rstrip("/") + f".nuova-{pid}"
        shutil.rmtree(nuova, ignore_errors=True)
        estratta = tempfile.mkdtemp(prefix=".p7mreader-", dir=os.path.dirname(percorso))
        with tarfile.open(scaricato) as tf:
            tf.extractall(estratta, filter="data")
        interna = next((os.path.join(r, "P7MReader") for r, dirs, _f in os.walk(estratta)
                        if "P7MReader" in dirs and os.path.isfile(os.path.join(r, "P7MReader", "P7MReader"))), None)
        if interna is None:
            shutil.rmtree(estratta, ignore_errors=True)
            raise ValueError(T("il pacchetto scaricato non contiene il programma"))
        os.replace(interna, nuova)
        shutil.rmtree(estratta, ignore_errors=True)
        os.remove(scaricato)
        vecchia = percorso.rstrip("/") + f".vecchia-{pid}"
        corpo = (f"mv {shlex.quote(percorso)} {shlex.quote(vecchia)} && mv {shlex.quote(nuova)} {shlex.quote(percorso)} "
                 f"&& rm -rf {shlex.quote(vecchia)}\nexec {shlex.quote(os.path.join(percorso, 'P7MReader'))}\n")
    elif modo == "app":
        punto = tempfile.mkdtemp(prefix="p7mreader-dmg-")
        subprocess.run(["hdiutil", "attach", scaricato, "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", punto],
                       check=True, capture_output=True, timeout=180)
        nuova = percorso[:-4] + f".nuova-{pid}.app"
        try:
            sorgente = next((os.path.join(punto, n) for n in os.listdir(punto) if n.endswith(".app")), None)
            if sorgente is None:
                raise ValueError(T("il pacchetto scaricato non contiene il programma"))
            shutil.rmtree(nuova, ignore_errors=True)
            subprocess.run(["ditto", sorgente, nuova], check=True, capture_output=True, timeout=600)
        finally:
            subprocess.run(["hdiutil", "detach", punto, "-quiet"], capture_output=True, timeout=120)
        os.remove(scaricato)
        vecchia = percorso[:-4] + f".vecchia-{pid}.app"
        corpo = (f"mv {shlex.quote(percorso)} {shlex.quote(vecchia)} && mv {shlex.quote(nuova)} {shlex.quote(percorso)} "
                 f"&& rm -rf {shlex.quote(vecchia)}\nopen {shlex.quote(percorso)}\n")
    else:
        raise ValueError(T("questa installazione si aggiorna a mano"))
    script = os.path.join(tempfile.gettempdir(), f"p7mreader-aggiorna-{pid}.sh")
    with open(script, "w", encoding="utf-8") as f:
        f.write("#!/bin/sh\n" + attendi + 'rm -f "$0"\n' + corpo)
    os.chmod(script, 0o700)
    return ["/bin/sh", script]


# ============================================================ UI: AGGIORNAMENTI
class LavoroAggiornamento(QThread):
    """Esegue in sottofondo funzione(lavoro): controllo, download e preparazione dell'aggiornamento."""
    avanzamento = pyqtSignal(int, int)
    finito = pyqtSignal(object, str)

    def __init__(self, funzione):
        super().__init__()
        self.funzione = funzione
        self.fermo = threading.Event()

    def run(self):
        try:
            self.finito.emit(self.funzione(self), "")
        except InterruptedError:
            self.finito.emit(None, "")
        except Exception as e:
            log_errore("aggiornamento\n" + traceback.format_exc())
            self.finito.emit(None, str(e) or type(e).__name__)


def _colora_link(documento, colore):
    """Il Markdown di Qt colora i link con il blu predefinito, illeggibile sul tema scuro: si ricolorano qui."""
    cursore = QTextCursor(documento)
    blocco = documento.begin()
    while blocco.isValid():
        it = blocco.begin()
        while not it.atEnd():
            pezzo = it.fragment()
            formato = pezzo.charFormat()
            if formato.isAnchor():
                formato.setForeground(QColor(colore))
                cursore.setPosition(pezzo.position())
                cursore.setPosition(pezzo.position() + pezzo.length(), QTextCursor.MoveMode.KeepAnchor)
                cursore.setCharFormat(formato)
            it += 1
        blocco = blocco.next()


class DialogoAggiornamento(QDialog):
    def __init__(self, parent, info: dict, sostituibile: bool):
        super().__init__(parent)
        self.setWindowTitle(T("Aggiornamento disponibile"))
        self.setMinimumWidth(720)
        self.scelta = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(etichetta(T("È disponibile P7MReader {nuova}", nuova=info["versione"]), "titoloMedio"))
        p = info.get("pacchetto")
        if p is None:
            spiega = T("Per questo sistema non c'è un pacchetto pronto: scaricalo dalla pagina della release.")
            if tipo_installazione()[0] == "sorgente":
                spiega = T("Stai usando il programma da sorgente: aggiornalo con «git pull» o scaricando il codice dalla release.")
        elif sostituibile:
            spiega = T("Il pacchetto ({nome}, {dim}) viene scaricato, confrontato con l'impronta SHA-256 pubblicata nella "
                       "release e installato al posto di questa versione. Poi P7MReader si riavvia.",
                       nome=p["nome"], dim=fmt_size(p["dimensione"]))
        else:
            spiega = T("Il pacchetto ({nome}, {dim}) viene scaricato nella cartella Download e controllato con l'impronta "
                       "SHA-256 della release; poi lo installi tu al posto di questa versione.",
                       nome=p["nome"], dim=fmt_size(p["dimensione"]))
        lay.addWidget(etichetta(T("Hai la versione {attuale}.", attuale=APP_VERSION) + " " + spiega, "attenuato", True))
        if info.get("note"):
            lay.addWidget(etichetta(T("Novità"), "etichetta"))
            note = QTextBrowser()
            note.setOpenExternalLinks(True)
            note.setMarkdown(info["note"])
            _colora_link(note.document(), C["accento_chiaro"])   # leggibili anche nel tema scuro
            note.setMinimumHeight(180)
            accessibile(note, T("Novità della versione {nuova}", nuova=info["versione"]))
            lay.addWidget(note, 1)
        riga = QHBoxLayout()
        if p is not None:
            b = pulsante(T("Aggiorna e riavvia") if sostituibile else T("Scarica"), "aggiorna", "primario")
            b.setAutoDefault(True)
            b.setDefault(True)
            b.clicked.connect(lambda: self._scegli("installa" if sostituibile else "scarica"))
            riga.addWidget(b)
        bp = pulsante(T("Pagina della release"), None, None, T("Apre la pagina della release nel browser"))
        bp.clicked.connect(lambda: self._scegli("pagina"))
        riga.addWidget(bp)
        riga.addStretch()
        bs = pulsante(T("Salta questa versione"), None, "fantasma", T("Non avvisare più per questa versione"))
        bs.clicked.connect(lambda: self._scegli("salta"))
        bd = pulsante(T("Più tardi"), None, "fantasma")
        bd.clicked.connect(self.reject)
        riga.addWidget(bs)
        riga.addWidget(bd)
        for i in range(riga.count()):                  # i pulsanti non si accorciano mai fino a tagliare il testo
            w = riga.itemAt(i).widget()
            if w is not None:
                w.setMinimumWidth(w.sizeHint().width())
        lay.addLayout(riga)

    def _scegli(self, s):
        self.scelta = s
        self.accept()


def cartella_download() -> str:
    from PyQt6.QtCore import QStandardPaths
    c = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation) or os.path.expanduser("~")
    os.makedirs(c, exist_ok=True)
    return c


# ============================================================ APP PRINCIPALE
class Finestra(QMainWindow):
    def __init__(self, percorsi_avvio=None):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION} · " + T("Verifica ed estrazione firme digitali"))
        self.setWindowIcon(icona_app())
        self.resize(1320, 860)
        self.setMinimumSize(980, 640)
        self.setAcceptDrops(True)
        centro = QWidget()
        centro.setObjectName("sfondo")
        self.setCentralWidget(centro)
        lay = QVBoxLayout(centro)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        barra = QWidget()
        barra.setObjectName("barraTitolo")
        bl = QHBoxLayout(barra)
        bl.setContentsMargins(16, 10, 16, 10)
        logo = QLabel()
        logo.setPixmap(icona_app().pixmap(30, 30))
        accessibile(logo, "P7M Reader")
        bl.addWidget(logo)
        bl.addSpacing(4)
        bl.addWidget(etichetta("P7M Reader", "marchio"))
        bl.addWidget(etichetta(f"v{APP_VERSION}", "versione"))
        bl.addStretch()
        self.b_tema = pulsante("", "luna", "fantasma", T("Cambia tema chiaro / scuro"), T("Cambia tema chiaro / scuro"))
        self.b_tema.clicked.connect(self.alterna_tema)
        bl.addWidget(self.b_tema)
        lay.addWidget(barra)

        self.verifica = PannelloLotto("verifica")
        self.estrazione = PannelloLotto("estrai")
        self.impostazioni = SchedaImpostazioni()
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.tabBar().setDrawBase(False)
        self.tabs.tabBar().setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.inizio = SchedaInizio(self)
        self._schede = [(self.inizio, T("Inizio"), "casa"), (self.verifica, T("Verifica firme"), "scudo"),
                        (self.estrazione, T("Estrazione"), "pacco"), (self.impostazioni, T("Impostazioni"), "ingranaggio")]
        for i, (w, t, ic) in enumerate(self._schede):
            self.tabs.addTab(w, icona(ic, C["accento_chiaro"], 16), t)
            self.tabs.setTabToolTip(i, f"{t} (Ctrl+{i + 1})")
            accessibile(w, t)
        BUS.tema.connect(self._icone_schede)
        lay.addWidget(self.tabs, 1)

        self.lbl_info = etichetta("", "versione")
        self.statusBar().addPermanentWidget(self.lbl_info)
        self.verifica.richiesta_estrazione.connect(self._estrai_da_verifica)
        for p in (self.verifica, self.estrazione):
            p.messaggio.connect(lambda m: self.statusBar().showMessage(m, 5000))
        self.impostazioni.cambiate.connect(self.aggiorna_info)
        BUS.tsl.connect(self.aggiorna_info)
        self.overlay = OverlayRilascio(centro)
        self.aggiorna_info()
        self._scorciatoie()
        # focus iniziale sul contenuto della scheda: nessun bordo di focus visibile finche' non si usa la tastiera
        QTimer.singleShot(0, lambda: self.tabs.currentWidget().setFocus(Qt.FocusReason.OtherFocusReason))
        self.tabs.currentChanged.connect(self._focus_scheda)
        scarica_tsl_in_sottofondo()
        self._lavoro_agg = self._lavoro_scarica = None
        self.impostazioni.b_agg.clicked.connect(lambda: self.controlla_aggiornamenti(True))
        QTimer.singleShot(4000, self.controlla_aggiornamenti_auto)
        if percorsi_avvio:
            QTimer.singleShot(300, lambda: self.gestisci_percorsi(percorsi_avvio))

    def _scorciatoie(self):
        """Tutto quello che si fa con il mouse si fa anche da tastiera (WCAG 2.1.1)."""
        def lotto():
            w = self.tabs.currentWidget()
            return w if w in (self.verifica, self.estrazione) else None

        def apri_file():
            (lotto().scegli_file if lotto() else self.scegli_file_inizio)()

        def apri_cartella():
            (lotto().scegli_cartella if lotto() else self.scegli_cartella_inizio)()

        def cerca():
            if lotto() is None:
                self.vai(self.verifica)
            lotto().cerca.setFocus(Qt.FocusReason.ShortcutFocusReason)
            lotto().cerca.selectAll()

        def annulla():
            if lotto() is not None and lotto().occupato():
                lotto().annulla()

        voci = [("Ctrl+O", apri_file), ("Ctrl+Shift+O", apri_cartella), ("Ctrl+F", cerca), ("Escape", annulla)]
        voci += [(f"Ctrl+{i + 1}", (lambda w=w: self.vai(w))) for i, (w, _t, _ic) in enumerate(self._schede)]
        self._tasti = []
        for tasti, fn in voci:
            s = QShortcut(QKeySequence(tasti), self)
            s.activated.connect(fn)
            self._tasti.append(s)

    def _focus_scheda(self, _indice):
        """Cambiando scheda Qt darebbe il focus al primo pulsante (bordo evidenziato anche per chi usa il mouse):
        lo si da' al contenitore, da cui Tab porta al primo controllo. Chi scorre le schede con le frecce resta li'."""
        if not self.tabs.tabBar().hasFocus():
            QTimer.singleShot(0, lambda: self.tabs.currentWidget().setFocus(Qt.FocusReason.OtherFocusReason))

    def _icone_schede(self):
        for i, (_w, _t, ic) in enumerate(self._schede):
            self.tabs.setTabIcon(i, icona(ic, C["accento_chiaro"], 16))

    def vai(self, w):
        self.tabs.setCurrentWidget(w)

    def aggiorna_info(self):
        self.lbl_info.setText(T("{n} radici", n=len(ARCHIVIO.radici)) + "  ·  " + (ARCHIVIO.tsl_descrizione or T("Trusted List AgID non disponibile"))
                              + "  ·  " + (T("revoca attiva") if IMP['revoca'] else T("revoca disattivata")))
        self.lbl_info.setToolTip(ARCHIVIO.tsl_dettaglio)

    def alterna_tema(self):
        IMP["tema"] = "Light" if C["sfondo"] == C_SCURO["sfondo"] else "Dark"
        IMP.salva()
        applica_tema()
        inv = {v: k for k, v in SchedaImpostazioni.TEMI.items()}
        self.impostazioni.tema.blockSignals(True)
        self.impostazioni.tema.setCurrentText(inv[IMP["tema"]])
        self.impostazioni.tema.blockSignals(False)

    def scegli_file_inizio(self):
        percorsi, _ = QFileDialog.getOpenFileNames(self, T("Scegli i documenti"), IMP["ultima_cartella"] or "",
                                                   T("Documenti firmati (*.p7m *.p7s *.pdf *.xml *.p7m* *.asics *.scs *.asice *.sce *.json *.jws *.jades)") + ";;" + T("Tutti i file (*)"))
        if percorsi:
            IMP["ultima_cartella"] = os.path.dirname(percorsi[0])
            IMP.salva()
            self.gestisci_percorsi(percorsi)

    def scegli_cartella_inizio(self):
        c = QFileDialog.getExistingDirectory(self, T("Scegli una cartella"), IMP["ultima_cartella"] or "")
        if c:
            IMP["ultima_cartella"] = c
            IMP.salva()
            self.gestisci_percorsi([c])

    def _estrai_da_verifica(self, percorsi):
        self.vai(self.estrazione)
        self.estrazione.carica(percorsi, [], False)

    def gestisci_percorsi(self, elementi):
        files = [os.path.normpath(f) for f in elementi if os.path.isfile(f)]
        cartelle = [os.path.normpath(d) for d in elementi if os.path.isdir(d)]
        if not files and not cartelle:
            return
        corrente = self.tabs.currentWidget()
        if corrente in (self.verifica, self.estrazione):
            bersaglio, ricorsiva = corrente, bool(IMP["sottocartelle"])
        else:
            d = DialogoAzione(self, len(files), bool(cartelle))
            if d.exec() != QDialog.DialogCode.Accepted or not d.azione:
                return
            bersaglio = self.verifica if d.azione == "verifica" else self.estrazione
            ricorsiva = d.sotto.isChecked()
        self.vai(bersaglio)
        bersaglio.carica([f for f in files if supportato(os.path.basename(f), bersaglio._estensioni)], cartelle, ricorsiva)

    # ---------------------------------------------------------------- aggiornamenti
    def controlla_aggiornamenti_auto(self):
        if _SELFTEST or not IMP["aggiornamenti_auto"]:
            return
        try:
            ultimo = float(IMP["agg_ultimo_controllo"] or 0)
        except (TypeError, ValueError):
            ultimo = 0
        if 0 <= time.time() - ultimo < INTERVALLO_CONTROLLO:
            return
        self.controlla_aggiornamenti(False)

    def controlla_aggiornamenti(self, manuale=True):
        if self._lavoro_agg is not None and self._lavoro_agg.isRunning():
            return
        self.impostazioni.stato_aggiornamenti(T("Controllo in corso…"))
        self._lavoro_agg = LavoroAggiornamento(lambda _l: controlla_aggiornamenti())
        self._lavoro_agg.finito.connect(lambda r, err: self._esito_controllo(r, err, manuale))
        self._lavoro_agg.start()

    def _esito_controllo(self, info, errore, manuale):
        IMP["agg_ultimo_controllo"] = time.time()
        IMP.salva()
        adesso = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        if errore or info is None:
            self.impostazioni.stato_aggiornamenti(T("Ultimo controllo non riuscito ({quando}).", quando=adesso))
            if manuale:
                avviso(self, "Aggiornamenti", T("Non è stato possibile controllare gli aggiornamenti: {errore}", errore=errore), "warn")
            return
        if not info["nuova"]:
            self.impostazioni.stato_aggiornamenti(T("Hai l'ultima versione ({versione}) · controllato il {quando}.",
                                                    versione=APP_VERSION, quando=adesso))
            if manuale:
                avviso(self, "Aggiornamenti", T("Hai già l'ultima versione di P7MReader ({versione}).", versione=APP_VERSION), "info")
            return
        self.impostazioni.stato_aggiornamenti(T("È disponibile la versione {nuova} · controllato il {quando}.",
                                                nuova=info["versione"], quando=adesso))
        self.statusBar().showMessage(T("È disponibile P7MReader {nuova}", nuova=info["versione"]), 15000)
        if not manuale and IMP["agg_ignorata"] == info["versione"]:
            return
        sostituibile = info.get("pacchetto") is not None and puo_sostituirsi()
        d = DialogoAggiornamento(self, info, sostituibile)
        if d.exec() != QDialog.DialogCode.Accepted:
            return
        if d.scelta == "salta":
            IMP["agg_ignorata"] = info["versione"]
            IMP.salva()
        elif d.scelta == "pagina":
            QDesktopServices.openUrl(QUrl(info["pagina"]))
        elif d.scelta in ("installa", "scarica"):
            self._scarica_aggiornamento(info, d.scelta == "installa")

    def _scarica_aggiornamento(self, info, installa):
        if installa and any(p.occupato() for p in (self.verifica, self.estrazione)):
            avviso(self, "Aggiornamenti", T("Attendi la fine della verifica o dell'estrazione in corso, poi riprova."), "info")
            return
        try:
            destinazione = os.path.dirname(tipo_installazione()[1]) if installa else cartella_download()
        except Exception as e:
            avviso(self, "Aggiornamenti", str(e), "error")
            return
        prog = QProgressDialog(T("Scaricamento di P7MReader {nuova}…", nuova=info["versione"]), T("Annulla"), 0, 100, self)
        prog.setWindowTitle(T("Aggiornamento"))
        prog.setWindowModality(Qt.WindowModality.WindowModal)
        prog.setMinimumDuration(0)
        prog.setAutoClose(False)
        prog.setAutoReset(False)
        prog.setValue(0)

        def lavoro(l):
            avanza = lambda fatti, totale: l.avanzamento.emit(fatti, totale)
            percorso = scarica_verificato(info, destinazione, avanza, l.fermo)
            if not installa:
                return percorso
            if l.fermo.is_set():
                os.remove(percorso)
                raise InterruptedError()
            l.avanzamento.emit(-1, 0)
            return prepara_installazione(percorso)

        def avanzamento(fatti, totale):
            if fatti < 0:
                prog.setLabelText(T("Preparazione dell'aggiornamento…"))
                prog.setRange(0, 0)
                prog.setCancelButton(None)
            elif totale > 0:
                prog.setValue(min(100, int(fatti * 100 / totale)))
                prog.setLabelText(T("Scaricamento di P7MReader {nuova}…", nuova=info["versione"]) + f"\n{fmt_size(fatti)} / {fmt_size(totale)}")

        def finito(risultato, errore):
            prog.close()
            if errore:
                avviso(self, "Aggiornamenti", T("Aggiornamento non riuscito: {errore}", errore=errore), "error")
            elif risultato is None:
                self.statusBar().showMessage(T("Download annullato"), 5000)
            elif installa:
                try:
                    _avvia_staccato(risultato)
                except Exception as e:
                    avviso(self, "Aggiornamenti", T("Aggiornamento non riuscito: {errore}", errore=str(e)), "error")
                    return
                self.close()
                QApplication.quit()
            else:
                mostra_in_cartella(risultato)
                if sys.platform == "darwin":
                    apri_con_sistema(risultato)
                avviso(self, "Aggiornamenti", T("Pacchetto scaricato e verificato (SHA-256): {percorso}\n\nChiudi P7MReader e "
                                                "installalo al posto di questa versione.", percorso=risultato), "info")

        self._lavoro_scarica = LavoroAggiornamento(lavoro)
        self._lavoro_scarica.avanzamento.connect(avanzamento)
        self._lavoro_scarica.finito.connect(finito)
        prog.canceled.connect(self._lavoro_scarica.fermo.set)
        self._lavoro_scarica.start()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.overlay.setGeometry(self.centralWidget().rect())

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            corrente = self.tabs.currentWidget()
            self.overlay.testo = {self.verifica: T("Rilascia per verificare"), self.estrazione: T("Rilascia per estrarre")}.get(
                corrente, T("Rilascia qui i documenti"))
            self.overlay.setGeometry(self.centralWidget().rect())
            self.overlay.raise_()
            self.overlay.show()

    def dragLeaveEvent(self, _e):
        self.overlay.hide()

    def dropEvent(self, e):
        self.overlay.hide()
        percorsi = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()]
        e.acceptProposedAction()
        if percorsi:
            QTimer.singleShot(0, lambda: self.gestisci_percorsi(percorsi))

    def closeEvent(self, e):
        for p in (self.verifica, self.estrazione):
            p.salva_colonne()
            p.ferma_e_attendi()
        IMP.salva()
        super().closeEvent(e)


def _eccezione_ui(tipo, valore, tb):
    testo = "".join(traceback.format_exception(tipo, valore, tb))
    log_errore(testo)
    sys.__stderr__ and sys.__stderr__.write(testo)
    try:
        avviso(QApplication.activeWindow(), "Errore imprevisto",
               f"{tipo.__name__}: {valore}\n\n" + T("Dettagli salvati in {percorso}", percorso=os.path.join(cartella_config(), "errori.log")), "error")
    except Exception:
        pass


def _traduzioni_qt(app):
    """Pulsanti standard di Qt (Si/No, Annulla, finestre di scelta file) nella lingua dell'interfaccia."""
    if LINGUA == "en":
        return None
    from PyQt6.QtCore import QTranslator, QLibraryInfo
    tr = QTranslator(app)
    for cartella in (QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath),
                     os.path.join(getattr(sys, '_MEIPASS', ''), "PyQt6", "Qt6", "translations")):
        if cartella and tr.load(f"qtbase_{LINGUA}", cartella):
            app.installTranslator(tr)
            return tr
    return None


def selftest() -> int:
    """Per gli automatismi di build: moduli, Trusted List, interfaccia. 0 = tutto bene."""
    global _SELFTEST
    _SELFTEST = True
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    esiti = []
    try:
        app = QApplication.instance() or QApplication(sys.argv[:1])
        tr = _traduzioni_qt(app)
        esiti.append(("Traduzioni Qt", LINGUA == "en" or tr is not None, f"qtbase_{LINGUA}"))
        applica_tema()
        # una copia della lista con firma alterata non viene mai caricata: se ci sono servizi, la lista e' integra
        esiti.append(("Trusted List", bool(ARCHIVIO.servizi), ARCHIVIO.tsl_descrizione))
        esiti.append(("Autenticita' lista", True, ARCHIVIO.tsl_dettaglio.replace("\n", " | ")))
        esiti.append(("Radici", len(ARCHIVIO.radici) > 0, str(len(ARCHIVIO.radici))))
        esiti.append(("Lingua", True, LINGUA))
        modo, percorso = tipo_installazione()
        esiti.append(("Aggiornamenti", True, f"{modo} · {suffisso_pacchetto() or '-'} · {percorso}"))
        # rapporto di convalida: PDF di Qt, PKCS#12 e firma PAdES devono esserci anche nell'eseguibile compilato
        from cryptography.hazmat.primitives.serialization import pkcs12  # noqa: F401
        from pyhanko.sign import signers, fields  # noqa: F401
        pdf = pdf_da_html("<p>P7MReader</p>")
        esiti.append(("Rapporto di convalida", pdf.startswith(b"%PDF") and etree is not None, f"PDF {len(pdf)} byte, XML/PKCS#12/PAdES"))
        f = Finestra([])
        f.close()
        esiti.append(("Interfaccia", True, "ok"))
    except Exception:
        esiti.append(("Eccezione", False, traceback.format_exc()))
    testo = "\n".join(f"[{'OK' if ok else 'KO'}] {n}: {d}" for n, ok, d in esiti)
    log_errore(f"selftest {APP_VERSION}\n{testo}")
    if sys.stdout is not None:
        print(testo)
    return 0 if all(ok for _n, ok, _d in esiti) else 1


def main():
    if sys.stdout is None or sys.stderr is None:        # exe senza console: niente print che vadano in crash
        nulla = open(os.devnull, "w", encoding="utf-8")
        sys.stdout = sys.stdout or nulla
        sys.stderr = sys.stderr or nulla
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"P7MReader.{APP_VERSION}")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(icona_app())
    _traduzioni_qt(app)                # il traduttore ha app come genitore: resta vivo quanto l'applicazione
    sys.excepthook = _eccezione_ui
    applica_tema()
    try:
        app.styleHints().colorSchemeChanged.connect(lambda _s: IMP["tema"] == "System" and applica_tema())
    except Exception:
        pass
    finestra = Finestra([a for a in sys.argv[1:] if os.path.exists(a)])
    finestra.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
