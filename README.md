<p align="center">
  <img src="docs/social-preview.png" alt="P7MReader" width="100%">
</p>

<p align="center">
  <b>Italiano</b> · <a href="README.en.md">English</a>
</p>

# P7MReader

**Verifica delle firme digitali ed estrazione dei documenti dalle buste `.p7m`, uno alla volta o a migliaia.**
Controlla firme CAdES (`.p7m`, `.p7s`), PAdES (PDF firmati), XAdES (`.xml`, fatture elettroniche) e JAdES (`.json`, `.jws`), anche nei contenitori ASiC (`.asice`, `.asics`), con catena di fiducia verso la **Trusted List AgID (eIDAS)**, dice per ogni firma *perché* è valida o no, ed estrae i documenti con il nome pulito — **i file restano sul tuo computer**.
Per ogni firma applica i requisiti dell'**art. 32 eIDAS** voce per voce, dà l'esito secondo **ETSI EN 319 102-1** e salva il rapporto di convalida europeo **ETSI TS 119 102-2**, anche firmato.

![Verifica firme](docs/screenshot.png)

## Indice

- [Scarica](#scarica)
  - [Primo avvio su macOS](#primo-avvio-su-macos)
- [Linux](#linux)
  - [AppImage: avvio senza installare](#appimage-avvio-senza-installare)
  - [tar.gz: installazione nel sistema (per l'utente corrente)](#targz-installazione-nel-sistema-per-lutente-corrente)
  - [Distribuzione per distribuzione](#distribuzione-per-distribuzione)
  - [Avvio da sorgente su Linux](#avvio-da-sorgente-su-linux)
  - [Se il programma non si apre](#se-il-programma-non-si-apre)
- [Lingua](#lingua)
- [Come si usa](#come-si-usa)
  - [Scorciatoie da tastiera](#scorciatoie-da-tastiera)
- [Aggiornamenti](#aggiornamenti)
- [Il motore di verifica](#il-motore-di-verifica)
  - [Firme JAdES e contenitori ASiC](#firme-jades-e-contenitori-asic)
  - [Una Trusted List di cui fidarsi](#una-trusted-list-di-cui-fidarsi)
  - [Lo stesso motore in PostaReader](#lo-stesso-motore-in-postareader)
- [Convalida secondo l'art. 32 eIDAS](#convalida-secondo-lart-32-eidas)
  - [Norme applicate](#norme-applicate)
  - [Rapporto di convalida ETSI, anche firmato](#rapporto-di-convalida-etsi-anche-firmato)
  - [Note informative: verifica tecnica e convalida qualificata](#note-informative-verifica-tecnica-e-convalida-qualificata)
- [Estrazione](#estrazione)
- [Accessibilità](#accessibilità)
- [Confronto con i programmi dei certificatori italiani](#confronto-con-i-programmi-dei-certificatori-italiani)
- [Avvio da sorgente](#avvio-da-sorgente)
- [Compilare l'eseguibile](#compilare-leseguibile)
- [Dove salva i dati](#dove-salva-i-dati)
- [Licenza](#licenza)

## Scarica

Dalla pagina **[Releases](https://github.com/KonjikiNoYami1991/P7MReader/releases/latest)**:

| Sistema | File | Note |
|---|---|---|
| Windows 11 (anche 10) | `P7MReader-<versione>-windows-x64.exe` | Un solo eseguibile, nessuna installazione |
| macOS 14+ fino a macOS 26 Tahoe (Apple Silicon / Intel) | `P7MReader-<versione>-macOS-arm64.dmg` / `-x86_64.dmg` | App non firmata: vedi [primo avvio su macOS](#primo-avvio-su-macos) |
| Linux x86_64 | `P7MReader-<versione>-x86_64.AppImage` oppure `-linux-x86_64.tar.gz` | Vedi [Linux](#linux) qui sotto |

### Primo avvio su macOS

L'app non è firmata da uno sviluppatore registrato Apple, quindi il primo avvio va autorizzato una volta:

- **macOS 15 Sequoia e successivi** (compreso macOS 26 Tahoe): apri l'app, chiudi l'avviso, poi *Impostazioni di Sistema → Privacy e sicurezza → Apri comunque* e conferma. Il vecchio *clic destro → Apri* qui non funziona più.
- **macOS 14**: *clic destro sull'app → Apri → Apri*.

In alternativa, dal Terminale, dopo averla copiata in Applicazioni:

```bash
xattr -dr com.apple.quarantine /Applications/P7MReader.app
```

Il file `SHA256SUMS.txt` della release contiene le impronte per controllare l'integrità dei download:

```bash
sha256sum -c SHA256SUMS.txt --ignore-missing
```

## Linux

Ci sono due pacchetti, con lo stesso programma dentro. Funzionano sulle distribuzioni desktop x86_64 con glibc 2.35 o successiva: dalle ultime release (Ubuntu 26.04 LTS e 26.10, Fedora 45, Debian 13, Linux Mint 22, openSUSE Leap 16 e Tumbleweed, Arch, RHEL/AlmaLinux/Rocky 10) fino a Ubuntu 22.04, Debian 12 e Leap 15.6; la [tabella per distribuzione](#distribuzione-per-distribuzione) dice cosa serve su ciascuna). Nessuno dei due richiede permessi di amministratore.

| Pacchetto | Quando sceglierlo |
|---|---|
| **AppImage** | Un solo file da scaricare e avviare, niente installazione. Comodo per provarlo o tenerlo su una chiavetta |
| **tar.gz** | Installazione vera per l'utente: voce nel menu delle applicazioni, icona, comando `p7mreader` nel terminale, apertura dei file con *Apri con…* |

### AppImage: avvio senza installare

```bash
chmod +x P7MReader-*-x86_64.AppImage
```

```bash
./P7MReader-*-x86_64.AppImage
```

Oppure dal file manager: *Proprietà → Permessi → Consenti l'esecuzione come programma*, poi doppio clic.

L'AppImage usa il runtime statico attuale: **non serve `libfuse2`**, basta il programma `fusermount` del pacchetto **`fuse3`**, già presente su quasi tutti i desktop. Se compare `No suitable fusermount binary found on the $PATH`, installalo:

```bash
sudo apt install fuse3
```

(Fedora, RHEL, Arch e openSUSE: pacchetto `fuse3` con `dnf`, `pacman` o `zypper`). In alternativa, senza installare niente:

```bash
./P7MReader-*-x86_64.AppImage --appimage-extract-and-run
```

**Metterlo nel menu delle applicazioni** (facoltativo): il modo più semplice è un gestore di AppImage come *Gear Lever* (Flathub) o *AppImageLauncher*. A mano:

```bash
mkdir -p ~/Applications ~/.local/share/applications ~/.local/share/icons/hicolor/256x256/apps
mv P7MReader-*-x86_64.AppImage ~/Applications/P7MReader.AppImage
cd ~/Applications && ./P7MReader.AppImage --appimage-extract p7mreader.png
mv squashfs-root/p7mreader.png ~/.local/share/icons/hicolor/256x256/apps/ && rm -rf squashfs-root
cat > ~/.local/share/applications/p7mreader.desktop <<EOF
[Desktop Entry]
Type=Application
Name=P7MReader
Exec="$HOME/Applications/P7MReader.AppImage" %F
Icon=p7mreader
Categories=Office;Viewer;Security;
MimeType=application/pkcs7-mime;application/pkcs7-signature;application/pdf;application/xml;
Terminal=false
EOF
```

Per aggiornare basta sostituire `~/Applications/P7MReader.AppImage` con la versione nuova.

### tar.gz: installazione nel sistema (per l'utente corrente)

```bash
tar -xzf P7MReader-*-linux-x86_64.tar.gz
```

```bash
cd P7MReader-*-linux-x86_64
```

```bash
./installa-linux.sh
```

Lo script copia il programma in `~/.local/opt/p7mreader`, crea il comando `p7mreader` in `~/.local/bin` e aggiunge la voce con l'icona nel menu delle applicazioni. Da quel momento P7MReader compare anche in *Apri con…* per i file `.p7m`, `.p7s`, PDF e XML. La cartella estratta si può cancellare.

Se il terminale dice che `p7mreader` non esiste, `~/.local/bin` non è nel `PATH` (succede su alcune distribuzioni finché non si esce e si rientra nella sessione). Si può aggiungere così:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

- **Aggiornare**: estrai il `.tar.gz` della versione nuova e lancia di nuovo `./installa-linux.sh`. Sostituisce il programma e lascia intatte le impostazioni.
- **Disinstallare**: dalla cartella estratta, `./installa-linux.sh --rimuovi`. Le impostazioni e la cache restano in `~/.config/P7MReader`: cancellala a mano se vuoi togliere tutto.
- **Senza installare**: dopo l'estrazione si può avviare direttamente `./P7MReader/P7MReader`.

### Distribuzione per distribuzione

Cosa serve, in breve, sulle famiglie principali. *Pacchetti* = AppImage e tar.gz; *Sorgente* = [avvio da sorgente](#avvio-da-sorgente-su-linux) con Python.

| Famiglia | Esempi | Pacchetti | Sorgente |
|---|---|---|---|
| Debian / Ubuntu | Debian 13 e 12, Ubuntu 26.10, 26.04, 24.04, 22.04, Mint 22 e 21, Pop!_OS, elementary, Zorin | Sì | Sì (Debian 12 e Ubuntu 22.04: Python troppo vecchio, usa `uv`) |
| Fedora | Fedora 45 e 44 (Workstation, KDE), Nobara, Bazzite | Sì | Sì |
| Red Hat | RHEL, AlmaLinux, Rocky 10 | Sì | Sì |
| Red Hat 9 | RHEL, AlmaLinux, Rocky 9 | **No** (glibc 2.34) | Sì, con `python3.12` |
| Arch | Arch, Manjaro, EndeavourOS, CachyOS, Garuda | Sì | Sì |
| openSUSE | Tumbleweed, Leap 16.0 e 15.6 | Sì | Sì |
| Altre | Alpine, Void musl (musl, non glibc) | **No** | Sì |

I pacchetti contengono già Python e Qt: di sistema servono al massimo **`fuse3`** (solo per l'AppImage, di solito c'è già) e qualche **libreria grafica X11** che su desktop minimali può mancare. Per l'avvio da sorgente le librerie grafiche servono sempre, perché PyQt6 installato con `pip` le prende dal sistema.

#### Debian, Ubuntu, Linux Mint e derivate

FUSE per l'AppImage:

```bash
sudo apt install fuse3
```

Librerie grafiche (se compare l'errore sul plugin `xcb`, e sempre per l'avvio da sorgente):

```bash
sudo apt install libegl1 libgl1 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xkb1
```

Per l'avvio da sorgente servono anche:

```bash
sudo apt install python3-venv git
```

#### Fedora

```bash
sudo dnf install fuse3
```

```bash
sudo dnf install mesa-libEGL mesa-libGL libxcb libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms xcb-util-renderutil
```

Per l'avvio da sorgente (Python con `venv` è già incluso):

```bash
sudo dnf install python3 git
```

Su **Fedora Atomic** (Silverblue, Kinoite, Bazzite…) conviene l'AppImage con *Gear Lever*, oppure l'avvio da sorgente dentro `toolbox`.

#### RHEL, AlmaLinux, Rocky Linux

Le **versioni 10** si comportano come Fedora: stessi comandi `dnf` qui sopra.

Le **versioni 9** hanno glibc 2.34, più vecchia della 2.35 richiesta: AppImage e tar.gz **non partono** (errore `GLIBC_2.35 not found`). Si usa l'avvio da sorgente con Python 3.12 (disponibile dalla 9.4):

```bash
sudo dnf install python3.12 git mesa-libEGL mesa-libGL libxcb libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms xcb-util-renderutil
```

Se `xcb-util-cursor` non viene trovato, attiva EPEL (`sudo dnf install epel-release`) e riprova. Nei comandi di [avvio da sorgente](#avvio-da-sorgente-su-linux) scrivi `python3.12` al posto di `python3`.

#### Arch Linux, Manjaro, EndeavourOS, CachyOS

```bash
sudo pacman -S --needed fuse3
```

```bash
sudo pacman -S --needed libglvnd libxcb libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms xcb-util-renderutil
```

Per l'avvio da sorgente:

```bash
sudo pacman -S --needed python git
```

Arch non permette `pip install` nel Python di sistema (PEP 668): l'ambiente virtuale descritto sotto è il modo giusto. Esiste anche `python-pyhanko` su AUR, ma può essere indietro rispetto alla versione su PyPI.

#### openSUSE Tumbleweed e Leap

```bash
sudo zypper install fuse3
```

```bash
sudo zypper install libglvnd libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xkb1
```

Per l'avvio da sorgente su Tumbleweed e Leap 16:

```bash
sudo zypper install python3 python3-pip git
```

Su Leap 15.6 il Python predefinito è il 3.6: installa il 3.12 e usa `python3.12` al posto di `python3` nei comandi sotto.

```bash
sudo zypper install python312 python312-pip git
```

#### Altre distribuzioni

- **NixOS**: l'AppImage si avvia con `appimage-run` (`nix-shell -p appimage-run --run "appimage-run ./P7MReader-*-x86_64.AppImage"`).
- **Alpine, Void musl** e altre distribuzioni basate su musl: i pacchetti non funzionano (sono compilati per glibc). Resta l'avvio da sorgente, se la distribuzione fornisce PyQt6 per musl.
- **ARM (aarch64, Raspberry Pi…)**: non ci sono pacchetti precompilati; l'avvio da sorgente funziona dove `pip` trova PyQt6 per quell'architettura.

### Avvio da sorgente su Linux

Dopo aver installato i pacchetti di sistema della tua distribuzione (vedi sopra):

```bash
git clone https://github.com/KonjikiNoYami1991/P7MReader.git
```

```bash
cd P7MReader
```

```bash
python3 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python P7MReader.py
```

Per controllare che sia tutto a posto, `.venv/bin/python P7MReader.py --selftest` termina con codice 0 e stampa `[OK]` per ogni verifica.

**Python troppo vecchio** (Debian 12, Ubuntu 22.04, Leap 15.x senza `python312`…)? [`uv`](https://docs.astral.sh/uv/) scarica da solo un Python recente nella cartella dell'utente, senza toccare quello di sistema. Al posto dei due comandi `venv` e `pip`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```bash
uv venv --python 3.13 .venv
```

```bash
uv pip install --python .venv -r requirements.txt
```

Poi si avvia come sopra, con `.venv/bin/python P7MReader.py`.

**Comando `p7mreader`** per l'avvio da sorgente (facoltativo), dalla cartella `P7MReader`:

```bash
mkdir -p ~/.local/bin && printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/P7MReader.py" "$@"\n' "$PWD" "$PWD" > ~/.local/bin/p7mreader && chmod +x ~/.local/bin/p7mreader
```

**Aggiornare**: `git pull` nella cartella, poi di nuovo il comando `pip install -r requirements.txt`: le versioni delle librerie sono quelle provate con quella versione del programma.

### Se il programma non si apre

- Avvialo da terminale per vedere il messaggio d'errore. Gli errori vengono anche scritti in `~/.config/P7MReader/errori.log`.
- `could not load the Qt platform plugin "xcb"`: manca una libreria grafica di sistema, di solito `libxcb-cursor0` (`sudo apt install libxcb-cursor0`; su Fedora `xcb-util-cursor`).
- Funziona su X11 e su Wayland. Se su Wayland la finestra si comporta in modo strano, prova a forzare X11: `QT_QPA_PLATFORM=xcb p7mreader`.

## Lingua

L'interfaccia è in **italiano** se il sistema è in italiano, altrimenti in **inglese**. Si può scegliere a mano in *Impostazioni → Aspetto → Lingua* (vale dal riavvio successivo).

## Come si usa

1. **Trascina** file o cartelle sulla finestra, oppure usa *Scegli i file…* / *Scegli una cartella…*.
2. Scegli **Verifica firme** o **Estrai documenti**: la tabella si riempie mentre il programma lavora.
3. **Espandi una riga** (doppio clic, oppure Invio) per vedere tutti i controlli eseguiti, il firmatario, il certificato e il documento.
4. Da lì: apri o estrai il documento, apri/esporta il certificato, vedi il riepilogo della fattura elettronica, copia il report.
5. *Report* esporta tutto in **CSV** (Excel), in una pagina **HTML** o nel **rapporto di convalida ETSI** (XML), anche firmato con un tuo certificato insieme alla versione PDF.

Da riga di comando i file e le cartelle passati come argomenti vengono aperti subito:

```bash
P7MReader.exe documento.pdf.p7m "C:\Atti firmati"
```

### Scorciatoie da tastiera

| Tasti | Azione |
|---|---|
| `Ctrl+O` | Apri file |
| `Ctrl+Maiusc+O` | Apri cartella |
| `Ctrl+F` | Vai al filtro della tabella |
| `Ctrl+1` … `Ctrl+4` | Inizio, Verifica, Estrazione, Impostazioni |
| `Invio` / `Spazio` | Espandi o chiudi la riga selezionata |
| `Menu` / `Maiusc+F10` | Azioni sulla riga (apri, estrai, certificato, copia…) |
| `Esc` | Annulla l'operazione in corso |
| `Tab` / `Maiusc+Tab` | Spostarsi tra i controlli (il bordo evidenziato mostra dove si è) |

## Aggiornamenti

P7MReader si aggiorna da solo, senza dover tornare sulla pagina delle release:

- **all'avvio** controlla se c'è una versione nuova (al massimo **una volta al giorno**; si spegne in *Impostazioni → Aggiornamenti*);
- **quando vuoi**: *Impostazioni → Aggiornamenti → Controlla ora*.

Se c'è una versione nuova vedi le novità e scegli *Aggiorna e riavvia*, *Salta questa versione* o *Più tardi*. Con *Aggiorna e riavvia* il programma scarica il pacchetto del tuo sistema, ne confronta l'impronta **SHA-256** con il file `SHA256SUMS.txt` della stessa release (se non coincide l'aggiornamento si ferma e non tocca nulla) e si sostituisce al riavvio:

| Come lo usi | Cosa succede |
|---|---|
| Windows, `.exe` | Il nuovo exe prende il posto di quello attuale (stesso percorso: collegamenti e associazioni restano validi) |
| Linux, AppImage | Il nuovo file prende il posto dell'AppImage attuale |
| Linux, `.tar.gz` installato con `installa-linux.sh` | Viene sostituita la cartella `~/.local/opt/p7mreader` |
| macOS, app in *Applicazioni* (o in un'altra cartella tua) | La nuova app prende il posto di quella attuale |
| Cartella senza permesso di scrittura, app aperta direttamente dal `.dmg`, avvio da sorgente | Il pacchetto verificato viene scaricato in *Download* e mostrato: lo installi tu (da sorgente: `git pull`) |

Per il controllo viene interpellata solo l'API pubblica di GitHub (`api.github.com`); i download arrivano da `github.com`. Non viene inviato nessun documento né dato personale.

## Il motore di verifica

Per ogni firma (e controfirma) vengono eseguiti e mostrati questi controlli:

| Controllo | Cosa verifica |
|---|---|
| **Integrità del documento** | Impronta del contenuto e firma crittografica (RSA, RSA-PSS, ECDSA, EdDSA). Per i PDF anche le **modifiche dopo la firma**; per XAdES riferimenti, trasformazioni e `SignedInfo`; per i contenitori ASiC tutti i documenti coperti dalla firma |
| **Legame firma-certificato** | Attributo `signing-certificate` (CAdES/PAdES), `SigningCertificate` (XAdES) o impronta nell'intestazione firmata (JAdES) |
| **Marca temporale** | Token RFC 3161 verificato davvero: impronta, firma del token, certificato della TSA fino a una radice attendibile. Se è valida, la firma si valuta **a quella data**; viene indicato se la marca è **qualificata eIDAS** |
| **Validità del certificato** | Alla data della marca, oppure (opzione) alla data di firma dichiarata per i certificati scaduti |
| **Catena di fiducia** | Fino a una radice della Trusted List AgID, dell'archivio di sistema (Windows, portachiavi di macOS, raccolta CA della distribuzione Linux) o delle CA aggiunte; i certificati intermedi mancanti si scaricano dall'AIA |
| **Trusted List AgID** | Stato del certificatore **alla data della firma**, usando lo storico della lista (servizi poi ritirati o sospesi vengono segnalati) |
| **Qualificazione eIDAS** | QcStatements del certificato + qualificazioni della Trusted List (QSCD, firma o sigillo, criteri di policy): **firma elettronica qualificata (QES)**, sigillo qualificato, firma avanzata con certificato qualificato, firma remota… |
| **Revoca** | OCSP/CRL (soft-fail: se i server non rispondono l'esito diventa *Attenzione* e lo dice). Se i dati hanno più di 24 ore viene scritto, e l'esito ETSI è *TRY_LATER*<sup>[12]</sup> |
| **Algoritmi / uso della chiave** | Algoritmi deboli (SHA-1, MD5, RSA < 2048), fine d'uso al 31/12/2028 di RSA e DSA sotto i 3000 bit e di SHA-224<sup>[25]</sup>, abilitazione del certificato alla firma |

L'esito è **Verificato**, **Attenzione** o **Non valido**, sempre con il motivo (il primo controllo non superato). Per ogni firma ci sono anche i requisiti dell'art. 32 eIDAS e l'esito ETSI: vedi [Convalida secondo l'art. 32 eIDAS](#convalida-secondo-lart-32-eidas).

### Firme JAdES e contenitori ASiC

- **JAdES** (`.json`, `.jws`, `.jades`) è la firma in formato JSON: si leggono le forme compatta e JSON, con una o più firme, controfirme e marca temporale della firma. Se il documento non è dentro la firma, P7MReader lo cerca **nella stessa cartella**, con il nome scritto nella firma.
- **ASiC** (`.asics`, `.scs`, `.asice`, `.sce`) è uno ZIP con i documenti e le loro firme CAdES o XAdES. Ogni firma si controlla sui documenti che dichiara. Un documento **cambiato o tolto** dà *Non valido*, uno **aggiunto senza firma** dà *Attenzione*.

**Cosa non viene verificato**: *evidence record*, marche temporali d'archivio JAdES (`arcTst`), firme JAdES su intestazioni HTTP o con estensioni obbligatorie sconosciute, documenti che stanno su Internet. In questi casi l'esito lo dice; quando la parte non verificata conta per la firma, l'esito è *Attenzione*, **mai *Verificato***. P7MReader non apre gli indirizzi scritti in una firma JAdES e rifiuta le firme con algoritmo `none` o a chiave condivisa (`HS256`…). I contenitori hanno un limite di 500 MB e 5.000 file.

### Una Trusted List di cui fidarsi

La Trusted List AgID si scarica a ogni avvio (con copia in cache e copia inclusa nel programma per l'uso offline) e **non viene usata se non è autentica**:

1. la sua firma XAdES viene verificata;
2. il certificato che l'ha firmata deve essere tra quelli che la **Commissione europea** pubblica per l'Italia nella *List of Trusted Lists* (LOTL). La LOTL a sua volta vale solo se la firma uno dei certificati pubblicati dalla Commissione, anche dopo un loro cambio<sup>[26]</sup>;
3. se la lista è scaduta (*NextUpdate* superato) viene segnalato.

Una copia scaricata con firma non valida o firmatario sconosciuto viene scartata; una copia locale alterata non viene mai caricata. Lo stato è visibile in *Impostazioni → Radici attendibili* e nella barra di stato.

### Lo stesso motore in PostaReader

**[PostaReader](https://github.com/KonjikiNoYami1991/PostaReader)**, il programma fratello per leggere la posta archiviata (export Zimbra/Carbonio, `.eml`, `.msg`, `.pst`, `.mbox`), verifica gli allegati firmati con questo stesso motore: stesse regole, stessi esiti, stesso rapporto ETSI. Se P7MReader è installato sullo stesso computer, PostaReader ne legge (senza modificarle) le impostazioni di verifica: controllo della revoca, convalida rigorosa, CA aggiunte.

| Ti serve | Programma |
|---|---|
| Verificare o estrarre file firmati, anche a migliaia | **P7MReader** |
| Leggere, cercare ed esportare in PDF la posta archiviata, con gli allegati firmati già verificati | **PostaReader** |

## Convalida secondo l'art. 32 eIDAS

Oltre ai controlli tecnici, per ogni firma P7MReader applica **voce per voce i requisiti dell'art. 32, par. 1 e 2, del Regolamento (UE) 910/2014** (eIDAS) per la convalida delle firme qualificate. Li applica anche ai sigilli (art. 40) e alle firme e sigilli avanzati con certificato qualificato (art. 32 bis / 40 bis, senza l'obbligo del dispositivo qualificato). Espandendo una riga trovi la sezione *Convalida eIDAS*:

| | Requisito (art. 32, par. 1) | Come si accerta |
|---|---|---|
| a) | Certificato qualificato al momento della firma (Allegato I) | QcStatements del certificato + qualificazioni della Trusted List AgID alla data della firma |
| b) | Rilasciato da un prestatore qualificato e valido al momento della firma | Catena fino al servizio CA/QC della lista, stato del servizio in quella data, validità, revoca OCSP/CRL |
| c) | Dati per la convalida corrispondenti a quelli forniti | Firma crittografica e legame firma-certificato (*signing-certificate*) |
| d) | Dati che identificano il firmatario forniti correttamente | Nome, codice fiscale (TINIT-…), organizzazione dal certificato |
| e) | Uso di uno pseudonimo indicato chiaramente | Attributo *pseudonym* del certificato: se c'è, è scritto accanto al nome e in una nota |
| f) | Creata con un dispositivo qualificato (QSCD) | Certificato e Trusted List (anche firma remota); non richiesto per l'art. 32 bis |
| g) | Integrità dei dati firmati | Impronta, modifiche del PDF dopo la firma, copertura della firma XML |
| h) | Requisiti della firma avanzata (art. 26) al momento della firma | Legame univoco, uso della chiave, algoritmi non deboli |
| par. 2 | Problemi di sicurezza rilevati | Algoritmi deboli, revoca non accertabile, marca non valida, Trusted List scaduta o non confrontata con la LOTL UE |

La conclusione è una frase sola: *requisiti soddisfatti*, *non dimostrabili per intero* (per esempio revoca non accertabile) o *non soddisfatti*, con il primo requisito che manca. Accanto c'è l'**esito secondo ETSI EN 319 102-1** (*TOTAL-PASSED*, *TOTAL-FAILED*, *INDETERMINATE* con sotto-indicazione, come *HASH_FAILURE*, *REVOKED_NO_POE* o *TRY_LATER*) e la **qualificazione secondo ETSI TS 119 172-4** (*QESig*, *QESeal*, *AdESigQC*…), con gli stessi codici della libreria DSS della Commissione europea.

Con *Impostazioni → Verifica → Convalida rigorosa* l'esito in tabella è «Verificato» solo se la convalida ETSI dà *TOTAL-PASSED*: una revoca non accertabile, disattivata o basata su dati di più di 24 ore diventa «Attenzione».

### Norme applicate

Controllate a **gennaio 2027**. «Obbligo» vuol dire scritto in un regolamento UE; «indicazione» vuol dire scritto in uno standard tecnico, che il regolamento non impone.

| Norma | Che cosa chiede | In P7MReader |
|---|---|---|
| Regolamento (UE) 910/2014, modificato dal 2024/1183 (eIDAS 2), artt. 32, 32 bis, 40, 40 bis<sup>[11]</sup> | **Obbligo**: i requisiti che una firma deve avere per essere convalidata | Verificati voce per voce |
| Regolamento di esecuzione (UE) 2025/1945<sup>[12]</sup>: ETSI TS 119 172-4 V1.1.1 con EN 319 102-1 V1.4.1, TS 119 102-2 V1.4.1, TS 119 612 V2.3.1 | Chi segue questi standard è **presunto conforme** all'art. 32; non è l'unico modo per esserlo. Dati di revoca del firmatario di non più di 24 ore | Esiti, qualificazione e rapporto seguono questi standard; il limite di 24 ore vale per l'esito ETSI |
| ETSI TS 119 312 V2.2.1 (dicembre 2026)<sup>[25]</sup> | **Indicazione**: chiavi RSA sotto i 3000 bit non più in nuovi certificati dopo il 31/12/2026 e non più in uso dopo il 31/12/2028 | Segnalato accanto all'algoritmo; «Attenzione» solo dopo il 31/12/2028 senza una marca temporale precedente |
| ETSI TS 119 615 V1.4.1<sup>[26]</sup> | Richiamato da TS 119 172-4: come accertare che LOTL e Trusted List siano autentiche | Applicato alla LOTL e alla lista italiana |
| Regolamento di esecuzione (UE) 2026/248<sup>[27]</sup> | **Obbligo per gli enti pubblici**: dal 23/02/2027 riconoscere i formati XAdES, CAdES, PAdES, JAdES e i contenitori ASiC. La novità è JAdES: gli altri erano già previsti dalla decisione (UE) 2015/1506 | Si leggono **tutti**<sup>[29]</sup>, con i limiti scritti in [Firme JAdES e contenitori ASiC](#firme-jades-e-contenitori-asic) |
| CAD (d.lgs. 82/2005) | La riforma approvata in via preliminare a novembre 2026 non è ancora in vigore<sup>[28]</sup> | Nessun cambiamento |

ETSI ha già pubblicato versioni più recenti di alcuni standard (TS 119 172-4 V1.2.1, TS 119 612 V2.4.1): finché il regolamento non cambia, fanno fede quelle citate nella tabella.

### Rapporto di convalida ETSI, anche firmato

*Report → Rapporto di convalida ETSI (XML)* salva tutte le convalide nel formato europeo **ETSI TS 119 102-2** (v1.4.1), leggibile da altri strumenti: per ogni firma indicazione, sotto-indicazione, qualificazione, ora della convalida e della prova d'esistenza, firmatario (con l'indicazione di pseudonimo), certificati, ogni controllo e ogni requisito dell'art. 32 come vincolo valutato. Le prove automatiche lo validano contro lo **schema XSD ufficiale**.

*Report → Rapporto di convalida firmato (XML + PDF)* firma il rapporto con un tuo certificato in un file **PKCS#12** (`.p12` / `.pfx`; la password non viene mai salvata): l'XML riceve una firma **XAdES** racchiusa, come prevede lo schema ETSI, e accanto viene salvata la versione **PDF** con firma **PAdES**. Chiunque può verificare che il rapporto non è stato modificato, anche con P7MReader stesso. È lo spirito dell'art. 33, par. 1, lett. b (risultato della convalida firmato), ma resta **la tua firma**: non quella di un prestatore qualificato.

> P7MReader esegue la convalida secondo i requisiti degli artt. 32, 32 bis e 40 e le norme ETSI, come strumento tecnico, al pari dei programmi gratuiti dei certificatori. Non è un *servizio di convalida qualificato* (artt. 33 e 40): quello può offrirlo solo un prestatore di servizi fiduciari qualificato, vigilato da AgID e iscritto nella Trusted List, che restituisce un rapporto firmato o sigillato da sé (in Italia, a gennaio 2027, nella lista c'è *InfoCert QSVS*<sup>[24]</sup>). Gli esiti di P7MReader non hanno valore legale di per sé.

### Note informative: verifica tecnica e convalida qualificata

- **Verifica tecnica e servizio qualificato.** P7MReader, come GoSign, ArubaSign e gli altri programmi gratuiti, esegue sul tuo computer i controlli del processo di convalida (art. 32, con le norme del Regolamento di esecuzione 2025/1945<sup>[12]</sup>). Un *servizio di convalida qualificato* (art. 33) è un servizio offerto da un prestatore qualificato, vigilato da AgID e iscritto nella Trusted List, che convalida sui propri sistemi e restituisce un rapporto firmato o sigillato da sé<sup>[11][13]</sup>. Lo status di prestatore qualificato è giuridico, non tecnico: nessun programma lo ottiene da solo. Nella Trusted List AgID n. 226 del 02/12/2026 l'unico servizio di questo tipo è *InfoCert QSVS*<sup>[24]</sup>.
- **Valore legale.** Sta nel file firmato (`.p7m`, PDF, XML), non nello strumento con cui lo si controlla. Lo strumento dà un esito tecnico, per P7MReader come per i programmi dei certificatori. Il rapporto firmato di P7MReader dimostra *chi* ha eseguito la convalida e che il rapporto non è stato modificato, ma non ha il valore del rapporto di un prestatore qualificato.
- **Quando si usa un servizio qualificato.** Soprattutto nei flussi ad alto volume e ad alto rischio (banche, assicurazioni, PA, gare), quando serve un esito firmato da un terzo vigilato, da allegare alla documentazione o da produrre in giudizio. Nell'uso quotidiano di cittadini e professionisti la verifica locale è di solito sufficiente.
- **Conservazione nel tempo.** Per mantenere valide nel tempo le firme qualificate esiste un servizio specifico, il **servizio di conservazione qualificato** dell'art. 34 (norme nel Regolamento di esecuzione 2025/1946)<sup>[15][22]</sup>, distinto dalla convalida dell'art. 33.
- **Responsabilità del prestatore.** L'art. 13 eIDAS rende i prestatori responsabili dei danni causati per dolo o negligenza; per i prestatori qualificati spetta a loro provare di non averne colpa<sup>[11][21]</sup>. Non è un trasferimento completo del rischio: chi si affida al servizio resta responsabile delle proprie scelte.
- **Elenco AgID dei «software di verifica».** È una pagina informativa con i programmi segnalati dai produttori<sup>[1]</sup>, non il registro dei servizi qualificati: quelli sono nella Trusted List AgID<sup>[24]</sup>.
- **Collegamento a un servizio qualificato.** Esiste un protocollo europeo per i servizi di convalida remota, **ETSI TS 119 442**, citato tra le norme per l'accreditamento di questi servizi (Regolamento di esecuzione 2025/2162)<sup>[14][19]</sup>. Richiederebbe un contratto con un prestatore e l'invio della firma (o del documento) ai suoi server: P7MReader per ora non lo prevede, così i documenti restano sul tuo computer.

**Fonti sulla convalida eIDAS e sui servizi qualificati** (consultate a dicembre 2026 e gennaio 2027; il Regolamento 2025/1945 e gli standard ETSI sono stati letti nel testo ufficiale, altri atti in copie e commenti concordi, perché EUR-Lex non era sempre raggiungibile)

11. Regolamento (UE) n. 910/2014 (eIDAS), [testo consolidato su EUR-Lex](https://eur-lex.europa.eu/legal-content/IT/TXT/HTML/?uri=CELEX:02014R0910-20240520) e [testo originale](https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:32014R0910)
12. Regolamento di esecuzione (UE) 2025/1945, convalida delle firme e dei sigilli (artt. 32, 32 bis, 40, 40 bis): [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2025/1945/oj) e [commento di Diritto Bancario](https://www.dirittobancario.it/art/eidas-specifiche-per-la-convalida-di-firme-e-sigilli-elettronici-qualificati/)
13. Regolamento di esecuzione (UE) 2025/1942, servizi di convalida qualificati (art. 33): [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2025/1942/oj/ita) e [commento di Diritto Bancario](https://www.dirittobancario.it/art/e-idas-standard-normativi-applicabili-ai-servizi-di-convalida-qualificati/)
14. Regolamento di esecuzione (UE) 2025/2162, norme per l'accreditamento (cita ETSI TS 119 441, TS 119 442, EN 319 102-1, TS 119 102-2): [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:L_202502162)
15. Regolamento di esecuzione (UE) 2025/1946, servizi di conservazione qualificati (art. 34): [testo su Diritto Bancario](https://www.dirittobancario.it/wp-content/uploads/2025/10/Regolamento-di-esecuzione-UE-2025_1946.pdf)
16. AgID, [Linee guida sulla firma elettronica qualificata (2024)](https://www.agid.gov.it/sites/agid/files/2024-06/Linee_guida_firma_elettronica_qualificata.pdf)
17. Agenda Digitale, [Firma e sigillo elettronici, le regole eIDAS per verifica e convalida](https://www.agendadigitale.eu/documenti/firma-e-sigillo-elettronici-le-regole-eidas-per-verifica-e-convalida/); Land.it, [Stato dell'arte per verifica e convalida di firme digitali in UE](https://www.land.it/post/stato-dell-arte-per-verifica-e-convalida-di-firme-digitali-in-ue)
18. Art. 32 eIDAS, [testo tedesco](https://gesetze.legal/eu/vo_eu_2014_910/32); Cyberlaws, [art. 32](https://www.cyberlaws.it/en/2019/articolo-32-regolamento-eidas/) e [art. 33](https://www.cyberlaws.it/en/2019/articolo-33-regolamento-eidas/)
19. ETSI, [TS 119 442 V1.1.1](https://www.etsi.org/deliver/etsi_ts/119400_119499/119442/01.01.01_60/ts_119442v010101p.pdf) (protocollo dei servizi di convalida) e [TS 119 441 V1.3.1](https://www.etsi.org/deliver/etsi_TS/119400_119499/119441/01.03.01_60/ts_119441v010301p.pdf) (requisiti dei servizi di convalida)
20. Commissione europea, [libreria DSS su GitHub](https://github.com/esig/dss): schema XSD ETSI TS 119 102-2 v1.4.1 (copiato in `packaging/xsd`) e URI di indicazioni, sotto-indicazioni e qualificazioni usati da P7MReader
21. Responsabilità dei prestatori: [commento all'art. 30 CAD e all'art. 13 eIDAS (Edizioni Europee)](https://www.edizionieuropee.it/LAW/HTML/207/eu3_01_165.html)
22. Agenda Digitale, [Gli standard di conservazione con il regolamento eIDAS](https://www.agendadigitale.eu/documenti/gli-standard-di-conservazione-con-il-regolamento-eidas-che-ce-da-sapere/)
23. EDPS, [parere sui progetti di atti di esecuzione per la convalida (giugno 2025)](https://www.edps.europa.eu/system/files/2025-06/2025_06_06_validation_qualified_electronic_signatures_and_qualified_electronic_seals_based_on_qualified_certificates_en_1.pdf)
24. AgID, [Trusted List italiana](https://eidas.agid.gov.it/TL/TSL-IT.xml) n. 226 del 02/12/2026 (copia in `TSL-IT.xml`): servizi di tipo `QESValidation/Q`
25. ETSI, [TS 119 312 V2.2.1](https://www.etsi.org/deliver/etsi_ts/119300_119399/119312/02.02.01_60/ts_119312v020201p.pdf) (dicembre 2026), algoritmi e lunghezze delle chiavi: par. 5.1 e 8.4
26. ETSI, [TS 119 615 V1.4.1](https://www.etsi.org/deliver/etsi_ts/119600_119699/119615/01.04.01_60/ts_119615v010401p.pdf) (maggio 2026), par. 4.1; Commissione europea, [meccanismo delle pivot LOTL](https://ec.europa.eu/tools/lotl/pivot-lotl-explanation.html)
27. Regolamento di esecuzione (UE) 2026/248, formati delle firme che gli enti pubblici devono riconoscere: [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2026/248/oj)
28. Cybersecurity360, [riforma del CAD](https://www.cybersecurity360.it/cybersecurity-nazionale/riforma-del-cad-piu-competenze-cyber-ad-acn-e-nuove-regole-per-le-pa/) (26 novembre 2026)
29. ETSI, [TS 119 182-1 V1.2.1](https://www.etsi.org/deliver/etsi_ts/119100_119199/11918201/01.02.01_60/ts_11918201v010201p.pdf) (JAdES), [EN 319 162-1 V1.1.1](https://www.etsi.org/deliver/etsi_en/319100_319199/31916201/01.01.01_60/en_31916201v010101p.pdf) ed [EN 319 162-2 V1.1.1](https://www.etsi.org/deliver/etsi_en/319100_319199/31916202/01.01.01_60/en_31916202v010101p.pdf) (ASiC)

## Estrazione

- Buste `.p7m` anche **annidate** (doppia firma) o in **base64/PEM**.
- **Contenitori ASiC** (anche con più documenti) e firme **JAdES** con il documento dentro. Nelle cartelle i `.json` si considerano solo se contengono una firma.
- **Nome pulito**: spariscono `.pdf (1) (1).p7m`, `.p7m (2)`, ` - Copia`; l'estensione si ricava dal contenuto (PDF, Office, ODF, immagini, XML…).
- Stesso nome e stesso contenuto = *Già presente*; contenuto diverso = `documento (2).pdf`.
- Destinazione accanto agli originali o in una cartella a scelta; opzionalmente elimina il `.p7m` dopo l'estrazione riuscita (mai se la firma non è valida, sempre con conferma).

## Accessibilità

Interfaccia pensata secondo le **WCAG 2.1 livello AA**, senza cambiare l'aspetto grafico:

- **tutto si fa da tastiera** (vedi le scorciatoie) e il **focus è sempre visibile** quando si usa la tastiera;
- **nomi e descrizioni accessibili** per i lettori di schermo (NVDA, Narratore, JAWS); gli esiti colorati hanno sempre anche testo, e i dettagli dei controlli sono letti per intero;
- **contrasto del testo almeno 4,5:1** in tutti e due i temi (chiaro e scuro);
- il testo segue la **dimensione impostata in Windows** (*Accessibilità → Dimensioni testo*);
- le **animazioni** si possono spegnere e restano spente se in Windows sono disattivati gli effetti di animazione;
- il report HTML usa intestazioni di tabella, lingua del documento e testo alternativo per i simboli.

## Confronto con i programmi dei certificatori italiani

I certificatori (QTSP) italiani distribuiscono gratuitamente un proprio programma per firmare e verificare, e AgID ne tiene un [elenco](https://www.agid.gov.it/it/piattaforme/firma-elettronica-qualificata/software-verifica)<sup>[1]</sup>. P7MReader non li sostituisce: **non firma documenti** (firma soltanto, se vuoi, i propri rapporti di convalida), si occupa di verificare ed estrarre. Ecco cosa ha in comune con loro e cosa cambia.

| Programma | Di chi | Cosa fa | Sistemi | Note |
|---|---|---|---|---|
| **GoSign Desktop** (ex Dike) | InfoCert | Firma CAdES e PAdES, verifica di file firmati in qualsiasi formato; firma XAdES solo nella versione PRO | Windows, macOS, Linux | Senza accesso con un account InfoCert il manuale indica al massimo 5 verifiche al mese<sup>[2]</sup> |
| **ArubaSign** | Aruba | Schede *Firma* e *Verifica*, apertura dei `.p7m` | Windows, macOS (alcune guide citano anche Linux) | Gratuito<sup>[3][4]</sup> |
| **Namirial Sign** (ex FirmaCerta) | Namirial | Firma e verifica, anche da browser; servizio di verifica online gratuito | Windows 10/11, macOS 13-26, Linux (Ubuntu LTS) | <sup>[5][6]</sup> |
| **firmaOK!** | Poste Italiane | Firma, verifica di firme e marche temporali, gestione PIN/PUK di smart card e token | Windows, macOS, Ubuntu | Usabile anche solo per verificare<sup>[7]</sup> |
| **Firma4NG** | Bit4id, distribuito dalle Camere di Commercio | Firma, verifica di firme PDF e XML e di marche temporali, cifratura | Windows, macOS, Linux | <sup>[8][9]</sup> |
| **DSS demonstration** | Commissione europea | Validazione online di firme eIDAS (libreria open source DSS) | Browser | Solo per prove: i file vengono inviati ai server della Commissione<sup>[10]</sup> |

**In comune con questi programmi**

- Verifica di firme **CAdES** (`.p7m`), **PAdES** (PDF) e, nella maggior parte dei casi, **XAdES**, con catena di fiducia fino alla **Trusted List AgID** e controllo della revoca (OCSP/CRL).
- Apertura del documento contenuto nella busta `.p7m` e dettaglio di firmatario e certificato.
- Uso gratuito, programma installato sul computer.

**Cosa cambia con P7MReader**

| | P7MReader | Programmi dei certificatori |
|---|---|---|
| Firmare documenti, marcare, gestire smart card e firma remota | **No** (firma solo i propri rapporti di convalida, con un file `.p12` / `.pfx`) | Sì: è il loro scopo principale |
| Lavoro su migliaia di file e cartelle intere, con nomi puliti all'estrazione | Sì | Varia da programma a programma |
| Motivo dell'esito per ogni controllo, qualificazione eIDAS (QES, sigillo, QSCD), stato del certificatore alla data della firma | Sì, sempre visibili | Il dettaglio varia da programma a programma |
| Trusted List accettata solo se la sua firma è integra e il firmatario è quello pubblicato dalla Commissione europea (LOTL) | Sì | Non documentato pubblicamente |
| Requisiti dell'art. 32 eIDAS verificati voce per voce, esito ETSI EN 319 102-1 | Sì | Non dichiarato nei manuali consultati |
| Rapporto di convalida nel formato europeo ETSI TS 119 102-2, firmabile (XAdES + PDF PAdES) | Sì | Non dichiarato nei manuali consultati |
| Riepilogo della fattura elettronica e report CSV/HTML | Sì | Variabile |
| Aggiornamento integrato, con verifica SHA-256 del pacchetto | Sì | Dipende dal programma |
| Account, registrazione, limiti d'uso | Nessuno | Dipende: ad esempio GoSign senza accesso ha un limite mensile<sup>[2]</sup> |
| Documenti inviati a un server | Mai | Sì per i servizi di verifica online; per i programmi desktop dipende dalle funzioni usate |
| Codice sorgente | Aperto (GPL v3) | Chiuso (DSS della Commissione è open source) |
| Assistenza di un'azienda | No (progetto indipendente; eseguibili non firmati da uno sviluppatore registrato) | Sì, dal certificatore |

> Le informazioni sui programmi di terzi vengono dalle pagine e dai manuali indicati qui sotto, consultati a **novembre 2026**: funzioni, limiti e sistemi supportati possono cambiare, quindi fa fede il sito del produttore. P7MReader non è affiliato a nessuno di questi certificatori.

**Fonti**

1. AgID, [Software di verifica](https://www.agid.gov.it/it/piattaforme/firma-elettronica-qualificata/software-verifica)
2. InfoCert, [Manuale utente GoSign Desktop](https://knowledgecenter.infocert.digital/documents/Manuale_Utente_GoSign_(DESKTOP)_PDF.pdf) (consultato a novembre 2026, oggi non più in linea) e [guida GoSign Desktop PRO](https://help.infocert.digital/)
3. Università di Genova, [Vademecum strumenti Aruba (dicembre 2025)](https://ict.unige.it/sites/ict.unige.it/files/2025-12/Vademecum%20Strumenti%20ARUBA-v.4_REV_0.pdf)
4. Fastweb, [Programmi per aprire i file p7m](https://www.fastweb.it/fastweb-plus/digital-magazine/programmi-per-file-p7m/)
5. Namirial, [Namirial Sign Desktop: caratteristiche](https://docs.namirial.app/products/namirialsign/desktop/userguide/characteristics)
6. Namirial, [Verifica firma digitale](https://focus.namirial.com/it/verifica-firma-digitale/)
7. Poste Italiane, [Manuale firmaOK!](https://postecert.poste.it/firma/download/firmaOK!_manuale.pdf) e [Firma Digitale Remota](https://www.poste.it/firma-digitale-remota)
8. Bit4id, [Scheda Firma4NG](https://support.bit4id.com/files/downloads/documents/datasheet/ds_firma4_it.pdf)
9. Camera di Commercio di Cosenza, [Manuale Firma4NG 3.3](https://www.cs.camcom.gov.it/sites/default/files/Manuale_firma4ng_3.3.pdf)
10. Commissione europea, [Digital Signature Service (DSS)](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467109107/Digital+Signature+Service+-+DSS) e [documentazione della demo](https://ec.europa.eu/digital-building-blocks/DSS/webapp-demo/doc/dss-documentation.html)

## Avvio da sorgente

Richiede **Python 3.12+** (testato con 3.13, 3.14 e 3.15). Su Linux segui la guida [avvio da sorgente su Linux](#avvio-da-sorgente-su-linux), con i pacchetti di sistema per ogni distribuzione.

```bash
pip install -r requirements.txt
```

```bash
python P7MReader.py
```

Prova automatica (moduli, Trusted List, interfaccia, aggiornatore, generazione e firma del rapporto), con codice di uscita 0 se tutto è a posto:

```bash
python P7MReader.py --selftest
```

## Compilare l'eseguibile

Windows (exe singolo con icona e informazioni di versione; al termine esegue il selftest e stampa lo SHA-256):

```bash
build_p7mreader.bat
```

macOS e Linux (`.app` + `.dmg`, oppure AppImage + `.tar.gz`):

```bash
./build_p7mreader.sh
```

Le release si costruiscono da sole su GitHub Actions al push di un tag `v*` (es. `v3.4.0`) per Windows, macOS e Linux (quest'ultimo nel container `ubuntu:22.04`, per restare compatibili con glibc 2.35). Prima della pubblicazione ogni pacchetto passa il `--selftest`, la prova dell'aggiornatore (`packaging/prova_aggiornamento.py`), quella della convalida eIDAS e del rapporto ETSI firmato (`packaging/prova_convalida.py`), quella di radici di sistema e HTTPS (`packaging/prova_fiducia.py`), quella del motore su marche non attendibili, esiti conservati, PDF certificati ed estrazione (`packaging/prova_motore.py`) e quella dei formati JAdES e ASiC (`packaging/prova_formati.py`).
Le librerie sono a versione fissa: `requirements.txt` per il programma, `requirements-build.txt` per compilare; build e prove usano solo quei file.
A ogni compilazione la copia inclusa della Trusted List AgID viene sostituita con quella ufficiale, se più recente (`packaging/aggiorna_tsl.py`); senza rete resta quella presente.
Il testo della release è la sezione della versione nel changelog in testa a `P7MReader.py` (`packaging/note_release.py`); per riscrivere le note di una release già pubblicata c'è il workflow *Note delle release*. Rilanciare *Build* con il tag di una release esistente ricompila il commit di quel tag e ne sostituisce pacchetti, impronte e note. Il workflow *Pulizia release* elimina tutte le release tranne una (con i loro tag); senza la parola `ELIMINA` nel campo di conferma fa solo una prova a vuoto.
L'indice all'inizio dei README si rigenera con `python packaging/genera_indice_readme.py` dopo aver aggiunto o rinominato una sezione; la build controlla che sia aggiornato e che nessun link interno sia rotto. Il workflow *Immagini* rifà screenshot e social preview dal programma vero.

## Dove salva i dati

| Cosa | Dove (Windows) |
|---|---|
| Impostazioni | `%APPDATA%\P7MReader\impostazioni.json` |
| Trusted List AgID e LOTL UE in cache | `%APPDATA%\P7MReader\TSL-IT.xml`, `eu-lotl.xml` |
| Log degli errori | `%APPDATA%\P7MReader\errori.log` |

Su macOS e Linux la cartella è `~/.config/P7MReader`.

**Connessioni di rete**: solo verso la Trusted List AgID, la LOTL della Commissione europea, i server OCSP/CRL/AIA indicati nei certificati e, per gli [aggiornamenti](#aggiornamenti), GitHub. I documenti non vengono mai inviati da nessuna parte. Spegnere *Controllo revoca OCSP / CRL* ferma le richieste OCSP e CRL, non lo scaricamento dei certificati intermedi (AIA) che mancano nella firma.

## Licenza

Distribuito con licenza **GNU GPL v3.0** — vedi [LICENSE](LICENSE).
