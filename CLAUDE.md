# CLAUDE.md: note per le sessioni di sviluppo

P7MReader verifica firme digitali (CAdES, PAdES, XAdES, JAdES, contenitori ASiC) con Trusted List AgID e LOTL UE ed estrae i documenti firmati.
Interfaccia in italiano e inglese; documentazione in **italiano** (`README.md`) e **inglese** (`README.en.md`), da aggiornare insieme.

## Regole del progetto

- **Si lavora direttamente su `main`**: niente altri branch, nemmeno temporanei, né pull request se non richieste.
- **Nessun dato personale** della persona titolare del repository in file, commit, note, immagini o dati di prova.
- Nessun identificativo di modello AI in commit, file o note.
- Le build di rilascio le avvia la titolare da GitHub (Actions → Build).

## Struttura

| Percorso | Contenuto |
|---|---|
| `P7MReader.py` | tutto il programma (PyQt6); `APP_VERSION` e changelog in testa |
| `traduzioni_en.py` | testi inglesi: la chiave è il testo italiano passato a `T()`, quindi se cambia uno cambia anche l'altro |
| `requirements.txt`, `requirements-build.txt` | librerie a versione fissa: programma; compilazione (include la prima) |
| `TSL-IT.xml` | copia offline della Trusted List AgID, aggiornata a ogni build da `packaging/aggiorna_tsl.py` |
| `packaging/` | prove, icone, immagini, note della release, script Linux |
| `.github/workflows/build.yml` | pacchetti per Windows, macOS e Linux; con `release` crea tag e Release |
| `.github/workflows/prove-sistemi.yml` | build e prove su molte distribuzioni, a ogni push che tocca il programma e ogni lunedì |

## Motore condiviso con PostaReader

[PostaReader](https://github.com/KonjikiNoYami1991/PostaReader) contiene una copia dello stesso motore dentro `PostaReader.py`
(sezione «Codice ripreso da P7MReader»). **Una correzione al motore va portata in entrambi.** Le differenze volute sono:

- PostaReader lavora sui byte (allegati delle mail), P7MReader sui file: `analizza_*` e `_tipo_reale` hanno parametri diversi;
- PostaReader ha solo testi in italiano: la sua `T()` compone il testo senza tradurlo;
- PostaReader legge `P7MReader/impostazioni.json` senza scriverlo e tiene le liste nella propria cartella di cache;
- nome del programma nei rapporti e nel campo di firma del PDF; stile delle finestre.

Tutto il resto (controlli, esiti, ETSI, Trusted List, radici di sistema, HTTPS, limite di 50 MB ai download) deve coincidere.
`FIRMATARI_LOTL` contiene i certificati con cui la Commissione firma la LOTL: se cambiano il programma risale dalle pivot LOTL, ma a ogni
release conviene riallinearli al puntatore «EU» della LOTL. Le norme seguite sono nel README, «Norme applicate».
Nei formati JAdES e ASiC ciò che non si sa verificare (evidence record, `HttpHeaders`, `crit` sconosciuti, documenti su Internet)
dà «Attenzione» con il motivo, mai «Verificato» (`arcTst`: solo una nota); `jku`, `x5u` e `jwk` non si usano, e nessun indirizzo scritto in una firma JAdES si apre.
`"revoca": false` spegne OCSP/CRL, non lo scaricamento dei certificati intermedi (AIA): è voluto, in entrambi.

## Librerie

Le versioni stanno **solo** nei due file `requirements*.txt`; dove possibile sono le stesse di PostaReader. Per aggiornarle (serve `uv`):

```bash
printf '%s\n' PyQt6 asn1crypto pyhanko pyhanko-certvalidator cryptography lxml certifi tzdata pyinstaller pillow \
  | uv pip compile --universal --python-version 3.12 -
```

Si riportano le differenze nei file, controllando su PyPI i pacchetti per Python 3.15 e macOS. La build installa con `--no-deps` ed
esegue `pip check`: fallisce se manca una libreria. **macOS 14 minimo**: è il requisito di PyQt6 6.12 (`LSMinimumSystemVersion` nello spec).

## Rilasciare una nuova versione

1. `P7MReader.py`: `APP_VERSION`, prima riga e sezione del changelog (diventa il testo della release: senza, la release non esce).
   Il changelog si scrive con gli accenti come apostrofo (`e'`, `piu'`); `packaging/note_release.py` li converte.
2. `python packaging/versione.py` riallinea `version_info.txt`.
3. README italiano e inglese; poi `python packaging/genera_indice_readme.py`.
4. Prove qui sotto, commit e push su `main`; il workflow **Prove sui sistemi** deve essere verde.
5. La titolare avvia **Actions → Build → Run workflow** con `release` = `vX.Y.Z`.

**Pacchetto Linux**: si compila nel container `ubuntu:22.04` su `ubuntu-latest`, perché GitHub ritira la macchina `ubuntu-22.04` il
17 aprile 2027. Serve a restare compatibili con glibc 2.35 (la build si ferma se il pacchetto ne chiede una più nuova). Il container è
minimale: una libreria nuova va aggiunta al passo «Strumenti e librerie di sistema». `AGENT_TOOLSDIRECTORY` non va tolto: senza, si
userebbe il Python della macchina, compilato per una glibc più recente.

Se un job Mac risulta «cancelled» senza essere partito, GitHub non aveva macchine libere: nella pagina dell'esecuzione si usa
**Re-run failed jobs**, che tiene i pacchetti gia' pronti e poi pubblica la Release. Non serve avviare una build da capo.

## Prove

```bash
export QT_QPA_PLATFORM=offscreen
python P7MReader.py --selftest
python packaging/prova_convalida.py       # art. 32, esiti ETSI, rapporto firmato
python packaging/prova_fiducia.py         # radici di sistema, file di CA, HTTPS
python packaging/prova_motore.py          # marche non attendibili, esiti conservati, PDF certificati, estrazione
python packaging/prova_formati.py         # JAdES e ASiC: esiti, alterazioni, limiti, estrazione
python packaging/prova_aggiornamento.py   # aggiornatore, con un server locale
python packaging/genera_indice_readme.py --controlla
```

Dati di prova solo inventati. `QApplication` va creata con `sys.argv[:1]`.
