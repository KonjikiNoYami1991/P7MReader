<p align="center">
  <img src="docs/social-preview.png" alt="P7MReader" width="100%">
</p>

<p align="center">
  <a href="README.md">Italiano</a> · <b>English</b>
</p>

# P7MReader

**Digital signature verification and document extraction from `.p7m` envelopes, one at a time or by the thousand.**
Checks CAdES (`.p7m`, `.p7s`), PAdES (signed PDFs), XAdES (`.xml`, Italian FatturaPA e-invoices) and JAdES (`.json`, `.jws`) signatures, also inside ASiC containers (`.asice`, `.asics`), with a chain of trust to the **Italian AgID Trusted List (eIDAS)**, tells you *why* each signature is valid or not, and extracts the documents with a clean file name — **your files never leave your computer**.
For every signature it applies the **eIDAS Article 32** requirements item by item, gives the **ETSI EN 319 102-1** outcome and saves the European **ETSI TS 119 102-2** validation report, optionally signed.

![Signature verification](docs/screenshot-en.png)

## Contents

- [Download](#download)
  - [First start on macOS](#first-start-on-macos)
- [Linux](#linux)
  - [AppImage: run without installing](#appimage-run-without-installing)
  - [tar.gz: install for the current user](#targz-install-for-the-current-user)
  - [Distribution by distribution](#distribution-by-distribution)
  - [Running from source on Linux](#running-from-source-on-linux)
  - [If the program does not open](#if-the-program-does-not-open)
- [Language](#language)
- [How to use it](#how-to-use-it)
  - [Keyboard shortcuts](#keyboard-shortcuts)
- [Updates](#updates)
- [The verification engine](#the-verification-engine)
  - [JAdES signatures and ASiC containers](#jades-signatures-and-asic-containers)
  - [A Trusted List you can trust](#a-trusted-list-you-can-trust)
  - [The same engine in PostaReader](#the-same-engine-in-postareader)
- [Validation according to eIDAS Article 32](#validation-according-to-eidas-article-32)
  - [Standards applied](#standards-applied)
  - [ETSI validation report, optionally signed](#etsi-validation-report-optionally-signed)
  - [Information notes: technical verification and qualified validation](#information-notes-technical-verification-and-qualified-validation)
- [Extraction](#extraction)
- [Accessibility](#accessibility)
- [Compared with the Italian trust service providers' software](#compared-with-the-italian-trust-service-providers-software)
- [Running from source](#running-from-source)
- [Building the executable](#building-the-executable)
- [Where data is stored](#where-data-is-stored)
- [License](#license)

## Download

From the **[Releases](https://github.com/KonjikiNoYami1991/P7MReader/releases/latest)** page:

| System | File | Notes |
|---|---|---|
| Windows 11 (also 10) | `P7MReader-<version>-windows-x64.exe` | Single executable, no installation |
| macOS 14+ up to macOS 26 Tahoe (Apple Silicon / Intel) | `P7MReader-<version>-macOS-arm64.dmg` / `-x86_64.dmg` | Unsigned app: see [first start on macOS](#first-start-on-macos) |
| Linux x86_64 | `P7MReader-<version>-x86_64.AppImage` or `-linux-x86_64.tar.gz` | See [Linux](#linux) below |

### First start on macOS

The app is not signed by a registered Apple developer, so the first start has to be allowed once:

- **macOS 15 Sequoia and later** (macOS 26 Tahoe included): open the app, dismiss the warning, then *System Settings → Privacy & Security → Open Anyway* and confirm. The old *right click → Open* no longer works there.
- **macOS 14**: *right click the app → Open → Open*.

Or, from Terminal, after copying it to Applications:

```bash
xattr -dr com.apple.quarantine /Applications/P7MReader.app
```

The release's `SHA256SUMS.txt` lists the fingerprints to check the downloads:

```bash
sha256sum -c SHA256SUMS.txt --ignore-missing
```

## Linux

There are two packages with the same program inside. They work on x86_64 desktop distributions with glibc 2.35 or later: from the latest releases (Ubuntu 26.04 LTS and 26.10, Fedora 45, Debian 13, Linux Mint 22, openSUSE Leap 16 and Tumbleweed, Arch, RHEL/AlmaLinux/Rocky 10) back to Ubuntu 22.04, Debian 12 and Leap 15.6; the [per-distribution table](#distribution-by-distribution) says what each one needs). Neither needs administrator rights.

| Package | When to choose it |
|---|---|
| **AppImage** | A single file to download and run, no installation. Handy to try it out or keep it on a USB stick |
| **tar.gz** | A real per-user installation: application menu entry, icon, `p7mreader` command in the terminal, files open with *Open with…* |

### AppImage: run without installing

```bash
chmod +x P7MReader-*-x86_64.AppImage
```

```bash
./P7MReader-*-x86_64.AppImage
```

Or from the file manager: *Properties → Permissions → Allow executing file as program*, then double click.

The AppImage uses the current static runtime: **`libfuse2` is not needed**, only the `fusermount` program from the **`fuse3`** package, already present on almost every desktop. If you see `No suitable fusermount binary found on the $PATH`, install it:

```bash
sudo apt install fuse3
```

(Fedora, RHEL, Arch and openSUSE: package `fuse3` with `dnf`, `pacman` or `zypper`). Or, without installing anything:

```bash
./P7MReader-*-x86_64.AppImage --appimage-extract-and-run
```

**Adding it to the application menu** (optional): the easiest way is an AppImage manager such as *Gear Lever* (Flathub) or *AppImageLauncher*. By hand:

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

To update, replace `~/Applications/P7MReader.AppImage` with the new version.

### tar.gz: install for the current user

```bash
tar -xzf P7MReader-*-linux-x86_64.tar.gz
```

```bash
cd P7MReader-*-linux-x86_64
```

```bash
./installa-linux.sh
```

The script copies the program to `~/.local/opt/p7mreader`, creates the `p7mreader` command in `~/.local/bin` and adds the entry with its icon to the application menu. From then on P7MReader also appears in *Open with…* for `.p7m`, `.p7s`, PDF and XML files. The extracted folder can be deleted.

If the terminal says `p7mreader` is not found, `~/.local/bin` is not in your `PATH` (on some distributions this lasts until you log out and back in). You can add it with:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

- **Update**: extract the new version's `.tar.gz` and run `./installa-linux.sh` again. It replaces the program and keeps your settings.
- **Uninstall**: from the extracted folder, `./installa-linux.sh --rimuovi`. Settings and cache stay in `~/.config/P7MReader`: delete it by hand to remove everything.
- **Without installing**: after extracting, you can run `./P7MReader/P7MReader` directly.

### Distribution by distribution

What you need, in short, on the main families. *Packages* = AppImage and tar.gz; *Source* = [running from source](#running-from-source-on-linux) with Python.

| Family | Examples | Packages | Source |
|---|---|---|---|
| Debian / Ubuntu | Debian 13 and 12, Ubuntu 26.10, 26.04, 24.04, 22.04, Mint 22 and 21, Pop!_OS, elementary, Zorin | Yes | Yes (Debian 12 and Ubuntu 22.04: Python too old, use `uv`) |
| Fedora | Fedora 45 and 44 (Workstation, KDE), Nobara, Bazzite | Yes | Yes |
| Red Hat | RHEL, AlmaLinux, Rocky 10 | Yes | Yes |
| Red Hat 9 | RHEL, AlmaLinux, Rocky 9 | **No** (glibc 2.34) | Yes, with `python3.12` |
| Arch | Arch, Manjaro, EndeavourOS, CachyOS, Garuda | Yes | Yes |
| openSUSE | Tumbleweed, Leap 16.0 and 15.6 | Yes | Yes |
| Others | Alpine, Void musl (musl, not glibc) | **No** | Yes |

The packages already contain Python and Qt: from the system they need at most **`fuse3`** (AppImage only, usually already there) and a few **X11 graphics libraries** that can be missing on minimal desktops. Running from source always needs the graphics libraries, because PyQt6 installed with `pip` takes them from the system.

#### Debian, Ubuntu, Linux Mint and derivatives

FUSE for the AppImage:

```bash
sudo apt install fuse3
```

Graphics libraries (if the `xcb` plugin error shows up, and always for running from source):

```bash
sudo apt install libegl1 libgl1 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xkb1
```

Running from source also needs:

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

For running from source (Python with `venv` is already included):

```bash
sudo dnf install python3 git
```

On **Fedora Atomic** (Silverblue, Kinoite, Bazzite…) the AppImage with *Gear Lever* is the easiest choice, or run from source inside `toolbox`.

#### RHEL, AlmaLinux, Rocky Linux

**Version 10** behaves like Fedora: same `dnf` commands as above.

**Version 9** has glibc 2.34, older than the required 2.35: AppImage and tar.gz **do not start** (`GLIBC_2.35 not found` error). Run from source with Python 3.12 (available since 9.4):

```bash
sudo dnf install python3.12 git mesa-libEGL mesa-libGL libxcb libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms xcb-util-renderutil
```

If `xcb-util-cursor` is not found, enable EPEL (`sudo dnf install epel-release`) and try again. In the [running from source](#running-from-source-on-linux) commands, write `python3.12` instead of `python3`.

#### Arch Linux, Manjaro, EndeavourOS, CachyOS

```bash
sudo pacman -S --needed fuse3
```

```bash
sudo pacman -S --needed libglvnd libxcb libxkbcommon-x11 xcb-util-cursor xcb-util-wm xcb-util-image xcb-util-keysyms xcb-util-renderutil
```

For running from source:

```bash
sudo pacman -S --needed python git
```

Arch does not allow `pip install` into the system Python (PEP 668): the virtual environment described below is the right way. There is also `python-pyhanko` on the AUR, but it can lag behind the version on PyPI.

#### openSUSE Tumbleweed and Leap

```bash
sudo zypper install fuse3
```

```bash
sudo zypper install libglvnd libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-shape0 libxcb-xkb1
```

For running from source on Tumbleweed and Leap 16:

```bash
sudo zypper install python3 python3-pip git
```

On Leap 15.6 the default Python is 3.6: install 3.12 and use `python3.12` instead of `python3` in the commands below.

```bash
sudo zypper install python312 python312-pip git
```

#### Other distributions

- **NixOS**: start the AppImage with `appimage-run` (`nix-shell -p appimage-run --run "appimage-run ./P7MReader-*-x86_64.AppImage"`).
- **Alpine, Void musl** and other musl-based distributions: the packages do not work (they are built for glibc). Running from source remains, if the distribution provides PyQt6 for musl.
- **ARM (aarch64, Raspberry Pi…)**: there are no prebuilt packages; running from source works where `pip` finds PyQt6 for that architecture.

### Running from source on Linux

After installing your distribution's system packages (see above):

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

To check that everything is fine, `.venv/bin/python P7MReader.py --selftest` ends with exit code 0 and prints `[OK]` for every check.

**Python too old** (Debian 12, Ubuntu 22.04, Leap 15.x without `python312`…)? [`uv`](https://docs.astral.sh/uv/) downloads a recent Python into your user folder by itself, without touching the system one. Instead of the `venv` and `pip` commands:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```bash
uv venv --python 3.13 .venv
```

```bash
uv pip install --python .venv -r requirements.txt
```

Then start it as above, with `.venv/bin/python P7MReader.py`.

**A `p7mreader` command** for the source version (optional), from the `P7MReader` folder:

```bash
mkdir -p ~/.local/bin && printf '#!/bin/sh\nexec "%s/.venv/bin/python" "%s/P7MReader.py" "$@"\n' "$PWD" "$PWD" > ~/.local/bin/p7mreader && chmod +x ~/.local/bin/p7mreader
```

**Updating**: `git pull` in the folder, then the `pip install -r requirements.txt` command again: the library versions are the ones tested with that version of the program.

### If the program does not open

- Start it from a terminal to see the error message. Errors are also written to `~/.config/P7MReader/errori.log`.
- `could not load the Qt platform plugin "xcb"`: a system graphics library is missing, usually `libxcb-cursor0` (`sudo apt install libxcb-cursor0`; on Fedora `xcb-util-cursor`).
- It works on X11 and Wayland. If the window misbehaves on Wayland, try forcing X11: `QT_QPA_PLATFORM=xcb p7mreader`.

## Language

The interface is in **Italian** when the operating system is in Italian, and in **English** otherwise. It can be set manually in *Settings → Appearance → Language* (applies from the next start).

## How to use it

1. **Drag** files or folders onto the window, or use *Choose files…* / *Choose a folder…*.
2. Choose **Verify signatures** or **Extract documents**: the table fills up while the program works.
3. **Expand a row** (double click, or Enter) to see every check performed, the signer, the certificate and the document.
4. From there: open or extract the document, open/export the certificate, see the e-invoice summary, copy the report.
5. *Report* exports everything to **CSV** (Excel), an **HTML** page or the **ETSI validation report** (XML), optionally signed with your own certificate together with a PDF version.

Files and folders passed on the command line are opened right away:

```bash
P7MReader.exe document.pdf.p7m "C:\Signed deeds"
```

### Keyboard shortcuts

| Keys | Action |
|---|---|
| `Ctrl+O` | Open files |
| `Ctrl+Shift+O` | Open folder |
| `Ctrl+F` | Go to the table filter |
| `Ctrl+1` … `Ctrl+4` | Home, Verification, Extraction, Settings |
| `Enter` / `Space` | Expand or collapse the selected row |
| `Menu` / `Shift+F10` | Row actions (open, extract, certificate, copy…) |
| `Esc` | Cancel the running operation |
| `Tab` / `Shift+Tab` | Move between controls (the highlighted border shows where you are) |

## Updates

P7MReader updates itself, with no need to go back to the releases page:

- **at startup** it checks for a new version (at most **once a day**; turn it off in *Settings → Updates*);
- **whenever you like**: *Settings → Updates → Check now*.

When a new version is out you see what's new and choose *Update and restart*, *Skip this version* or *Later*. With *Update and restart* the program downloads the package for your system, checks its **SHA-256** fingerprint against the `SHA256SUMS.txt` file of the same release (if it does not match the update stops and nothing is touched) and replaces itself on restart:

| How you use it | What happens |
|---|---|
| Windows, `.exe` | The new exe replaces the current one (same path: shortcuts and file associations keep working) |
| Linux, AppImage | The new file replaces the current AppImage |
| Linux, `.tar.gz` installed with `installa-linux.sh` | The `~/.local/opt/p7mreader` folder is replaced |
| macOS, app in *Applications* (or another folder of yours) | The new app replaces the current one |
| Folder without write permission, app opened straight from the `.dmg`, running from source | The verified package is downloaded to *Downloads* and shown: you install it yourself (from source: `git pull`) |

The check only calls GitHub's public API (`api.github.com`); downloads come from `github.com`. No documents or personal data are sent.

## The verification engine

For every signature (and countersignature) these checks are performed and shown:

| Check | What it verifies |
|---|---|
| **Document integrity** | Content digest and cryptographic signature (RSA, RSA-PSS, ECDSA, EdDSA). For PDFs also **changes after signing**; for XAdES references, transforms and `SignedInfo`; for ASiC containers all the documents covered by the signature |
| **Signature-certificate binding** | `signing-certificate` attribute (CAdES/PAdES), `SigningCertificate` (XAdES) or digest in the signed header (JAdES) |
| **Timestamp** | RFC 3161 token truly verified: digest, token signature, TSA certificate up to a trusted root. When valid, the signature is assessed **at that date**; an **eIDAS qualified** timestamp is reported as such |
| **Certificate validity** | At the timestamp date or (optionally) at the claimed signing date for expired certificates |
| **Chain of trust** | Up to a root in the AgID Trusted List, the system store (Windows, macOS keychain, the Linux distribution's CA bundle) or the CAs you added; missing intermediates are downloaded via AIA |
| **AgID Trusted List** | Status of the certification authority **at signing time**, using the list history (services later withdrawn or suspended are reported) |
| **eIDAS qualification** | Certificate QcStatements + Trusted List qualifications (QSCD, signature or seal, policy criteria): **qualified electronic signature (QES)**, qualified seal, advanced signature with qualified certificate, remote signing… |
| **Revocation** | OCSP/CRL (soft-fail: if servers do not answer the result becomes *Warning* and says so). Data older than 24 hours is pointed out, and the ETSI result is *TRY_LATER*<sup>[12]</sup> |
| **Algorithms / key usage** | Weak algorithms (SHA-1, MD5, RSA < 2048), end of use on 31/12/2028 for RSA and DSA below 3000 bits and for SHA-224<sup>[25]</sup>, whether the certificate is enabled for signing |

The result is **Verified**, **Warning** or **Invalid**, always with the reason (the first failed check). Every signature also gets the eIDAS Article 32 requirements and the ETSI outcome: see [Validation according to eIDAS Article 32](#validation-according-to-eidas-article-32).

### JAdES signatures and ASiC containers

- **JAdES** (`.json`, `.jws`, `.jades`) is the JSON signature format: compact and JSON forms are read, with one or more signatures, countersignatures and the signature timestamp. If the document is not inside the signature, P7MReader looks for it **in the same folder**, under the name written in the signature.
- **ASiC** (`.asics`, `.scs`, `.asice`, `.sce`) is a ZIP holding the documents and their CAdES or XAdES signatures. Every signature is checked against the documents it declares. A document **changed or removed** gives *Invalid*, one **added without a signature** gives *Warning*.

**What is not verified**: evidence records, JAdES archive timestamps (`arcTst`), JAdES signatures over HTTP headers or with unknown mandatory extensions, documents stored on the Internet. The result says so; when the unverified part matters to the signature, the result is *Warning*, **never *Verified***. P7MReader does not open addresses written in a JAdES signature and rejects signatures with the `none` algorithm or a shared key (`HS256`…). Containers are limited to 500 MB and 5,000 files.

### A Trusted List you can trust

The AgID Trusted List is downloaded at every start (with a cached copy and a copy bundled in the program for offline use) and **is not used unless it is authentic**:

1. its XAdES signature is verified;
2. the certificate that signed it must be among those the **European Commission** publishes for Italy in the *List of Trusted Lists* (LOTL). The LOTL in turn counts only if signed with one of the certificates published by the Commission, even after they change<sup>[26]</sup>;
3. an expired list (*NextUpdate* passed) is reported.

A downloaded copy with an invalid signature or an unknown signer is rejected; a tampered local copy is never loaded. The status is shown in *Settings → Trusted roots* and in the status bar.


### The same engine in PostaReader

**[PostaReader](https://github.com/KonjikiNoYami1991/PostaReader)**, the sibling program for reading archived mail (Zimbra/Carbonio exports, `.eml`, `.msg`, `.pst`, `.mbox`), verifies signed attachments with this same engine: same rules, same results, same ETSI report. If P7MReader is installed on the same computer, PostaReader reads (without changing) its verification settings: revocation check, strict validation, added CAs.

| What you need | Program |
|---|---|
| Verify or extract signed files, even thousands of them | **P7MReader** |
| Read, search and export archived mail to PDF, with signed attachments already verified | **PostaReader** |

## Validation according to eIDAS Article 32

Beyond the technical checks, for every signature P7MReader applies **item by item the requirements of Article 32(1) and (2) of Regulation (EU) No 910/2014** (eIDAS) for validating qualified signatures. It also applies them to seals (Article 40) and to advanced signatures and seals based on a qualified certificate (Article 32a / 40a, without the qualified-device requirement). Expanding a row shows the *eIDAS validation* section:

| | Requirement (Article 32(1)) | How it is established |
|---|---|---|
| a) | Qualified certificate at the time of signing (Annex I) | Certificate QcStatements + AgID Trusted List qualifications at signing time |
| b) | Issued by a qualified provider and valid at the time of signing | Chain up to the list's CA/QC service, service status at that date, validity, OCSP/CRL revocation |
| c) | Signature validation data matching the data provided | Cryptographic signature and signature-certificate binding (*signing-certificate*) |
| d) | Data identifying the signatory correctly provided | Name, tax code (TINIT-…), organisation from the certificate |
| e) | Use of a pseudonym clearly indicated | Certificate *pseudonym* attribute: if present, it is shown next to the name and in a note |
| f) | Created by a qualified device (QSCD) | Certificate and Trusted List (remote signing included); not required for Article 32a |
| g) | Integrity of the signed data | Digest, PDF changes after signing, XML signature coverage |
| h) | Advanced signature requirements (Article 26) at the time of signing | Unique link, key usage, no weak algorithms |
| para. 2 | Security-relevant issues detected | Weak algorithms, revocation not established, invalid timestamp, Trusted List expired or not checked against the EU LOTL |

The conclusion is one sentence: *requirements met*, *cannot be fully established* (e.g. revocation not established) or *not met*, with the first missing requirement. Next to it are the **ETSI EN 319 102-1 outcome** (*TOTAL-PASSED*, *TOTAL-FAILED*, *INDETERMINATE* with a sub-indication such as *HASH_FAILURE*, *REVOKED_NO_POE* or *TRY_LATER*) and the **ETSI TS 119 172-4 qualification** (*QESig*, *QESeal*, *AdESigQC*…), using the same codes as the European Commission's DSS library.

With *Settings → Verification → Strict validation* the table shows "Verified" only when the ETSI validation gives *TOTAL-PASSED*: revocation that cannot be established, is turned off, or relies on data older than 24 hours, becomes "Warning".

### Standards applied

Checked in **January 2027**. "Obligation" means written in an EU regulation; "guidance" means written in a technical standard the regulation does not impose.

| Rule | What it asks | In P7MReader |
|---|---|---|
| Regulation (EU) No 910/2014, amended by 2024/1183 (eIDAS 2), Articles 32, 32a, 40, 40a<sup>[11]</sup> | **Obligation**: the requirements a signature must meet to be validated | Checked one by one |
| Implementing Regulation (EU) 2025/1945<sup>[12]</sup>: ETSI TS 119 172-4 V1.1.1 with EN 319 102-1 V1.4.1, TS 119 102-2 V1.4.1, TS 119 612 V2.3.1 | Following these standards gives a **presumption of compliance** with Article 32; it is not the only way to comply. Revocation data for the signer no older than 24 hours | Results, qualification and report follow these standards; the 24-hour limit applies to the ETSI result |
| ETSI TS 119 312 V2.2.1 (December 2026)<sup>[25]</sup> | **Guidance**: RSA keys below 3000 bits no longer in new certificates after 31/12/2026 and no longer in use after 31/12/2028 | Shown next to the algorithm; "Warning" only after 31/12/2028 without an earlier timestamp |
| ETSI TS 119 615 V1.4.1<sup>[26]</sup> | Referenced by TS 119 172-4: how to establish that the LOTL and Trusted Lists are authentic | Applied to the LOTL and the Italian list |
| Implementing Regulation (EU) 2026/248<sup>[27]</sup> | **Obligation for public bodies**: from 23/02/2027 recognise the XAdES, CAdES, PAdES and JAdES formats and ASiC containers. JAdES is the new one: the others were already in Decision (EU) 2015/1506 | **All** are read<sup>[29]</sup>, within the limits listed in [JAdES signatures and ASiC containers](#jades-signatures-and-asic-containers) |
| CAD (Italian Legislative Decree 82/2005) | The reform approved as a preliminary draft in November 2026 is not in force yet<sup>[28]</sup> | No change |

ETSI has already published newer versions of some standards (TS 119 172-4 V1.2.1, TS 119 612 V2.4.1): until the regulation changes, the ones in the table apply.

### ETSI validation report, optionally signed

*Report → ETSI validation report (XML)* saves all validations in the European **ETSI TS 119 102-2** format (v1.4.1), readable by other tools: for each signature the indication, sub-indication, qualification, validation and proof-of-existence time, signer (with the pseudonym flag), certificates, every check and every Article 32 requirement as an evaluated constraint. The automated tests validate it against the **official XSD schema**.

*Report → Signed validation report (XML + PDF)* signs the report with your own certificate in a **PKCS#12** file (`.p12` / `.pfx`; the password is never saved): the XML gets an enveloped **XAdES** signature, as the ETSI schema provides, and a **PDF** version with a **PAdES** signature is saved next to it. Anyone can check that the report has not been changed, P7MReader included. It follows the spirit of Article 33(1)(b) (signed validation result), but it remains **your signature**, not that of a qualified provider.

> P7MReader validates according to the requirements of Articles 32, 32a and 40 and the ETSI standards, as a technical tool, like the providers' free programs. It is not a *qualified validation service* (Articles 33 and 40): only a qualified trust service provider, supervised by AgID and listed in the Trusted List, can offer one, returning a report signed or sealed by itself (in Italy, as of December 2026, the list includes *InfoCert QSVS*<sup>[24]</sup>). P7MReader's results have no legal value by themselves.

### Information notes: technical verification and qualified validation

- **Technical verification and qualified service.** P7MReader, like GoSign, ArubaSign and the other free programs, runs on your computer the checks of the validation process (Article 32, with the standards of Implementing Regulation 2025/1945<sup>[12]</sup>). A *qualified validation service* (Article 33) is a service offered by a qualified provider, supervised by AgID and listed in the Trusted List, which validates on its own systems and returns a report signed or sealed by itself<sup>[11][13]</sup>. Qualified provider status is legal, not technical: no program obtains it on its own. In AgID Trusted List no. 226 of 2026-12-02 the only such service is *InfoCert QSVS*<sup>[24]</sup>.
- **Legal value.** It lies in the signed file (`.p7m`, PDF, XML), not in the tool used to check it. The tool gives a technical outcome, for P7MReader as for the providers' programs. P7MReader's signed report proves *who* performed the validation and that the report has not been changed, but it does not have the value of a qualified provider's report.
- **When a qualified service is used.** Mostly in high-volume, high-risk flows (banks, insurers, public administration, tenders), when an outcome signed by a supervised third party is needed, to attach to records or to produce in court. In the everyday use of citizens and professionals, local verification is usually enough.
- **Preservation over time.** To keep qualified signatures valid over time there is a specific service, the **qualified preservation service** of Article 34 (standards in Implementing Regulation 2025/1946)<sup>[15][22]</sup>, separate from the Article 33 validation.
- **Provider liability.** Article 13 eIDAS makes providers liable for damage caused intentionally or negligently; for qualified providers it is up to them to prove they were not at fault<sup>[11][21]</sup>. It is not a full transfer of risk: whoever relies on the service remains responsible for their own choices.
- **AgID list of "verification software".** It is an information page with programs reported by their vendors<sup>[1]</sup>, not the register of qualified services: those are in the AgID Trusted List<sup>[24]</sup>.
- **Connection to a qualified service.** There is a European protocol for remote validation services, **ETSI TS 119 442**, listed among the standards for accrediting these services (Implementing Regulation 2025/2162)<sup>[14][19]</sup>. It would require a contract with a provider and sending the signature (or the document) to its servers: P7MReader does not provide it for now, so your files stay on your computer.

**Sources on eIDAS validation and qualified services** (consulted in December 2026 and January 2027; Regulation 2025/1945 and the ETSI standards were read in the official text, other acts in consistent copies and commentaries, because EUR-Lex was not always reachable)

11. Regulation (EU) No 910/2014 (eIDAS), [consolidated text on EUR-Lex](https://eur-lex.europa.eu/legal-content/IT/TXT/HTML/?uri=CELEX:02014R0910-20240520) and [original text](https://eur-lex.europa.eu/legal-content/IT/TXT/?uri=CELEX:32014R0910) (Italian)
12. Implementing Regulation (EU) 2025/1945, validation of signatures and seals (Articles 32, 32a, 40, 40a): [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2025/1945/oj) and [Diritto Bancario commentary](https://www.dirittobancario.it/art/eidas-specifiche-per-la-convalida-di-firme-e-sigilli-elettronici-qualificati/) (Italian)
13. Implementing Regulation (EU) 2025/1942, qualified validation services (Article 33): [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2025/1942/oj/ita) and [Diritto Bancario commentary](https://www.dirittobancario.it/art/e-idas-standard-normativi-applicabili-ai-servizi-di-convalida-qualificati/) (Italian)
14. Implementing Regulation (EU) 2025/2162, accreditation standards (lists ETSI TS 119 441, TS 119 442, EN 319 102-1, TS 119 102-2): [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:L_202502162)
15. Implementing Regulation (EU) 2025/1946, qualified preservation services (Article 34): [text on Diritto Bancario](https://www.dirittobancario.it/wp-content/uploads/2025/10/Regolamento-di-esecuzione-UE-2025_1946.pdf) (Italian)
16. AgID, [Guidelines on qualified electronic signatures (2024)](https://www.agid.gov.it/sites/agid/files/2024-06/Linee_guida_firma_elettronica_qualificata.pdf) (Italian)
17. Agenda Digitale, [eIDAS rules for verification and validation](https://www.agendadigitale.eu/documenti/firma-e-sigillo-elettronici-le-regole-eidas-per-verifica-e-convalida/); Land.it, [State of the art of signature verification and validation in the EU](https://www.land.it/post/stato-dell-arte-per-verifica-e-convalida-di-firme-digitali-in-ue) (Italian)
18. eIDAS Article 32, [German text](https://gesetze.legal/eu/vo_eu_2014_910/32); Cyberlaws, [Article 32](https://www.cyberlaws.it/en/2019/articolo-32-regolamento-eidas/) and [Article 33](https://www.cyberlaws.it/en/2019/articolo-33-regolamento-eidas/)
19. ETSI, [TS 119 442 V1.1.1](https://www.etsi.org/deliver/etsi_ts/119400_119499/119442/01.01.01_60/ts_119442v010101p.pdf) (validation service protocol) and [TS 119 441 V1.3.1](https://www.etsi.org/deliver/etsi_TS/119400_119499/119441/01.03.01_60/ts_119441v010301p.pdf) (validation service requirements)
20. European Commission, [DSS library on GitHub](https://github.com/esig/dss): ETSI TS 119 102-2 v1.4.1 XSD schema (copied into `packaging/xsd`) and the indication, sub-indication and qualification URIs used by P7MReader
21. Provider liability: [commentary on Article 30 CAD and Article 13 eIDAS (Edizioni Europee)](https://www.edizionieuropee.it/LAW/HTML/207/eu3_01_165.html) (Italian)
22. Agenda Digitale, [Preservation standards under the eIDAS regulation](https://www.agendadigitale.eu/documenti/gli-standard-di-conservazione-con-il-regolamento-eidas-che-ce-da-sapere/) (Italian)
23. EDPS, [opinion on the draft validation implementing acts (June 2025)](https://www.edps.europa.eu/system/files/2025-06/2025_06_06_validation_qualified_electronic_signatures_and_qualified_electronic_seals_based_on_qualified_certificates_en_1.pdf)
24. AgID, [Italian Trusted List](https://eidas.agid.gov.it/TL/TSL-IT.xml) no. 226 of 2026-12-02 (copy in `TSL-IT.xml`): `QESValidation/Q` services
25. ETSI, [TS 119 312 V2.2.1](https://www.etsi.org/deliver/etsi_ts/119300_119399/119312/02.02.01_60/ts_119312v020201p.pdf) (December 2026), algorithms and key sizes: clauses 5.1 and 8.4
26. ETSI, [TS 119 615 V1.4.1](https://www.etsi.org/deliver/etsi_ts/119600_119699/119615/01.04.01_60/ts_119615v010401p.pdf) (May 2026), clause 4.1; European Commission, [pivot LOTL mechanism](https://ec.europa.eu/tools/lotl/pivot-lotl-explanation.html)
27. Implementing Regulation (EU) 2026/248, signature formats public sector bodies must recognise: [EUR-Lex](https://eur-lex.europa.eu/eli/reg_impl/2026/248/oj)
28. Cybersecurity360, [reform of the Italian CAD](https://www.cybersecurity360.it/cybersecurity-nazionale/riforma-del-cad-piu-competenze-cyber-ad-acn-e-nuove-regole-per-le-pa/) (26 November 2026, Italian)
29. ETSI, [TS 119 182-1 V1.2.1](https://www.etsi.org/deliver/etsi_ts/119100_119199/11918201/01.02.01_60/ts_11918201v010201p.pdf) (JAdES), [EN 319 162-1 V1.1.1](https://www.etsi.org/deliver/etsi_en/319100_319199/31916201/01.01.01_60/en_31916201v010101p.pdf) and [EN 319 162-2 V1.1.1](https://www.etsi.org/deliver/etsi_en/319100_319199/31916202/01.01.01_60/en_31916202v010101p.pdf) (ASiC)

## Extraction

- `.p7m` envelopes, also **nested** (double signature) or **base64/PEM**.
- **ASiC containers** (also with several documents) and **JAdES** signatures with the document inside. In folders, `.json` files are considered only if they contain a signature.
- **Clean name**: `.pdf (1) (1).p7m`, `.p7m (2)`, ` - Copia` are removed; the extension comes from the content (PDF, Office, ODF, images, XML…).
- Same name and same content = *Already present*; different content = `document (2).pdf`.
- Output next to the originals or in a folder of your choice; optionally deletes the `.p7m` after a successful extraction (never if the signature is invalid, always after confirmation).

## Accessibility

Designed following **WCAG 2.1 level AA**, without changing the look:

- **everything works from the keyboard** (see the shortcuts) and the **focus is always visible** when using the keyboard;
- **accessible names and descriptions** for screen readers (NVDA, Narrator, JAWS); coloured results always come with text, and check details are read in full;
- **text contrast of at least 4.5:1** in both themes (light and dark);
- text follows the **size set in Windows** (*Accessibility → Text size*);
- **animations** can be turned off and stay off when animation effects are disabled in Windows;
- the HTML report uses table headers, document language and text alternatives for symbols.

## Compared with the Italian trust service providers' software

Italian qualified trust service providers (QTSPs) each give away their own program to sign and verify, and AgID keeps a [list of them](https://www.agid.gov.it/it/piattaforme/firma-elettronica-qualificata/software-verifica)<sup>[1]</sup>. P7MReader does not replace them: **it does not sign documents** (it only signs, if you want, its own validation reports), it verifies and extracts. Here is what it shares with them and what is different.

| Program | By | What it does | Systems | Notes |
|---|---|---|---|---|
| **GoSign Desktop** (formerly Dike) | InfoCert | CAdES and PAdES signing, verification of signed files in any format; XAdES signing only in the PRO version | Windows, macOS, Linux | Without signing in with an InfoCert account the manual states at most 5 verifications a month<sup>[2]</sup> |
| **ArubaSign** | Aruba | *Sign* and *Verify* tabs, opens `.p7m` files | Windows, macOS (some guides also mention Linux) | Free<sup>[3][4]</sup> |
| **Namirial Sign** (formerly FirmaCerta) | Namirial | Signing and verification, also in the browser; free online verification service | Windows 10/11, macOS 13-26, Linux (Ubuntu LTS) | <sup>[5][6]</sup> |
| **firmaOK!** | Poste Italiane | Signing, signature and timestamp verification, smart card and token PIN/PUK management | Windows, macOS, Ubuntu | Can be used for verification only<sup>[7]</sup> |
| **Firma4NG** | Bit4id, distributed by the Chambers of Commerce | Signing, verification of PDF and XML signatures and timestamps, encryption | Windows, macOS, Linux | <sup>[8][9]</sup> |
| **DSS demonstration** | European Commission | Online validation of eIDAS signatures (open source DSS library) | Browser | For testing only: files are sent to the Commission's servers<sup>[10]</sup> |

**What it has in common with them**

- Verification of **CAdES** (`.p7m`), **PAdES** (PDF) and, in most cases, **XAdES** signatures, with a chain of trust to the **AgID Trusted List** and revocation checks (OCSP/CRL).
- Opening the document inside the `.p7m` envelope, with details of the signer and the certificate.
- Free of charge, installed on your computer.

**What is different with P7MReader**

| | P7MReader | Providers' programs |
|---|---|---|
| Signing documents, timestamping, smart card and remote signing | **No** (it only signs its own validation reports, with a `.p12` / `.pfx` file) | Yes: it is their main purpose |
| Thousands of files and whole folders, clean names on extraction | Yes | Varies by program |
| Reason for the outcome of every check, eIDAS qualification (QES, seal, QSCD), provider status at signing time | Yes, always shown | Level of detail varies by program |
| Trusted List accepted only if its signature is intact and the signer is the one published by the European Commission (LOTL) | Yes | Not publicly documented |
| eIDAS Article 32 requirements checked item by item, ETSI EN 319 102-1 outcome | Yes | Not stated in the manuals consulted |
| Validation report in the European ETSI TS 119 102-2 format, signable (XAdES + PAdES PDF) | Yes | Not stated in the manuals consulted |
| Italian e-invoice summary and CSV/HTML report | Yes | Varies |
| Built-in updater, with SHA-256 check of the package | Yes | Depends on the program |
| Account, registration, usage limits | None | Depends: e.g. GoSign without signing in has a monthly limit<sup>[2]</sup> |
| Documents sent to a server | Never | Yes for online verification services; for desktop programs it depends on the features used |
| Source code | Open (GPL v3) | Closed (the Commission's DSS is open source) |
| Support from a company | No (independent project; executables not signed by a registered developer) | Yes, from the provider |

> Information about third-party programs comes from the pages and manuals listed below, consulted in **November 2026**: features, limits and supported systems may change, so the vendor's website is authoritative. P7MReader is not affiliated with any of these providers.

**Sources**

1. AgID, [Verification software](https://www.agid.gov.it/it/piattaforme/firma-elettronica-qualificata/software-verifica) (Italian)
2. InfoCert, [GoSign Desktop user manual](https://knowledgecenter.infocert.digital/documents/Manuale_Utente_GoSign_(DESKTOP)_PDF.pdf) (consulted in November 2026, no longer online) and [GoSign Desktop PRO guide](https://help.infocert.digital/)
3. University of Genoa, [Aruba tools handbook (December 2025)](https://ict.unige.it/sites/ict.unige.it/files/2025-12/Vademecum%20Strumenti%20ARUBA-v.4_REV_0.pdf) (Italian)
4. Fastweb, [Programs to open p7m files](https://www.fastweb.it/fastweb-plus/digital-magazine/programmi-per-file-p7m/) (Italian)
5. Namirial, [Namirial Sign Desktop: characteristics](https://docs.namirial.app/products/namirialsign/desktop/userguide/characteristics)
6. Namirial, [Digital signature verification](https://focus.namirial.com/it/verifica-firma-digitale/) (Italian)
7. Poste Italiane, [firmaOK! manual](https://postecert.poste.it/firma/download/firmaOK!_manuale.pdf) and [Remote digital signature](https://www.poste.it/firma-digitale-remota) (Italian)
8. Bit4id, [Firma4NG datasheet](https://support.bit4id.com/files/downloads/documents/datasheet/ds_firma4_it.pdf) (Italian)
9. Chamber of Commerce of Cosenza, [Firma4NG 3.3 manual](https://www.cs.camcom.gov.it/sites/default/files/Manuale_firma4ng_3.3.pdf) (Italian)
10. European Commission, [Digital Signature Service (DSS)](https://ec.europa.eu/digital-building-blocks/sites/spaces/DIGITAL/pages/467109107/Digital+Signature+Service+-+DSS) and [demo documentation](https://ec.europa.eu/digital-building-blocks/DSS/webapp-demo/doc/dss-documentation.html)

## Running from source

Requires **Python 3.12+** (tested with 3.13, 3.14 and 3.15). On Linux follow [running from source on Linux](#running-from-source-on-linux), with the system packages for each distribution.

```bash
pip install -r requirements.txt
```

```bash
python P7MReader.py
```

Automatic check (modules, Trusted List, interface, updater, report generation and signing), exit code 0 when everything is fine:

```bash
python P7MReader.py --selftest
```

To force a language, set `P7MREADER_LANG=en` or `P7MREADER_LANG=it`.

## Building the executable

Windows (single exe with icon and version info; runs the self-test and prints the SHA-256 at the end):

```bash
build_p7mreader.bat
```

macOS and Linux (`.app` + `.dmg`, or AppImage + `.tar.gz`):

```bash
./build_p7mreader.sh
```

Releases are built automatically on GitHub Actions when a `v*` tag (e.g. `v3.4.0`) is pushed, for Windows, macOS and Linux (the latter in the `ubuntu:22.04` container, to stay compatible with glibc 2.35). Before publication every package passes the `--selftest`, the updater test (`packaging/prova_aggiornamento.py`), the eIDAS validation and signed ETSI report test (`packaging/prova_convalida.py`), the system roots and HTTPS test (`packaging/prova_fiducia.py`), the engine test on untrusted time-stamps, cached outcomes, certified PDFs and extraction (`packaging/prova_motore.py`) and the JAdES and ASiC format test (`packaging/prova_formati.py`).
Library versions are pinned: `requirements.txt` for the program, `requirements-build.txt` for building; builds and tests use only those files.
On every build the bundled copy of the AgID Trusted List is replaced with the official one if it is newer (`packaging/aggiorna_tsl.py`); without a network the existing copy is kept.
The release text is the version's section of the changelog at the top of `P7MReader.py` (`packaging/note_release.py`); to rewrite the notes of a release already published there is the *Note delle release* workflow. Running *Build* again with the tag of an existing release rebuilds that tag's commit and replaces its packages, fingerprints and notes. The *Pulizia release* workflow deletes every release but one (with their tags); without the word `ELIMINA` in the confirmation field it only does a dry run.
The table of contents at the top of the READMEs is regenerated with `python packaging/genera_indice_readme.py` after adding or renaming a section; the build checks that it is up to date and that no internal link is broken. The *Immagini* workflow remakes the screenshots and the social preview from the real program.

## Where data is stored

| What | Where (Windows) |
|---|---|
| Settings | `%APPDATA%\P7MReader\impostazioni.json` |
| Cached AgID Trusted List and EU LOTL | `%APPDATA%\P7MReader\TSL-IT.xml`, `eu-lotl.xml` |
| Error log | `%APPDATA%\P7MReader\errori.log` |

On macOS and Linux the folder is `~/.config/P7MReader`.

**Network connections**: only to the AgID Trusted List, the European Commission LOTL, the OCSP/CRL/AIA servers named in the certificates and, for [updates](#updates), GitHub. Documents are never sent anywhere. Turning off the *OCSP / CRL revocation check* stops OCSP and CRL requests, not the download of intermediate certificates (AIA) missing from the signature.

## License

Released under the **GNU GPL v3.0** — see [LICENSE](LICENSE).
