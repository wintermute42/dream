<p align="center"><img src="static/icons/logo.svg" alt="Dream – ein träumendes, leuchtendes Mandala" width="128" height="128"></p>

<h1 align="center">Dream</h1>

<p align="center"><b>Live-KI-Visuals für VJs, Künstler und Installationen</b><br>
<i>Deutsch · English: <a href="README.md">README.md</a></i></p>

<p align="center"><a href="#installation-in-drei-befehlen">Installieren</a> · <a href="#auf-einen-blick">Schnellstart</a> · <a href="#starten">Starten</a> · <a href="#bedienung">Bedienung</a> · <a href="#fernbedienung-per-handy">Handys</a> · <a href="#dreamy-eyes--ein-handy-als-träumende-augen-installation">Dreamy Eyes</a> · <a href="#bewegung">Bewegung</a> · <a href="#scaleway-gpu">Cloud-GPU</a> · <a href="#wenn-etwas-hakt">Hilfe</a> · <a href="#lizenzen">Lizenzen</a></p>

Dream ist ein endloser, sich ständig verwandelnder Bilderstrom: Ein schnelles Bildmodell (SD-Turbo bzw. SDXL-Turbo)
verwandelt jedes Bild ins nächste. Es läuft auf einem Mac mit Apple Silicon im Browser, nur unter
`127.0.0.1`. Gerechnet wird wahlweise **lokal** auf der Apple-GPU oder auf einer gemieteten **Cloud-GPU** (RunPod, Rechenzentren in Europa).

<p align="center"><img src="docs/images/dreams.webp" alt="Sechs Bilder, die Dream mit SD-Turbo gemalt hat: ein Quallennebel, ein Lotostempel in der Dämmerung, ein Koi zwischen Galaxien, leuchtende Pilze unter Nordlicht, ein Wal über den Wolken, ein Neon-Kaleidoskop" width="900"></p>

<p align="center"><b>Neu hier? <a href="https://wintermute42.github.io/dream/de.html">Die Kurzanleitung</a></b> zeigt Dream in Bildern und Filmen: der erste Traum in fünf Minuten, dann zwölf Rezepte.</p>

<h3 align="center">Hier unten steht viel Text. Ehrlich gesagt: Geh einfach spielen. Viel Spaß.</h3>

## Inhalt

**Loslegen**

- [Installation in drei Befehlen](#installation-in-drei-befehlen)
- [Auf einen Blick](#auf-einen-blick)
- [Starten](#starten)
  - [Aktualisieren](#aktualisieren)
- [Ordner und eigene Einstellungen](#ordner-und-eigene-einstellungen)

**Spielen**

- [Bedienung](#bedienung)
  - [Tiefenlicht (Licht im Raum des Bildes)](#tiefenlicht-licht-im-raum-des-bildes)
  - [Motiv verwandeln (Menschen vor der Kamera, Bilder, Clips)](#motiv-verwandeln-menschen-vor-der-kamera-bilder-clips)
  - [Das neue Bedienfeld (Prototyp)](#das-neue-bedienfeld-prototyp)
  - [Autopilot](#autopilot)
  - [Bilder und Clips per Prompt](#bilder-und-clips-per-prompt)
  - [Clip-Library](#clip-library)
  - [Unterbewusstsein (Szenen im Hintergrund)](#unterbewusstsein-szenen-im-hintergrund)
- [Playlists und Autostart](#playlists-und-autostart)
- [Ausgabe auf Beamer oder zweitem Monitor (16:9)](#ausgabe-auf-beamer-oder-zweitem-monitor-169)
- [Als Quelle in Resolume (Syphon)](#als-quelle-in-resolume-syphon)
- [Aufnehmen, was das Publikum sieht](#aufnehmen-was-das-publikum-sieht)
- [Ein Musikvideo aus einem Lied und eigenen Bildern](#ein-musikvideo-aus-einem-lied-und-eigenen-bildern)
- [Raumlicht (WLED)](#raumlicht-wled)
- [Hue-Lampen träumen mit](#hue-lampen-träumen-mit)
- [Sternprojektoren träumen mit](#sternprojektoren-träumen-mit)

**Handys und Tablets**

- [Fernbedienung per Handy](#fernbedienung-per-handy)
  - [Dream Remote (Gäste) und Dream Control (du)](#dream-remote-gäste-und-dream-control-du)
  - [Dream Control über https und als App](#dream-control-über-https-und-als-app)
  - [Auf dem Tablet (Android, #141)](#auf-dem-tablet-android-141)
  - [Live-Kamera und Bewegung des Control-Geräts](#live-kamera-und-bewegung-des-control-geräts)
  - [Wenn das Handy nicht verbindet](#wenn-das-handy-nicht-verbindet)
- [Dreamy Eyes – ein Handy als träumende Augen (Installation)](#dreamy-eyes--ein-handy-als-träumende-augen-installation)
- [Traum-Fenster – alte Handys und Tablets als Fenster zum Traum](#traum-fenster--alte-handys-und-tablets-als-fenster-zum-traum)

**Bewegung und Controller**

- [Bewegung](#bewegung)
  - [Lichtspuren träumen (Quelle „Leuchtspuren“)](#lichtspuren-träumen-quelle-leuchtspuren)
  - [Umrisse erhalten (ControlNet, #113)](#umrisse-erhalten-controlnet-113)
  - [Pose formt die Figur (ControlNet)](#pose-formt-die-figur-controlnet)
  - [Tiefe formt die Figur (ControlNet)](#tiefe-formt-die-figur-controlnet)
- [Flowtrack](#flowtrack)
  - [Personen: ein Profil je Person](#personen-ein-profil-je-person)
  - [Leuchtende Poi (LED-Poi)](#leuchtende-poi-led-poi)
- [Tanz](#tanz)
  - [Dream Dance: die Seite, die Kupplung, die Sets](#dream-dance-die-seite-die-kupplung-die-sets)
  - [Die Sätze – was dein Tanz bewirkt](#die-sätze--was-dein-tanz-bewirkt)
  - [Eigene Bewegungen – eine Bewegung lernen](#eigene-bewegungen--eine-bewegung-lernen)
  - [Eigene Grundbewegungen – ein Regler durch Vormachen](#eigene-grundbewegungen--ein-regler-durch-vormachen)
  - [Tanz-Labor](#tanz-labor)
- [MIDI-Controller](#midi-controller)
- [Drehregler-Box (8 Knöpfe am Empfänger)](#drehregler-box-8-knöpfe-am-empfänger)
- [Sensor-Eingang (Bewegung im Dunkeln: Handy am Arm, später Armband)](#sensor-eingang-bewegung-im-dunkeln-handy-am-arm-später-armband)
- [Getragene Geräte (StickS3 am Handgelenk)](#getragene-geräte-sticks3-am-handgelenk)

**Cloud-GPU**

- [Cloud-GPU](#cloud-gpu)
  - [Benutzen](#benutzen)
- [RunPod-GPU](#runpod-gpu)
- [Scaleway-GPU (zurzeit nicht verfügbar)](#scaleway-gpu-zurzeit-nicht-verfügbar)

**Claude**

- [Claude](#claude)
  - [Einmal anmelden](#einmal-anmelden)
  - [Budget und was es gekostet hat](#budget-und-was-es-gekostet-hat)
  - [Das Claude-Feld](#das-claude-feld)
  - [Sprache: zuerst Claude, dann das lokale Modell](#sprache-zuerst-claude-dann-das-lokale-modell)
  - [Ohne Claude](#ohne-claude)

**Hilfe und mehr**

- [Wenn etwas hakt](#wenn-etwas-hakt)
- [Platz und Entfernen](#platz-und-entfernen)
- [Abnahme](#abnahme)
- [Tests](#tests)
- [Eine Einstellung hinzufügen](#eine-einstellung-hinzufügen)
- [Lizenzen](#lizenzen)

---

## Installation in drei Befehlen

Auf einem Mac mit Apple Silicon (M1 oder neuer) und 16 GB Arbeitsspeicher oder mehr, mit installiertem [Homebrew](https://brew.sh):

```bash
brew install uv
git clone https://github.com/wintermute42/dream && cd dream
./dream.sh --open
```

Der erste Start installiert die Python-Pakete selbst; beim ersten Bild wird das Bildmodell geladen (etwa 2,6 GB,
einmalig). Optionales (Ollama, ffmpeg, eine Cloud-GPU) steht unter [Starten](#starten).

<sub>[↑ Inhalt](#inhalt)</sub>

## Auf einen Blick

| Was | Befehl / Adresse |
|---|---|
| Starten (nur dieser Mac) | `./dream.sh` |
| Starten mit Handy-Fernbedienung | `./dream.sh --lan` |
| Bedienfeld und Bühne | http://127.0.0.1:7860 (selbst öffnen, oder `./dream.sh --open`) |
| Bildausgabe für Beamer (rechnet nicht mit) | http://127.0.0.1:7860/output, Knopf „⧉ Ausgabe öffnen“ oder `dream.sh --beamer` |
| Nur Bühne, ohne Bedienelemente | http://127.0.0.1:7860/?stage=1 (oder `dream.sh --stage`), dann **F** |
| Handy verbinden | auf der Bühne **Q** → QR-Code scannen (siehe unten) |
| Alle Optionen | `./dream.sh --help` |
| Beenden | Strg+C im Terminal |
| Cloud-GPU prüfen | `./dream-cloud status` |

<sub>[↑ Inhalt](#inhalt)</sub>

## Starten

**Was du brauchst:**

| | Nötig | Wofür |
|---|---|---|
| Mac mit Apple Silicon (M1 oder neuer), 16 GB Arbeitsspeicher oder mehr | ja | lokal rechnen (SD-Turbo; SDXL-Turbo braucht mehr Speicher oder die Cloud) |
| [uv](https://docs.astral.sh/uv/) (`brew install uv`) | ja | `dream.sh` installiert die Python-Pakete selbst |
| etwa 3 GB freier Platz (SDXL-Turbo: etwa 7 GB mehr) | ja | die Modelle, beim ersten Gebrauch geladen |
| Chrome (oder ein anderer aktueller Browser) | ja | Bedienfeld und Bühne; Chrome für `--beamer` und die installierbaren Apps |
| [Ollama](https://ollama.com) mit `llama3.2:3b` | optional | gesprochene Prompts, KI-Playlists, Wörter für ruhig/wild, wenn Claude nicht gefragt wird (Dream startet es selbst) |
| `ffmpeg` (`brew install ffmpeg`) | optional | Clips als Video speichern |
| Ein [RunPod](https://www.runpod.io/)-Konto | optional | eine Cloud-GPU statt der des Macs |

Auf dem Mac:

```bash
./dream.sh
```

Dream öffnet **kein** Browserfenster von selbst; nach etwa 15 Sekunden steht im Terminal „Dream ist bereit“ mit den
Adressen. Dann http://127.0.0.1:7860 im Browser öffnen (oder gleich `./dream.sh --open`). **Gerechnet wird nur,
während Bedienfeld oder Bühne in einem Browser offen sind** – das Ausgabefenster allein rechnet nicht. Beenden mit Strg+C. Beim ersten lokalen Bild wird
SD-Turbo geladen (etwa 2,6 GB, einmalig) – die Bühne zeigt das mit einem Badge an, das Terminal den Fortschritt; das erste
Bild nach jedem Start dauert ein paar Sekunden.

Läuft Dream schon im Hintergrund (ohne Terminal), beendest du es mit `pkill -f "uvicorn server:app"`.

<sub>[↑ Inhalt](#inhalt)</sub>

### Aktualisieren

Nach neuen Funktionen (oder wenn etwas fehlt, das hier beschrieben ist):

```bash
cd <Dream-Ordner> && git switch main && git pull
```

Danach Dream mit Strg+C beenden und neu starten – ein laufendes Dream behält sonst den alten Stand. Neue
Python-Pakete installiert `dream.sh` beim Start von selbst.

**Seiten, die noch offen sind** (#262), merken das Update von selbst – sie fragen Dream alle 20 Sekunden, welchen Code
es ausführt. Eine Seite, die jemand bedient (die Bühne mit dem Bedienfeld, Dream Control, die Handy-Fernbedienung, die
Seiten von Dream Dance und Flowtrack), zeigt unten links einen kleinen Hinweis: **„Dream wurde aktualisiert – lade
diese Seite neu, damit alles zusammenpasst.“** mit **Seite neu laden** (auf der Bühne setzt das Bild kurz aus) und
**Später** (fragt in einer halben Stunde wieder). Die Bühne lädt nie von selbst neu, und im Vollbild der Bühne zeigt
sich der Hinweis nicht. Die Seiten, die niemand bedient – das Ausgabefenster, Dreamy Eyes, Traum-Fenster – laden in
einem ruhigen Moment selbst neu: sobald Dream zweimal mit dem neuen Code geantwortet hat (der Neustart ist durch), nach
einer eigenen Wartezeit von 5–45 Sekunden (damit nicht mehrere Geräte zugleich dunkel werden) und erst nach einer
Minute ohne Hand darauf. Mit `DREAM_RELOAD=manual` in `dream.env` (oder `&reload=manual` an der Adresse eines Geräts)
zeigen sie stattdessen den Hinweis. Eine Seite von Dream Dance oder Flowtrack, die aus einem älteren Bühnenfenster
geöffnet wurde, bittet darum, die Bühne neu zu laden. Nur Code zählt: Ein Neustart ohne Update, eine geänderte
Einstellung oder ein neues Bild bringen den Hinweis nie.

Zum Ausprobieren eines Tickets vor der Abnahme: `git switch <branch>` (steht im Ticket), danach zurück mit
`git switch main`.

Paket-Updates kommen von Dependabot (`.github/dependabot.yml`): eine Lösung für eine bekannte Sicherheitslücke sofort,
sobald sie veröffentlicht ist, alles andere einmal im Monat als ein Pull Request für die Python-Pakete und einer für
die GitHub Actions. Die Pakete, von denen die Bild- und Sprachmodelle abhängen (torch, diffusers, transformers,
accelerate, peft, mlx-whisper, huggingface-hub, safetensors, tokenizers), bekommen so nur Sicherheits-Updates: Eine neue
Version kann den Look oder das Tempo des Traums ändern, deshalb werden sie von Hand hochgezogen und mit dem echten
Modell gemessen (siehe [Tests](#tests)). Jeder dieser Pull Requests läuft wie jeder andere durch die Tests und wird von
Hand gemergt.

## Ordner und eigene Einstellungen

Alle Befehle hier laufen im **Dream-Ordner** (dort, wo dieses Repository liegt): `cd <Dream-Ordner>`, dann `./dream.sh`.
Die Bewegungserkennung ist in Dream eingebaut; das separate Programm flowtrack braucht Dream nicht mehr.

**Einstellungen auf diesem Mac** (Pfade, Ports, Kamera) gehören in `~/.config/dream/dream.env` – nicht ins Repository.
`dream.sh` liest die Datei bei jedem Start, eine Zeile pro Einstellung:

```bash
DREAM_PORT=7860
```

**Andere Ordner** (eine zweite Installation auf demselben Mac, ein Testlauf): drei Einstellungen verlegen Dreams eigene
Ordner – in `dream.env` oder in der Umgebung; ohne sie bleibt alles, wo es ist:

| Einstellung | Standard | Darin |
|---|---|---|
| `DREAM_STATE_DIR` | `~/.local/state/dream` | Einstellungen (`state.json`), die Schlüssel der Fernbedienung, die Zertifikate, Uploads, Stilbilder |
| `DREAM_CONFIG_DIR` | `~/.config/dream` | `dream.env` selbst, eigene Playlists, MIDI-, Sensor- und Bewegungs-Zuordnungen |
| `DREAM_SAVE_DIR` | `~/Pictures/Dream` | mit 💾 behaltene Bilder und Clips |

`dream.sh`, `dream-cloud` und `install-autostart.sh` nehmen dieselben Ordner; der Autostart liest auch `DREAM_PORT` aus
`dream.env`.

**Eine Testkopie** (Neues ausprobieren, ohne dein echtes Dream anzufassen): `./dream.sh --test-copy` startet Dream mit
eigenen Ordnern unter `~/dream-test-copy` (`state`, `config`, `pictures`; ein anderer Ort: `--test-copy=<Ordner>`) auf
Port **7870** (https 7470, Sensoren 7170) – egal, was in einer `dream.env` steht. Die echten Einstellungen, Schlüssel,
Tabellen und Bilder bleiben, wie sie sind. Damit sie mit deinen Einstellungen startet, kopiere einmal deine
`dream.env` hinein:

```bash
mkdir -p ~/dream-test-copy/config && cp ~/.config/dream/dream.env ~/dream-test-copy/config/
./dream.sh --test-copy --open        # Bedienfeld: http://127.0.0.1:7870/
```

Das echte Dream und die Kopie nicht gleichzeitig auf der Cloud-GPU rechnen lassen: beide bräuchten den Port 7861 des
Cloud-Tunnels. Entfernen: `rm -rf ~/dream-test-copy`.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Bedienung

<p align="center"><img src="docs/images/panel-de.webp" alt="Das Bedienfeld am Mac: links die Karten mit den Reglern, rechts die Bühne mit dem Traum" width="900"></p>

Das Bedienfeld ist eine breite Spalte links, die Vorschau steht rechts daneben (Taste H blendet das Bedienfeld aus,
dann füllt die Vorschau den Bildschirm). Die Breite lässt sich an der Kante ziehen und wird gemerkt. Die Bereiche
(Quelle & Prompt · Traum · Szenen & Playlists · Bewegung · Musik · Ausgabe · Rechnen)
stehen als offene Karten in Spalten nebeneinander. Die Aufteilung passt sich dem Bildschirm an, sodass
alles ohne Scrollen sichtbar ist: Die Karten werden in ihrer Reihenfolge möglichst gleichmäßig auf die Spalten verteilt,
die Schrift im Bedienfeld wird bei Bedarf etwas kleiner (bis 12 px), und reicht das nicht, wird das Bedienfeld etwas
breiter und die Vorschau kleiner (nur auf sehr kleinen Bildschirmen scrollt das Bedienfeld).

**Fester Aufbau (#121):** Die Karten werden nur verteilt, wenn sich die Form des Bedienfelds ändert – beim Start,
wenn sich die Fenstergröße ändert, beim Ziehen der Kante und beim Wechsel des Bildformats. Sonst bleibt jede Karte in ihrer Spalte:
Zuklappen, neue Texte, Diagnose oder Taste H verschieben nichts in eine andere Spalte (nur die Karten
darunter in derselben Spalte rücken nach), und die Schrift ändert sich nicht mehr von selbst. Wird eine Karte später
länger, scrollt der Kartenbereich statt umzubauen.
- **🔓/🔒 Aufbau sperren** (oben rechts im Bedienfeld, gemerkt pro Gerät) – für die Show: Eine zugeklappte Karte behält ihren Platz als
  gestrichelter Rahmen, sodass auch in ihrer Spalte nichts nachrückt, und Fenstergröße oder Bildformat passen nur noch
  die Vorschau an, die Karten bleiben stehen. Nur das Ziehen der Kante verteilt auch gesperrt neu.
  Entsperren holt nach, was sich in der Zwischenzeit geändert hat.

**Unter der Vorschau** stehen immer **Pause, Neu, Vollbild, Speichern**, die **Statuszeile** und die **Auslastung**, jede Sekunde neu:
KI-Bilder pro Sekunde, GPU-Zeit pro Bild, wie viel Prozent der Zeit die KI rechnet, Anzeige-fps, Bildgröße und
Modell, CPU von Dream und dem ganzen Mac, Speicher von Dream, GPU-Speicher und Speicher gesamt (sowie
Bewegungs-Werte pro Sekunde, wenn die Bewegung an ist). Rot heißt: am Anschlag. Bleibt unter der Vorschau Platz (vor
allem bei 16:9), wandern Karten wie Rechnen und Ausgabe dorthin. Die Werte gibt es auch als JSON unter
http://127.0.0.1:7860/stats.

**Die Statuszeile** (#358) zeigt jeden Zustand als ein Symbol an einem festen Platz – während einer Show muss man nichts
lesen, und nichts wird abgeschnitten: ⏸ Pause · 💻/☁ wer rechnet (Mac oder Cloud-GPU) · ⏳ Bildmodell (lädt, Fehler,
Speicher knapp) · 🤖 Autopilot · ▶ Playlist · ♪ Musik (blinkt im Takt) · 🕺 Bewegung und in Dream Dance die Kupplung ·
🐢 entlastet · ● Aufnahme · ■ Blackout oder Master-Helligkeit · ⧉ Ausgaben und Syphon · 🎛 MIDI, Drehregler-Box, Sensor,
Armband · 📱 ein Handy, das Kamera oder Bewegung leiht. **Gedimmt** = aus, **farbig** = an, **gelb** = hinschauen (Pause,
Blackout, die Cloud-GPU kostet Geld), **rot** = Fehler (keine Kamera für Bewegung, Armband weg, Modell nicht geladen). Die
Worte stehen im Tooltip (Maus) und kommen beim Antippen (oder Enter) als kurze Notiz über der Zeile; Screenreader lesen
sie vor. Die Zeile ändert weder Höhe noch Breite, egal wie viele Zustände an sind. Ein kurzes Ereignis („Zurückgesetzt“,
„Der Traum beginnt neu“) liegt ein paar Sekunden über der Zeile und verschiebt nichts. Das neue Bedienfeld und Dream
Control zeigen dieselben Symbole an denselben Plätzen, soweit sie sie kennen (Pause, Rechnen, Autopilot, Playlist, Musik,
Bewegung, Aufnahme, Master). #359: ♪ zeigt Musik nur, wo Musik klingt – ist **Musikdatei** gewählt, aber keine
Datei (noch nicht, oder nach einem Neuladen wieder nicht: der Browser kann die Datei nicht behalten), ist es gelb und sagt
„♪ Musikdatei: keine gewählt – Datei …“.

**📏 Messen** (unter der Auslastung, #180) läuft 60 s mit festen Einstellungen (fester Prompt und Seed, 512 px, 2 Schritte,
ohne Effekte, Umrisse, Pose oder Stil; danach ist alles wie vorher) und zeigt, wohin die Zeit eines Bildes geht: Warten,
Eingangsbild dekodieren, Warten auf die GPU, Prompt kodieren, UNet, Decoder, Kodieren, das Flussfeld (#205: es wird neben
dem nächsten Bild geschätzt, seine Zeit gehört also nicht zur Zeit des Bildes) und Senden – Mittel, Median und die
langsamsten 5 % in Millisekunden –, dazu, wie flüssig jede offene Seite währenddessen gezeichnet hat (Bühne, Dream Remote,
Dreamy Eyes: Bilder pro Sekunde, Frame-Zeit, Anteil langsamer Frames; für die Bühne auch, was das Bild zeichnet, #204:
die Grafikkarte mit WebGL 2 oder ohne sie Canvas 2D, und #205: für wie viele KI-Bilder ein Flussfeld kam und was eines
gekostet hat – diese Zeile sagt es auch für die Cloud-GPU, deren eigene Teile die Tabelle nicht zeigt). Die Tabelle steht auch im Terminal und als JSON in
`~/.local/state/dream/measure/`, um eine Änderung vorher und nachher zu vergleichen. Beim Messen werden die Teile zusammen
mit der GPU gestoppt, deshalb ist der Lauf selbst etwas langsamer als sonst. Starten können ihn nur Dream Control und der Mac.
- Die Schrift im Bedienfeld passt sich selbst an (#125: Show-Ansicht, A−/A+ und Nachtmodus gibt es dort nicht mehr).
- **DE | EN – Sprache (#132):** oben rechts im Bedienfeld und am Handy. Die ganze Oberfläche (Bühne, Handy, Ausgabe,
  Meldungen von Dream und der Cloud-GPU) gibt es auf Deutsch und Englisch; gemerkt pro Gerät, beim ersten Mal nach der
  Sprache des Browsers. Ein Wechsel übersetzt die Seite an Ort und Stelle (#359): nichts lädt neu – eine Musikdatei
  spielt weiter, Musikreaktion, Kamera und Traum laufen weiter. Code, Doku und gespeicherte
  Namen sind Englisch (#133), die deutschen Texte liegen in `static/i18n/de.json` – auch die deutschen Namen der
  mitgelieferten Playlists und Musik-Muster („Fire“ heißt auf Deutsch „Feuer“). Terminal-Meldungen (`dream.sh`,
  `dream-cloud`, Autostart) folgen der Systemsprache bzw. `DREAM_LANG=de`. Was die Bühne ans Handy meldet
  (Autopilot-Zeile, „Jetzt läuft“), kommt in der Sprache der Bühne. Prüfen: `python3 scripts/i18n_check.py` meldet
  jeden Text ohne deutsche Fassung.
- **Das Bedienfeld ist die Hauptkontrolle (#241):** Alles, was Dream Control einstellen oder auslösen kann, kann auch
  das Bedienfeld auf dem Mac – beschriftet und in der Karte, in die es gehört. Dream Control kann nie mehr; nur was das
  Handy selbst beiträgt (seine eigene Kamera, seine Bewegung und seinen leuchtenden Bildschirm leihen, Karte „Dieses
  Gerät“) und wie die Seite auf dem Handy aussieht (Schriftgröße, Nachtfarben, ihre Live-Vorschau), bleibt Dream
  Control vorbehalten. Ein Test (`tests/test_panel_parity.py`) hält das fest. Seit #241 hat das Bedienfeld außerdem:
  - **Master-Helligkeit und ■ Blackout** zusammen oben in der Karte **„Ausgabe“**, wie ein Master-Fader am Pult: Sie
    wirken nur auf das, was Publikum, Beamer und Syphon sehen. Blackout fährt den Master auf Schwarz und, noch einmal
    gedrückt, zurück auf die Helligkeit davor (solange es schwarz ist, leuchtet der Knopf; die Statuszeile zeigt ■ in Gelb).
    Derselbe Knopf steht in Dream Control in der Karte „Ausgabe“ und in der Show-Leiste, und eine MIDI-Taste kann es
    auch; „↺ Zurücksetzen“ bringt den Master auf 100 %.
  - **■ Beenden** unter der Kamera-Wahl (Karte „Eingang & Prompt“), solange ein anderes Gerät seine Live-Kamera leiht
    (Dream Control, Dreamy Eyes): Es sagt, wer es ist, und beendet sie.
  - **● Aufnehmen** fürs Tanz-Labor im Teil „Dream Dance“ der Bewegungskarte, solange das Labor
    auf seiner Seite offen ist.
- Die Handy-Fernbedienung hat Show, A−/A+ und 🌙 weiterhin; ihre Abschnitte lassen sich durch Tippen auf die Überschrift zuklappen.
  Auf dem Handy ist ihr Kopf eine Zeile (#360): „Dream“ und **☰** – Entlasten, Reset, Show, A−/A+, 🌙, DE | EN und
  Vollbild öffnen sich darunter als Menü (Tippen daneben oder Escape schließt es).

- **Rechnen auf:** „Lokal (Mac)“ oder „Cloud-GPU“. Umschalten geht jederzeit, ohne Neustart. Das **Abzeichen** oben
  in der Karte sagt, wer gerade rechnet – „Rechnet gerade: Mac“, „Rechnet gerade: Cloud ✓“, „Mac überbrückt – Cloud:
  …“ – siehe „[Wer gerade rechnet](#wer-gerade-rechnet)“.
- **Modell:** SD-Turbo (schnell) oder SDXL-Turbo (schöner, lokal sehr langsam, in der Cloud gut). Umschalten geht
  mitten in der Show: Das neue Modell lädt im Hintergrund (SD-Turbo Sekunden, SDXL-Turbo lokal etwa 20–60 s, beim
  allerersten Mal mit Download deutlich länger), das alte träumt so lange weiter, ein Chip zeigt „⏳ … wird geladen“.
  Das erste Bild des neuen Modells entsteht aus dem letzten des alten, Bühne und Beamer blenden 2,5 s weich über.
  Danach gibt Dream das alte Modell frei, der Speicher ist wieder da. Reicht der Speicher nicht für beide zugleich,
  gibt Dream erst das alte frei und hält solange das letzte Bild an (der Chip sagt das). Lädt das neue Modell nicht
  (z. B. nicht heruntergeladen, kein Netz), läuft das alte weiter und der Chip meldet es. „Umrisse erhalten“ und
  „Pose formt die Figur“ träumen währenddessen ebenfalls weiter; nur wer eins davon zum ersten Mal einschaltet, während
  ein Modell lädt, wartet auf dieses Laden.
- **Eingang & Prompt** (eine Karte, zwei Ebenen): Oben **„Eingang – woraus malt die KI?“** als Reiter: **Nur Traum**
  (kein Eingangsbild, die KI träumt aus ihrem letzten Bild weiter), **Kamera**, **Bild**, **Video**, **Leuchtspuren** (aus der Bewegungserkennung).
  Jeder Reiter zeigt, was zu ihm gehört: Im Reiter Bild wählst du eine eigene Datei oder lässt die KI ein Bild
  erzeugen (dort liegt auch die Galerie; „✕“ nimmt das Bild wieder heraus, dann träumt es aus dem aktuellen Bild
  weiter); im Reiter Video spielt der **Clip-Player** Clips der [Clip-Library](#clip-library) („☾“ geht zurück in den
  Traum). **Kamera:** welche Kamera des Macs Dream nimmt
  (z. B. eine 60-fps-Webcam oder ein Handy per Continuity, Iriun oder DroidCam), auch am Handy wählbar. Darunter **„Prompt – was malt die KI daraus?“**: das eine Textfeld
  für den Traum (Verwandlung 0: „KI aus“, der Prompt ruht).
- **Ein neues Motiv kommt an (#355):** Beim Eingang **Nur Traum** behält die Bildschleife ihre Formen, und nach einer
  Weile würde ein neuer Prompt nur noch die Farben ändern. Wechselt das Motiv – eine Szene der Playlist, Tippen (sobald
  du innehältst), Sprache oder Dream Control –, bittet Dream die KI deshalb einmal um ein frisches Schlüsselbild allein
  aus dem neuen Prompt (das Live-Modell mit voller Verwandlung, wie „✨ Bild“ ohne Feinschliff) und legt es in die
  nächsten Eingänge, so lange die Überblendung des Prompts läuft (1,5–8 s), an- und wieder abschwellend: Das neue Motiv
  ist nach wenigen Sekunden da, und der Traum malt von dort weiter – kein Schnitt; mit „Wechsel einrasten“ beginnt es auf
  dem Takt. Einzustellen ist nichts. Nicht bei Kamera, Bild, Video oder Lichtspuren, nicht, während die KI ruht, und
  nicht für eingewebte Inspirationen. Das Schlüsselbild kostet die Grafikkarte die Zeit eines Bildes und wird selbst nie
  gezeigt. **Auch dasselbe Motiv wird aufgefrischt:** Etwa alle 17 s legt Dream ein weiteres Schlüsselbild davon ein,
  sanfter (höchstens zur Hälfte) und über 4 s, damit der Traum nicht in abstrakte Formen zerfällt – dazwischen malt er
  frei weiter, anders als beim Eingang Bild.
- **Weiche Wechsel (#211):** Ein neuer Eingang und ein neuer Prompt blenden in etwa 3 s über, statt zu springen;
  einzustellen ist nichts. **Eingang** (von Hand, Autopilot, Szene, MIDI oder Dream Control; auch ein anderes Bild
  oder Video): Das letzte Bild, das die KI aus dem alten Eingang bekam, liegt über dem neuen und geht in 3 s, gezählt
  ab dem ersten Bild der neuen Quelle. **Prompt** (Tippen, Sprache, Dream Control): Die KI bekommt den alten und den
  neuen Prompt gemischt, die Mischung wandert zum neuen; beim Tippen bleibt der alte, bis du innehältst.
  Playlist-Szenen behalten ihre eigene Überblendzeit, der Sprung des Autopiloten zurück in den Traum bei einem Drop
  bleibt ein harter Schnitt. Ein Wechsel während einer laufenden Überblendung geht vom Zwischenstand aus weiter: beim
  Eingang genau, beim Prompt behält der stärkere der beiden seinen Anteil und der schwächere macht dem neuen Prompt
  Platz (die KI mischt zwei Prompts, nicht drei). Es kostet die KI keine Zeit: Die Bilder mischt der Browser, die
  Prompts wie bei einem Szenenwechsel.
- **Die KI bekommt (#127):** Direkt unter dem Prompt steht, was die KI wirklich bekommt: dein Text, dahinter jeder
  Zusatz als farbiger Chip – lila **Prompt sanft variieren** (die zwei Varianten und wie weit es gerade von der einen
  zur anderen ist), grün **Inhalt reagiert auf Energie** (ruhig ⇄ wild, wie wild gerade), blau **Autopilot: Wörter zur
  Musik**, grau ein laufender **Prompt-Wechsel** (eine Szene oder ein Wechsel von Hand). Ein ✕ im Chip schaltet den Zusatz sofort ab (dasselbe wie der Haken
  an seinem Platz; für die Musik-Wörter neu in der Karte Autopilot: „Wörter zur Musik an den Prompt hängen“). Steht
  dort „genau den Prompt oben, nichts dazu“, mischt niemand etwas hinein. Stil-Modell und Referenzbild (#123)
  ändern den Prompt nie; „in Englisch umformulieren“ wirkt nur beim Sprechen – das Ergebnis steht dann schon im Textfeld. Lehnt das kleine
  lokale Modell, das umformuliert, ab oder fragt zurück, statt einen Prompt zu schreiben, bleiben deine Worte so, wie
  gesprochen, der Prompt (die Zeile unter „Sprechen“ sagt es); eine Ablehnung wird nie zum Prompt. Die Bildmodelle
  selbst filtern nichts.
- **Jetzt läuft:** Unter der Vorschau steht immer, woraus die KI gerade malt und womit – z. B. „Eingang: Bild aus der
  Galerie „lighthouse …“ · KI malt: „raining cats and dogs“ · Verwandlung 0,40“, mit „(Autopilot)“, wenn er die
  Quelle gewählt hat –, daneben ein kleines Bild des Eingangs (was in die KI hineingeht). Dieselbe Zeile steht am
  Handy unter dem Verbindungsstatus.
- **Sprechen:** Knopf gedrückt halten oder Taste V. Whisper schreibt lokal mit; Claude – oder ohne Claude bzw. mit
  „Sprache nur lokal“ ein kleines lokales Modell (Ollama, `llama3.2:3b`) – formuliert daraus einen englischen
  Bild-Prompt. Die Tonaufnahme bleibt auf dem Mac; der Text geht an Anthropic, außer „Sprache nur lokal“ ist an
  ([Sprache](#sprache-zuerst-claude-dann-das-lokale-modell)).
- **Musik:** Mikrofon oder Musikdatei. Bass zieht den Zoom, Mitten verschieben die Farben, Höhen lassen Funken ins
  Bild streuen und drehen es. Beats geben kurze Impulse – welche, hängt vom **Muster** ab: Puls (Blitz und stärkere
  Verwandlung), Ruck (Dreh-Ruck), Sprung (neuer Seed jeden zweiten Beat), Fluss (weich, viel Farbe). Die Auswahl
  **„Muster“** in der Karte Musik (auch am Handy, oder als MIDI-Taste „Muster weiter“) legt es fest: **Automatisch**
  (mit „Muster wechseln“ alle 16–32 Takte und bei Drops ein anderes, auch Playlist-Szenen und Autopilot dürfen es
  setzen) oder ein festes Muster, das dann bleibt – nichts anderes ändert es. Leise Stellen reagieren ruhig und weich, laute wild und schnell. Nach einem
  **Break** (das Schlagzeug setzt aus) löst der **Drop** einen Umbruch aus: neuer Seed, Blitz, neues Muster und – mit „Drop →
  nächste Szene“ – der nächste Prompt der Playlist. Unter dem Pegel stehen Muster, Takt, ungefähres Tempo und Lautstärke.
  Beim Mikrofon schaltet Dream die Sprach-Filter des Browsers ab (Rauschunterdrückung, Echo-Unterdrückung,
  Lautstärkeautomatik – sie dämpfen die Kick-Drum) und prüft, ob der Browser das wirklich tut: Dort steht dann
  „Mikrofon ungefiltert“ oder ein Hinweis, falls der Browser trotzdem filtert (dann lieber Chrome nehmen).
- **Takterkennung (gemacht für Musik aus dem Raum):** Dream hört den Takt selbst heraus, auch übers Mikrofon in einem
  lauten Raum mit Hall und Gesprächen. Es sucht die Momente, in denen der Klang lauter wird (vor allem die Kick-Drum),
  findet das Tempo in den letzten 8 Sekunden (60–180 BPM; doppeltes, halbes oder Triolen-Tempo wird in 80–160 BPM
  gefaltet, ein Halftime-Teil behält also das Tempo) und **sagt die Schläge dann voraus**: Sie kommen pünktlich statt
  einen Moment zu spät und ticken durch einen kurzen Break weiter („Takt gehalten“, das Bild ruht so lange), bis das
  Schlagzeug wieder da ist. Es schätzt auch **die Eins** (erster Schlag im Takt: Kick, neue Basstöne, dagegen die
  Snare auf 2 und 4) und die **Phrasen** (4, 8 oder 16 Takte, aus Änderungen im Klang und einem Crash auf der Eins);
  ein **Drop** nach einem Break ist die Eins und beginnt eine Phrase. Unter dem Pegel zeigen die vier Punkte den Schlag
  im Takt (der große ist die Eins; blass: durch einen Break gehalten), daneben, wie sicher Dream ist: „Takt 90 %
  sicher · Eins 60 % · Phrase 8 Takte (80 %)“. Der Taktzähler und die Phrasen des Autopiloten folgen den gefundenen
  Takten.
- **Breaks und Drops in elektronischer Musik** (#377, an echten Tracks gemessen): Wie ein üblicher Schlag klingt, lernt
  Dream aus der Musik vor einem Break, nie aus den Schlägen, die in ihn hinein ausklingen. Ein einzelner leiser Kick im
  Break ist deshalb kein Drop, nur ein Kick so stark wie vorher mit zurückgekehrtem Bass. Ein Drop, der leiser kommt als
  die Musik vor dem Break (der Bass zurück, ein Kick dabei), wird einen Schlag später gemeldet und nennt trotzdem die
  Eins, auf der er kam. Setzt unter einer trockenen Kick eine Bassline ein, ist das kein endloser Break: Nach 8 Takten
  mit vollem Bass endet er. Im Break hält der Takt seinen Platz (Hi-Hats auf der Offbeat verschieben ihn nicht), und
  Dream erwartet den Drop auf der nächsten Phrasengrenze, 8 Takte nach Beginn des Breaks (danach alle 8 Takte): Die
  Zeile unter dem Pegel sagt „Drop erwartet in 3 Takten“. Grenzen: Ein Break, in dem nur die Melodie aussetzt und der
  Bass weiterläuft, ist hier keiner; ein einzelner schwerer Schlag mitten im Break kann noch als Drop zählen. Ohne Takt
  (ruhige Musik, Sprache) ändert sich nichts: kein Takt, kein Break, kein Drop.
- **Wechsel einrasten** (Karte Musik, auch für Dream Control am Handy): **Takt** (Voreinstellung) lässt einen
  Szenenwechsel („Nächste Szene“, die Szenen des Autopiloten), „Effekte neu würfeln“ und Ähnliches auf die nächste
  Eins warten; **Schlag** auf den nächsten Schlag, **Phrase** auf den Anfang der nächsten Phrase, **Aus** handelt
  sofort. Ein Druck kurz nach der Eins (bis zu einer Viertelsekunde) zählt noch für diese Eins; ohne Takt geht es
  sofort, und nichts wartet je länger als einen Takt oder eine Phrase. Ein Drop blitzt sofort und wechselt die Szene
  spätestens auf dem nächsten Schlag.
- **Tap-Tempo – Ersatz und Korrektur:** Wenn die Takterkennung schwächelt oder das falsche Tempo nimmt (Drum & Bass
  liest sie oft halb, 87 statt 174 BPM): **„👆 Tap“** in der Karte Musik (oder Taste **T**, am Handy unter Musik, oder
  als MIDI-Taste „Tap-Tempo“ lernen) im Takt drücken, **auf der Eins anfangen**. Ab 2 Tippern stehen Tempo und Schlag
  (Median der letzten bis zu 8 Abstände), und das erste Tippen der Reihe ist die Eins. Der Takt bleibt dann in diesem
  Tempo – auch ohne Musik –, und alles folgt ihm: Musik-Reaktion, Autopilot, Effekte, das Einrasten. Die Musik zieht
  nur sanft an der Lage der Schläge, verpasste Schläge stören nicht. Nachjustieren: einfach neu tippen (2 s Pause
  beginnen eine neue Reihe). **✕** beendet Tap-Tempo, dann zählen wieder nur die Beats der Musik.
- **Grenzen der Takterkennung:** Sie braucht einen Beat – Musik ohne Schlagzeug ergibt eine geringe Sicherheit (dann
  tippen). Eins und Phrasen sind Schätzungen: Bei durchgehender Kick ohne Basslinie bleibt die Eins unsicher (die
  Sicherheit sagt es), und Phrasen brauchen ein paar deutliche Wechsel in der Musik, bevor sie bekannt sind (vorher
  zählen sie ab der Eins). Drum & Bass und sehr schnelle oder langsame Musik können auf halbem oder doppeltem Tempo
  landen. Wechsel durch den Timer der Playlist, das Handy oder MIDI-„Nächste Szene“ rasten nicht ein (nur die aus dem
  Bedienfeld des Bühnen-Macs und seinem Autopiloten).
- **Was die Regler zeigen (#216):** Die Füllung eines Reglers zeigt, wie stark er das Bild gerade prägt – kühles
  Violett auf seinem Standard, über Orange zu Rot, je weiter er davon weg ist (gewichtet: Verwandlung, Zoom-Sog und
  Drehung zählen am meisten), und sie wird dabei dicker. Die drei stärksten schimmern sanft, und jede Karte trägt am
  linken Rand einen schmalen Streifen in denselben Farben, breiter, je stärker – auch eingeklappt. So zeigt ein Blick,
  woher eine Drehung oder ein unruhiges Bild kommt. Ein Regler, dessen Schalter aus ist (Effekt-Stärke ohne Effekt,
  Musik-Reaktion ohne Musik), bleibt kühl. Screenreader hören „stark verändert“.
  **Null in der Mitte:** Zoom-Sog und Drehung haben ihre Null innerhalb des Bereichs: Dort steht eine Marke, die
  Füllung beginnt an ihr, ein gezogener Knopf rastet leicht auf ihr ein, und ein kleiner **0**-Knopf neben dem Regler
  (sichtbar, solange er nicht auf 0 steht) stellt ihn auf null. **Doppelklick oder Doppeltipp** auf einen Regler: null
  bei diesen beiden, der Standard bei allen anderen. Genauso in Dream Control auf dem Handy.
- **Bewegte Zeichen und Bildcharakter (#217):** Neben dem Namen der wichtigsten Regler bewegt sich ein kleines Zeichen
  im echten Tempo dessen, was der Regler tut – ohne Text. **Drehung:** Eine Marke läuft um ihren Kreis, so schnell,
  wie sich das Bild dreht (rückwärts, wenn es andersherum dreht). **Zoom-Sog:** Ringe wachsen so schnell, wie das Bild
  hineingezogen wird (sie schrumpfen, wenn es wegrückt). **Farbdrift:** Ein Farbrad kreist mit den Farben.
  **Glätten:** Ein Punkt zieht einen Schweif, so lang wie das Nachleuchten. **Verwandlung:** Eine Form wächst in ihren
  Rahmen, so schnell, wie das Bild ein neues wird. **Musikreaktion:** Balken hüpfen im Takt, so hoch wie die Reaktion.
  Das Tempo folgt den KI-Bildern pro Sekunde der Bühne und dem Takt der Musik (solange beides unbekannt ist: 4 Bilder
  pro Sekunde, 120 BPM). Bei 0 – und solange der Schalter aus ist, z. B. Musikreaktion ohne Musik – steht ein Zeichen
  still und blass; je stärker die Einstellung, desto heller das Zeichen.
  **Die Form** – unter der Vorschau neben „Jetzt läuft“, in Dream Control neben der Live-Vorschau (auf dem Handy am
  Kopf der Regler-Karte) – zeigt den Bildcharakter auf vier Achsen: **Wandel** oben (Verwandlung, Drift), **Bewegung**
  rechts (Zoom-Sog, Drehung), **Farbe** unten (Farbdrift), **Musik** links (Musikreaktion, nur mit Musik). Jede Achse
  ist so lang wie ihr stärkster Regler und mit dessen Zeichen markiert, nicht mit einem Wort; die Form folgt den
  Reglern sofort. Ihre Ecken nehmen die Farbe ihres Reglers an (dasselbe Kühl → Orange → Rot), alles andere ist
  neutral. Zeichen, die nicht zu sehen sind, pausieren (Bedienfeld mit H verborgen, Karte eingeklappt, weggescrollt);
  mit „Bewegung reduzieren“ im System steht jedes Zeichen still und zeigt nur die Stärke. Die Zeichen kosten die KI
  nichts. Screenreader überspringen die Zeichen und hören die Form als „Bildcharakter: Wandel … %“.
- **↺ Zurücksetzen** (Titelleiste des Bedienfelds und von Dream Control, nicht für Gäste): ohne Bruch zurück zu einem
  ruhigen, schönen Traum. Alles, was das Bild formt, gleitet in etwa 4 Sekunden auf seinen Standard – Verwandlung
  0,45, Traum-Anteil 35 %, Zoom-Sog 0,008, Drehung 0,2°, Farbdrift 2°, Drift 50 %, Glätten 30 %, Bewegung zwischen den
  Bildern 100 %, Musik- und Bewegungs-Reaktion 1×, Direktheit, Umriss- und Pose-Stärke, Effekt-Stärke –, die Effekte
  blenden aus, und der Autopilot geht aus. Auch der **Stil** geht – kein Stil-Modell, kein Stil-Referenzbild, beide
  Stärken auf Standard –, und zwar in einem Schritt am Anfang statt gleitend, damit das Modell nur einmal umgebaut
  wird; und das **Muster** der Musik steht wieder auf „Automatisch“. Die **Master-Helligkeit** steht sofort wieder auf
  100 % (eine gedimmte oder schwarze Bühne leuchtet wieder). **Es bleiben:** Prompt, Modell, Qualität,
  Auflösung, Format, Eingang und Kameras, MIDI- und Sensor-Zuordnungen, Playlist, Ausgaben, Cloud,
  die Schlüssel und alle anderen Schalter (Berührungs-Optionen, im Takt pulsieren, Wechsel einrasten, Umrisse und Pose
  an oder aus …). 10 Sekunden lang steht auf dem Knopf **„Zurückgesetzt · ↶ Rückgängig“** (darunter läuft ein Balken
  ab): ein Tipp, und alles gleitet genau auf die Werte von vorher zurück (Stil und Muster kommen ebenfalls in einem
  Schritt wieder). Es gibt keine Sicherheitsabfrage. Ein Regler, den du während des Gleitens selbst bewegst, gehört
  sofort dir.
- **Ein leerer Eingang wird gesagt:** Beim Eingang **Bild** ohne geladenes Bild oder **Video** ohne laufendes Video steht
  das in Rot unter den Eingangs-Knöpfen – die KI träumt dann ohne Vorlage weiter.
- **Zoom-Sog und Drehung zählen pro Sekunde (#356):** Der Traum bewegt sich auf einer schnellen Cloud-GPU so schnell wie
  auf dem Mac. Der Wert eines Reglers ist das, was ein Bild beim üblichen Tempo des Mac tut (etwa 2,7 Bilder pro
  Sekunde); ein schnellerer Rechner macht pro Bild kleinere Schritte, ein langsamerer größere. Viel Verwandlung malt
  weiterhin einen Teil der Bewegung weg.
- **Das Ende des Zoom-Sogs ist ein Tunnel (#363):** Bis 0,040 ist der Regler so fein wie bisher; darüber wächst der
  Sog steil, und am Anschlag (0,060) zieht er etwa zweieinhalbmal so schnell – bei „Nur Traum“ ein Sog in einen Tunnel.
- **Zoom-Sog und Drehung wirken bei „Nur Traum“ und „Bild“:** Über einer Kamera, einem Video oder den Lichtspuren sind
  sie ausgegraut („nicht bei Kamera“) – der Eingang wird für jedes Bild neu hingelegt, bewegen würde sich nur der Traum-Anteil.
- **Das Bild füllt immer seinen Rahmen (#356):** Wie auch immer Drehung, Musik (Muster Ruck und Fluss, Autopilot),
  Bewegung oder Hand den Traum drehen oder zoomen – es zeigt sich kein schwarzer Keil und keine Bildkante: auf der Bühne,
  im Ausgabefenster, in der Vorschau des neuen Bedienfelds, in der Aufnahme und über Syphon. Zwischen zwei KI-Bildern wird
  jedes Bild gerade so groß gezeigt, wie es die stärkste Drehung in seiner Zeit braucht (ein Drehpunkt direkt am Rand
  ist auf doppelte Größe begrenzt). Drehen Musik oder Drift ein Bild stärker als das nächste, folgt die Größe nicht
  jedem Bild: ein neues Bild beginnt in der Größe, die die Bühne hat, und gleitet über ein paar Sekunden – nichts pulsiert. Bei „Nur Traum“ füllt das letzte Bild selbst die Ecken,
  die die Drehung im nächsten Eingang frei lässt, statt Schwarz – so malt die KI nie einen schwarzen Keil in den Traum.
- **Kamerafahrt durchs Bild (#351):** Beim Eingang **Bild** bewegt der Zoom-Sog eine Kamera durch das Bild: Sie fährt
  auf eine interessante Stelle zu – zuerst ein Gesicht, dann **das, was im Bild selbst ins Auge fällt** (ein Ding, dessen Farbe oder
  Helligkeit anders ist als der Rest und als seine Umgebung: ein Tier, eine Lampe, ein Turm – keine feine Textur wie
  Wellen oder Zweige; `travel.js` `salient()`, sofort bekannt, sobald das Bild da ist), dann das, was in der
  Tiefenkarte des Bildes nah ist; die Drittel des Bildes nur, wenn nichts heraussticht, und selten neben einem
  einzelnen Ding –, verweilt dort kurz, gleitet zur nächsten Stelle und fährt ab und zu ganz heraus aufs ganze
  Bild, bevor sie wieder hineinfährt. **Zoom-Sog** bestimmt, wie schnell und wie nah (mehr Sog, näher; ein Gesicht wird
  nie angeschnitten, es füllt höchstens etwa die halbe Höhe); **negativ** fährt von einer Stelle heraus aufs ganze Bild
  und blendet zur nächsten Stelle über; **0** lässt das Bild stehen, wo es ist. **Drehung** wiegt die Kamera hin und her
  (bis 18°), statt das Bild zu überschlagen. Mit der Tiefe des Bildes (vorab berechnet für Bilder der Galerie und des
  Medienordners, sonst einmal vom Live-Tiefenmodell) kommt Nahes schneller näher als der Hintergrund; ohne Tiefenkarte
  ist die Fahrt flach. Der Bildrand ist nie zu sehen (eine gedrehte Kamera geht etwas näher heran; fährt die Kamera
  heraus, zeigt die Bühne jedes Bild etwas größer, damit zwischen zwei KI-Bildern kein Rahmen erscheint), und der Traum-Anteil
  fließt mit dem Bild. Solange die Kamera bewegt ist, nehmen Tiefenlicht, Muster und „Tiefe formt die Figur“ die Tiefe
  des Bildes, wie es gezeigt wird, nicht die eigene Karte des Bildes. Ruht die KI (Verwandlung 0), bleibt die Kamera
  stehen. Die Kamera ist `static/travel.js` (`tests/js/travel.test.mjs`). Grenzen: Zwischen zwei KI-Bildern führt die
  Bühne nur Zoom und Drehung fort – ein seitliches Gleiten rückt mit jedem neuen Bild weiter (die Glättung verdeckt es);
  die Tiefen-Parallaxe rechnet der Prozessor des Macs, etwa 15–40 ms pro Bild.
- **Regler:** Verwandlung, Traum-Anteil, Zoom-Sog, Drehung, Farbdrift, Qualität (1 bis 3 Schritte), Auflösung, Seed.
  Über einer Kamera oder einem Video dreht sich der Traum-Anteil gar nicht – auch nicht durch Drift oder einen Ruck der
  Musik, sonst stünde er schief zum Eingang.
  **„wirkt …“ unter Verwandlung (#115):** zeigt, woraus die Verwandlung gerade besteht, z. B. „wirkt 0,52 = Regler 0,03 ·
  Musik +0,21 · Bewegung +0,13 · Mindestwert 0,15“ – so sieht man sofort, wer sie hochdreht (die KI braucht mindestens
  0,15, darunter macht sie keinen ganzen Schritt). Leer, solange der Regler allein wirkt.
  **Auflösung:** 384, 512, 768 oder 1024 px – die Höhe des Bildes; 16:9 macht es breiter (704×384, 896×512, 1344×768,
  1792×1024). Dream kennt genau diese Größen: Eine Zahl dazwischen, die auf anderem Weg ankommt (ein Skript an `/ctl`,
  eine Szene, eine von Hand geänderte Einstellungsdatei), wird zur nächstgelegenen – aus 640 wird 512 –, und jede Seite
  zeigt diese Größe.
  **Echte Stile (#123, Karte Traum, nur mit SDXL-Turbo):** Beides verändert den Look der KI, **nie den Prompt**.
  - **Stil-Modell:** Aquarell, Wachsmalstift, Pixel-Art, Scherenschnitt, Sticker oder Illustration, mit Stärke bis 200 %
    (über 100 % wird der Stil stärker gedrückt, als er gelernt wurde – Pixel-Art braucht etwa 200 %). Es sind kleine
    Zusatz-Modelle (LoRAs, je 10–320 MB, freie Lizenzen: Apache 2.0, MIT, CreativeML OpenRAIL-M), die beim ersten Wählen
    heruntergeladen und dann in das Modell eingerechnet werden: Ein Stilwechsel dauert 1–3 s (das Bild bleibt so lange
    stehen), die Stärke ändern etwa 1 s, Bilder pro Sekunde bleiben gleich.
  - **Stil-Referenzbild:** „🖼️ Bild …“ oder ein Bild auf die Zeile ziehen – die KI übernimmt dessen Farben, Striche und
    Texturen, nicht dessen Inhalt (IP-Adapter im Modus „nur Stil“). Stärke daneben, ✕ entfernt es. Die Technik dazu
    (etwa 3 GB) kommt beim ersten Referenzbild im Hintergrund – in der Cloud wie auf dem Mac (#131: der Cloud-Start bleibt
    schlank).
  - Je höher die Verwandlung, desto deutlicher der Stil (ab etwa 0,7 gut sichtbar). Mit SD-Turbo sind beide Zeilen
    ausgegraut: Für SD-Turbo gibt es solche Stil-Modelle kaum und keinen Referenzbild-Adapter.
  - In Szenen: `| style=crayon style_amt=1.5 style_ref=6dade65bd6cc style_ref_amt=0.8` (`off` für keinen; Stil-Namen:
    watercolour, crayon, pixel, papercut, sticker, illustration – die alten deutschen gehen weiter). Die
    Bild-Kennung zeigt das kleine Vorschaubild, wenn man mit der Maus darauf zeigt; die Bilder liegen in
    `~/.local/state/dream/refs`.
  **Verwandlung 0 = KI aus:** Das Eingangsbild (Kamera, Bild, Video, Leuchtspuren) geht unverändert und gestochen scharf
  durch, ohne Verzögerung, mit rund 30 Bildern pro Sekunde; die GPU hat frei. **Kamera pur** (#111): Dann wirkt auch
  nichts von Dreams eigenen Bild-Effekten – kein Traum-Anteil, kein Wirbel durch Bewegung oder Musik, keine Farbdrift
  oder Drehung, kein Malen, Anfassen oder Lichtkreis, kein Glätten, kein Musik-Puls. Nur die Effekte, die du in der
  Karte **Effekte** gewählt hast, liegen weiter darüber. Es geht wie gewohnt an Beamer, WLAN-Ausgabe und Syphon.
  Ab etwa 0,15 malt die KI wieder (darunter macht sie nicht einmal einen ganzen Rechenschritt). **Was solange nicht
  wirkt, ist ausgegraut**, mit dem Grund daneben („KI ruht“); ebenso, wenn die KI nur das Material eines Motivs malt
  („wirkt nicht“). Verstellen kannst du diese Regler trotzdem – sie wirken, sobald die KI wieder malt.
- **Bewegung zwischen den Bildern** (Karte Traum, #194): Die KI macht ein paar Bilder pro Sekunde; dazwischen bewegt
  sich jedes Bild so weiter, wie der Traum sich bewegt – um denselben Punkt gezoomt und gedreht, wie es die nächste
  Eingabe wird –, mit voller Bildrate, und das nächste Bild übernimmt genau dort, wo die Bewegung gerade ist. Es ist
  eine durchgehende Bewegung (#215): Dream weiß zu jedem Bild, wie weit der Traum war, als seine Eingabe gebaut wurde,
  und zeigt es um das verschoben, was seitdem passiert ist – ein Bild, das spät kommt, oder eines von mehreren, die
  gleichzeitig unterwegs sind (Kamera, Video, Lichtspuren), reiht sich in die Bewegung ein, statt sie neu zu beginnen,
  und das geglättete Bild und das Bild davor bleiben an ihrem Platz, während das neue einblendet. Nichts auf der Bühne
  bewegt sich zurück, bei jeder Zahl von Bildern pro Sekunde, lokal wie mit der Cloud-GPU; bleiben die Bilder aus,
  läuft die Bewegung sanft aus, statt davonzulaufen. 100 % (Standard) = die volle Bewegung, 0 = aus (das Bild steht
  bis zum nächsten). Mit einem Eingang (Kamera, Bild, Video) bewegt sich nur der Traum-Anteil weiter; bei Verwandlung
  0 bewegt sich nichts. Das Ausgabefenster bewegt sich mit; Syphon bekommt die Bilder selbst (ohne diese
  Bewegung).
- **Formen wandern zwischen den Bildern** (Karte Traum, #205): Was die KI selbst von einem Bild zum nächsten verändert
  – ein Tentakel, der gewachsen ist, ein Gesicht, das sich gedreht hat –, wurde bisher übergeblendet: Für einen Moment
  war die Form doppelt da. Jetzt schätzt der Renderer zu jedem neuen Bild, wohin die Formen des vorigen gegangen sind
  (ein grobes Flussfeld: optischer Fluss auf einem Graubild mit 128 Pixeln Breite, in einem eigenen Prozess neben dem
  nächsten Bild, auf dem Mac oder auf der Cloud-GPU; es reist mit dem Bild als 48 × 27 kleine Vektoren, unter 3 kB).
  Die Bühne zieht das alte Bild auf diesem Weg vorwärts und das neue zurück und mischt beide, die Formen wandern also
  – innerhalb der einen durchgehenden Bewegung oben (das Feld zählt von dort, wo die Kamera die beiden Bilder zeigt:
  es fügt hinzu, was die KI verändert hat, und nichts bewegt sich zurück), mit voller Bildrate. Wo das Feld nichts erklärt (das alte Bild passt dort,
  verschoben, nicht zum neuen), schrumpfen seine Vektoren auf nichts, und dieser Teil blendet einfach über; ein Bild,
  das zu wenig mit dem vorigen zu tun hat (neuer Seed, neue Szene, Drop, anderes Modell, Neustart), bekommt gar kein
  Feld und blendet als Ganzes über. 100 % (Standard) = die Formen gehen den ganzen Weg, weniger = einen Teil davon,
  0 = aus (es wird nichts geschätzt, die Bilder blenden über). Ausgabefenster und WLAN-Ausgabe morphen genauso; die
  Syphon-Quelle morpht mit demselben Feld bei 30 Bildern pro Sekunde (ohne Bewegung und Effekte der Bühne, wie bisher).
  Es braucht das Zeichnen auf der Grafikkarte (WebGL 2); das Canvas-2D-Zeichnen blendet über. Die Überblendung selbst
  ist jetzt eine echte Mischung der beiden Bilder – sie wird in der Mitte nicht mehr dunkler. **📏 Messen** zeigt, was
  ein Feld kostet und für wie viele Bilder es eines gab. Grenzen: Der Morph beginnt, wenn das nächste Bild da ist (die
  Verzögerung von einem Bild bleibt); das Feld ist grob, feine Details blenden also weiter über, statt zu wandern;
  Formen, die zwischen zwei Bildern weiter als ein Viertel des Bildes wandern, werden nicht verfolgt.
- **Schärfe beim Vergrößern** (Karte Traum, #282): Die Bühne schärft das KI-Bild, während sie es auf den Bildschirm
  vergrößert – eine kontrastbegrenzte Unschärfemaske auf der Grafikkarte, nie heller oder dunkler als die Nachbarn
  eines Pixels: Kanten werden knackig ohne Lichthöfe, glatte Flächen bleiben, wie sie sind. Am meisten bringt es bei
  einem kleinen Bild (384 px, „⚡ Schnell“): Die KI malt mehr Bilder pro Sekunde, und der Beamer zeigt trotzdem ein
  scharfes Bild. Standardmäßig aus (0); 40 % ist ein guter Wert zum Ausprobieren. Das Ausgabefenster schärft genauso; es braucht WebGL 2 (Canvas 2D und die
  Syphon-Quelle zeigen das Bild ungeschärft).
- **Glätten – gegen Flackern** (Karte Traum, auch am Handy und als MIDI-Ziel): Die KI malt jedes Bild neu, feine
  Details springen deshalb von Bild zu Bild leicht – das wirkt wie Flackern. Glätten mischt jedes neue KI-Bild mit
  voller Bildrate weich in das Gezeigte (ein gleitender Mittelwert): kleine Sprünge verschwinden, große Änderungen
  kommen trotzdem, nur weicher. 0 = aus, 30 % (Standard) nimmt etwa die Hälfte des Flackerns, 60 % gut vier Fünftel,
  100 % fast alles (dann wird es träge). Beamer-Fenster und WLAN-Ausgabe glätten genauso, die Effekte setzen auf dem
  geglätteten Bild auf; die KI selbst bekommt weiter die echten Bilder, Syphon das ungeglättete Bild. Beim Zeichnen
  auf der Grafikkarte wird das geglättete Bild als Gleitkommazahlen gehalten (#205), auch die stärkste Glättung kommt
  so beim neuen Bild an – vorher konnte ein schwacher Schatten des alten für immer stehen bleiben (bei 100 % bis zu 48
  von 255 Helligkeitsstufen). Das Canvas-2D-Zeichnen mischt stattdessen in größeren, selteneren Schritten (höchstens 4
  Stufen bleiben).
- **Drift – Traum bleibt lebendig:** Ohne neuen Input (nur Prompt) friert die Bild-zu-Bild-Schleife sonst nach
  einer Weile ein. Drift lässt das Rauschen weich von Seed zu Seed wandern, bewegt das Bild leicht von selbst
  (Atmen, Pendeln, Wandern) und gibt einen Anstoß, wenn sich das Bild ein paar Sekunden kaum ändert. „Prompt sanft
  variieren“ überblendet den Prompt langsam zwischen Varianten (Licht, Farbe, Material). Regler 0 = aus wie früher,
  Standard 50 %. Auch am Handy.
- **Tasten:** H Bedienfeld aus/an, F Vollbild, Leertaste Pause, V gedrückt halten = sprechen, S Bild speichern, T Tap-Tempo,
  Q Handy-QR, D Bewegungs-Diagnose, E Trance von Dreamy Eyes.

Tempo lokal (M2 Max, 512 px): etwa 4 bis 5 Bilder pro Sekunde mit 1 Schritt, etwa 2 mit 2 Schritten.

**Tipps:**
- Traum friert ein oder wird statisch → Drift hochdrehen (30–60 %) oder Verwandlung auf 0,5–0,65 senken.
- Zu unruhig → Verwandlung senken, Traum-Anteil erhöhen, Drift senken.
- 🎲 gibt einen neuen Seed: der Traum springt woanders hin.
- Läuft gleichzeitig ein zweites Dream oder ein anderes GPU-Programm, wird alles deutlich langsamer.

<sub>[↑ Inhalt](#inhalt)</sub>

### Tiefenlicht (Licht im Raum des Bildes)

Dream schätzt, wie nah jede Stelle des Bildes ist (#344, #347), und setzt zwei weiche Lichter in diesen Raum. Sie wandern
langsam um das Motiv herum und dahinter vorbei: Vorn beleuchten sie, was ihnen zugewandt ist, dahinter steht die Figur
dunkel vor dem Schein, Näheres wirft einen weichen Schatten, und ab und zu läuft eine Lichtwelle von hinten nach vorn.
Nur Helligkeit und Farbe ändern sich – **im Bild verschiebt und verbiegt sich nichts, ein Gesicht bleibt, wie es ist**.

- **Einschalten:** Karte **Tiefenlicht**, Regler **Licht um das Motiv und dahinter** (0 = aus, der Standard; 60 % ist ein guter
  Wert zum Probieren). Darüber wird der Regler kräftiger: Gegen 100 % wird der Raum dunkler, die Lichter und ihr Schein
  etwa doppelt so stark – ein dramatisches Licht. Er ist auch Ziel für MIDI und Sensoren (`depth_light`). Das kleine Bild darunter zeigt die Tiefe, die Dream
  sieht (Nahes ist hell), mit den zwei Lichtern auf ihrem Weg; die Zeile daneben sagt, woher die Tiefe kommt oder warum es
  keine gibt.
- **Lichtmuster entlang der Konturen** (der zweite Regler, `depth_lines`, 0 = aus): Linien aus Licht liegen auf den Formen des
  Bildes, folgen einem Körper, laufen um ihn herum und wandern langsam. Sie entstehen im Schein der zwei Lichter und auf der
  Helligkeit des Bildes selbst, kommen und gehen also mit dem Licht, statt wie Farbe darauf zu liegen. Sie
  gehören zum Motiv: deutlich auf ihm und dicht um seinen Umriss, fast nichts auf Wand oder Himmel dahinter. Beide Regler
  wirken einzeln oder zusammen.
- **Jede Stilwelt hat ihr eigenes Motiv:** Klassisch – ruhige Linien; Tiefsee – Quallen, die den Umriss entlangschwimmen, die Fäden
  wehen hinterher, zwischen glimmendem Plankton;
  Tusche – Pinselstriche als Schatten mit hellem Rand; Kupferstich – feine Linien, im Schatten gekreuzt; Aurora – Vorhänge
  mit Strahlen; Rauch – Schwaden, die aufsteigen und sich auflösen; Fraktal – Verästelungen, die aus dem Umriss wachsen,
  jede Gabel eine kleinere Kopie des Ganzen, und sich wieder zurückziehen; Yantra –
  Ringe aus Lotusblättern um das Motiv; Geometrie – gerade Linien mit klaren Winkeln; Pilze – kleine Pilze, die auf dem
  Umriss stehen und Sporen als feinen Staub abgeben; Organisch – Ranken mit Blättern. Wechselt die Welt, verschwindet erst das alte Motiv, dann kommt das neue.
- **… und ihre eigenen Farben:** Die Muster sind nicht einfarbig. Jede Stilwelt hat drei Farben, die von nah nach fern
  ineinander laufen und mit dem Muster weiterwandern – warmes Gold, Rosé und Himmelblau in Klassisch, Meergrün bis
  Violett in der Tiefsee, Weiß mit einem Siegelrot in Tusche, Grün, Türkis und Violett in Aurora, Magenta, Cyan und
  Gelb in der Fraktalwelt, Gold und Zinnober in Yantra. Wo das Traumbild selbst eine kräftige Farbe hat, nimmt das
  Muster etwas davon an (am meisten in Klassisch, Rauch und Organisch), dazu ein wenig von den beiden Lichtern.
- **Tempo des Lichts** (`depth_tempo`, 0,5 × bis 4 ×, 1 × wie bisher; auch als MIDI- und Drehregler-Ziel): wie schnell
  die Lichter kreisen, die Muster fließen, Ringe und Lichtscheiben laufen, Wasserlicht, Gitter und Wellen fließen. Mit Musik bleiben Ringe und Atem im
  Takt: unter 0,75 × bei jedem zweiten Schlag, ab 1,5 × zweimal pro Schlag, ab 3 × die Ringe viermal pro Schlag (der Atem
  bleibt bei zweimal: mit ihm schwillt das ganze Licht, schneller würde es flackern). Ohne Musik wird ihr Eigentakt kürzer oder länger.
- **Bewegung des Lichts** (#350, die Auswahl unter den Reglern, `depth_move`; kein eigener Regler – die zwei Regler oben
  sagen, wie stark):
  - **◯ Kreisen** (Standard, wie bisher): Die zwei Lichter kreisen um das Motiv, ab und zu läuft eine Welle von hinten nach vorn.
  - **◎ Konzentrisch, im Beat:** Lichtringe laufen vom Motiv aus durch die Tiefe des Raums nach außen – bei jedem Beat
    einer; ohne Musik in einem ruhigen eigenen Takt (alle 1,8 s), höchstens vier zugleich.
  - **◉ Atmen:** Die zwei Lichter bleiben stehen und schwellen im Beat an und ab (ein Atemzug auf zwei Beats; ohne Musik
    alle 4,5 s).
  - **≋ Durch die Tiefe:** Eine Lichtscheibe wandert schräg durch den Raum und beleuchtet, was gerade dort steht: Über
    die Wand dahinter zieht sie als Band und knickt um das Motiv, das näher ist. Eine bei jedem Beat, abwechselnd von
    vorn nach hinten und von hinten nach vorn, von beiden Seiten.
  - **≈ Wasserlicht:** Ein Netz heller Linien wie auf dem Grund eines Beckens spielt über alles und steht nie still.
    Es liegt auf dem Motiv und bricht an dessen Rand, weil Näheres es verschiebt. Ein Beat lässt es aufleuchten und
    schneller fließen.
  - **⬡ Lichtformen über dem Motiv:** Ein Muster aus geometrischen Figuren liegt über dem Raum und fließt weiter,
    seine Linien in den drei Farben der Stilwelt: Waben, Dreiecke, verschachtelte Rauten oder Ringe in Feldern. Wo
    etwas näher ist, wird das Muster zur Seite gedrückt: Es biegt sich über das Motiv und zeigt seine Form. Bei jedem
    Beat dreht es und blendet in die nächste von acht Figuren; ein Beat macht die Linien breiter.
  - **◌ Kreuzende Wellen:** Ringe laufen von drei Stellen zugleich aus – vom Motiv und von den zwei Lichtern – durch
    die Tiefe des Raums. Wo sie sich treffen, leuchten sie, dazwischen löschen sie sich aus, und das Muster wandert,
    weil die Lichter kreisen. Ein Beat schiebt die Ringe an.
  - **Farben:** Alle außer Kreisen und Atmen nehmen die drei Farben der Stilwelt (die der Muster); bei einem Drop der Musik springen
    sie eine weiter. **Schatten:** Ihr Licht kommt von vor dem Motiv, also wirft
    das Motiv einen weichen Schatten nach hinten – er blitzt auf, wenn das Licht durchläuft;
    nie eine harte Kante. **Muster:** Mit ihnen leuchten die Muster entlang der Konturen nur dort auf, wo das
    Licht gerade durchläuft.
  - Eine andere Wahl blendet erst aus, dann die neue ein; die Lichter gleiten, sie springen nie. Auch hier ändern sich
    nur Helligkeit und Farbe – ein Gesicht bleibt, wie es ist, und die Ausgabefenster zeigen dasselbe.
  - **MIDI und Drehregler-Box:** Tasten „Taste: Licht – Kreisen / Konzentrisch / Atmen / durch die Tiefe / Wasserlicht / Lichtgitter / kreuzende Wellen“, „nächste Bewegung des
    Lichts“ und „vorige …“ (Aktionen `light_circle`, `light_rings`, `light_breathe`, `light_scan`, `light_water`, `light_grid`, `light_waves`, `light_next`,
    `light_prev`); der Schalter der Drehregler-Box kann jede davon übernehmen, und ein **Knopf** kann „nächste Bewegung des
    Lichts“ nehmen: nach rechts die nächste, nach links die vorige (Schritt für Schritt), Drücken: Kreisen; sein Licht ist
    umso heller, je weiter hinten die Bewegung in der Liste steht.
  - **Autopilot** (mit „Tiefeneffekte einbeziehen“): Jedes Kapitel hat seine Lichtbewegung oder keine, und eine
    Variation kann sie ändern (#366). Eine von Hand gewählte Bewegung bleibt bis zum nächsten Wechsel im Kapitel.
- **Schattenmuster** (#354, der Regler `depth_gobo` mit der Auswahl **Muster der Schatten** `depth_gobo_look` darunter;
  anfangs aus; auch als MIDI-, Sensor- und Drehregler-Ziel): Das Tiefenlicht fällt durch eine Schablone wie vor einem
  Scheinwerfer. **▤ Streifen** (Lamellen), **▦ Fenster** (Scheiben und Sprossen), **❦ Blätter** (Licht durch ein
  Blätterdach), **✺ Strahlen** (ein Strahlenkranz von oben), **⁘ Punkte** oder **≈ Wasser** (Licht durch bewegtes
  Wasser) werfen ihre Schatten über das Motiv; wo die Schablone Licht durchlässt, wird das Bild etwas heller in der Farbe
  der Lichter. **Wie die Stilwelt** (Voreinstellung) nimmt das Muster der Welt: Streifen in Klassisch, Wasser in Tiefsee
  und Aurora, Blätter in Tusche, Rauch und Organisch, ein Fenster in Kupferstich und Geometrie, Strahlen in Fraktal und
  Yantra, Punkte in Pilze.
  - **Es liegt im Raum:** Die Schablone hängt vor und über dem Motiv. Was näher ist, fängt das Muster kleiner und
    verschoben auf, so legt es sich um einen Körper und bricht an seiner Kante, statt flach auf dem Bild zu liegen; weit
    weg von der Schablone werden seine Kanten weicher. Eine Fläche, die sich abwendet, bekommt etwas weniger davon.
  - **Im Takt** wandert es um ein Viertel seiner Zelle oder dreht sich ein wenig (wandern, drehen, wandern, zurückdrehen –
    es bleibt, wo es war) und gleitet in etwa einer Drittelsekunde dorthin; höchstens ein Schritt pro Beat, unter 0,75 ×
    **Tempo des Lichts** jeden zweiten Beat, und nie mehr als etwa zwei pro Sekunde. Ein **Drop** macht es größer, der
    nächste Drop wieder kleiner. Ohne Musik zieht es langsam weiter und macht alle 4 s einen Schritt (mit dem Tempo
    kürzer oder länger).
  - **Kein Flackern:** Nur das Muster bewegt sich – die Helligkeit des ganzen Bildes bleibt bei jedem Beat gleich.
  - **Ein Gesicht bleibt frei:** Auf einem Gesicht, das Vision findet, behalten die Schatten nur ein Viertel ihrer Stärke.
  - **Ausgegraut**, solange das Tiefenlicht (der erste Regler) auf 0 steht oder die Bühne ohne Grafikkarte zeichnet: Das
    Muster gehört zum Tiefenlicht. Es verträgt sich mit allen Bewegungen des Lichts und mit den Mustern entlang der
    Konturen (die liegen über den Schatten). Ein anderes Muster blendet erst aus, dann kommt das neue.
  - **Autopilot** (mit „Tiefeneffekte einbeziehen“): In Kapiteln mit den ruhigen Bewegungen des Lichts – Kreisen, Atmen,
    Wasserlicht – hebt er die Schattenmuster ein wenig an (25–60 %), im Muster, das du gewählt hast.
- **Gesichter bleiben fast frei:** Dream sucht Gesichter mit Apples Vision, nur auf diesem Mac, und nimmt die Muster dort auf
  ein Fünftel zurück. Es merkt sich nur ihren Platz im Bild (bis zu vier). Auch wo das Bild feine Einzelheiten hat, etwa
  Augen und Haare, treten die Muster zurück.
- **Die Farben** folgen der Stilwelt; ein Beat macht die Lichter etwas heller.
- **Die Muster gehen mit der Musik** (#349): Jeder Schlag schiebt sie entlang der Konturen weiter, Bass macht sie
  breiter, und laute Stellen lassen sie schneller fließen (bis etwa doppelt so schnell). Das folgt dem Regler
  **Reaktion** der Musik und einem getippten Takt; ein ruhiger Autopilot dämpft es. Ohne Musik wandern sie wie bisher.
- **Clips und Bilder bekommen ihre Tiefe sofort:** Sobald ein Clip in der Library liegt (vom Unterbewusstsein, von RunPod
  oder von dir) oder ein Bild im Medienordner, wird seine Tiefe im Hintergrund berechnet – von Dream, solange es läuft,
  sonst vom Dienst des Unterbewusstseins (am Netzteil). Beim ersten Mal geht Dream alles Vorhandene durch. Der Schalter
  **Tiefe von Clips und Bildern gleich mitberechnen** stellt das ab. Ein Clip von 20 s braucht etwa 9 s und 3,4 MB
  (MacBook Pro M2 Max). Clips über 10 Minuten bleiben außen vor; sie werden live beleuchtet.
- **Während der Traum läuft:** Solange der Traum die Formen seines Clips oder Bildes behält (Verwandlung bis 60 %, Traumanteil bis 50 %), gilt
  die vorab berechnete Tiefe. Sonst schätzt Dream die Tiefe jedes KI-Bildes, das es gerade gemalt hat, auf der Neural
  Engine neben dem Traum: etwa 26 ms pro Bild. Gemessen mit SD-Turbo bei 896×512: 2,80 Bilder/s ohne Licht, 2,72 mit;
  in späteren Läufen 3,20 ohne und 3,10 mit Licht und Mustern. Die Bühne bleibt bei 60 Bildern/s.
- **Was es braucht:** einen Mac mit Apple-Chip und einmal Internet (das Modell Depth Anything V2 Small, etwa 50 MB). Ist das
  Licht aus, liegt nichts davon im Speicher; eine Minute nach dem letzten Bild wird es freigegeben.

**Grenzen:** Das Licht braucht WebGL 2; Canvas 2D, Traumfenster und die Syphon-Quelle zeigen das Bild ohne. Unter Spiegel,
Kaleidoskop, Mandala und Tunnel tritt es zurück, denn sie falten das Bild von seiner Tiefe weg. Tiefe ist geschätzt: In
flachen, grafischen Bildern gibt es wenig davon, und feines Haar oder Nebel kann falsch eingeordnet werden.
Ein Gesicht, das weit weggedreht, halb verdeckt oder stark übermalt ist, wird vielleicht nicht erkannt; dann können
schwache Muster darüberlaufen.

**Wenn kein Licht kommt:** Lies die Zeile in der Karte. „Nicht auf diesem Rechner“ – kein Apple-Chip, oder `DREAM_DEPTH=off` ist
gesetzt. „Gerade keine Tiefe“ – meist konnte das Modell nicht geladen werden; Dream versucht es nach einer halben Minute von
selbst wieder. Die Karten liegen in `~/.local/state/dream/depth/`; den Ordner kannst du jederzeit löschen, sie werden neu
gerechnet.

### Motiv verwandeln (Menschen vor der Kamera, Bilder, Clips)

Die Menschen vor der Kamera stehen selbst auf der Bühne, live verwandelt: Ringe folgen der Form des Körpers, ein Material
liegt darauf, Licht wandert um ihn herum, und der Raum dahinter wird dunkler (#343). Jedes Kamerabild bekommt seine
eigene Tiefe und erscheint zusammen mit ihr, also hinkt nichts einer Bewegung hinterher.

- **Auf allem, was der Traum zeigt:** Karte **Motiv verwandeln**; der Regler wirkt bei jedem Eingang: Bild, Clip, Leuchtspuren
  und der Traum selbst. Material liegt auf allem, was näher ist als sein Hintergrund: Menschen, Tiere, Dinge. In flachen,
  grafischen Bildern findet es wenig Halt.
- **Motive live:** Knopf **Motive live verwandeln**. Der gewählte Eingang bleibt (Kamera, Bild oder Clip) und ist zu
  sehen, wie er ist, die KI ruht, und der Regler beginnt bei 70 %. Drückst du den Knopf noch einmal, ist die Verwandlung
  aus, und die KI arbeitet so stark wie vorher. Beides geht weich, in etwa drei Sekunden: Das KI-Bild blendet in das
  Live-Bild über, während Muster und Material aus den Konturen herauswachsen; beim Ausschalten ziehen sie sich dorthin
  zurück, und die KI kommt sanft dazu. Bei „Nur Traum“ malt die KI weiter. Für Menschen vor der Kamera wählst
  du vorher **Eingang & Prompt → Kamera** (auch die eines Handys).
- **Bei 100 %** verwandelt sich der ganze Körper: Er nimmt die Farbe des Looks an, und das Muster ist auch auf dunkler
  Kleidung deutlich. Ein Gesicht bleibt weiter, wie es ist. Kleine Werte bleiben sanft.
- **Mehr oder weniger Verwandlung des Motivs** ist der eine Regler (`body_amt`, auch Ziel für MIDI und Sensoren): Licht,
  Ringe und Material zusammen. Bei 0 bleibt das Bild, wie es ist.
- **Look** (Bildkarten, `body_look`): eine Auswahl für Material, Muster und Licht zusammen. **Lichtringe**, **Tiefsee**
  (Quallen entlang der Konturen), **Aurora** (Vorhänge aus Licht), **Goldlotus**, **Hennablätter**, **Tuschepinsel**, **Traum gemalt** und
  **Traum als Licht**. Auf schwarzem Stoff werden Henna und Tusche hell gezeichnet, damit man sie sieht. **Wie die Stilwelt**
  überlässt der Welt die Wahl: ihr eigenes Muster (siehe „Tiefenlicht“), bei Tusche und Kupferstich in Tusche, bei Yantra in
  Gold, bei Organisch in Henna, bei Fraktal und Geometrie in Glas, sonst aus Licht. Die ersten sechs Looks bringen ihr
  eigenes Licht mit, die beiden Traum-Looks nehmen Licht und Muster der Stilwelt (Quallen also nur in der Tiefsee).
- **Der Traum als Material** (#345): die Karten **Traum gemalt** und **Traum als Licht**. Kamera, Bild oder Clip kommen so,
  wie sie sind, auf die Bühne, und daneben malt die KI den Traum zu deinem Prompt; seine Bilder liegen auf dem Motiv, darüber
  gemalt oder wie Licht darauf geworfen, mit den Schatten seiner Falten und Formen. Änderst du Prompt, Szene oder Stil,
  ändert sich das Material mit; von selbst wandert es langsam weiter. **Verwandlung** wirkt dabei nicht, und der Traum braucht
  einen Eingang, auf dem er liegt: Bei „Nur Traum“ und Leuchtspuren gilt das Material der Stilwelt. Reiche Muster und klare
  Farben wirken am besten; ein sehr dunkler Traum gibt ein dunkles Material.
- **Wie weit das Material gewachsen ist** (`body_grow`, auch Ziel für MIDI und Sensoren): Material und Muster beginnen an den
  Konturen und wachsen über das Motiv; ganz links noch nichts, ganz rechts alles. **Wächst und geht von selbst**
  (`body_grow_auto`): Es kommt in 9 Sekunden, bleibt und geht wieder, jede halbe Minute, so weit, wie der Regler sagt. Beides
  wirkt mit jedem Material.
- **Gesichter bleiben, wie sie sind:** Nichts wird verschoben oder verbogen, Ringe und Material treten auf einem Gesicht fast
  ganz zurück. Dicht vor der Kamera, wo ein Gesicht das Bild füllt, siehst du deshalb kaum mehr als das Licht.
- **Mit der KI:** Zieh **Verwandlung** hoch, dann malt die KI wieder aus der Kamera; Ringe und Material liegen dann auf der
  gemalten Figur.
- **Bilder und Clips ohne KI** (Verwandlung 0) erscheinen ebenfalls zusammen mit ihrer eigenen Tiefe, also sitzt das Material
  auch auf einem bewegten Clip genau. Über gemalten Bildern gilt die Tiefe, wie sie unter „Tiefenlicht“ beschrieben ist.
- **Der Boden bleibt frei:** Material liegt nur auf dem, was näher ist als der Rest derselben Bildhöhe.
- **Privatsphäre:** Die Bilder bleiben auf diesem Mac; für die Tiefe wird keines aufgehoben.
- **Gemessen** (MacBook Pro M2 Max, 896×512): 23 Kamerabilder/s mit ihrer Tiefe, solange die KI ruht, die Bühne bei
  60 Bildern/s. Malt die KI mit (SD-Turbo): aus der Kamera 3,17 und 3,08 Bilder/s ohne, 3,16 und 3,08 mit
  Verwandlung; bei „Nur Traum“ etwa 3,0 ohne und 2,8 mit. Mit dem Traum als Material:
  23 Bilder/s vom Eingang, daneben 2,4 bis 2,5 Traumbilder/s, die Bühne bei 60 Bildern/s.

**Grenzen:** Es braucht WebGL 2 und einen Mac mit Apple-Chip. Nur menschliche Gesichter werden erkannt: Auf dem Gesicht
eines Tieres können Muster und Material liegen. Beim ersten Mal läuft die Kamera ohne Ringe, bis das
Tiefenmodell geladen ist. Wer weit hinten zwischen Näheren steht, bekommt wenig Material. Mehrere Menschen gehen;
mehr als vier Gesichter werden nicht einzeln geschützt.

### Das neue Bedienfeld (Prototyp)

Ein zweites Bedienfeld neben dem alten, gebaut nach dem Bedienkonzept „Dream als Instrument“ (#291, Teil 1). Das alte
Bedienfeld bleibt, wie es ist; beide steuern denselben Traum und zeigen denselben Stand – was du in einem änderst, zeigt
das andere sofort. **Öffnen:** „🎛 Neues Bedienfeld“ oben im alten Bedienfeld öffnet es in einem eigenen Fenster (leg es
auf einen zweiten Bildschirm). So geöffnet zeigt es auch, was Musik und Körper gerade auf jeden Regler legen; unter
`http://127.0.0.1:7860/console` geht es auch, nur ohne diese Balken. Es ist eine Seite nur für diesen Mac (nicht übers WLAN).

<p align="center"><img src="docs/images/console-de.webp" alt="Das neue Bedienfeld: oben das Bild, darunter die Looks auf Kacheln, Musik, Körper und Autopilot, dann die Kette Quelle → Traum → Effekte → Ausgabe" width="900"></p>

Was es hat, von oben nach unten – ein Fenster, nichts blendet von selbst ein oder aus:
- **Das Bild**, wie das Publikum es sieht (das Bild des Ausgabefensters). 👁 schaltet es hier aus und schont die
  Grafikkarte (Beamer und Syphon laufen weiter; der Rahmen sagt das, Antippen oder 👁 holt es zurück), ⧉ öffnet ein Ausgabefenster. Drei Lämpchen zeigen die Mitspieler (gelb
  Musik, magenta Körper, cyan Autopilot); der Rahmen wird magenta, solange die Kupplung an ist. Darunter eine Zeile:
  Eingabe, Motiv, gehalten, Aufnahme, Bilder pro Sekunde der KI, ob die Bühne verbunden ist.
- **Looks:** Taste antippen = mit dem gewählten Übergang spielen (Schnitt, 2, 4, 8 oder 16 s; die Zahlen gleiten,
  Eingabe und Motiv kommen sofort; fasst die Hand einen Regler an, nimmt sie ihn aus dem Gleiten). Freie (oder eigene)
  Taste lange drücken = den aktuellen Stand dort merken: Eingabe, Motiv mit Inspirationen, die Regler des Traums und ihre
  Feinheiten, Effekte, Stil und Seed – nie die Helligkeit. Mit der Eingabe Bild oder Clip merkt sich der Look auch das
  eingespeiste Bild oder den Clip (als Kopie, sie bleibt, wenn die Galerie geleert wird) und speist es beim Spielen wieder
  ein; eine direkt auf der Bühne gewählte Datei kann er sich nicht merken – so ein Look lässt die Eingabe, wie sie ist.
  Zwei eigene Looks heißen nie gleich („ 2“, „ 3“). ✕ löscht einen eigenen Look (zweimal tippen). Ein Punkt auf
  der Taste: seit dem Spielen geändert. Vier Looks sind fest und lassen sich weder ändern noch löschen – **Spiegel,
  Aura, Ich im Traum, Kostüm**: Sie stellen nur die Regler „Raum verwandeln“, „Ich verwandeln“ und „Aura“ und schalten
  die Kamera ein; Motiv, Inspirationen und Effekte bleiben. Deine Looks liegen in `~/.config/dream/looks.json`. In den
  Feinheiten der Looks steht die Playlist (wählen, nächste, Abstand, zufällig).
- **Mitspieler:** 🎵 Musik, 🕺 Körper und 🤖 Autopilot, je ein Schalter mit Stärke. Der Schalter des Körpers ist die
  Kupplung, solange Dream Dance den Körper liest; „liest ihn“ wählt, wer den Körper liest (Stimmung, Flowtrack, Dream
  Dance – der Bewegungsmodus). Gelöst gleiten die Werte des Tanzes in etwa 1,5 s zur Hand zurück.
- **Die Kette** von links nach rechts: **1 Quelle** (Eingaben Nur Traum, Kamera, Bild, Video; das Motiv – der eine
  Prompt, auch für „Bild machen“ und „Clip machen“; **Inspirationen**: ein Wort, das der Traum deutlich zeigt – sechs
  Kacheln (anfangs Blätter, Blumen, Regenbogen, Schmetterlinge, Sterne, Kristalle; eine Kachel lange drücken = anderes
  Wort oder leeren, gemerkt in `looks.json`) oder ein Wort aus dem Eingabefeld (Englisch wirkt am besten). Höchstens zwei
  zugleich, ein drittes verdrängt das älteste. Angetippt führt ein Wort etwa 8 s kräftig den Prompt an und bleibt dann
  eingewoben; nochmal angetippt blendet es weich aus. Das alte Bedienfeld und Dream Remote/Dream Control haben unter dem
  Prompt ein Feld „✦ Inspiration“ (ein Wort, ✦ Inspirieren; ✕ an einem Wort blendet es aus) – auch Gäste dürfen das.
  „Bild machen“, „Clip machen“ und die Galerie), **2 Traum** (die Hauptregler Raum verwandeln, Ich verwandeln, Aura, Lebendigkeit,
  Traum-Anteil, Drehung, Zoom, Farbe; 📌 Halten, 🎲 Variante – ein neuer Seed – und ↩ zurück zur Fassung davor), **3 Effekte** (der Regler
  Effekte, fünf Gruppen – Symmetrie, Raum, Nachleuchten, Glitch, Farbe –, von denen höchstens drei zugleich wirken, die
  älteste geht; Auslöser), **4 Ausgabe** (Helligkeit, ■ Blackout, ● Aufnehmen). Jede Stufe klappt ihre **Feinheiten**
  von Hand aus (das Bedienfeld merkt sich, welche offen sind). Was in einer Feinheit vom Grundwert abweicht, steht
  auch zugeklappt in ihrer Zeile (z. B. „Playlist: Stadt ✕“, „Stilmodell: Pixel-Art ✕“; ✕ stellt es zurück). Eine
  laufende Playlist zeigt sich außerdem unter den Eingabe-Knöpfen – sie wechselt Motiv und Quelle von selbst („✕ Stopp“
  beendet sie).
- **Wer einen Regler bewegt:** die Punkte neben jedem Hauptregler – weiß die Hand (dieses Bedienfeld, das alte, Dream
  Control, MIDI, ein Look), gelb die Musik, magenta der Körper, cyan der Autopilot; die Balken auf der Schiene zeigen,
  was Musik und Körper auf den Hand-Wert legen. Fasst die Hand „Raum verwandeln“, „Zoom“ oder „Farbe“ an, gewinnt sie:
  Der Anteil von Musik und Körper an diesem Regler tritt zurück, solange du ihn hältst, und kommt innerhalb einer
  Sekunde danach wieder.

**Was es noch nicht kann** (Teil 1 eines Prototyps):
- „Ich verwandeln“ und „Aura“ haben noch keine Einstellung (sie brauchen die Personenerkennung); sie sind grau und
  gestreift. Ein Look merkt sich ihre Werte trotzdem. Die Auslöser „Druckwelle“ und „Farbwechsel“ sind ebenfalls grau
  (gibt es noch nicht); heute wirken Wirbel, Lichtimpuls und Neu.
- Keine Tanzleiste, kein Set „Natürlich“, kein „Was Dream sieht“ auf der Bühne, keine Personen und Elemente (Teil 2).
- **⚙ Einrichten** ist noch das alte Bedienfeld: Rechnen und Cloud, Kameras und Erkennung, Geräte, Raumlicht, MIDI und
  Sensoren, Playlists bearbeiten, eigene Bild- oder Videodatei, das Stil-Referenzbild, Dreamy Eyes und Traum-Fenster.
  Die Eingabe „Lichtspuren“ gibt es hier nicht mehr (im alten Bedienfeld lebt sie weiter).
- Dream Control auf dem Handy bleibt unverändert; die Looks gehören diesem Mac (Dream Control erfährt von ihnen, hat aber
  noch keine Tasten).
- Das Bild oben ist ein zweites Ausgabefenster: Es zählt als eines und kostet die Grafikkarte etwas (👁 aus).

<sub>[↑ Inhalt](#inhalt)</sub>

### Autopilot

Der Autopilot steuert Dream von selbst: Er führt Regie in Kapiteln (siehe unten), geführt von der Musik. Einschalten mit
**„🤖 Autopilot“** unter der Vorschau (oder am Handy in der Karte „Autopilot“). In der Karte „Autopilot“:
**Lebendigkeit** (ruhig … wild) – sie hat Vorrang: Sie legt fest, wie dynamisch das Bild ist (Regler-Ausschläge,
Tempo der Wechsel, Effekte, Tempo vor Qualität); die Musik-Erkennung kommt nur obendrauf. **Ruhig** heißt ruhig und
fließend: kein Flackern, keine Blitze, keine Rucke oder Sprünge (nur das weiche Muster „Fluss“), lange Überblendungen,
Regler gleiten langsam, Wechsel nur alle 16 Takte, höchstens sanfte Effekte (Wellen, Nachleuchten, Spiegel, Mandala).
**Wild** heißt Power: volle Regler-Ausschläge, alle Effekte in voller Stärke, kräftiger Puls und Blitz auf den Beat,
die harten Muster (Puls, Ruck, Sprung) im schnelleren Wechsel, Wechsel alle 4 Takte. **Vorhandene Clips & Bilder
einbauen**, **Kamera einbeziehen**, **Leuchtspuren einbeziehen** (nur wenn die Bewegung an ist). Kamera und
Leuchtspuren nimmt er nur dazu, wenn das Häkchen gesetzt ist.

- **Er führt Regie in Kapiteln (#366):** Der Autopilot würfelt nicht. Er spielt ein **Kapitel** nach dem anderen,
  jedes etwa zwei bis vier Minuten (ruhig: länger). Ein Kapitel ist eine Idee: ein **Motiv** (eine Szene deiner
  Playlists), eine **Stilwelt**, eine **Kamerabewegung** (sie steht, treibt, zieht nach innen, schiebt nach außen,
  dreht, reist nach innen, fliegt durch den Tunnel), höchstens **eines, das das Motiv auflöst** (ein Effekt oder das
  verwandelte Motiv, nie beides), eine **Bewegung des Tiefenlichts** und wie sich die **Farben** verhalten. Das spielt
  er als Thema mit zwei bis vier **Variationen**, und jede Variation ändert genau eine Sache: dasselbe Motiv in einer
  anderen Welt, durch einen Effekt, mit anderer Bewegung, ein verwandtes Motiv derselben Playlist … Ein Kapitel hat
  einen Bogen: Es baut sich auf, steigt und fällt oder beruhigt sich. Das nächste Kapitel ist ein **Kontrast**, und was
  am längsten nicht dran war, kommt zuerst: Jede Welt, jeder Effekt, jede Bewegung, jeder Look kommt an die Reihe,
  bevor sich etwas wiederholt, auch über einen Neustart hinweg (die Bühne merkt sich, was gespielt wurde). Jedes dritte
  Kapitel lässt das Motiv klar, damit das Bild nicht immer abstrakter wird; in „Nur Traum“ wird jedes neue Motiv als
  frisches Schlüsselbild eingelegt (#355).
  **Die Lebendigkeit bestimmt die Mittel:** Ruhig hat die stehende und treibende Kamera, Wellen und Nachleuchten,
  ruhende Farben; ab mittel kommen Kaleidoskop, Feedback und das drehende Bild dazu; Tunnel, Pixel, Raster und Glitch
  erst, wenn es wild ist. Drehst du die Lebendigkeit weit, endet ein Kapitel, das nicht mehr passt, sofort.
  Die Zeile unter der Vorschau sagt es: das Kapitel, wo es steht (2/4), was er jetzt macht und was dann kommt.
  **Nächste Szene** (der Knopf, Dream Control, ein MIDI-Knopf) geht zum nächsten Kapitel. Ein Motiv, das du tippst,
  bleibt zwei Minuten, dann spielt das nächste Kapitel dieses Motiv mit Variationen. Dein eigener Bildstil und deine
  Inspirationen bleiben, bis ein Kapitel eigene mitbringt. Solange er Regie führt, ruht deine Playlist (die Liste
  zeigt „aus“); schaltest du den Autopiloten aus, läuft die Playlist wieder.

- **Er zeigt, was er tut (#370):** Was der Autopilot führt, atmet sanft in seiner Farbe, was er gerade gesetzt hat,
  blitzt einmal auf, was deine Hand hält, trägt ✋, bis er es zurücknimmt (Regler 1 Minute; Eingang, Prompt, Welten 2).
  Die Autopilot-Karte zeigt das Kapitel als Titel (✦: von Claude geplant; seine Idee unter dem Mauszeiger), seine Teile
  als Lichterreihe und zwei kurze Zeilen, **jetzt** und **gleich**. Das 🤖 der Statusreihe sagt alles unter dem
  Mauszeiger. Das Wort ruhig/mittel/wild ist das des Reglers. Die Leiste der
  Welten sagt „der Autopilot führt die Welten“, solange er es tut. **Ein Wunsch:** Tippe in das Feld der Karte, was das
  nächste Kapitel zeigen soll, und drücke Enter – das Sprachmodell plant daraus ein Kapitel, und es beginnt sofort
  (mit Claude etwa 20 s); ohne Modell ist der Wunsch das nächste Motiv. Andere Bedienfelder bekommen alles über `/ctl`
  als Befehl `autostate` (`on`, `level`, `mood`, `leads`, `held`, `touch`, `title`, `part`, `parts`, `by`, `now`,
  `next`, `why`, `music`, `text`) und schicken einen Wunsch als `{"cmd": "wish", "arg": {"text": "…"}}` (dieser Mac und
  Dream Control, nie ein Gast).

- **Regie – ein zweiter VJ (#371):** 🎬 neben dem Wunschfeld öffnet ein eigenes Fenster (nur dieser Mac). Es zeigt das
  Kapitel, seine Teile als Lichter, jetzt und gleich und neun Zeichen dafür, was der Autopilot führt (sie atmen), was
  deine Hand hält (✋ mit den restlichen Sekunden) und was er gerade gesetzt hat (ein Aufblitzen). Vier Knöpfe: 👍 mehr
  davon (das Kapitel geht weiter, höchstens zweimal), 👎 das nicht (es endet sofort; ein Sprachmodell bekommt gesagt,
  ganz woanders hinzugehen), ⏭ nächstes Kapitel, 🎓 **wie machst du das?** – der Autopilot zeigt den Look in bis zu
  vier Schritten: Jeder Schritt lässt seine Zeichen leuchten und die Regler am Bedienfeld aufblitzen, dazu ein kurzer
  Satz (Claudes stärkeres Modell, etwa 8 s und ein, zwei Cent je Lektion; ohne Claude nennt die einfache Regel, was
  jeder geführte Regler tut). Ein Wunsch wird getippt oder gesprochen (🎙: tippen, sprechen, tippen; verstanden auf
  diesem Mac). Auch das Wunschfeld des Bedienfelds hat 🎙. Das Fenster steuert nichts selbst: Es schickt die Befehle
  `wish`, `next`, `apmore`, `apless` und `apshow` über `/ctl`, wie jedes Bedienfeld es darf.

- **Ein gemaltes Standbild unter dem Traum (#364):** Beim Eingang „Nur Traum“ lässt der Autopilot jede Szene zuerst
  richtig malen (mehrere Schritte und ein Durchgang für Details, etwa eine Sekunde) und legt dieses Standbild als Grund
  unter den Traum, mit einer eigenen langsamen Kamera; der Traum atmet nur darüber (die Verwandlung bleibt niedrig), und
  alle 9 bis 22 Sekunden – je wilder, desto eher – kommt eine neue Fassung derselben Szene, in die der Traum
  hinübergleitet. So bleibt eine Szene eine Szene, und Fotografien und Filmbilder halten so gut wie Drucke. Was eine
  Szene zerlegt (Kaleidoskop, Tunnel …), kommt als Variation, nicht am Anfang. Ab und zu (etwa jedes sechste Kapitel) wird
  eine Szene dunkel oder drastisch, wie Träume eben; die meisten nicht. Je lebendiger der Autopilot, desto öfter bewegt sich
  eine Szene von selbst (Tanzende, Gesichter, Tiere, Korallen, Wetter, schillernde Formen), und die Kamera schwenkt
  über das gemalte Standbild; die Bildsprachen gehen über Malerei hinaus (Hochgeschwindigkeits-, Makro- und
  Unterwasserfoto, Filmstills, Glas, Chrom, Textil) und durch Stile von Anime bis Surrealismus. Die meisten
  Szenen und Bildsprachen improvisiert er aus Bausteinen (wer, tut was, wo, welche Verwandlung, welches Licht; eine
  Richtung, ein Medium, eine Ausführung); feste Szenen kommen nur ab und zu.

- **Szenen statt eines Looks (#364):** Die eigenen Kapitel des Autopiloten sind Szenen, die man nacherzählen kann –
  konkret und seltsam wie Träume –, jede in einer anderen Bildsprache gemalt (Holzschnitt, Knetfiguren, Wandteppich,
  Bleiglas, Comicbild …); Claude als Regisseur bekommt denselben Auftrag und soll den Look meiden, in den Bildmodelle
  fallen. Eine klare Szene wird gehalten: Ihr frisches Bild kommt etwa alle 8 s und stärker, ein Ornament
  (Kaleidoskop, Mandala) darf wandern. Grenze: Die Endlosschleife des schnellen Modells macht aus jedem Bild binnen
  Sekunden Flächen und Konturen – grafische Bildsprachen überstehen das, fotografische nicht, und Kamerabewegung und
  Tiefenlicht lösen eine Szene schneller auf. Soll eine Szene lesbar bleiben: Lebendigkeit niedrig bis mittel.

- **Die Musik inspiriert die Bilder (#369):** Mit Musik beschreibt der Autopilot, was für Musik läuft – Tempo, Energie
  und wohin sie geht, schwerer Bass oder helle Höhen, wie stetig der Rhythmus ist, Breaks und Drops – und legt sich auf
  einen von einem Dutzend Charakteren fest (schwebend, fließend, groovig, treibend, stampfend, rasend, dunkel,
  glitzernd, gebrochen, anschwellend, karg; die Zeile unter der Vorschau nennt ihn). Jeder Charakter hat eigene Motive,
  Farben, Kamerafahrten, Effekte und Lichter: Die Regeln nehmen sie für die nächsten Kapitel meistens, zwei seiner
  Farben gehen in den Prompt (mit „Autopilot: neue Wörter für den Prompt“), ein neuer Abschnitt der Musik bringt die
  nächste Variation, und das Sprachmodell bekommt die Beschreibung in Worten. Wie weit er geht, bestimmt weiter die
  Lebendigkeit. Grenze: Er hört Zahlen, keine Genres oder Instrumente; die Schwellen sind an Testklängen gesetzt und
  wollen mit deiner Musik geprüft werden.

- **Ein Sprachmodell als Regisseur (#368):** Mit **Ein Sprachmodell plant die Kapitel** (ab Werk an) fragt die Bühne
  Dream nach den nächsten zwei Kapiteln, während das laufende spielt: zuerst **Claude** (das kleine, schnelle Modell,
  strukturierte Antworten – ein paar Cent pro Abend), dann das **lokale Modell** (Ollama), und ohne Antwort planen
  die eigenen Regeln des Autopiloten, die Show wartet also nie. In die Planung gehen die Lebendigkeit, was schon
  gespielt wurde, was der Blick aufs Bild sagt, der Charakter der Musik und – nur in „Nur Traum“ – ein kleines Bild
  des Traums selbst (nie von einer Kamera oder deinen eigenen Bildern). Was zurückkommt, geht durch zwei Schleusen
  (die von Dream und die der Bühne): nur Werte, die Dream hat, eine Sache zur Zeit, die das Motiv auflöst, passend zur
  Lebendigkeit. Ein von Claude geplantes Kapitel trägt ✦ in der Zeile unter der Vorschau, und seine Idee steht ein
  paar Sekunden dort, wenn es beginnt. „Wörter nur auf diesem Mac“ schickt nichts an Claude. Grenze: Das lokale
  Modell trifft das Format nicht immer; dann planen die Regeln.

- **Er sieht sein Bild (#367):** Einmal pro Sekunde schaut der Autopilot auf das, was das Publikum sieht – klein, nur
  auf diesem Mac, nichts vom Bild verlässt die Bühne – und merkt, wenn es dunkel, ausgewaschen oder flach geworden
  ist, in Rauschen zerfällt, nur noch auf der Stelle flimmert oder immer wiederkehrt. In „Nur Traum“ steuert er dann
  gegen, einen Schritt nach dem anderen und für den Rest des Kapitels: ein frisches Bild des Motivs, ohne das, was
  das Motiv auflöst, mehr oder weniger Verwandlung, mehr Bewegung – und ein neues Kapitel, wenn nichts half. Die
  Zeile unter der Vorschau sagt, was er sah und was er tut („sieht: das Bild steht – mehr Bewegung“). Mit der Maus
  über der Zeile liest du sie ganz. Ein Blick kostet etwa eine halbe Millisekunde. Grenze: Er misst Helligkeit,
  Farbe, Struktur und Veränderung, nicht, was das Bild zeigt.

- **Musik führt:** Musik unter „Musik“ einschalten (Mikrofon oder Datei). Phrasen von 8 Takten sind seine Zeitpunkte
  für Wechsel; die Lautstärke (gemessen an der Musik selbst) bestimmt die Stimmung von ruhig bis wild; ein Break
  beruhigt, ein Drop gibt einen Umbruch (die nächste Variation des Kapitels, bzw. zurück in den Traum). Ohne Musik hat er einen eigenen,
  ruhigen Takt (alle 12–26 s). Ruhige Phasen braucht er nicht: Bleibt die Musik durchgehend gleich laut, hält eine
  eigene langsame Welle die Stimmung in Bewegung, und die Kapitel gehen in ihrem eigenen Tempo weiter. Auch sehr laute, dichte Musik erkennt die Beat-Erkennung zuverlässig.
- **Tiefeneffekte (#349):** Ist **Tiefeneffekte einbeziehen** angehakt (das ist die Vorgabe), sagt das Kapitel, ob
  das **Licht um das Motiv und dahinter** zu sehen ist, **wie es sich bewegt** und ob das **Motiv verwandelt** wird
  (im Look der Stilwelt oder als Lichtringe); die Stärke folgt dem Bogen des Kapitels. Dafür wird die Tiefe jedes
  Bildes berechnet, das kostet auf dem Mac etwas Rechenzeit; ohne Haken bleiben die Tiefeneffekte deiner Hand
  überlassen. Den Traum als Material wählt er nie.
- **Traum:** Verwandlung, Traum-Anteil, Zoom, Drehung, Farbdrift und Drift gleiten weich dorthin, wo das Kapitel sie
  haben will – nie Sprünge. Unter einem Effekt oder einem verwandelten Motiv bleibt die Verwandlung niedriger, damit
  das Motiv erhalten bleibt.
- **Musik-Charakter:** Aus Tempo, Beat-Regelmäßigkeit, Dynamik und dem Verhältnis Bass zu Höhen erkennt er grob, wie
  die Musik wirkt: **ruhig/flächig** (kein Beat oder langsam), **treibend** (gleichmäßiger Beat ab ~112 BPM),
  **gebrochen** (Beat fällt oft aus dem Raster), **dunkel/bassig**, **hell/glitzernd**. Der Charakter wechselt erst,
  wenn er 6 s anhält, und steht im Chip. Er färbt die Regler, hängt passende Wörter an den Prompt, den die KI bekommt
  (der sichtbare Prompt bleibt, z. B. „psychedelic tunnel, kaleidoscope, fractal patterns, neon“ bei treibend).
- **Effekte:** Das Kapitel nennt seinen Effekt – einen zur Zeit, und viele Kapitel haben keinen –, dazu Tunnel-Puls
  und Lichtblitz auf die Beats der Musik, ohne Beat auf einen eigenen Puls (je wilder, desto schneller). Die Palette:
  Kaleidoskop, Mandala, Spiegel, Endlos-Tunnel, Wellen, Rückkopplung, Nachleuchten, Pixel, Raster (Punkte oder
  Linien), RGB-Versatz, Glitch-Streifen, Farbrotation und – selten und kurz, nur auf Drops – Invertieren. Ein Effekt
  blendet in ~1,5 s ein und aus. Seine Stärke folgt dem Bogen des Kapitels und der Lebendigkeit; ein Beat und
  treibende (oder gebrochene) Musik
  legen etwas drauf, ruhige Musik nimmt etwas weg. Kein Stroboskop, keine harten Schwarzbilder. Die Effekte laufen
  mit voller Bildrate (60 fps), egal wie schnell die KI rechnet (auf dem Mac mit Grafikchip gemessen: 60 fps mit
  drei Effekten), und erscheinen auch im Ausgabefenster (Beamer, WLAN-Ausgabe), nicht aber in Syphon.
- **Auf der Grafikkarte gezeichnet (#204, #210):** Bühne und Ausgabefenster zeichnen das Bild als eine Kette in
  WebGL 2 – die letzten zwei KI-Bilder mit ihrer Bewegung, ineinander gemorpht (#205) oder übergeblendet, die Glättung, die Effekte, die
  Berührungs-Ebenen (Lichtstriche, Rühren, Lichtkreis), Farbrotation, Helligkeit und Master. Auf einem Mac teilt sich
  diese Kette die Grafikkarte mit der KI, deshalb zeichnet sie sparsam: in der Auflösung, die das Bild wirklich hat
  (ein KI-Bild mit 512 px oder der Puffer der Effekte – nicht jeder Pixel eines Retina-Bildschirms; der Browser
  vergrößert es wie jedes Bild), nur wenn sich etwas bewegt (ein stehendes Bild wird nicht neu gezeichnet, die
  Glättung ruht, sobald sie das neueste Bild eingeholt hat), und die Vorschau neben dem Bedienfeld mit 30 statt 60
  Bildern pro Sekunde, solange ein Ausgabefenster offen ist. Die Seite fragt den Browser nicht in jedem Frame nach
  Größen und Stilen, und der Blick der Bewegungserkennung auf das gezeigte Bild (für „Projektion herausrechnen“)
  lässt die Grafikkarte nicht warten (#205). Gemessen auf einem Mac mit M2 Max (sd-turbo, 512 px,
  1 Schritt, Verwandlung 0,5; die Bühne allein und das Bedienfeld mit Ausgabefenster, jeweils auch in
  Retina-Auflösung) malt die KI damit so viele Bilder wie mit Canvas 2D: Der Unterschied liegt in der Streuung der
  Messung (etwa 2 %); wie man sie wiederholt, steht unter „Tests“. Einzustellen ist nichts: Ohne WebGL 2, oder wenn
  das Zeichnen auf der Grafikkarte im Betrieb ausfällt, zeichnen dieselben Seiten von selbst mit Canvas 2D (ein Chip
  unter der Vorschau sagt es; kommt die Grafikkarte zurück, übernimmt wieder WebGL 2). **📏 Messen** zeigt für die
  Bühne, was zeichnet: „Grafikkarte (WebGL 2)“ oder „Canvas 2D (kein WebGL 2)“. Zum Vergleichen, oder wenn ein
  Grafiktreiber Ärger macht, `?render=canvas` an die Adresse der Bühne oder des Ausgabefensters hängen
  (http://127.0.0.1:7860/?render=canvas). Syphon, die Vorschau von Dream Control und die Traum-Fenster bekommen die
  KI-Bilder selbst; Dreamy Eyes und die Traum-Fenster zeichnen für sich.
- **Effekte von Hand:** Dieselben Effekte gibt es ohne Autopilot in der Karte **Effekte** (unter Traum): zwölf Kacheln
  zum An- und Ausschalten (aus jeder Familie – Kaleidoskop/Mandala/Spiegel, Pixel/Raster, Rückkopplung/Nachleuchten –
  einer zur Zeit), **Effekt-Stärke** für alle, **Im Takt pulsieren** (nur auf echte Beats von Musik oder Tap; aus = die
  Effekte stehen ruhig), **🎲 Würfeln** (eine passende Mischung aus 2–3 Effekten) und **Alle aus**. Läuft der
  Autopilot, zeigt die Karte gestrichelt, was er gerade gewählt hat; tippst du selbst etwas an (auch Stärke oder Im
  Takt), übernimmst du genau das, und er lässt die Effekte 1 Minute in Ruhe. Die Auswahl bleibt nach einem Neustart.
- **Lebendigkeit wild** (ab ca. zwei Dritteln): Wechsel alle 4 statt 8 Takte, Regler folgen schneller, kurze
  Überblendungen und **Tempo vor Qualität**: 1 Schritt und 384 px (etwa doppelt so viele KI-Bilder pro Sekunde,
  gröber). Unter wild stellt er Qualität und Auflösung zurück. Hast du sie selbst verstellt, lässt er sie in Ruhe.
- **Treibende Musik** (gleichmäßiger Beat ab ~100 BPM) färbt zusätzlich: mehr Tunnel-Sog, schnellere Drehung und
  Farbdrift, psychedelische Wörter im Prompt. Ein Break schaltet den Charakter nicht
  gleich auf ruhig.
- **Motive & Playlists:** Die Motive sind die Szenen all deiner Playlists (die mitgelieferten, deine eigenen, die
  der KI); der Autopilot nimmt eine Playlist nach der anderen, so wechseln die Themen. Während er Regie führt, ruht
  die Playlist selbst („Playlist: aus“) – ihre Szenen würden das Motiv mitten im Kapitel wechseln. Ein Drop wird
  inszeniert (siehe unten). Wählst du selbst eine Playlist, läuft sie ihre zwei Minuten, wie du sie
  gewählt hast; danach nehmen die nächsten drei Kapitel ihre Motive aus ihr.
- **Drops werden inszeniert** (#374): Im **Break** steht das Kapitel still (vor dem Drop wird keine Variation
  verbraucht), und das Bild wird karg – weniger Effekte, weniger Tiefenlicht, eine ruhigere Kamera, weniger
  Verwandlung –, während ein langsamer Zug nach innen bis zum erwarteten Drop anspannt. Unterdessen malt Dream im
  Hintergrund das Standbild, das der Drop bringt: die nächste Variation des Kapitels, oder das nächste Kapitel, wenn
  dieses über seine Mitte hinaus oder im letzten Teil ist. Bei einem **großen Drop** (nach einem Break von sechs
  Takten oder mehr) wird dieses Bild auf dem Schlag hineingeschnitten, mit einem Kamerastoß und dem einen Lichtstoß
  des Raumlichts, den der Drop ohnehin hat, und der Bogen des Kapitels hat für ein paar Sekunden seinen Höhepunkt;
  der Traum geht von diesem Bild aus weiter. Ein **kurzer Drop** ist nur ein Akzent (die Effekte drehen, die
  Verwandlung springt kurz) und ändert sonst nichts. Die Lebendigkeit führt: Ruhig wird das Bild kaum karg, und das
  Standbild blendet in etwa anderthalb Sekunden ein, statt zu schneiden; wild schneidet es hart. Gemalt wird das
  Standbild nur bei „Nur Traum“ – mit Kamera, Bild oder Video wirkt der Drop über Licht, Effekte und Kamera (und
  holt wie bisher den Traum zurück). Kommt der Drop nicht, füllt sich das Bild weich wieder, und das Standbild wartet
  auf den nächsten Break. Eine Hand am Regler gewinnt wie immer: Hält sie das Motiv, ist das Standbild eine neue
  Fassung des gezeigten Motivs. Ein neuer Abschnitt der Musik bringt die nächste Variation nur außerhalb eines Breaks
  und nicht direkt nach einem Drop. Ohne Musik geschieht nichts davon.
- **Eingang:** Er bleibt im Traum. Höchstens einmal pro Kapitel, in einem ruhigen Teil, kommt für eine halbe Minute
  etwas Vorhandenes dazu – ein Clip der gezeigten Stilwelt oder der Library, ein Bild der Galerie, die Kamera oder die
  Leuchtspuren, wenn angehakt –, dann geht der Traum nahtlos aus diesem Bild heraus weiter, ohne Neustart. Eigene
  Bilder oder Clips erzeugt er dafür nicht (dafür ist „✨ Automatik“ bei den Eingängen Bild und Video da).
- **Deine Hand hat Vorrang:** Was du am Mac, am Handy oder per MIDI verstellst, lässt er 1 Minute in Ruhe; einen
  selbst gewählten Eingang, eine Playlist oder einen getippten Prompt 2 Minuten. Eine Welt, einen Effekt, einen Look
  oder eine Lichtbewegung, die du gewählt hast, behält er bis zum nächsten Wechsel dieses Reglers im Kapitel. Ist „Von
  selbst durch die Welten wandern“ aus, lässt der Autopilot die Stilwelt in Ruhe; ist es an, führt der Autopilot die
  Welten, und Dreams eigenes Wandern wartet.
- **Was er steuert, ist eingefärbt:** Läuft der Autopilot, liegt hinter allem, was er verstellen darf, ein dezenter
  blauer Ton, und die Karte zeigt im Titel 🤖. Getönt sind die Traum-Regler
  (Verwandlung, Traum-Anteil, Zoom-Sog, Drehung, Farbdrift, Drift), Eingang, Prompt, Playlist, die Effekte und bei
  wild Qualität und Auflösung. Was du gerade selbst hältst, ist neutral, gestrichelt
  umrandet und mit ✋ markiert, solange es dir gehört. Lebendigkeit, Direktheit, Master, MIDI und Ausgabe fasst er nie an.
- **Direkte Interaktion mit Autopilot:** Er nutzt nur die Interaktionen, die in der Bewegungs-Tabelle an sind, und
  dosiert sie nach der Lebendigkeit: ruhig nur Malen und Licht, ab mittel auch Anfassen und Inhalt-reagiert, wild auch
  Impulse. Die Direktheit bleibt dein eigener Regler.
- **Was er gerade macht**, steht im grünen Chip unter der Vorschau, in der Karte und am Handy
  (z. B. „🤖 wild · ♪ folgt dem Beat · nächste Szene“).
- Der Schalter bleibt über einen Neustart erhalten (für Installationen). Pause hält auch den Autopilot an.

### Bilder und Clips per Prompt

Statt eigene Bilder vorzubereiten, lässt du Dream gezielt ein Bild oder einen kurzen Clip erzeugen (Karte
**„Eingang & Prompt“**, Reiter **Bild** bzw. **Video**; am Handy die Karte „Bild & Clip erzeugen“):

- Erzeugt wird aus dem **Prompt des Traums**. Soll das Bild etwas anderes zeigen, „… oder anderer Text“ aufklappen und
  dort eintippen (leer lassen = Prompt des Traums).
- **🖼 Bild:** Dasselbe Modell wie der Traum rechnet ein einzelnes Bild aus dem Text: 4 Schritte, danach ein
  Feinschliff in 1,5-facher Größe (Quadrat 768×768, 16:9 1344×768 bei 512 px). Das dauert lokal etwa 3–15 s
  (beim allerersten Mal länger, weil das Modell lädt). Das Bild wird sofort zum Eingang „Bild“, der Traum malt darauf
  weiter.
- **✨ Clip aus dem Traum** (im Clip-Player, Reiter **Video**): Erst das Bild, daraus rechnet Dream 48 Bilder, in denen
  die Kamera langsam hineinzoomt und sich leicht dreht, während der Traum weitermalt (jedes Bild bleibt nah am
  Ausgangsbild, damit nichts verschwimmt). Vorwärts und rückwärts abgespielt ergibt das eine nahtlose Schleife von etwa
  8 s, die als Quelle „Video“ läuft. Gemessen auf dem Mac (#361, SD-Turbo, 512 px): etwa 10 s, wenn sonst nichts
  rechnet, etwa 15–20 s, während der Traum läuft – Clip und Traum nehmen die Grafikkarte abwechselnd, der Traum läuft
  so lange mit etwa halb so vielen Bildern pro Sekunde. Mit SDXL-Turbo oder 768 px dauert es länger. Der Fortschritt
  zeigt, wie weit er ist und wie lange es noch etwa dauert. Der Knopf 🎞 unter einem Bild in der Galerie macht aus
  genau diesem Bild einen Clip. Ein solcher Clip ist **temporär**: Er steht mit ⌛ oben in der Clip-Library und ist nach
  einem Neustart von Dream weg, außer du behältst ihn mit **💾 Behalten** (dann kommt er dauerhaft in den
  Library-Ordner).
- **Galerie:** die letzten 5 Bilder (Clips sind in der Library). Antippen speist sie wieder ein; was gerade läuft, ist markiert („läuft“). **💾** speichert dauerhaft nach
  `~/Pictures/Dream/` (Dateiname mit Datum und Prompt), ✓ heißt: schon gespeichert. Die Galerie selbst ist
  vorübergehend: Sie ist nach einem Neustart von Dream leer.
- **🗑 Löschen** (Bühne, Handy, Tablet, #142) nimmt ein Bild sofort aus der Galerie – auch was der
  Autopilot erzeugt hat; **„↶ Rückgängig“** holt es in den nächsten Sekunden zurück, danach ist die Datei weg.
  **🗑 Alle löschen** unter der Galerie fragt einmal nach. Läuft das Gelöschte gerade als Eingang, träumt Dream aus
  dem aktuellen Bild weiter. Mit 💾 gespeicherte Kopien in `~/Pictures/Dream/` bleiben.

### Bilder und Clips von selbst (#352)

Dream kann auch von selbst immer wieder ein neues Bild oder einen neuen Clip erzeugen – eine endlose Reise von Bild zu
Bild, ohne dass du tippen musst:

- **✨ Automatik: neue Bilder und Clips von selbst** – ein Schalter (`auto_make`) unter dem Eingang, zu sehen bei den
  Eingängen **Bild** und **Video**; Dream Control hat ihn in der Karte „Bild & Clip erzeugen“. Beim Eingang Bild
  erzeugt Dream neue Bilder, bei Video neue Clips. Es gibt keinen Abstand zu wählen: Dream erzeugt sie **so schnell,
  wie es geht, ohne den Traum merklich zu bremsen** (unten). Eine Zeile unter dem Schalter sagt, was er gerade tut. Bei einem anderen Eingang ist der
  Schalter ausgegraut und sagt, warum („nicht bei Kamera“).
- Der Text ist der von **✨ Bild**: der Prompt des Traums, wie er gerade gemalt wird (mit den Inspirationen und den
  Worten des Autopiloten – wechselt eine Playlist oder der Autopilot die Szene, ändert sich auch das nächste Bild),
  oder „… anderer Text“. Jedes Bild bekommt einen neuen Seed.
- Erzeugt wird **im Hintergrund**: Nach jedem Durchgang wartet der Renderer dreimal so lange, wie der Durchgang
  gedauert hat. So nimmt er höchstens ein Viertel der Grafikkarte, und der Traum malt dazwischen weiter (ein
  Durchgang selbst hält die Karte für seine Dauer, auf dem Mac etwa eine halbe Sekunde). **Nach jedem Bild oder Clip
  macht Dream eine Pause**, anfangs so lang, wie das Erzeugen gedauert hat. Dream vergleicht die Bilder pro
  Sekunde des Traums während des Erzeugens mit denen davor: Fielen sie unter 90 %, wird die nächste Pause länger (bis
  zum Zwölffachen), sonst kürzer (bis zur Hälfte; ein Bild nie früher als 4 s nach dem letzten, ein Clip 30 s). Ein
  neues entsteht erst, wenn das letzte gezeigt wurde. Das erste entsteht sofort beim Einschalten.
- Das neue Bild oder der neue Clip **übernimmt weich** (Überblendung), nie mit hartem Schnitt. Ein Clip läuft in
  Schleife, bis der nächste kommt.
- **Mit Zoom-Sog** und der Kamerafahrt durchs Bild (#351) **wechselt die Kamera von Bild zu Bild**: Sie fährt in eine
  interessante Stelle; ist sie dort angekommen, erscheint das nächste Bild aus dieser Stelle heraus, und die Kamera
  sucht sich darin die nächste Stelle. Der **Zoom-Sog bestimmt, wie schnell** die Bilder wechseln. Das nächste Bild
  ist ein **neues**, sobald eines fertig ist; sonst geht die Kamera durch die Bilder des Stapels – zuerst die noch
  nicht gezeigten (das neueste zuerst), dann das am längsten nicht gezeigte. Ein neues Bild, das die Kamera binnen
  einer Minute nicht erreicht, kommt trotzdem. **Ohne Zoom-Sog** übernimmt ein neues Bild weich, sobald das letzte
  15 s da war (ein Clip 30 s); die älteren Bilder des Stapels werden dann nicht durchgewechselt.
- **Der Stapel:** Was Dream von selbst erzeugt, landet auf einem eigenen Stapel, nicht in der Galerie (die behält, was
  du von Hand erzeugst). Der Stapel hält die **letzten 5 Bilder** und die **letzten 5 Clips**; ein neues ersetzt das
  älteste, dessen Dateien gelöscht werden – so füllt nichts die Platte. Die fünf Plätze unter dem Schalter zeigen ihn
  (Bilder beim Eingang Bild, Clips bei Video), das Bild auf der Bühne trägt „läuft“. Antippen zeigt eines; **💾**
  speichert ein Bild dauerhaft (~/Pictures/Dream), einen Clip behältst du wie bisher mit 💾 in der Library. Beim
  Neustart von Dream ist der Stapel leer. Dream Control zeigt den Stapel nicht.
- **Groß unter der Maus:** Bleibt die Maus im Bedienfeld auf einer kleinen Vorschau stehen – einem Bild der Galerie
  oder des Stapels, einem Clip des Stapels oder der Library –, erscheint es groß daneben (ein Clip läuft stumm in
  Schleife). Die Vorschau schwebt über dem Bedienfeld, nichts verschiebt sich, und sie verschwindet, sobald die Maus
  weggeht. Nur mit Maus, nicht auf einem Touchscreen.
- **Hand und Autopilot:** Ein Bild, Clip oder eine Datei, die du von Hand wählst, wird gezeigt wie jedes andere: ohne
  Zoom-Sog bleibt es seine 15 s (ein Clip 30 s), mit Zoom-Sog, bis die Kamera in ihrer Stelle angekommen ist. Solange der Eingang seine Bilder
  selbst erzeugt, lässt der Autopilot den Eingang in Ruhe – kein „zurück in den Traum“, keine Kamera, keine eigenen
  Bilder – und wechselt nur Szene und Playlist. Das gilt für einen Eingang, den du selbst gewählt hast: Einen
  Eingang, auf den der Autopilot selbst geschaltet hat (sein Clip, sein Bild, die Kamera), verlässt er immer wieder, und
  für diesen Besuch wird nichts von selbst erzeugt (#365). „Video“ ohne Clip oder „Bild“ ohne Bild – übrig von vor
  einem Neustart oder Neuladen, oder nachdem ein Clip gelöscht wurde – bleibt mit Autopilot nie stehen: Innerhalb von
  zwei Sekunden spielt er einen Clip der Library (zuerst aus der gezeigten Stilwelt; nur mit Häkchen bei „Bilder & Clips
  erzeugen“) oder geht zurück in den Traum. Einen von Hand gewählten Eingang lässt er seine zwei Minuten in Ruhe;
  dass du ihn gewählt hast, merkt sich dieses Gerät, ein Neuladen behält also einen Eingang mit selbst erzeugten Bildern. Ein ✨ Bild von Hand wartet währenddessen, bis das gerade entstehende
  fertig ist („Es wird schon gerechnet“).
- „Läuft gerade“ sagt „(von selbst erzeugt)“.

Gut zu wissen:
- Gerechnet wird dort, wo auch der Traum rechnet (Mac oder Cloud-GPU). Der Traum ruckelt währenddessen etwas,
  weil sich beide die GPU teilen (selbst erzeugte Bilder und Clips nehmen höchstens ein Viertel davon, siehe oben).
- Die Bühne bzw. das Bedienfeld muss offen sein, auch wenn du am Handy auf „Erzeugen“ tippst.
- Clips brauchen **ffmpeg** auf dem Mac (`brew install ffmpeg`); fehlt es, sagt Dream das in der Karte.
- Es ist kein echtes Videomodell: Die Bewegung ist eine Kamerafahrt durch den Traum. Clips für die Dauer sammelt die
  [Clip-Library](#clip-library).

### Clip-Library

Die **Clip-Library** ist die eine Liste des Eingangs **Video**: die Szenen der
[Unterbewusstsein](#unterbewusstsein-szenen-im-hintergrund) (im Hintergrund gerechnet, während du den Mac nicht brauchst,
`dream-subconscious`), **jedes Video, das du in den Library-Ordner legst**, und die Clips aus dem Traum (✨, temporär, bis du
sie behältst). Aus dem Bedienfeld wird kein Clip gerechnet.

**Der Clip-Player** – in der Karte **„Eingang & Prompt“**, Reiter **Video** (Dream Control hat denselben, ohne 📂): ein
kleiner Player mit Bild, Titel, Liste und Fortschritt des laufenden Clips, **⏮ ⏯ ⏭**, der Reihenfolge (**🔂** ein Clip
im Loop – der Standard –, **🔁** alle der Liste der Reihe nach, **🔀** Zufall – antippen wechselt), das **Tempo** (🐢,
siehe unten), **🎞 Library …**, **✨ Clip aus dem Traum** und **☾** zurück in den Traum.
Alles geht direkt aus diesem kleinen Player, ohne das Fenster: Läuft nichts, spielt **▶** aus der Library (die
zuletzt gespielte Liste, ihr erster Clip, mit 🔀 ein zufälliger). Die **Liste darunter** enthält jeden Clip nach seinen
Listen (alle, ⭐ Favoriten, deine Sammlungen), eine Auswahl spielt ihn ab. **✨ Clip aus dem Traum** zeigt gleich hier,
wie weit der Clip ist (so lange kein zweiter), und **💾** behält den gerade erzeugten Clip dauerhaft (ausgegraut,
solange keiner läuft).

**🎞 Library …** öffnet die Library als Fenster über dem Bedienfeld (ein Klick daneben oder **Esc** schließt es):

- **Suche** (Titel und Szenentext) und eine **Liste** mit kleinem Vorschaubild pro Clip; das Bild bewegt sich nur,
  solange der Zeiger auf seiner Zeile liegt. Der laufende Clip ist mit ▶ markiert. **Zeile antippen**, und der Clip
  läuft im Traum.
- **Collections** links: **Alle Clips**, **⭐ Favoriten** und eigene (Name + **＋** legt eine an, **×** löscht sie – die
  Clips bleiben). **＋** an einer Zeile legt den Clip in Collections (ein Clip kann in mehreren sein), zeigt ihn im
  Finder (nur auf diesem Mac) oder löscht ihn (fragt einmal). **⭐** markiert einen Favoriten. Ein Clip spielt **in der
  Liste, aus der er gestartet wurde**.
- **Viele Clips auf einmal in eine Collection:** Jede Zeile hat ein **Kästchen** zum Anhaken, das Kästchen **Alle**
  über der Liste hakt alle gezeigten Clips an (mit Suche deren Ergebnis; auch **⌘A**); **⌘-Klick** und **⇧-Klick**
  (Bereich) gehen auch, auf dem Tablet startet **langes Drücken** die Auswahl. Mit angehakten Clips bietet die Leiste
  über der Liste **＋ In eine Collection …**; oder einen Clip bzw. die angehakten links auf eine Collection **ziehen**
  (sie leuchtet auf). Eine **leere Collection** bietet **＋ Clips auswählen**: alle Clips mit Kästchen, Antippen hakt an,
  **＋ Hinzufügen** legt sie hinein. **Esc** hebt die Auswahl auf; ein einfacher Klick spielt weiter ab. Das ＋-Menü
  einer Zeile schließt bei einem Klick daneben, mit Esc und nach einer Wahl.
- In einer eigenen Collection bietet die Leiste auch **− Aus Collection entfernen**: Die angehakten Clips verlassen nur
  diese Collection (sie bleiben in der Library), ein paar Sekunden lang mit **↶ Rückgängig**.
- **▶ Abspielen** in der Kopfzeile des Fensters (und ▶ neben einer Collection links, beim Überfahren) spielt die ganze
  Liste der Reihe nach: den ersten Clip – bei 🔀 einen zufälligen –, und 🔂 wird zu 🔁; ein einzeln angetippter Clip läuft
  weiter im Loop (🔂 ist der Standard). Ein langer Collection-Name steht beim Überfahren ganz da.
- Clips aus dem Traum stehen oben mit **⌛**; **💾 Behalten** bringt sie dauerhaft in die Library.
- **Die Wiedergabeleiste** unten: **⏮ / ⏭** voriger / nächster Clip der Liste, **±2 s**, **⏯**, die **Position** (fein
  mit der Maus; solange du sie festhältst, steht das Video still), die Reihenfolge, das **Tempo** und
  **Überblenden** (0–6 s, Standard 3 s).
- **Das Tempo** (🐢, auch im kleinen Player, für jedes Video des Eingangs) ist ein stufenloser Regler, gemacht für
  Zeitlupe: ganz links steht das Bild still, dorthin wird der Regler immer feiner (0,05–0,2× sind gut zu treffen),
  **1×** liegt an der Marke bei vier Fünfteln (rastet dort ein; Doppelklick springt zurück), das letzte Fünftel geht
  bis 2×. Unter etwa 0,06× – langsamer, als ein Browser ein Video abspielt – schiebt Dream das Video selbst Bild für
  Bild weiter.
- **Ohne harten Schnitt:** ein Clip, der Wechsel von Clip zu Clip (auch an seinem Ende) und **☾** zurück in den Traum
  werden live über die Überblendzeit überblendet – das letzte Bild liegt über der neuen Quelle und blendet aus, die KI
  träumt darüber weiter. Szenen des Unterbewusstseins beginnen und enden deshalb ruhig; sie formen sich nicht mehr aus
  dem Element und lösen sich nicht mehr darin auf.
- **📂 Ordner** (dieser Mac) öffnet den Library-Ordner im Finder: **jedes Video dort** (`.mp4`, `.m4v`, `.mov`, `.webm`)
  steht in der Liste – der Titel ist der Dateiname (im Finder umbenennen), Vorschaubild und Länge macht Dream selbst
  (ffmpeg; abgelegt in `~/.local/state/dream/library-thumbs/`). Im Browser läuft ein Video nur in einem Format, das
  Chrome abspielt (H.264 oder VP9; HEVC-`.mov` eventuell nicht).
- **Autopilot:** spielt höchstens einmal pro Kapitel für etwa eine halbe Minute einen Clip der gezeigten Stilwelt ein
  (die Clips des Unterbewusstseins kennen ihre), Favoriten dreimal so oft; ohne einen solchen irgendeinen Clip der
  Library. Während zwei Welten ineinander überblenden, nimmt er die Welt, der das Bild näher ist.
- **Dateien:** `~/Pictures/Dream/Library/` (der Speicherordner, `DREAM_SAVE_DIR`). Neben einem Clip können zwei
  gleichnamige Dateien liegen: `.jpg` (sein Bild) und `.json` (Titel, Prompt, Welt, die Akte einer Szene, Modell,
  Lizenz, Datum). Favoriten und Collections stehen nach Dateinamen in `~/.config/dream/library.json`. Kein DXV:
  Resolumes Alley wandelt bei Bedarf um.
- **Clips früherer Tests, einmalig:** `uv run python library.py gather ORDNER …` listet jedes Video unter den Ordnern,
  das die Library noch nicht hat (nach Inhalt, es kommt also nichts doppelt); mit `--move` verschiebt es sie hinein
  (samt gleichnamiger `.jpg`/`.json`). Noch einmal ausgeführt: nichts mehr zu verschieben.
- **Gäste** (Dream Remote) sehen nichts von der Library und erfahren nie, was der Player spielt.
- **Einstellungen** (bleiben über einen Neustart): `clip_fade` (Überblenden, s), `clip_speed` (0 = Standbild … 2; ein MIDI-Ziel, also drehbar mit einem Regler der Drehregler-Box oder einem MIDI-Controller, ein Druck auf den Regler bringt es zurück auf 1×),
  `clip_order` (`one` – der Standard –, `all`, `shuffle`).

`uv run python scripts/measure_motion.py` misst das Videomodell des Unterbewusstseins (Wan 2.2 TI2V-5B) auf deinem Mac (Dream
läuft nicht; zuerst `--quick`; `--download` lädt es nur, 34 GB); Zahlen und Clip landen in
`~/.local/state/dream/measure/`. Braucht **ffmpeg** (`brew install ffmpeg`). `uv run python scripts/measure_still.py
--model zimage` (oder `--model sdxl`) misst ebenso ein Startbild (siehe [Tests](#tests)).

### Unterbewusstsein (Szenen im Hintergrund)

Wenn du den Mac nicht brauchst, träumt er **Szenen von 1–20 s** (der Traumdeuter wählt, unten) für die Clip-Library – keine Loops, sondern kleine
Geschichten: ein Startbild in einer Stilwelt (ihr Element – Rauch, Nordlicht, Tusche, Plankton … – liegt in der Luft)
und **eine Traumhandlung**, die **ruhig beginnt und ruhig endet** (#329: Dream blendet live in einen Clip hinein und
wieder heraus, deshalb formt sich eine Szene nicht mehr aus dem Element und löst sich nicht mehr darin auf). Erzeugt wird sie von einem Hintergrund-Dienst mit
eigener Warteschlange, außerhalb von Dream, gesteuert mit dem Befehl `dream-subconscious` (auch von Claude in einem
Projekt-Thread, z. B. über Remote Control) und über einen Stern ✺ in der **Menüleiste**. Qualität geht vor Dauer: Eine
Szene braucht auf einem Mac mit 32 GB etwa **1–1,5 Stunden**.

Der Name ist die Idee: Das sind die Träume von Dreams **Unterbewusstsein** – was es von sich aus träumt, aus deinen
Archetypen, Einflüssen und Erinnerungen, gedacht zum Deuten wie ein Traumdeuter Träume deutet. Früher hieß es
„Traumwerkstatt“; `dream-dreams` funktioniert weiter und reicht alles an `dream-subconscious` weiter. Der erste Start
nach dem Update verschiebt Warteschlange, Archetypen und Einflüsse aus den Ordnern `dreams/` nach `subconscious/`
(Status- und Konfigurationsordner), und `dream-subconscious install` ersetzt den alten Hintergrund-Dienst und die
Menüleiste (`local.dream.dreams…`) durch die neuen (`local.dream.subconscious…`) – solange gerade eine Szene entsteht,
wird nichts verschoben: vorher stoppen (`dream-dreams uninstall` mit der alten Version).

**Eine Szene, Schritt für Schritt** (jeder wird gesichert, sobald er fertig ist):

1. **Foto** (nur mit Foto, siehe unten): das Startbild **stellt das Foto nach** (`plan --memory close`, Standard):
   Claude beschreibt das Foto genau (Aufbau, Gegenstände, Kleidung, Farben, Licht, Ausdruck – nie ein Name), und SDXL
   malt diese Beschreibung im Look des Traums neu entlang der Umrisse des Fotos (Canny-ControlNet mit 0,8). Kein Pixel
   des Fotos wird übermalt, das Foto selbst erscheint also nie – nur seine möglichst getreue Nachbildung. Ein
   fotografischer Look (Film, Rauch) ließe es fast unverändert, darum wird eine solche Szene im Look *painted*
   gemalt.
   `plan --memory dream` bringt den früheren Weg zurück: Das Videomodell nimmt das Foto als erstes Bild und lässt es
   zum Traum werden (25 Bilder, ca. 10 Minuten); aus einem späten, schon verwandelten Bild wächst das Startbild.
2. **Startbild:** SDXL 1.0 + Refiner, Film-Look, 35 Schritte (ca. 75 s). Mit Archetyp: seine Referenzbilder über den
   IP-Adapter, in jeder Szene neu gewichtet gemischt und schwächer als eine Kopie – die Figur ist wiederzuerkennen,
   aber nie zweimal dasselbe Bild. Aus einer Erinnerung: über deren Bild gemalt (img2img mit 0,75), das Foto erscheint
   also nie so im Clip, wie es war.
3. **Handlung:** 5 s am Stück (Wan 2.2 TI2V-5B, 121 Bilder, ca. 65 Minuten – das Maximum, das ein 32-GB-Mac am Stück
   schafft).
4. **Höhepunkt** (optional): 2,5 s mehr ab dem letzten Bild der Handlung.
5. **Ruhig an beiden Enden:** Die Handlung soll leise, fast still beginnen, der letzte Akt am Ende langsamer werden und
   zur Ruhe kommen; jeder Akt nennt die Farben der Stilwelt, damit ein Höhepunkt die Palette hält.

   Eine Figur mit Gesicht bewegt sich in Handlung und Höhepunkt ruhig (langsame Gesten, keine schnellen Drehungen: das
   Videomodell verzerrt ein Gesicht in schneller Bewegung zur Maske), und Schauplatz und Hauptmotiv einer Szene stehen
   schon im Startbild – das Videomodell fügt sie später kaum noch hinzu.
6. **Nur vorwärts zusammengefügt** (Handlung + Höhepunkt) zu einem Clip der Library: `.mp4` (24 fps, läuft einmal,
   kein Loop), `.jpg` (das Startbild), `.json` (die Prompts der Akte, Welt, Element, Archetyp, Lizenzen). Er wird wie
   jeder Clip abgespielt, in Collections gelegt, im Finder gezeigt und gelöscht (neu würfeln nur im Unterbewusstsein).
   Szenen, die vor #329 in die Warteschlange kamen, behalten ihre Prompts fürs Auflösen und Entstehen, diese Akte werden
   aber nicht mehr gerechnet.

**Geht nie verloren:** Das Videomodell sichert seinen Stand **nach jedem Schritt** (ca. 2 Minuten). Ein Stopp, ein
Absturz oder ein Neustart des Macs kostet höchstens den laufenden Schritt; ein fertiger Akt wird nie neu gerechnet.

**Wann sie arbeitet:** nur am **Netzteil** (am Akku läuft nichts), nur solange **Dream nicht läuft**, und nur wenn du
**untätig** bist (5 Minuten ohne Tastatur und Maus) **oder das Nachtfenster** offen ist. Kommst du an den Mac zurück,
wird der Job **sofort eingefroren** (er behält seinen Speicher und läuft weiter, sobald du wieder weg bist). Länger als
10 Minuten eingefroren, zu wenig freier Speicher, **Dream startet** (`dream.sh` bittet das Unterbewusstsein vorher, Platz zu
machen – bevor Dream ein Modell lädt) oder Akku → sie **stoppt** (der Speicher ist sofort frei, jeder fertige Schritt
bleibt). Sie startet nur mit 18 GB freiem Speicher. Während eine Szene entsteht, schläft der Mac nicht ein (der
Bildschirm darf).

**Einmal einrichten** (im Dream-Ordner):

```bash
./dream-subconscious install                 # Dienst und Menüleiste, starten bei jeder Anmeldung
./dream-subconscious plan --night 01:00-07:00 --idle 5
```

Die erste Szene lädt SDXL 1.0 und den Refiner (ca. 13 GB), den IP-Adapter (3 GB, mit Archetyp) und – falls noch nicht
da – Wan 2.2 (34 GB). `./dream-subconscious uninstall` entfernt Dienst und Menüleiste; Warteschlange und
angefangene Szenen bleiben. Log: `~/Library/Logs/dream-subconscious.log`.

**Warteschlange füllen:**

```bash
./dream-subconscious add "a diver without a face walks through a flooded office" --world deepsea
./dream-subconscious add "a lighthouse breathes slowly" --world aurora --climax "its light turns into moths"
./dream-subconscious add --world ink --archetype lantern-keeper --influence 2 --write     # Claude deutet (unten)
./dream-subconscious worlds                  # die Stilwelten und ihre Elemente
./dream-subconscious list | status | plan    # --json für Skripte und Claude
./dream-subconscious move <id> 1 | remove <id> | retry <id>
./dream-subconscious start | pause | stop | resume
```

Ohne `--write` schreibt eine einfache Regel die Akte aus Geschichte, Element der Welt und Archetyp; mit `--write`
schreibt Claude (Abschnitt Claude: deine Anmeldung, Budget und Kassenbuch) Startbild, Handlung, optionalen Höhepunkt und
Auflösung – surreal, nie kitschig. Die Prompts sind englisch. `--start`, `--action`, `--climax`, `--dissolve` und
`--emerge` setzen einen Prompt wie angegeben. `plan` zeigt die wartenden Szenen mit geschätzter Dauer und wie viele in
ein Nachtfenster passen (die Schätzung lernt das Tempo deines Macs).

**Archetypen und Einflüsse** (deine eigenen, in `~/.config/dream/subconscious/`, nie im Repository):

```bash
./dream-subconscious archetype add "Lantern keeper" --about "an old keeper whose coat is sewn from maps" --picture a.jpg --picture b.jpg
./dream-subconscious archetype picture "Lantern keeper" --picture c.jpg     # ein weiteres Referenzbild (höchstens 12)
./dream-subconscious archetype list | clear "Lantern keeper" | remove "Lantern keeper"
./dream-subconscious influence add "the night train I took as a child" --kind scene     # gedeutet wie im Traum
./dream-subconscious influence add "that summer" --picture strand.jpg --kind feeling    # ein Foto als Erinnerung
./dream-subconscious influence list | remove 2
./dream-subconscious add --world deepsea --influence 3 --write          # Claude träumt aus der Erinnerung
```

Ein Archetyp ohne Bild bekommt eins: Seine erste Szene malt zuerst ein Porträt und behält es als Referenz für alle
weiteren Szenen. Gib mehrere Bilder derselben Figur: Jede Szene mischt sie neu (jedes mit eigenem Gewicht, der
IP-Adapter auf 0,2 – stärker übermalt die Figur die Szene), die Figur ist also wiederzuerkennen, sieht aber jedes Mal
etwas anders aus. **Schneide die Bilder auf die Figur zu** (wenig Hintergrund): Was um sie herum ist, käme sonst in jede
Szene mit. Ein langer Start-Prompt wird ganz gelesen (SDXL bekommt ihn in Stücken zu 77 Tokens, nichts wird
abgeschnitten).

Ein **Einfluss** ist ein Text – ein **Gefühl** (`feeling`: Stimmung und Licht), eine **Szene** (`scene`: Ort und
Symbole) oder eine **Dynamik** (`dynamic`: wie sich die Dinge bewegen) – und kann ein **Foto** mitbringen. Ein Foto
wirkt wie eine Erinnerung, nicht wie eine Vorlage: Mit `--write` sieht Claude es an (klein geschickt, 768 px, über deine
Anmeldung) und schreibt die Akte aus Stimmung, Symbolen, Farben und Bewegung zusammen mit deinem Text – ohne es zu
beschreiben, wie es ist, ohne eine Person oder einen Ort zu nennen; ohne Claude schreibt die Regel aus deinem Text. Die
Szene beginnt dann mit dem Schritt **Erinnerung** oben. Fotos werden nach `~/.config/dream/subconscious/influences/` kopiert
(höchstens 1536 px, neu gespeichert ohne EXIF – kein Ort, keine Zeit, keine Kamera; nur du kannst sie lesen);
`influence remove` löscht die Kopie. Sie kommen nie ins Repository, in ein Log oder in die Beschreibung des Clips.
**Aus einem Projekt-Thread:** Lade die Fotos in deinem angepinnten Thread hoch und bitte Claude, sie dem Unterbewusstsein zu
geben – Claude legt sie über den Zugriff des Threads auf den Mac, ruft dort `dream-subconscious influence add … --picture` auf
und löscht danach die abgelegte Datei (das Unterbewusstsein behält seine eigene Kopie). Der Upload selbst bleibt im Thread.

**Menüleiste:** ein Stern ✺, dessen Titel den Zustand auf einen Blick zeigt: **✺ 42 %** farbig, während er rechnet, **✺ ❄** eingefroren, **✺ ⏳** mit kurzem Grund, während er wartet (Speicher, Dream, Akku, Nutzer aktiv), **✺ ⏸** pausiert, **✺ ■** gestoppt, ein grauer **✺** allein, wenn nichts zu tun ist (kein Mond, den zeigt macOS für den Fokus). Am Mac siehst du ihn meist eingefroren, deshalb sagt die erste Zeile des Menüs, was **seit deinem letzten Blick** gerechnet wurde (z. B. *Seit 11:40: 18 min gerechnet, +2 Schritte · zuletzt 12:21*; gezählt wird ab dem Schließen des Menüs), und jeder fertige Clip kommt als **macOS-Mitteilung** mit seinem Titel. Das Menü zeigt Status, laufende Szene,
Teil und Schritt, Fortschritt und Restzeit, dazu **▶ Jetzt starten** (arbeitet auch, während du am Mac bist, bis die
Warteschlange leer ist), **⏸ Pausieren** (eingefroren, Speicher bleibt belegt), **■ Stoppen** (Speicher frei, jeder
Schritt bleibt), **↺ Automatik** und *Library öffnen*. Was du gewählt hast, zeigt sie sofort (✺ ■ gestoppt, ✺ ⏸ pausiert, ▶ gestartet), auch während der Dienst noch einen Schritt beendet.

**Grenzen:** etwa 3 Szenen pro Nacht auf einem 32-GB-Mac. Der Mac darf nicht einschlafen, bevor die eingestellten
Minuten Untätigkeit um sind (Systemeinstellungen → Displays/Energie: am Netzteil nur den Bildschirm schlafen lassen,
nicht den Mac) – läuft eine Szene, hält sie den Mac selbst wach. Szenen entstehen auf diesem Mac, außer du schickst sie
zu RunPod (unten). Mit `plan --memory dream` braucht der Schritt Erinnerung Wan 2.2 wie die Akte
und verlängert eine Szene um etwa 10 Minuten.

#### Der Traumdeuter (Looks, Figuren, Feinschliff)

Seit #331 plant der **Traumdeuter** (`interpreter.py`) eine neue Szene, bevor sie in die Warteschlange kommt: was sie
**bedeutet** (eine Idee pro Clip, nie eine Aufzählung), ihren **Look**, ihre **Länge** und ihre **Akte**, welche
Archetypen vorkommen und wie offen ihre **Zeichen** zu sehen sind. Mit `--write` plant Claude (die Traumarbeit:
verdichten, verschieben, in Symbole übersetzen), sonst eine einfache Regel. `list` und `add` zeigen Länge, Look und die
geschätzte Rechenzeit.

```bash
./dream-subconscious add "der Hüter faltet die Nacht zu einem Papierboot" --world ink --archetype lantern-keeper --write
./dream-subconscious add "zwei Reisende treffen sich an einem brennenden Tor" --archetype lantern-keeper --archetype paper-diver \
    --look woodcut --secs 10 --variants 4 --write
./dream-subconscious style add golden --picture goldene-geometrie.png   # ein Stilbild: der Look, nie der Inhalt
./dream-subconscious add "ein Tempel atmet" --style golden --write
```

- **Looks:** `ink` (Tusche), `charcoal` (Kohle), `woodcut` (Holzschnitt), `etching` (Radierung), `goldline`
  (Goldlinien), `gouache`, `screenprint` (Siebdruck), `smoke` (Rauch, schwarz-weiß), `painted` (gemalt), `film`. Der
  Traumdeuter wählt einen pro Clip (nie ganz fotografisch); `--look` legt ihn fest. Ein Look kann an einer Aktgrenze
  wechseln (der nächste Akt beginnt mit dem letzten Bild, im neuen Look neu gezeichnet, die Kanten hält ein ControlNet).
- **Stil-LoRAs (#338):** Worte allein geben SDXL nur begrenzt viele Bildsprachen, darum darf ein Traum auch mit einem
  kleinen Stil-Modell (einem LoRA) malen – höchstens einem pro Traum, vom Traumdeuter samt Stärke (0,3–1,2) gewählt, nie
  eines der letzten vier Träume (die Regel nimmt in etwa jedem dritten Traum eines). `./dream-subconscious loras` listet
  sie; `add … --lora woodblock` legt eines fest, `--lora none` verbietet es. Die kuratierte Auswahl
  (`styleloras.STYLE_LORAS`): `pointillist` (pointillistische Punkte), `haunted` (unheimliche klare Linien),
  `blockprint` (getuschter Blockdruck mit wenigen Farben), `woodblock` (alter japanischer Holzschnitt), `melt` (weiche
  surrealistische Illustration, zerfließende Formen), `lightwash` (leuchtendes impressionistisches Aquarell),
  `paranormal` (farbreiche unheimliche Illustration), `embroidery` (mit Garn gestickt) und `chineseink` (chinesische
  Tusche und Lavierung). Jedes wird beim ersten Gebrauch einmal in den Hugging-Face-Cache geladen (je 12–460 MB; nichts
  davon in diesem Repository). Das LoRA malt das Startbild und jedes neue Bild eines Akts (das Bild eines Schnitts oder
  einer Überblendung, einen Look-Wechsel, das Ziel einer Traumreise) auf dem SDXL-Basismodell (nicht dem Refiner); seine
  Auslösewörter kommen an den Prompt. Das realistische erste Bild eines Traums mit Gesichtern wird ohne gemalt, der
  eigene Durchgang jedes Gesichts mit nur einem Drittel der Stärke (`styleloras.FACE_SHARE`), damit die Person
  erkennbar bleibt. Das eigene LoRA eines Archetyps (`lora.safetensors` in seinem Ordner) wirkt wie bisher daneben.
  **Eigene:** `.safetensors`-LoRAs für SDXL 1.0 nach `~/.config/dream/subconscious/loras/` legen (privat, nie in diesem
  Repository); sie werden als `own-<name>` angeboten, und eine `<name>.json` daneben kann `{"trigger": "…", "strength":
  0.8, "looks": "ein paar Worte für den Traumdeuter"}` angeben. Auf RunPod lädt ein Pod die kuratierten selbst; deine
  eigenen gehen mit den Szenen mit, die sie nutzen. Ohne Netz (oder wenn ein eigenes LoRA entfernt wurde) wird ein Bild
  ohne das LoRA gemalt, ebenso eines, dessen LoRA sich nicht laden lässt (im Log `style LoRA … cannot be loaded – painted
  without`; seine Triggerwörter fallen dann auch weg) – ein Stil kostet nie eine Szene. LoRAs mit gemischten
  Schlüsselnamen (Kohya-Präfix mit der alten Endung `_lora.down.weight`, etwa `melt`) werden vor dem Laden umbenannt
  (`styleloras.kohya_names`). Wie stark jedes mit den Looks der Träume wirkt, ist auf dem Mac noch nicht gemessen
  (`add … --lora <key>` probiert eines aus; die Standardstärken sind erste Schätzungen).
- **Ein eigenes Stil-LoRA (#342):** aus 10–40 Bildern – deinen eigenen oder aus einem Film gezogen – wird auf RunPod
  ein eigenes LoRA trainiert und danach wie die kuratierten gewählt (`own-<name>`). Die Schritte:
  1. `./dream-subconscious lora new NAME --film film.mp4 [--from 0:12:00 --to 0:18:30] [--count 30]` liest den Film
     (oder eine Szene daraus) mit ffmpeg: alle paar Sekunden ein Bild und das erste nach jedem Schnitt. Schwarzbilder,
     Überblendungen, unscharfe Bilder (viel weniger scharf als die Mitte des Films), Bilder mit eingebrannten Untertiteln
     und zu kleine (unter etwa einem Megapixel) fallen weg, ebenso doppelte einer Einstellung; schwarze Balken und das
     Logo eines Senders in einer Ecke werden abgeschnitten; vom Rest werden die verschiedensten `--count` (20–40)
     gewählt und 15 weitere als Reserve. `lora add NAME p1.jpg …` nimmt stattdessen eigene Bilder (ohne EXIF kopiert).
  2. `lora review NAME` öffnet die Bilder auf einer Seite dieses Macs (127.0.0.1, mit eigenem Schlüssel): ein Klick
     nimmt ein Bild heraus oder eines aus der Reserve hinein, Bildunterschriften lassen sich korrigieren, ein paar Worte
     zur Bildsprache eintragen; „Fertig“ speichert.
  3. `lora caption NAME` lässt Claude schreiben, was jedes Bild zeigt (nur kleine Bilder; nie den Stil, einen Film oder
     den Namen einer Person). Wo Claude keine liefert – kein Claude, eine Ablehnung, eine leere Zeile –, beschreibt ein
     Bildmodell in Ollama auf diesem Mac das Bild (`qwen3-vl:8b`, ein anderes mit `DREAM_CAPTION_MODEL`; einmal
     `ollama pull qwen3-vl:8b`, etwa 6 GB, langsamer: Sekunden pro Bild); `--local` fragt nur dieses, und kein Bild
     verlässt den Mac. Jede Bildunterschrift beginnt mit den Triggerwörtern des Sets (`NAME_style`, oder
     `--trigger` bei `new`).
  4. `lora plan NAME` nennt Bilder, Schritte (80 pro Bild, 1000–2500), Minuten und Dollar und die zu nennende
     Obergrenze (geschätzt: etwa 30 min und 0,5 $ auf einer RTX 4090/5090, noch nicht gemessen). `lora train NAME --cap
     USD --ok` startet nur nach deinem Ja: ein eigener Pod („dream-lora“, Europa), seine Leitung geprüft, Dreams Code und
     nur die gewählten Bilder mit ihren Bildunterschriften hin, SDXL dort geladen, trainiert (`lorafit.py`: LoRA Rang 16
     auf der Attention des UNet, bfloat16), das LoRA abgeholt, der Pod gelöscht – auch bei der Obergrenze (das Training
     stoppt dann und behält, was es gelernt hat), bei `lora stop` und bei jedem Fehler. `lora status` zeigt Schritt und
     Dollar.
  5. Das LoRA landet in `~/.config/dream/subconscious/loras/NAME.safetensors` mit seiner `.json` (Trigger, Stärke 0,8,
     die Worte zur Bildsprache) – der Traumdeuter darf es ab dem nächsten Traum wählen. `lora try NAME [--looks
     ink,woodcut]` malt Probebilder auf diesem Mac (eines pro Look, das erste auch ohne LoRA) in `try/` des Sets.
     `lora list`, `lora remove NAME` (das Set; ein trainiertes LoRA bleibt).
  Sets liegen in `~/.config/dream/subconscious/lora-sets/` – privat, nie in diesem Repository; der Film selbst wird nie
  aufbewahrt. Ein Stil aus einem fremden Film ist nur für private Nutzung gedacht.
- **Länge und Rhythmus:** Akte von 0,5, 1, 1,5, 2,5, 3,5, 5 oder 8 s (ein Akt des Videomodells höchstens 5 s; 8 s nur
  für eine gehaltene Kamerafahrt oder eine Traumreise), höchstens 4 Akte und 20 s (`--secs`). Der Traumdeuter gibt jedem
  Traum einen eigenen Rhythmus – nie alle Akte gleich lang. Ein Akt nach dem ersten beginnt auf eine von drei Arten:
  **fließend** (weiter vom letzten Bild), **harter Schnitt** oder **Überblendung** (0,75 s) zu einem eigenen neuen Bild
  (gemalt wie ein Startbild; Teil `shot-actN`). Etwa 13 Minuten Rechenzeit pro Sekunde Video auf einem 32-GB-Mac.
- **Figuren:** bis zu zwei Archetypen pro Szene (`--archetype` zweimal). Zwei Figuren stehen links und rechts; die
  Referenzbilder jeder Figur wirken nur auf ihre Hälfte (maskierte IP-Adapter), so **mischen sich Gesichter nie**.
- **Zeichen:** `archetype add … --signs "ein Stab mit einem Feuerball an jedem Ende"` – der Traumdeuter zeigt sie offen,
  als Andeutung oder gar nicht; ihre Farben folgen der Welt.
- **Gesichter:** `archetype face <Name> --picture p.jpg [--box x0,y0,x1,y1]` legt einen Gesichtsausschnitt ab (512 px,
  ohne EXIF); `archetype faces <Name>` lässt Claude die Gesichter in den Referenzbildern finden. Eine Szene mit
  Gesichtern wird **erst realistisch gemalt, dann in ihren Look übermalt**, und jedes Gesicht bekommt einen eigenen
  Durchgang **nur mit den Ausschnitten dieser Person** (IP-Adapter Plus Face, Stärke 0,55 – `DREAM_FACE_STRENGTH`).
  Ab und zu (etwa jeder vierte Traum des Tages) holt der Traumdeuter einen bekannten Archetyp mit Gesichtsausschnitten
  auch ohne Nennung in einem Eindruck dazu; dann ist sein Gesicht groß, dem Betrachter zugewandt und klar beleuchtet,
  und bei mehreren Akten ist ein kurzer erster Akt eine ruhige Kamerafahrt, damit das Gesicht einmal zu sehen ist, bevor das
  Videomodell es bewegt.
- **Eigene Regeln:** `./dream-subconscious rules set --file meine-regeln.md` (oder über stdin) legt eigene Regeln für
  den Traumdeuter im Konfigurationsordner ab (`subconscious/rules.md`, 0600, nie in diesem Repository); Claude liest
  sie nach seinen allgemeinen Regeln, wenn es einen Traum plant, die Eindrücke deutet oder ein Startbild wählt.
  `rules show`, `rules clear`.
- **Eindrücke wiegen am meisten:** ein Traum des Tages bekommt die Eindrücke so, wie sie gegeben wurden, ihre Motive
  sind seine Hauptsymbole (groß im Startbild, mindestens eins in jedem Akt); das Traumgedächtnis gibt nur wenig dazu.
- **Startbilder zur Auswahl:** `--variants` (Standard 4, `plan --variants 1–8`) Startbilder werden gemalt; Claude wählt
  das, das die Idee am besten erzählt, und verwirft gemischte Gesichter (Züge der einen Figur im Gesicht der anderen …) – passt
  keins, folgt eine weitere Runde. Ohne Claude wird das erste genommen.
- **Die Symbole bleiben erkennbar:** Element und Farben der Welt sind nur die Luft eines Bildes – die Hauptsymbole des
  Traums (ein Schlüssel, eine Uhr, ein Fluss …) sind immer klar als das zu erkennen, was sie sind, auch in einer abstrakten Welt
  (Fraktal, Geometrie, Yantra: ihr Muster nur schwach im Hintergrund) oder einem stark stilisierten Look. Claude
  verwirft ein Startbild, in dem ein Hauptsymbol fehlt oder in einem Muster oder Farbstrudel untergeht – mit Symbolen
  prüft es auch eine einzelne Variante und malt nötigenfalls eine weitere Runde.
- **Frische Bilder:** Wählt der Dienst die Welt selbst, nimmt er eine, die die letzten vier Träume (fertige und wartende)
  nicht hatten – die Welten wechseln sich ab. Das Element der Welt ist nie ein Symbol des Traums, und Claude bekommt die
  Symbole der letzten Träume gesagt: Sie kehren nur zurück, wenn die Eindrücke oder die Zeichen einer mitspielenden
  Archetypen-Figur sie verlangen.
- **Viele Looks, eigene Farben, wechselnde Nachfärbung (#337):** Der Traumdeuter wählt aus rund 30 Looks (Tusche,
  Holzschnitt, Risografie, Aquarell, Cyanotypie, Bleiglas, japanischer Holzschnitt, Jugendstil, expressionistische und
  surrealistische Malerei, Pastell, Collage, Schabkarton, Fresko, Pointillismus, Fauvismus, Lithografie, Buchmalerei,
  Kreide, Schattenspiel, Wandteppich, Infrarotfilm …) und einer eigenen Palette (`interpreter.PALETTES`: ember, ice,
  acid, dawn, crimson, noir, seaglass, ultraviolet, desert …) oder den Farben der Welt – nie Look oder Palette der
  letzten vier Träume. Die Nachfärbung (`finish.py`) färbt einen Clip mit der Palette des Traums; Stärke, Körnung und
  Vignette wechseln pro Clip (`interpreter.vary_grade`), etwa jeder vierte Clip behält seine eigenen Farben ganz ohne Tönung.
- **Klar, absurd, nicht immer dieselben Figuren:** der Traumdeuter hält die Symbolik klar und die Bildsprache absurd –
  manchmal direkt (die Sache selbst in einer unmöglichen Lage) statt verschlüsselt. Archetypen spielen nur, wenn ein
  Eindruck sie nennt oder deine Notiz sagt, dass sie wichtig waren, nie als Standard; andere Personen, Tiere und
  Ereignisse kommen ohne einen vor. Der Prompt jedes Akts nennt sein Hauptsymbol und was mit ihm geschieht, und die
  Symbole des Traums kommen in jeden Akt des Videomodells – so bleibt die Bedeutung in den Bildern lesbar.
- **Zwei Maler (#339):** Die neuen Bilder eines Traums – die Varianten seines Startbilds, das Bild, mit dem ein harter
  Schnitt oder eine Überblendung beginnt, das Ziel einer Reise – malt **SDXL 1.0 + Refiner** (malerisch, weich,
  35 Schritte, etwa 75 s) oder **Z-Image-Turbo** (Tongyi-MAI, 6B, Apache 2.0: klar, detailreich und wörtlich,
  9 Schritte ohne Guidance; etwa 60 s geschätzt – auf dem Mac noch nicht gemessen, siehe [Tests](#tests)). Der
  Traumdeuter wählt pro Traum (`model` im Plan, `add --model sdxl|zimage` legt es fest) und wechselt ab: Claude erfährt,
  welches Modell die letzten beiden Träume hatten; die Regel nimmt Z-Image etwa bei jedem zweiten Traum, selten zweimal
  hintereinander. **Gesichter bleiben bei SDXL:** Ein Traum mit Archetypen oder mit einem Stilbild wird immer von SDXL
  gemalt – die Gesichtsausschnitte eines Archetyps und ein Stilbild kommen nur über die IP-Adapter von SDXL ins Bild
  (Z-Image hat keine), und eine fremde Person mit Z-Image zu malen und das Gesicht erst im Gesichtsdurchgang
  einzusetzen, hinge daran, dass Claude jedes Gesicht findet, und daran, dass Stärke 0,55 aus einer fremden Person die
  richtige macht. Ein eng nachgestelltes Foto, das Bild einer Erinnerung, ein Traum, der an einem früheren weitergeht,
  und ein Lookwechsel an einer Aktgrenze bleiben ebenfalls bei SDXL (sie malen entlang von Umrissen oder über ein Bild –
  Canny-ControlNet oder img2img, hier beides SDXL). Z-Image wird nur für sein Bild geladen und sofort wieder
  freigegeben – sein Text-Encoder (etwa 8 GB) liest den Prompt und geht, bevor sein Transformer (etwa 12 GB in
  bfloat16) malt; ein 32-GB-Mac hält es also nie neben SDXL oder Wan 2.2. **SDXL springt ein**, wann immer Z-Image
  nicht malen kann: diffusers ohne `ZImagePipeline`, weniger als 16 GB freier Speicher, ein gescheiterter Download oder
  ein Fehler beim Laden – das Log des Workers sagt es („Z-Image-Turbo cannot paint (…) – SDXL paints instead“), den
  Rest der Szene malt SDXL, und ein Traum scheitert nie an Z-Image. `plan --zimage off` schaltet Z-Image ab (nur SDXL
  malt, auch für schon geplante Träume), `plan --zimage on` wieder an (Standard). Das erste Z-Image-Bild lädt es
  herunter, etwa 33 GB (vorher `hf download Tongyi-MAI/Z-Image-Turbo`, wenn du magst). Das `.json` des Clips nennt
  `model` und die Lizenz dessen, was ihn gemalt hat.
- **Feinschliff:** jeder Clip bekommt die Farbstimmung seiner Welt (eine 3D-LUT), Körnung und eine Vignette, dazu
  Zwischenbilder für eine Zeitlupe (`plan --tween 1–4`, Standard 2: 48 fps). Die Zwischenbilder macht **RIFE** – einmal
  installieren mit `./dream-subconscious rife` (rife-ncnn-vulkan, etwa 440 MB, in den Zustandsordner); ohne RIFE macht
  sie ffmpegs `minterpolate`. Alles im Unterbewusstsein, nie live.

- **Arten (#335):** jeder Akt entsteht auf eine von drei Arten, die der Traumdeuter pro Akt wählt – gemischt in einem Traum:
  - **Bewegung** (Videomodell, Wan 2.2): Handlung, Figuren, die etwas tun, Dinge, die wachsen – etwa 13 min Rechenzeit
    pro Sekunde Video.
  - **Kamerafahrt** (ohne Modell): eine ruhige Fahrt über das Bild – `in` (hinein), `out` (heraus, nur im ersten Akt:
    sie beginnt im Startbild), `left`, `right`, `up`, `down`, `drift` (hinein, etwas seitlich, langsam drehend) – weich
    an- und auslaufend. Für weite, stille Bilder; wenige Sekunden Rechenzeit. Ins Startbild (1344 × 768) geht sie bis
    1,35×, ins letzte Bild eines Akts nur 1,18× (das ist kleiner).
    Ein Traum besteht vor allem aus bewegten Bildern: Kamerafahrten nehmen höchstens ein Drittel ein und nie den ganzen
    Traum (`interpreter.lively` macht die längste zu Video), ein Aufblitzen von 0,5–1,5 s ist eine Kamerafahrt, und ein
    Video-Akt dauert mindestens 2,5 s – kürzer bewegt er sich kaum; ein kurzer Akt soll sich vom ersten Bild an deutlich
    bewegen, nur ein Akt ab 3,5 s beginnt oder endet ruhig.
  - **Traumreise** (SDXL-Turbo, Dreams eigener Morph, ohne Eile): das Bild träumt sich weiter ins Motiv des Akts –
    alle 3 Bilder ein Schlüsselbild, während Prompt und Startrauschen dorthin wandern, die Kamera jedes Mal etwas
    näher; dazwischen wird überblendet. Etwa 2–3 s pro Schlüsselbild (geschätzt, 40 für einen 5-s-Akt) plus ihr Ziel.
    Einen neuen Look erreicht sie von selbst. Ihr **Ziel** – das Motiv des Akts mit den Symbolen des Traums – malt SDXL
    einmal wie ein Startbild, klar und erkennbar; jedes Schlüsselbild wird aus Start und Ziel gemalt, so weit gemischt,
    wie die Reise gekommen ist – nie aus dem vorigen (ein Bild, das immer wieder auf sich selbst gemalt wird, zerfällt
    in dasselbe Zellmuster) –, und das letzte Schlüsselbild ist das Ziel selbst. Eine Traumreise ist **nur ein Übergang
    zwischen zwei Akten**: nie das Ende eines Traums (der endet in einer Bewegung, die zur Ruhe kommt, oder einer
    gehaltenen Kamerafahrt) und nie in einem Traum mit Archetypen (sie verändert Gesichter).

  Ohne Claude mischt die Regel (mit Figuren: Bewegung; eine Traumreise nur zwischen Akten).
  `--way motion|camera|journey` legt die Art aller Akte fest (wo sie erlaubt ist). `add` zeigt sie an, z. B. *Akte: 5 s
  Kamerafahrt heraus · 2.5 s Bewegung · 2.5 s Traumreise*. Jeder Akt hat die Größe des Videomodells (960 × 544) und
  beginnt auf dem letzten Bild des vorigen – sie gehen ohne Sprung ineinander über; eine Traumreise behält jedes
  Schlüsselbild (ein Stopp kostet höchstens eins). Die `.json` des Clips nennt seine `ways`; die Lizenz nennt Wan 2.2
  nur, wenn er sich bewegt hat, SDXL-Turbo bei einer Traumreise. Eine Traumreise lädt SDXL-Turbo einmal herunter
  (etwa 7 GB); ein Traum ohne Bewegung braucht kein Wan 2.2. Eine Szene `--where runpod` ohne Bewegungs-Akt
  entsteht ganz auf diesem Mac – nur das Videomodell lohnt einen Pod; auf einem Pod lädt eine Traumreise SDXL-Turbo dort
  ebenfalls herunter.

Ruhig an beiden Enden bleibt: der erste Akt beginnt fast still, der letzte kommt zur Ruhe (Dream blendet in den Clip
über). Szenen, die vor #331 eingereiht wurden, entstehen wie bisher. Eine LoRA pro Archetyp (`lora.safetensors` in
seinem Ordner) wird geladen, wenn eine Szene genau eine Figur hat; sie zu trainieren gehört nicht zu Dream.

#### Eindrücke und Traumgedächtnis

Seit #332 arbeitet das Unterbewusstsein wie eines: über den Tag gibst du **Eindrücke** – Ideen, Szenen, Gefühle, Fotos –,
meist an Claude in einem eigenen (angepinnten) Projekt-Thread, der sie mit `dream-subconscious impression add` auf
diesen Mac legt. Jeder wird **sofort so gespeichert, wie du ihn gegeben hast**. Bevor der nächste Traum geplant wird,
werden alle Eindrücke seit dem letzten **gemeinsam gedeutet**, mit den Mitteln der Traumarbeit – Verdichtung (zwei Dinge
werden eins), Verschiebung (das Wichtige steckt im Nebendetail), Symbolisierung (ein Gedanke wird ein Bild),
Inszenierung (ein Gefühl wird Handlung); kein Eindruck erscheint wörtlich, aber **jeder Eindruck bleibt erkennbar**:
jeder bringt mindestens ein konkretes, sichtbares Motiv in den Traum (die Sache selbst; bei einem Foto sein
Hauptmotiv), und diese Motive werden die Symbole des Traums – in jedem Startbild geprüft. Die Deutung steht **neben**
den Eindrücken und ersetzt sie nicht.

```bash
./dream-subconscious impression add "ein Reiher stand auf den Straßenbahnschienen" --kind scene
./dream-subconscious impression add "dieses Licht" --picture foto.jpg     # ohne EXIF kopiert, als Erinnerung
./dream-subconscious impression list [--all] | remove <id>
./dream-subconscious interpret                 # wartende Eindrücke jetzt deuten (sonst beim nächsten add --write)
./dream-subconscious add --write               # ohne Geschichte: die Eindrücke des Tages und das Traumgedächtnis
./dream-subconscious dream                     # dasselbe (der Dienst ruft `dream --auto` selbst auf, #334)
```

- **Archetypen** spielen mit, wenn ein Eindruck sie nennt oder beschreibt, oder wenn das Gedächtnis sagt, dass sie
  zuletzt bedeutsam waren – nie aus Pflicht; viele Träume kommen ganz ohne Figur aus. Neue Archetypen wie bisher
  (`archetype add … --signs …`).
- **Fortsetzung:** manchmal setzt ein Traum einen früheren fort – er beginnt an dessen **letztem Bild** (für jeden Traum
  aufgehoben), neu gemalt in seinem eigenen Look, und erzählt weiter (selbst höchstens 20 s). Das entscheidet der
  Traumdeuter; das Gedächtnis hält fest, welcher Traum welchen fortsetzt.
- **Traumgedächtnis:** jeder fertige Traum hinterlässt einen Eintrag – Geschichte, Figuren, Symbole, Gefühl, Look und
  woraus er entstand (Eindrücke, Archetypen, frühere Träume). **Was bedeutsam ist**, sagst du Claude im Thread in deinen
  Worten; Claude hält es als Notiz fest (was ein Motiv bedeutet und warum – kein Punktwert):
  `diary note <id> "…" [--motif …] [--fades]`. Bedeutsames kann in späteren Träumen **wiederkehren**, verwandelt statt
  kopiert; worüber niemand sprach, **verblasst** (alle 10 Tage halb so präsent, unter einem Fünftel sieht der Traumdeuter
  es nicht mehr – im Tagebuch bleibt es).
- **Es plant von selbst (#334):** sobald der älteste wartende Eindruck **6 Stunden** alt ist, die Warteschlange auf
  diesem Mac leer ist und das Unterbewusstsein rechnen dürfte (Netzteil, Dream läuft nicht, untätig oder Nachtfenster,
  nicht pausiert oder gestoppt), plant es aus allen wartenden Eindrücken und dem Gedächtnis einen Traum – genau wie
  `add --write` – und reiht ihn ein. Was in diesen Stunden dazukommt, fließt in denselben Traum. Während es plant,
  zeigt die Menüleiste das (✺ ⏳ plant). Schlägt das Planen fehl (Claude nicht erreichbar, Budget aufgebraucht), versucht
  es es eine Stunde später wieder; ohne Claude plant die Regel. `plan --gather <Stunden>` stellt die Sammelzeit ein
  (0 = sofort), `plan --auto-dream off` schaltet es ab. Die Claude-Kosten laufen über Dreams Budget und Kassenbuch
  (Zweck „subconscious“; bis zu drei Fragen pro Traum: Deutung, Plan, Wahl des Startbilds – geschätzt wenige Cent pro
  Traum, noch nicht gemessen).
- **Das Tagebuch:**

  ```bash
  ./dream-subconscious diary list | show <id> | why <id>     # why: woraus der Traum entstand
  ./dream-subconscious diary significant                     # was gerade als bedeutsam gilt
  ./dream-subconscious diary news [--json] | told [<id>]     # Träume, die der Thread noch nicht gezeigt hat
  ./dream-subconscious diary forget <id> | clear --yes       # die Eindrücke bleiben: einzeln entfernen
  ```

Alles davon gehört dir und ist privat: `~/.config/dream/subconscious/diary/` (0600), nie im Repository, in einem Log oder
der Beschreibung eines Clips; ein Foto steht nie im Tagebuch (nur, dass ein Eindruck eines hatte). Eine auf RunPod
gemachte Szene wird auf dem Mac erinnert, wenn sie zurückkommt (ihr letztes Bild wird nicht aufgehoben, also setzt kein
Traum sie fort).

#### Auf RunPod (Szenen in der Cloud)

Szenen können stattdessen auf einer gemieteten GPU entstehen – gesteuert nur über die Kommandozeile (und von Claude in
einem Projekt-Thread), nie aus Dreams Seiten. Eine Szene mit `--where runpod` (oder verschoben mit
`place <id> runpod`) lässt der Dienst auf dem Mac liegen; sie wartet auf einen RunPod-Lauf:

```bash
./dream-subconscious add "a lighthouse breathes slowly" --world aurora --where runpod
./dream-subconscious place <id> runpod | mac
./dream-subconscious cloud plan [--model ti2v-5b|a14b] [--cap 5]     # Anzahl, Stunden, Dollar, Obergrenze – startet nichts
./dream-subconscious cloud run --model ti2v-5b --cap 5 --ok          # startet den Pod, arbeitet im Hintergrund
./dream-subconscious cloud status | stop
./dream-subconscious cloud check --ok [--pods 3] [--cap 0.5]                              # nur der Geschwindigkeitstest (#333)
./dream-subconscious cloud volume [create --dc EU-RO-1 --ok | delete --ok]                # das Modell-Volume (#333)
./dream-subconscious cloud auto --min 5 --cap 3 --month 15 --ok | auto off | auto           # der Stapel-Auftrag (#333)
```

- **Erst dein OK:** `cloud run` startet nichts ohne `--cap` und `--ok`. Claude zeigt den Plan (Szenen, Stunden,
  Dollar, Obergrenze) und gibt `--ok` erst weiter, wenn du in Worten zugestimmt hast.
- **Ein eigener Pod:** „dream-clips“, in einem europäischen Rechenzentrum (RunPod Secure Cloud, der Schlüssel aus dem
  Schlüsselbund wie bei `dream-cloud`; `--community` nimmt stattdessen RunPods Community Cloud: Rechner privater
  Anbieter, öfter frei, wenn die Secure Cloud keine GPU hat), nie der Pod des Live-Traums. Ohne Modell-Volume (unten) werden Dreams Code, Python und
  die Modelle bei jedem Start geladen (etwa 40 Minuten mit TI2V-5B, 60 mit A14B, im Plan eingerechnet – das meiste ist
  der Download des Modells; der Pod lädt mit deiner Hugging-Face-Anmeldung vom Mac, `hf auth login` oder `HF_TOKEN`,
  falls vorhanden: anonyme Downloads sind gedrosselt) – ist der Pod weg, kostet nichts mehr.
- **Startbild auf dem Mac, Video auf dem Pod** (#333): Eine Szene für RunPod bekommt zuerst auf diesem Mac ihr Startbild,
  gemacht vom Dienst des Unterbewusstseins wie jede Szene (nur, wenn du den Mac nicht brauchst): Erinnerung, Varianten,
  Claudes Auswahl und die Gesichter – sie brauchen deine Claude-Anmeldung, die den Mac nie verlässt, und sind hier
  billig. Erst dann wartet sie auf RunPod (`cloud plan` zählt die Szenen, die noch auf ihr Startbild warten). Der Pod
  bekommt das Startbild und macht den Rest mit demselben Szenen-Generator (`subconscious.py batch`: die Akte, ein
  Wechsel des Looks, die Nachbearbeitung – Zwischenbilder per ffmpeg, RIFE gibt es nur auf dem Mac). Jeder fertige Clip
  wird sofort in die Library auf dem Mac geholt und seine Szene als fertig markiert. Ein Traum, den Z-Image malt (#339),
  bekommt hier auch die Bilder, mit denen seine harten Schnitte und Überblendungen beginnen; der Pod lädt Z-Image nie
  (keine 33 GB Download auf bezahlter Zeit – fehlte dort doch ein Bild, malt es SDXL).
- **Deine Bilder:** Nur die Referenzbilder und Erinnerungen, die die geschickten Szenen brauchen, gehen auf den Pod
  (nie die Texte deiner Einflüsse, sonst nichts aus dem Konfigurationsordner), und sie verschwinden mit ihm.
- **Am Ende weg:** Der Pod wird gelöscht, wenn der Stapel fertig ist, drei Minuten vor der Obergrenze, bei
  `cloud stop` und bei jedem Fehler; der Lauf prüft, dass er weg ist (sonst sagt es `cloud status`: dann in der
  RunPod-Konsole löschen). Passt die nächste Szene nicht mehr unter die Obergrenze, startet nach der laufenden keine
  mehr. Ist der Mac weg (Ruhezustand, offline), löscht sich der Pod zur Zeit der Obergrenze selbst (`runpodctl` mit dem
  eigenen Schlüssel des Pods); während eines Laufs hält sich der Mac wach.
- **Modelle:** `ti2v-5b` (Wan 2.2 TI2V-5B, wie auf dem Mac) auf einer Karte mit 24–48 GB, `a14b` (Wan 2.2 A14B
  Bild → Video, das größere Modell) auf einer H100 80 GB. Welches der Standard wird, entscheidet ein Vergleichslauf, nur
  mit deinem OK.
- **Die günstigste Karte pro Szene zuerst** (#333): `ti2v-5b` versucht RTX 5090, RTX 4090, A40, RTX A6000, L40S in der
  Reihenfolge Preis pro Stunde geteilt durch Tempo der Karte (grobe Schätzungen bis zu echten Läufen; nur der Clip-Pod,
  nie der Live-Traum). Ist keine frei, endet der Lauf ohne Kosten; ein Stapel-Auftrag (unten) versucht es 20 Minuten
  später wieder. Die Obergrenze gilt, was die Karte auch kostet, `cloud status` nennt die Karte.
- **Der Geschwindigkeitstest** (#333): Bevor ein Pod etwas herunterlädt, holt er 15 Sekunden lang eine große
  Modelldatei. Unter 25 MB/s wird der Pod sofort gelöscht (ein paar Cent) und ein anderer versucht; ist auch der zu
  langsam, endet der Lauf („slow“). Die ersten echten Läufe (Dezember 2026) bekamen etwa 1 MB/s und verbrauchten ihre
  Obergrenze mit dem Download. Hat ein Volume das Modell schon, gibt es nichts zu laden und keinen Test.
  `cloud check --ok` macht nur den Test: ein Pod auf der günstigsten freien Karte, Leitung gemessen, sofort gelöscht –
  nichts von dir geht dorthin, ein paar Cent pro Pod (`--pods 3`: drei Rechner nacheinander; `--cap`, Standard 0,5 $,
  begrenzt alles).

**Das Modell-Volume** (#333, optional, kostet jeden Monat): ein RunPod-Netzwerk-Volume „dream-models“ in einem
europäischen Rechenzentrum behält Python und die Modelle zwischen den Läufen – der erste Lauf füllt es (Startzeit wie
ohne Volume), jeder spätere Pod startet in etwa 8 statt 40 Minuten. Es kostet etwa 0,07 $ pro GB und Monat, auch wenn
nichts läuft (80 GB für `ti2v-5b`: etwa 5,60 $ im Monat; 200 GB für `a14b`). Die Pods laufen dann im Rechenzentrum des
Volumes (eines mit vielen Karten wählen, z. B. `EU-RO-1`; nur RunPods Secure Cloud – `--community` läuft ohne Volume).
Deine Hugging-Face-Anmeldung, deine Bilder und die Szenen kommen nie auf das Volume; sie verschwinden mit dem Pod.

```bash
./dream-subconscious cloud volume                                  # was es gibt, was es kostet, welches Modell es hat
./dream-subconscious cloud volume create --dc EU-RO-1 --ok         # [--size 80] [--model a14b]
./dream-subconscious cloud volume delete --ok                      # nichts kostet mehr
```

**Der Stapel-Auftrag** (#333, „RunPod-Stapel“): Statt eines OKs für jeden Lauf gibst du ein stehendes. Szenen mit
`--where runpod` sammeln sich; sobald mindestens `--min` warten, startet der Dienst des Unterbewusstseins auf dem Mac
selbst einen Stapel (der Mac muss an sein: er holt die Clips; schläft er ein, löscht sich der Pod zur Zeit der
Obergrenze selbst):

```bash
./dream-subconscious cloud auto --min 5 --cap 3 --month 15 --ok    # ab 5 Szenen, höchstens 3 $ pro Stapel, 15 $ im Monat
./dream-subconscious cloud auto                                    # der Auftrag, die Ausgaben des Monats, warum er wartet
./dream-subconscious cloud auto off                                # RunPod startet wieder nur mit cloud run
```

- Ohne Auftrag startet nichts (`--ok` ist dein Ja in Worten, Claude gibt es erst nach deinem Ja weiter).
- **Pro Stapel:** die Obergrenze wie bei `cloud run`. **Pro Monat:** Ein Stapel startet nur, solange die Pods dieses
  Monats plus die Obergrenze des Stapels unter `--month` bleiben (der Monatspreis des Volumes kommt dazu und steht in
  `cloud plan`).
- Nach einem Lauf, der nicht arbeiten konnte, wartet er: keine Karte frei 20 Minuten, langsame Leitung oder ein Fehler
  3 Stunden; nie, solange ein Pod nicht gelöscht werden konnte (`cloud status` sagt es).
- `cloud plan` zeigt die Kosten pro Szene und gesamt, die Obergrenze, das Volume und wie lange dieselben Szenen auf dem
  Mac bräuchten – der Vergleich für die Entscheidung, wo sie entstehen.

**Was eine Szene kostet** (Schätzungen bis zum ersten echten Lauf – jede fertige Szene lehrt das echte Tempo; Preise
der RunPod Secure Cloud, Stand Dezember 2026: RTX 4090 0,89 $/h, H100 2,89 $/h):

| Modell | GPU | pro Szene (5–7,5 s; geschätzt mit dem früheren Entstehen und Auflösen – eine Obergrenze) | Start eines Laufs | Start mit gefülltem Volume | 10 Szenen |
|---|---|---|---|---|---|
| Wan 2.2 TI2V-5B | RTX 4090 | etwa 9–12 min, 0,13–0,17 $ | etwa 0,60 $ | etwa 0,12 $ | etwa 1,90–2,30 $ |
| Wan 2.2 A14B | H100 80 GB | etwa 15–19 min, 0,70–0,92 $ | etwa 2,90 $ | etwa 0,40 $ | etwa 10–12 $ |

## Playlists und Autostart

- **Playlists:** im Bedienfeld bzw. am Handy eine Playlist wählen – die Szenen wechseln automatisch (Intervall,
  optional Zufall), „Weiter“ springt sofort. Jeder Szenenwechsel blendet den Prompt weich vom alten zum neuen über.
  Mitgeliefert: Psychedelisch, Feuer, Wasser, Kosmos, Ruhe, Natur, Stadt, Mythen, Tiefsee, Kristall, Retro,
  Organisch, Figuren und Abstrakt (je 8 Szenen), **Mix** (28 Szenen quer durch alle Stimmungen) und drei
  **Traumreisen** (siehe unten). Ein Drop in der Musik springt mit „Drop → nächste Szene“ ebenfalls weiter.
  Eine Szene kann eigene Werte mitbringen (Verwandlung, Drift, Zoom, Farbdrift …; die Reisen tun das). **Was du
  währenddessen selbst einstellst, bleibt stehen:** Die Szenen lassen diesen Regler in Ruhe, bis du eine andere
  Playlist wählst oder „Zurücksetzen“ drückst; die Zeile unter der Playlist nennt die Regler, die du hältst.
- **✨ Überraschung:** eigene Playlist-Auswahl – nimmt bei jedem Wechsel eine zufällige Szene aus allen Playlists und
  hängt ein bis zwei zufällige Stile an (z. B. Aquarell, Tusche, Buntglas, Neon, Bauhaus).
- **Traumreisen** („Reise: Ozean“, „Reise: Feuer“, „Reise: Kosmos“): feste Reihenfolge als Bogen – ruhiger Anfang,
  Höhepunkt, ruhiger Ausklang – mit langen Übergängen (8–10 s). Jede Szene bringt eigene Einstellungen mit
  (Verwandlung, Drift, Farbdrift, Musik-Muster, Dauer); Zufall gilt für Reisen nicht.
- **Bearbeiten:** „✎ Bearbeiten“ (gewählte Playlist) bzw. „＋ Neu“ im Bedienfeld oder am Handy. Eine Szene pro Zeile,
  auf Englisch; optional nach „|“ Einstellungen, z. B.
  `glowing glass forest at night | strength=0.6 drift=0.4 hue=6 pattern=Flow secs=40`
  (erlaubt: strength, drift, hue, zoom, rot, mix, fx = Effekte wie `tunnel+waves` oder `off`, fx_amt = Effekt-Stärke
  0–1, pattern = Pulse/Jolt/Jump/Flow (Puls/Ruck/Sprung/Fluss), secs = Dauer der Szene). Effekt-Namen: kaleido, mandala, mirror, tunnel,
  waves, feedback, trails, pixel, raster, rgb, glitch, hue. Die deutschen Schlüsselwörter früherer Fassungen
  (`aus`, `Fluss`, `# Reise`) gehen weiter.
  Erste Zeile `# Journey` (optional `# Journey fade=10`) macht daraus eine Traumreise. Gespeichert wird in
  `~/.config/dream/playlists.json` (nie im Repository); eine mitgelieferte Playlist bekommt so deine eigene Fassung,
  „Löschen“ entfernt nur diese wieder.
- **✨ KI-Playlist:** Stichwort eintippen (oder am Mac mit 🎙 sprechen, am Handy mit dem Mikrofon der Tastatur),
  „Erzeugen“ – das Sprachmodell (Claude, sonst das lokale: [Sprache](#sprache-zuerst-claude-dann-das-lokale-modell)) schreibt 8 Szenen, die Playlist „KI: …“ (gespeichert als „AI: …“) startet sofort.
  KI-Playlists sind **vorübergehend**: Sie liegen nur im Speicher, verschwinden beim Neustart von Dream, und es gibt
  höchstens 5 auf einmal (die älteste fliegt raus). **„📌 Behalten“** (oder im Editor „Speichern“) macht die gewählte
  zu deiner eigenen, dauerhaften Playlist. Antworten weder Claude noch das lokale Modell, sagt Dream das (Ollama: Modell
  einmal mit `ollama pull llama3.2:3b` holen).
- **Autostart:** `./install-autostart.sh --lan --x 1920` startet Dream nach jeder Anmeldung,
  hält den Bildschirm wach und öffnet die Bühne im Vollbild in einem eigenen Chrome-Fenster auf dem Beamer
  (`--x` = linke Kante des Beamer-Bildschirms in macOS). Entfernen: `install-autostart.sh --remove`.
- Alle Einstellungen bleiben nach einem Neustart erhalten (`~/.local/state/dream/state.json`). Dream schreibt die Datei
  etwa eine Sekunde nach der letzten Änderung (beim langen Ziehen eines Reglers alle 5 Sekunden) und beim Beenden.

<sub>[↑ Inhalt](#inhalt)</sub>

## Ausgabe auf Beamer oder zweitem Monitor (16:9)

- **Format:** im Bedienfeld bzw. am Handy „Format“ → **16:9 (Beamer)** oder Quadrat. 16:9 rechnet z. B. 896×512
  (bei 512 px) bzw. 1344×768 (bei 768 px, Cloud). Alle Quellen, Zoom, Drift, Bewegung und Syphon nutzen das Format.
  16:9 hat etwa 1,75× so viele Pixel: lokal etwas weniger Bilder pro Sekunde, die Ausgabe blendet weich über.
- **Ausgabefenster:** Knopf **„⧉ Ausgabe öffnen“** im Bedienfeld (oder http://127.0.0.1:7860/output) – zeigt nur das
  Bild, ohne Bedienelemente und Mauszeiger, und rechnet **nicht** selbst: Es zeigt genau, was die Bühne am Mac zeigt.
  Fenster auf den Beamer ziehen, **F** (oder Klick) für Vollbild, Doppelklick beendet es. Das Bedienfeld am Mac muss
  dafür offen bleiben.
  - **Nur eine Bühne (#306):** Jedes offene Bedienfeld- oder Bühnenfenster würde seine Bilder schicken. Die Ausgabe
    zeigt eines: das Fenster, in das du zuletzt geklickt hast. Ist ein zweites offen (ein alter Tab, ein zweites
    `--open`), zeigt das Bedienfeld „⚠ 2 Bühnenfenster offen – die Ausgabe zeigt dieses“; das andere Fenster sagt
    „⚠ Die Ausgabe zeigt ein anderes Bühnenfenster – hier klicken“ – ein Klick dort holt die Ausgabe zu ihm. Das
    überflüssige Fenster schließen: Jedes rechnet auch Bilder und halbiert das Tempo der KI. `dream.sh --open` und
    `--stage` öffnen kein Browserfenster, wenn schon eine Bühne offen ist (ein alter Tab verbindet sich nach einem
    Neustart von selbst wieder: ihn neu laden).
  - **Format:** Die Ausgabe zeigt das ganze Bild mit schwarzen Rändern: ein quadratisches Bild bekommt im 16:9-Fenster
    Balken links und rechts, ein 16:9-Bild füllt es. Abgeschnitten wird nichts; die Bühne zeigt dasselbe Bild.
- **Ausgabe im WLAN (optional):** Statt eines HDMI-Kabels vom Mac kann ein **zweites Gerät am Beamer** das Bild zeigen
  (altes Notebook, Mini-PC, Raspberry Pi, Android-TV-Box oder Fire TV Stick mit Browser – Apple TV geht nicht, es hat
  keinen Browser). Dream mit `./dream.sh --lan` starten, im Bedienfeld unter „Ausgabe“ **„📶 Ausgabe im WLAN“**
  antippen: Der QR-Code öffnet sich groß, darunter steht der Link – scannen oder den Link am Gerät eingeben (er enthält
  den Zugangsschlüssel, wie der QR-Code fürs Handy; „⧉ Link kopieren“ legt ihn in die Zwischenablage). Am Gerät einmal ins Bild tippen bzw. F für Vollbild.
  Neben dem Knopf steht, wie viele Ausgaben gerade verbunden sind.
  - Datenmenge und Verzögerung sind unkritisch (etwa 1–2 MB/s, Bruchteil einer Sekunde; die Überblendung glättet).
  - Bei WLAN-Aussetzern bleibt das Bild kurz stehen, die Seite sagt „Verbindung zu Dream weg – verbinde neu …“ und
    macht von selbst weiter. Für Auftritte sicherer: LAN-Kabel oder ein eigener Router beim Beamer.
  - „Kein Zugriff“ heißt: Der Schlüssel stimmt nicht mehr (z. B. neuer Gast-Code) – QR-Code neu scannen.
  - Die Bühne (Bedienfeld) auf dem Mac muss weiter offen sein, der Mac darf nicht gesperrt sein oder schlafen.
  - Am Empfangsgerät Bildschirmschoner und Energiesparen ausschalten, sonst wird der Beamer irgendwann schwarz.
- **Automatisch beim Start:** `dream.sh --lan --beamer` öffnet das Ausgabefenster im Vollbild (Chrome-Kiosk) auf dem
  zweiten Bildschirm. Liegt der Beamer nicht rechts von einem 1920 px breiten Hauptbildschirm: `--beamer=X` mit X =
  linke Kante des Beamers in macOS (Systemeinstellungen → Displays → Anordnen). Ohne Google Chrome öffnet sich das
  Fenster normal, dann von Hand hinüberziehen. Kiosk beenden: Cmd+Q.
- **Alternative** ohne Bedienfeld am Mac: `dream.sh --stage` (oder `?stage=1`) auf dem Beamer und übers Handy steuern.
  Nicht beides gleichzeitig als Bühne öffnen – jede offene Bühne rechnet selbst, die GPU liefe doppelt.

<sub>[↑ Inhalt](#inhalt)</sub>

## Als Quelle in Resolume (Syphon)

Schalter „Syphon-Ausgabe „Dream“ für Resolume“ (Bühne oder Handy). Dann erscheint in Resolume unter
**Sources → Syphon** die Quelle **„Python – Dream“**. Dream schickt sie mit 30 Bildern pro Sekunde und blendet
weich zwischen den KI-Bildern über – mit „Formen wandern zwischen den Bildern“ (#205) morpht es sie entlang des
Flussfelds, wie die Bühne –, damit es auch bei 2–5 KI-Bildern pro Sekunde flüssig wirkt. „Bewegung sofort im
Bild“, das Schärfen (#282) und das Tiefenlicht (#344) gibt es nur auf der Bühne und in den Ausgabefenstern: Syphon bekommt die KI-Bilder
unverbogen. Die Bühne muss
dafür offen sein (sie liefert die Bilder). Ohne Resolume einfach aus lassen.

<sub>[↑ Inhalt](#inhalt)</sub>

## Aufnehmen, was das Publikum sieht

Bedienfeld → Karte **Ausgabe** → **● Aufnehmen** (oder derselbe Knopf in der Karte „Ausgabe“ von Dream Control, oder
ein MIDI-Knopf – Ziel „Knopf: Ausgabe aufnehmen an/aus“) nimmt genau das Bild auf, das das Publikum sieht: die
KI-Bilder mit ihrem Morph, die Glättung, die Effekte, die Touch-Ebenen, den Zoom-Puls, die **Master-Helligkeit und den
Blackout**. Vom Bedienfeld und von der Aufnahme selbst ist nie etwas im Bild. Noch einmal drücken stoppt sie.

- **Während der Aufnahme** ist der Knopf rot und zeigt, wie lange sie schon läuft: **● 02:14**. Eine Aufnahme dauert
  höchstens **15 Minuten**; in der letzten Minute **blinkt** der Knopf (mit „Bewegung reduzieren“ in macOS wird er
  stattdessen gelb), dann **stoppt sie von selbst**. Eine längere Show wird in mehreren Aufnahmen aufgenommen.
- **Danach** steht in der Karte „Gespeichert: dream-rec-20261126-221530.mp4 (412 MB, 08:03)“ – oder „Nach 15 Minuten
  von selbst gestoppt – gespeichert: …“ – mit **Im Finder zeigen** (nur am Mac). Die Datei liegt im Speicherordner von
  Dream (`DREAM_SAVE_DIR`, Standard `~/Pictures/Dream`), mit Datum und Uhrzeit im Namen.
- **Bild:** MP4 mit H.264, wenn der Browser es kann (Chrome am Mac: ja, kodiert von der Media-Engine des Macs), sonst
  WebM (VP9/VP8). 30 Bilder pro Sekunde, im Format des Bildes so groß, wie es in **1920 × 1080** passt (quadratisch:
  1080 × 1080; WebM, das der Prozessor kodiert, höchstens 1280 × 720), etwa **8 Mbit/s** bei 1080p. Die Aufnahme ist
  so scharf wie das Bild auf der Bühne – ein KI-Bild mit 512 px wird auf diese Größe gebracht, nicht feiner gemacht.
- **Ton:** hört Dream Musik (Mikrofon oder Musikdatei, Karte „Musik“), kommt ihr Ton mit – ohne zweite
  Freigabe-Abfrage; sonst ist das Video stumm. Einzustellen gibt es nichts.
- **Sicher gegen Abstürze:** die Bühne gibt das Video etwa einmal pro Sekunde an Dream, und Dream schreibt es sofort in
  die Datei. Ein geschlossener Tab, ein abgestürzter Browser oder eine verlorene Verbindung kostet höchstens die
  letzte Sekunde oder zwei; was da ist, spielt (nach 15 s ohne Nachricht schließt Dream die Datei, und die Karte sagt
  „Die Bühne ist während der Aufnahme weggefallen …“). Eine sauber gestoppte Datei räumt ffmpeg einmal auf (ohne neu
  zu kodieren: Dauer und Index für jeden Player).
- **Platte:** mit weniger als etwa 1,3 GB frei startet Dream gar nicht erst, und es stoppt von selbst, bevor die Platte
  voll ist; die Karte sagt es nur, wenn es passiert.
- **Wer:** das Bedienfeld an diesem Mac und Dream Control starten und stoppen; Gäste nicht (und sie sehen es auch
  nicht). Aufgenommen wird auf der Bühne am Mac – sie muss offen sein, und ihr Fenster sollte sichtbar bleiben (ein
  verdecktes oder minimiertes Browserfenster zeichnet seltener).
- **Last:** das Kopieren des Bildes und der Encoder (die Media-Engine des Macs) kosten die KI wenig – mit 📏 Messen
  (sd-turbo, 512 px, quadratisch, Retina, Mac mit M-Chip; vier Paare à 40 s, abwechselnd) machte die KI mit einer
  1080p-Aufnahme 2,72 Bilder/s und ohne 2,80: etwa 3 % weniger, so viel, wie Läufe untereinander streuen. Die Bühne
  zeichnete weiter jedes Bild, und die Dateien hatten genau 30 Bilder pro Sekunde.

<sub>[↑ Inhalt](#inhalt)</sub>

## Ein Musikvideo aus einem Lied und eigenen Bildern

`musicvideo.py` macht ein Video zu einem Lied – offline, nie live. Der Live-Autopilot hört die Musik, wie sie kommt;
ein Video kennt das ganze Lied vor seinem ersten Bild: Das Lied wird im Voraus gelesen (Tempo, Takte, Breaks, Drops,
Trommelschläge), ein Regisseur schreibt ein Drehbuch Takt für Takt, die Bilder und Clips entstehen ohne Eile, und der
Schnitt legt sie bildgenau auf die Originalspur des Lieds (24 Bilder pro Sekunde, 1920 × 1080, H.264 mit dem Lied als
AAC). Es ist ein Werkzeug für die Kommandozeile neben Dream, keine Seite.

**Der Ordner.** Ein Ordner pro Video, irgendwo außerhalb von Dreams Code: `music/` (das Lied), `pictures/` (deine
eigenen Bilder); Dream legt `work/` und `out/` dazu. Eine `video.json` darin kann den Auftrag enthalten (`"brief"`:
worum es im Video geht, in deinen Worten), Momente, auf die reagiert werden kann (`"marks": "2:04, 2:56-3:04"`), das
Tempo (`"bpm"`) und andere Namen für die vier Ordner. Nichts von einem Video – Lied, Bilder, Drehbuch, Prompts –
gehört je ins Repository.

**Die Schritte**, jeweils `uv run python musicvideo.py <Schritt> --dir ORDNER`:

1. `analyse` – die Karte des Lieds: Tempo, die Takte, jeder Teil (Intro, Groove, Lücke, Break, Outro), die Drops (ein
   Groove nach einem Break; groß nach sechs Takten ohne Kick, wie der Autopilot zählt), die Trommelschläge und deine
   Momente. Es liest das Signal – es hört nicht: Vergleiche die ausgegebene Karte einmal mit dem Lied.
2. `pictures` – listet deine Bilder: Größe und wo Gesichter sind (Apples Vision auf diesem Mac; nichts wird irgendwohin
   geschickt). `--told datei.json` ergänzt, was jedes zeigt (`[{"file", "what", "mood", "crop"}]`), damit der Regisseur
   es lesen kann; Dream selbst beschreibt nie ein Bild.
3. `plan` – das Drehbuch. Claude führt Regie (eine Anfrage der Stufe „plan“, ein paar Cent, verbucht wie jede Anfrage –
   siehe [Claude](#claude); es liest den Auftrag, die Karte des Lieds und die Beschreibungen, nie ein Bild); ohne
   Claude oder mit `--rule` plant eine einfache Regel. Was auch geplant wurde, geht durch ein Tor, das nur durchlässt,
   was der Schnitt machen kann. `work/story.txt` ist das Drehbuch zum Lesen, `work/story.json` das zum Ändern von Hand –
   `check` schickt es noch einmal durch das Tor.
4. `draft`, dann `cut --preview` – ein schnelles Bild (SD-Turbo) für jedes neue Bild und ein kleines Video, in dem
   Zeit, Takt und Einstellung im Bild stehen: der ganze Schnitt auf der Musik, bevor etwas Zeit oder Geld kostet. Ein
   Bild oder Clip, den es noch nicht gibt, erscheint als Entwurf oder als Karte mit seinem Prompt, ein noch nicht
   gemalter Traum als weiche Unschärfe.
5. `wings` und `dream` – auf diesem Mac mit SDXL-Turbo: die Seiten hochkanter Bilder und die Schlüsselbilder jedes
   Traums (eins pro Schlag; Gemaltes bleibt, ein zweiter Lauf malt nur, was fehlt).
6. `musicvideo_cloud.py plan|run|status|stop --dir ORDNER` – die neuen Bilder (FLUX.2 klein und SDXL, jedes in zwei
   oder drei Varianten) und die Clips (Wan 2.2) auf einer gemieteten GPU. `plan` nennt die Schätzung; `run` startet
   einen eigenen Pod („dream-video“) nur mit `--cap USD` und `--ok`, und der Pod wird gelöscht, wenn der Stapel fertig
   ist, am Deckel, bei `stop` und bei jedem Fehler. **Nur `work/jobs.json` reist: Prompts, Seeds und Größen – nie eins
   deiner Bilder, nie das Lied.** Während der Pod malt, erscheint in `work/sheets/` ein Bogen mit den Startbildern der
   Clips; eine `work/picks.json` (`{"Einstellung": Variante}`), die dort liegt, bevor die Bilder fertig sind, sagt,
   von welcher Variante jeder Clip ausgeht (ohne sie wartet der Pod bis zu zehn Minuten und nimmt dann die erste).
7. `choose` (die gewählten Varianten werden die Bilder des Schnitts; `sheet` zeigt alle), `smooth` (Zwischenbilder für
   die Clips, mit RIFE, wenn installiert) und `cut` – das Video in `out/`. `cut --from 180 --to 200` schneidet einen
   Teil.

**Was eine Einstellung sein kann:** eins deiner Bilder, gezeigt, wie es ist, mit einer langsamen Kamerabewegung (ein
hochkantes ganz zwischen geträumten Seiten oder mit der Kamera, die an ihm entlangfährt); ein Traum, der aus dem Bild
davor wächst – immer weiter übermalt oder auf dem Bild der nächsten Einstellung ankommend; ein neues gemaltes Bild; ein
Clip, verlangsamt, bis er seine Einstellung füllt. Einstellungen kommen mit einem Schnitt, einer Überblendung, durch
Schwarz oder – einmal, auf dem größten Drop – mit einem Blitz; Akzente sind ein kurzer Puls oder ein anderes Bild, das
eine halbe Sekunde durchscheint. Sonst nichts: Schnitt, Kamera und Bilder tragen das Video.

**Gesichter.** Ein Gesicht in einem deiner Bilder wird nie übermalt, solange das Bild gezeigt wird. Im Traum danach
bleiben die Gesichter die erste Hälfte lang (mindestens vier Sekunden) die des Fotos, dann darf der Traum sie
verändern. Gesichter bleiben nur dort erhalten, wo Vision sie gefunden hat (`work/pictures.json`, `"faces"` als
Anteile des Bilds) – sieh dir die Vorschau an.

**Grenzen.** Höchstens 70 neue Bilder und 12 Clips pro Video. Die Schlüsselbilder der Träume sind 1024 × 576 groß,
die neuen Bilder 1536 × 864 (klein) und 1344 × 768 (SDXL), die Clips etwa 960 × 544: Alle werden auf 1920 × 1080
vergrößert. Zeiten und Preise des Pods sind geschätzt, nicht gemessen – der Deckel gilt, was immer es wirklich kostet.
Die Tests (`tests/test_musicvideo.py`) nutzen ein erfundenes Lied und erfundene Bilder, einen Schein-Pod und kein
Modell.

### Die Bühne selbst, in Zeitlupe (ein Versuch)

`scripts/slow_stage.cjs` filmt Dreams echte Bühne mit dem Autopiloten zu einem Lied, Bild für Bild: der Look einer
Live-Show, mit mehr KI-Bildern pro Sekunde, als ein Rechner live malt, und mit dem Lied im Voraus bekannt. Es öffnet
die Bühne (`/?stage=1`) in einem Chrome ohne Fenster, hält die Uhr der Seite an (Zeit, Animationsbilder, Timer) und
stellt sie jeweils um ein Videobild weiter; statt des Mikrofons hört die Bühne das Spektrum des Lieds zur Zeit der
Uhr. Jedes Bild wird ein JPEG; ffmpeg fügt sie zusammen und legt das Originalstück darunter.

```
PORT=7860 node scripts/slow_stage.cjs <Pfad zu playwright> --song lied.mp3 --out bilder \
    [--from 0] [--to S] [--fps 30] [--wait 900] [--lead 8] [--size 1920x1080] \
    [--reset name=wert,…] [--set id=wert,…] [--pin id=wert,…] [--plan plan.json] [--log status.tsv] [--watch id,…] \
    [--paint ws://127.0.0.1:7861]
```

- `--wait` sind die echten Millisekunden nach jedem Bild: je länger, desto mehr Bilder malt die KI pro Videosekunde
  (gemessen auf einem M2 Max mit SDXL-Turbo in 1792 × 1024: 900 ergibt etwa 5,6 Bilder und braucht 28 s pro
  Videosekunde). `--lead`: Sekunden, die die Bühne vor dem ersten Bild hört.
- `--set` stellt Bedienelemente der Bühne einmal am Anfang, wie eine Hand (ihre ids in `static/index.html`; ein
  Häkchen ist 0 oder 1) – ein Bedienelement, das eine Hand berührt hat, lässt der Autopilot ein bis zwei Minuten in
  Ruhe. `--reset` ändert Einstellungen (mit ihren Namen, z. B. `style=,body_amt=0`) über die Steuerleitung, so wie
  Dream es selbst tut: Was die Sandbox von einem früheren Lauf behalten hat, ist weg, und das Bedienelement bleibt
  beim Autopiloten. `--pin` hält ein Bedienelement vor jedem Bild fest, was immer der Autopilot stellt: `id=wert`,
  `id<=wert` (eine Obergrenze) oder `id==wert` (auch was Musik und Körper von sich aus zu diesem Regler geben, bleibt
  weg). Ein Pin ist keine Hand: Sobald er geht, gehört das Bedienelement wieder dem Autopiloten.
- `--plan` ist das im Voraus bekannte Lied, eine JSON-Datei: `breaks` (`[{"from": s, "to": s}]` – die Takterkennung
  meldet den Break in seiner ersten Sekunde und den Drop in seiner letzten, ihre eigenen Vermutungen entfallen),
  `chapters` (das Kapitelformat der Regie, jedes mit `at` in Sekunden: Es wird in dieser Sekunde gewünscht, und die
  Frage der Bühne nach geplanten Kapiteln wird aus dieser Liste beantwortet statt von einem Sprachmodell; das Kapitel
  am Ende eines Breaks kommt mit dem davor, so schneidet der Drop es herein) und `cues` (`[{"at": s, …}]`: `picture`
  – eine Datei als Eingang „Bild" –, `input`, `set`, `pin`, `cmd` – ein Befehl, wie ihn ein Bedienfeld schickt, z. B.
  `{"flash": 0.1}` –, `write` – eine kleine JSON-Datei neben dem Plan –, `click`, `eval`). Ein Lauf, der in der Mitte
  beginnt (`--from`), startet in dem Zustand, den der Plan dort hinterlassen hat: sein letztes Bild und sein letzter
  Eingang, und was bis dahin festgehalten, gestellt und geschrieben ist.
- `--log` schreibt einmal pro Sekunde des Lieds den Zustand der Bühne (Musik, Takt, die Zeile des Autopiloten, den
  Eingang, die Standbilder, die sie angefragt hat, wo die Kamera des Eingangs „Bild" steht), `--watch` dazu die Werte
  von Bedienelementen.

Lass es gegen ein eigenes Dream laufen (eigene Ordner, eigener Port), ohne erreichbares Sprachmodell, und schalte ab,
was der Server nach seiner eigenen Uhr tut (`world_auto`): Nur die Uhr der Seite wird angehalten. Die Funktionen der
Bühne lassen sich von außen nicht aufrufen – alles geht über ihre Bedienelemente, das Wunschfeld und die
Steuerleitung. Ein Lauf, dessen Befehle die Bühne nicht erreichen, bricht mit Exit-Code 3 ab: wenn `--reset` oder der
Befehl eines Einsatzes keine Steuerleitung findet, oder wenn die eigene Steuerleitung der Bühne fünf Sekunden des
Lieds lang unten bleibt (`tests/js/slowstage.test.mjs`, mit einem Ersatz für die Bühne; der Test braucht Playwright
und wird ohne übersprungen).

Zwei Schalter des Renderers gehören zum Versuch. `DREAM_KEEP_FACES=<Datei>` (`facekeep.py`, nur auf diesem Mac): Vor
jedem Bild liest der Renderer `{"amt": 0…1}` aus der Datei und legt die Gesichter des Bilds, das die Bühne geschickt
hat – gefunden von Apples Vision, nur ihr Ort – weich über das gemalte; so bleibt ein Mensch auf einem Eingangsfoto
dieser Mensch, während alles ringsum geträumt wird; mit `"people": 0…1` in der Datei bleiben die ganzen Personen so,
wie das Foto sie zeigt (Visions Personen-Segmentierung: ihr Umriss, etwas weiter, weich), und geträumt wird nur, was
um sie herum liegt; nichts wird gespeichert. `DREAM_KLEIN=noise|ref` lässt einen
Worker jedes Bild der Bühne mit FLUX.2 klein malen statt mit dem Modell, das die Bühne nennt (`noise`: vom Bild
davor aus, verrauscht bis zum Anteil der Verwandlung; `ref`: das Bild davor als Vorlage des Modells) – langsam,
gedacht für einen Blick darauf, wie der Traum damit aussähe, und mit dem echten Modell noch nicht ausprobiert. Ein
solcher Worker lädt klein, bevor er sich bereit meldet, und malt auch die Standbilder der Bühne damit;
`DREAM_KLEIN_GAIN` multipliziert den Anteil der Verwandlung (ein Flow-Modell verändert ein Bild beim selben Anteil
weniger). Für eine Cloud-GPU beides vor `dream-cloud start` setzen: es geht zum Worker mit. Mit
`--paint ws://127.0.0.1:7861` holt die Bühne in Zeitlupe ihre Bilder und Standbilder von diesem Renderer (dem
Cloud-Worker hinter dem Tunnel von `dream-cloud`) statt von dem Dream, das die Seite ausliefert; das braucht dann
kein eigenes Modell.

Ein weiterer Probeschalter gehört zum Skript: Eine mit `--eval` übergebene Datei kann
`window.dreamTrial = { turn: { in: 3000, out: 1500 } }` setzen (Millisekunden). In „Nur Traum" blendet das
Standbild, das ein neues Motiv trägt, dann über `in` ein, während das Standbild des Motivs davor innerhalb von `out`
loslässt. Für einen Moment verwandelt so der Traum selbst das alte Bild in das neue Motiv, statt dass zwei
Standbilder ineinander überblenden. Ohne den Schalter verhält sich die Bühne wie immer; ein zu langes `in` lässt
den Traum ohne Grund, und das Bild zerfällt.

### Ein ganzes Video von der Bühne: planen, filmen, zusammenfügen

Aus dem Versuch oben ist ein eigener Weg geworden: Aus dem Storyboard des Lieds wird ein Plan für die Bühne, die Bühne
wird mit dem Autopiloten Abschnitt für Abschnitt gefilmt, und die Abschnitte werden auf das Lied gelegt. Ein Lied, ein
Briefing, eine Handvoll Befehle – im Code steht nichts von einem Lied (`stageplan.py` plant, rein; `stagefilm.py` filmt
und fügt zusammen).

```
python musicvideo.py analyse  --dir ORDNER            # das Lied, vorausgelesen (wie oben)
python musicvideo.py pictures --dir ORDNER            # deine Bilder: Größen, Gesichter
python musicvideo.py plan     --dir ORDNER            # das Storyboard: Kapitel, Motive, Fotos im Taktraster
python musicvideo.py stage-plan  --dir ORDNER         # der Plan der Bühne, durch sein Tor; deine Fotos vorbereitet
python musicvideo.py stage-sides --dir ORDNER         # Hochkant-Fotos: ihre Seiten einmal gemalt (dieser Mac, SDXL-Turbo)
python musicvideo.py stage-probe --dir ORDNER         # 2 × 30 s zuerst gefilmt: ein Foto mit Menschen, der größte Drop
python musicvideo.py stage-film  --dir ORDNER         # das ganze Lied, Abschnitt für Abschnitt (Stunden; lässt sich anhalten)
python musicvideo.py stage-join  --dir ORDNER         # das Video, eine Fassung fürs Handy, ein Bogen zum Durchsehen
```

**Das Briefing** ist `stage.json` im Ordner des Videos – alles, was zu diesem einen Lied gehört. Jeder Schlüssel ist
freiwillig; ohne die Datei planen die Regeln allein.

```json
{
  "look": "ink and gold leaf",
  "media": [["Hand-tinted woodcut", "bold carved lines"], ["Gouache on black paper", "chalky strokes"]],
  "only_photo_people": true,
  "motifs": {"26": {"words": "A whale of folded maps breaching", "medium": ["Etching", "fine lines"]}},
  "photos": {
    "tower": {"sides": "cliffs and sea birds, nobody there", "bold_sides": true},
    "crew":  {"around": "sails and gulls behind a table on deck"},
    "quay":  {"more": "the ropes uncoil into sea snakes of ink"}
  },
  "chapters": {"Sails": {"moves": ["travel", "turn"], "colour": "vivid", "body": "gold"}},
  "title": {"lines": ["PAPER", "HARBOUR"], "from": 0.3, "to": 8}
}
```

- `look`: der Look des Videos in wenigen Worten, am Ende eines Motivs. `media`: die handgemachten Medien, die die
  Motive reihum bekommen (ein Name für den Anfang des Motivs, seine Spuren für das Ende) – eine Liste für alle oder
  eine je Kapiteltitel; `[]` schaltet sie ab. Ohne den Schlüssel gilt eine Reihe bewährter Medien auf dunklem Grund.
- `only_photo_people` (Standard an): Die einzigen Personen des Videos sind die deiner Fotos. Das Tor weist dann ein
  Motiv ab, das einen Menschen nennt („dancers", „a crowd", „faces"); Gestalten aus Licht, Silhouetten und Dinge sind
  in Ordnung, und „without faces" oder „nobody there" sagen das Gegenteil.
- `motifs`: ein Motiv des Storyboards neu geschrieben, nach seinem Takt, auf Wunsch mit eigenem Medium.
- `photos`: was ein Foto braucht, benannt nach einem Teil seines Dateinamens – `sides` (was neben einem Hochkant-Foto
  steht; nie eine Figur), `bold_sides` (freier gemalt: für eine Seite, die als glatter Himmel oder Sand beginnt),
  `around` (was der Traum aus der Umgebung eines Fotos mit Menschen macht), `more` (andere Worte als das, was das Foto
  zeigt, und seine Umrisse führen weniger), `far` (Menschen darauf, die zu klein sind, um gefunden zu werden: wie ein
  Foto mit Menschen behandeln), `gentle` (es bleibt fast, wie es ist: eine Figur, die kein Mensch ist, oder Menschen, die der Schutz nicht alle
  findet), `material`
  (das Foto bleibt stehen, und der Traum liegt als Material auf seiner Figur, #345), `steps`
  (`[[Sekunden, "Datei"]]`: Bilder in `work/stage/photos/`, die den Platz des Fotos einnehmen, während es steht).
- `chapters`: je Kapiteltitel die Kamerabewegungen (`moves`) reihum, das Verhalten der Farben (`colour`), der Stil des
  Modells für seine Fotos (`style`) und der Look seiner Akzente (`body`; `""`: keiner). `layers`:
  `[{"chapter", "motif", "layer"}]` – eine Effektebene für die zweite Hälfte eines Motivs. `shadows`:
  `[{"at", "look", "secs"}]` – das Tiefenlicht durch ein Schattenmuster für ein paar Sekunden. `breaks`:
  `[{"from", "to"}]` in Takten, wenn die Analyse überstimmt werden soll. `level`: die Lebendigkeit des Autopiloten
  (0,85). `section_s`: wie lang ein gefilmter Abschnitt etwa ist (36).
- `title`: bis zu drei Zeilen, auf eine Breite gesetzt; in den Buchstaben laufen andere Bilder des Videos (`inside`:
  ihre Sekunden; ohne Angabe vier weit auseinander liegende Motive), das Bild ringsum ist abgedunkelt, und bei `to` ist
  der Titel weg. `font` nennt eine Schriftdatei; ohne sie wird eine fette Systemschrift genommen.

**Was der Plan von selbst weiß** – jede dieser Regeln wurde auf der Bühne gemessen, steht in `stageplan.py` und ist
in `tests/test_stageplan.py` einzeln geprüft:

- Motive und Fotos wechseln sich im Taktraster ab; ein Drop und der Anfang bringen ein Motiv, nie ein Foto.
- Ein Foto wird drei Sekunden vorher gewählt und bleibt die Eingabe, bis sein Teil endet. Die Worte des Motivs danach
  werden gewünscht, solange das Foto das Bild noch hält – der Traum allein, mit seinem eigenen Bild gefüttert, macht
  eine Szene in Sekunden flach.
- Ein Foto mit Menschen: Seine Personen bleiben die des Fotos selbst (`facekeep.py`), die KI nimmt 0,68 bis 0,76 von
  dem, was um sie herum liegt, und am Ende wird es in einem Zug übermalt (Stärke 1 für 3,2 s) – weich übergeben,
  lösten sich seine Menschen in fremde Gesichter auf. Die Personen bleiben ab dem Moment, in dem das Foto gewählt wird,
  und bis es steht, nimmt die KI nur 0,15 – später geschützt oder mit 0,3 zeigten sich eine halbe Sekunde lang fremde
  Gesichter, während das Foto kam. Bei der Übergabe blenden die geschützten Personen innerhalb einer Sekunde aus, statt
  sofort zu verschwinden. Wo der Schutz nicht alle findet (unscharf, vom Bildrand angeschnitten), hält `gentle` die KI
  bei 0,34: Wer nicht gefunden wurde, bleibt er selbst. Ein Foto ohne Menschen wird mit 0,6 bis 0,72 genommen.
- Die Kamera fährt nur hinein, langsam. Ein Hochkant-Foto steht ganz in einem breiten Bild zwischen gemalten Seiten.
- Ein Motiv nennt sein Medium zuerst und dessen Spuren zuletzt, und kein Stil des Modells liegt darauf. Ein Motiv,
  das acht Sekunden oder länger steht, wird in seiner Mitte neu gesehen: andere Sicht, andere Bewegung.
- Nur ein Break von sechs Takten oder mehr wird der Bühne gesagt (sein Drop schneidet das nächste Kapitel ein); nach
  einem kurzen Break wird das Kapitel des Drops vorab gewünscht.
- Der eigene Anteil des Traums an dem, was die KI bekommt, ist gedeckelt, im Break niedriger; nach einer Übergabe im
  Break steht die Kamera fünf Sekunden fast still.
- Die Formen an den Konturen sind ein Akzent von wenigen Sekunden: mindestens 20 s auseinander, nie auf einem Foto
  mit Gesichtern, nicht gleich nach einem Drop, nicht in den letzten zehn Sekunden. Rufe, die du markiert hast,
  bekommen reihum Formen, Licht durch die Tiefe, eine kleine Drehung oder ein Aufleuchten; ein Drop leuchtet auf; die
  Trommelschläge in einem Break leuchten leise.

**Das Tor** (`stage-plan` endet mit 1 und schreibt nichts): ein Mensch in einem Motiv unter `only_photo_people`, ein
Kapitel ohne Motiv, ein Traum, der ein Foto übernimmt, während ein anderes Bild kommt, ein Schlüssel des Briefings,
der unbekannt ist oder kein Foto oder Kapitel trifft, ein fehlendes Bild, ein Abschnitt, der endet, während ein Foto
im Bild ist. Jede Zeile nennt ihre Stelle.

**Welche Fotos Menschen zeigen**, steht in der Liste der Bilder (`pictures`). Nennt diese Liste kein Gesicht, weil sie
auf einem anderen Rechner geschrieben wurde, fragen die Bühnen-Befehle auf diesem Mac selbst Apples Vision. So rechnet
der Plan mit genau dem, was beim Filmen erhalten bleibt. Ein Plan, der Menschen erhält, wird nur gefilmt, wo Vision da
ist; anderswo enden `stage-film` und `stage-probe` mit 1. Menschen, die zu weit weg sind, um gefunden zu werden, nennt
das Briefing (`far`).

**Filmen.** `stage-film` startet ein eigenes Dream (Port 7895, seine Ordner in `work/stage/sandbox/` – nie die
Einstellungen deines Dream), filmt einen Abschnitt nach dem anderen über `scripts/slow_stage.cjs` und beendet dieses
Dream wieder. Es braucht Node, Playwright mit seinem Chrome (`--playwright` oder `DREAM_PLAYWRIGHT`) und ffmpeg. Ein
Abschnitt wird ein Stück über sein Ende hinaus gefilmt, damit der nächste darüber einblendet; ein Abschnitt endet, wo
ein Motiv beginnt, nie in einem Foto. Ein fertiger Abschnitt (`work/stage/takes/<Abschnitt>/take.json`) wird
übersprungen, ein angehaltener Lauf geht also dort weiter, wo er war; `--only s03,s05` filmt einzelne Abschnitte,
`--again` filmt sie neu und behält die früheren Aufnahmen als Runde (`work/stage/rounds/r1/…`). Solange ein anderes
Dream auf Port 7860 lauscht (`--busy`), wird nichts gefilmt – eine Grafikkarte –, und eine Datei `work/stage/STOP`
hält zwischen zwei Abschnitten an. Auf einem M2 Max mit SDXL-Turbo braucht eine Sekunde Video etwa 35 s
(`--wait 900`): ein Lied von sechs Minuten etwa vier Stunden. Der Lauf bricht mit einer Meldung ab, wenn ein Befehl
die Bühne nicht erreicht.

**Zusammenfügen.** `stage-join` legt die Aufnahmen auf das Lied, mit einer Sekunde Überblendung an jeder Naht, und
schreibt das Video (1920 × 1080), eine Fassung fürs Handy unter 30 MB (`--phone-mb`) und einen Bogen mit einem Bild
alle vier Sekunden nach `out/`. Um Runden zu mischen, nenne die Aufnahmen in einer Datei (`--takes`), je Zeile eine –
ein Ordner und, wenn gewünscht, die Sekunde, ab der er gezeigt wird:

```
takes/s02_084_116
rounds/r1/s03_116_148
takes/s03_116_148 131.5      # ab hier die neuere Aufnahme
```

Wo eine Naht in einem Foto liegt (nur, wenn du sie so setzt), werden die beiden Aufnahmen beim Überblenden
aufeinandergelegt: Jede Aufnahme rahmt das Foto etwas anders, und einfach überblendet stünden seine Menschen doppelt
da.

**Grenzen.** Der Look ist der der Live-Bühne mit dem Modell aus `stagefilm.SET` (SDXL-Turbo, 1024); ob er einen
Look trägt, den du im Kopf hast, zeigt `stage-probe`. Personen bleiben nur auf einem Mac erhalten (Apples Vision).
Die Zeiten sind auf einem Rechner gemessen. Briefing, Plan, deine Fotos und das Ergebnis bleiben im Ordner des Videos
und sind nie Teil dieses Repositorys; die Tests (`tests/test_stageplan.py`, `tests/test_stagefilm.py`,
`tests/js/slowstage.test.mjs`) nehmen ein erfundenes Lied und erfundene Bilder, kein Modell und einen Ersatz für die
Bühne.

<sub>[↑ Inhalt](#inhalt)</sub>

## Raumlicht (WLED)

Der Raum träumt mit: eine LED-Kette leuchtet in der Farbe des Traums – dem geglätteten Durchschnitt dessen, was das
Publikum sieht, Effekte eingeschlossen –, pulsiert im Takt, blitzt kurz auf bei einem Drop und wenn die Dreamy Eyes
in Trance gehen, und folgt dem Master-Regler und seinem **Blackout**. Das Licht kommt von einem **WLED**-Gerät (ein
ESP32-LED-Controller mit der freien Firmware WLED) im WLAN; Dream schickt ihm live per **DDP** (UDP, Port 4048) 40
Bilder pro Sekunde. Heute zeigt die ganze Kette eine Farbe; mehrere Zonen folgen später.

So funktioniert es: Die Bühne schaut sich ihr eigenes Bild winzig an (16×16 Punkte, etwa 12-mal pro Sekunde, ohne die
Grafikkarte warten zu lassen – die KI merkt davon nichts) und sagt Dream die Durchschnittsfarbe; Dream macht sie etwas
farbiger, gleitet sanft von Farbe zu Farbe und schickt sie weiter. Ein Gerät, das nicht antwortet, bremst nichts: Dream
wartet nie darauf. Schaltest du das Licht aus, schließt die Bühne oder endet Dream, bittet Dream WLED sofort, zu
seinem eigenen Programm zurückzukehren; geht das verloren, tut WLED es nach seinem Realtime-Timeout (2,5 s) selbst.

### Was kaufen (die getestete Kombination)

- **Controller:** Gledopto **GL-C-017WL-D** – ESP32 mit vorinstalliertem WLED, 4 Ausgänge, Stromeingang 5–24 V.
- **LEDs:** eine **WS2811-Lichterkette, 12 V** (z. B. von BTF-Lighting) – jedes „Pixel“ ist ein Chip mit seiner
  Lampe oder einer Gruppe von 3 LEDs; die LED-Zahl in WLED ist also die Zahl der Pixel, nicht der einzelnen LEDs.
- **Netzteil:** **12 V, 60 W** (IP67 für draußen oder feuchte Räume).
- Strombedarf: ein 12-V-WS2811-Pixel braucht bei vollem Weiß bis etwa 0,25–0,3 W, 50 Pixel also etwa 15 W, 100
  Pixel etwa 30 W. Das 60-W-Netzteil (5 A) reicht für etwa 150–200 Pixel in vollem Weiß; stell die Stromgrenze in
  WLED auf etwa 4500 mA (unten). Dreams Licht ist selten voll weiß – eine Traumfarbe braucht weit weniger.
- Alternative (klein, 5 V): ein **M5Stack Atom Lite** mit einem **SK6812**-Streifen und einem 5-V-Netzteil (etwa
  60 mA pro LED bei vollem Weiß: 30 LEDs ≈ 1,8 A). WLED kommt aus Chrome auf den Atom: https://install.wled.me
  (USB-Kabel, „Install“); die Datenleitung ist G26 oder G32 (Grove-Anschluss). Ein RGBW-Streifen (SK6812 RGBW) geht
  auch – den Weißkanal rechnet WLED selbst (LED Preferences → „Auto-calculate white channel“).

### Anschließen (Strom aus, solange du verkabelst)

1. Netzteil **12 V+ und GND** an den Stromeingang des Controllers (V+ / GND oder die DC-Buchse).
2. Das **Eingangsende** der Kette (der Pfeil auf der Kette zeigt davon weg) an **Ausgang 1** des Controllers:
   12 V (meist rot) an V+, GND (meist weiß oder schwarz) an GND, **Daten** (meist grün) an DATA dieses Ausgangs.
3. Eine längere Kette (mehr als etwa 100 Pixel) bekommt zusätzlich am fernen Ende 12 V und GND vom Netzteil
   („Einspeisung“), sonst wird das Ende gelblich. GND bleibt immer mit dem Controller verbunden.

### WLED einrichten

1. Einschalten. Der Controller öffnet ein eigenes WLAN **`WLED-AP`**, Passwort **`wled1234`**. Mit Handy oder Mac
   verbinden; die WLED-Seite öffnet sich von selbst (oder http://4.3.2.1 öffnen).
2. **WiFi Setup:** Name und Passwort deines Heim-WLANs → Save. Der Controller startet neu in deinem WLAN.
3. Seine Adresse finden: in der Geräteliste des Routers (Name wie `wled-…`), in der WLED-App, oder Dream suchen lassen
   („🔍 Suchen“, unten).
4. **Im Router eine feste IP geben**, damit Dream es jedes Mal gleich findet – z. B. in der FRITZ!Box: Heimnetz →
   Netzwerk → das WLED-Gerät → bearbeiten → „Diesem Netzwerkgerät immer die gleiche IPv4-Adresse zuweisen“.
5. In WLED **Config → LED Preferences:**
   - LED-Typ **WS281x**, **Farbreihenfolge** wie deine Kette sie braucht (WS2811-Ketten meist **GRB** oder **RGB**;
     prüfen, siehe unten), **Length** = Zahl der Pixel, der GPIO des benutzten Ausgangs (Gledopto: für Ausgang 1
     voreingestellt).
   - **Automatic Brightness Limiter:** Höchststrom etwa **4500 mA** für das 60-W-Netzteil.
6. **Config → Sync Interfaces → Realtime:** „Receive UDP realtime“ an (ist es ab Werk), Timeout 2500 ms. Haken bei
   **„Force max brightness“** – dann bestimmen Dreams Stärke und Master, wie hell es ist (sonst dimmt WLEDs eigene
   Helligkeit Dreams Licht mit).
7. Farbreihenfolge prüfen: in WLED im Farbrad reines Rot wählen – die Kette muss rot leuchten, dann Grün, dann Blau.
   Zeigt sie eine andere Farbe, die Farbreihenfolge in LED Preferences ändern, bis alle drei stimmen.

### In Dream

Panel → Karte **Ausgabe** → **„Raumlicht (WLED) träumt mit“**:

- den Schalter **an**;
- das Gerät: seine **IP-Adresse** (oder einen Namen wie `wled-room.local`) eintippen und Enter – oder **„🔍 Suchen“**:
  Dream fragt im WLAN nach WLED-Geräten (mDNS `_wled._tcp`, etwa zwei Sekunden) und zeigt sie als Knöpfe; ein Tipp
  übernimmt es. Dream schickt nur an Adressen im Heimnetz.
- **Lichtstärke:** wie hell die Kette leuchtet (Master-Regler und Blackout wirken obendrauf). Ein MIDI-Controller kann
  sie lernen („Raumlicht: Stärke“).
- **Im Takt pulsieren:** mit Musik sinkt das Licht zwischen den Schlägen etwas ab und ist auf jedem Schlag voll
  (Beat-Erkennung der Karte Musik). Aus: ruhiges Licht.
- Die Lampe neben dem Schalter leuchtet in der Farbe, die die Kette bekommt, und schwillt im Takt. Darunter sagt Dream,
  was es tut: „Live: wled-… · 50 LEDs“ (Name und LED-Zahl des Geräts aus seiner JSON-API), „Warte auf das Bild der
  Bühne …“ (die Bühne zeichnet nicht – sie muss offen und sichtbar sein), „… das Gerät antwortet nicht“ (Dream sendet,
  aber WLED antwortet nicht unter der Adresse), „im Netz nicht zu finden“, „liegt nicht im Heimnetz“.
- Gäste (Dream Remote) können nichts davon ändern; die Einstellung bleibt nach einem Neustart, wie sie war.

**Mit dem Autopiloten** (#274) folgt das Licht seiner Lebendigkeit, wie das Bild: Richtung **ruhig** bringt ein Drop
keinen Blitz, der Takt-Puls ist nur ein sanftes Atmen und die Farbe wechselt langsam; Richtung **wild** pulsiert es
kräftig, ein Drop blitzt heller und die Farbe folgt dem Bild schnell; in der Mitte (und ohne Autopilot) bleibt alles wie
oben beschrieben. Die Hue-Lampen und die Sternprojektoren (unten) bleiben eine ruhige Stimmung – nur das Tempo ihrer Farbwechsel folgt
ihm; am ruhigen Ende dreht ein Drop auch die Farbe der Projektoren nicht. Die
Einstellungen des Raumlichts (an/aus, Stärke, Takt, Lampen) ändert der Autopilot nie, und der Blitz einer Trance der
Dreamy Eyes ist kein Drop: Er bleibt.

### Die LEDs tanzen mit (Dream Dance)

Solange das Raumlicht an ist und ein Gerät eingetragen ist, bietet Dream Dance neben den Wirkungen im Bild eine
eigene Gruppe an, **Raumlicht** (siehe [die Sätze](#die-sätze--was-dein-tanz-bewirkt)):

- **Aufleuchten** (ein Akzent): die Geste lässt die ganze Kette in der Traumfarbe voll aufblitzen, sie klingt weich ab –
  auf dem Höhepunkt der Geste, so stark, wie der Satz sagt; solange die Geste weitergeht (immer wieder hochwerfen),
  etwa alle 0,7 s ein weiteres, nie ein Stroboskop (höchstens vier pro Sekunde, egal was ankommt).
- **Lauflicht** (ein Akzent): die Geste schickt einen Lichtpuls die Kette entlang. Er läuft in die Richtung, in die
  deine Hände kurz vorher gingen – so, wie die Kamera es sieht: zur letzten LED der Kette, wenn sie im Bild nach rechts
  gingen, zur ersten, wenn sie nach links gingen. Ein Kreis, immer wieder gezogen, schickt ein Licht nach dem anderen.
  Läuft er für deinen Raum falsch herum, häng die Kette andersherum
  auf.
- **Helligkeit** (eine Grundbewegung, z. B. „Wenn ich mich viel bewege“): ruhig dimmt die Kette, wild leuchtet sie so
  hell wie ihre Grundfarbe. Niemand erkannt: volle Grundfarbe.

Stärke **leicht · mittel · stark** wie bei jedem Satz: wie hoch Aufleuchten und Lauflicht gehen, wie weit es in Ruhe
dunkel wird. Alle drei liegen über der Farbe des Raumlichts (mit dem Takt-Puls); sie leuchten den Raum aus, nicht das
Bild, zählen also zu keiner Gruppe der Bild-Wirkungen und nicht zu deren Budget von drei. **Lichtstärke**, **Master**
und **Blackout** gelten auch für sie; bei **gelöster Kupplung** zeigt die Kette nur ihre Farbe. Hue-Lampen (unten)
machen nicht mit – sie bleiben eine ruhige Stimmung. Ist das Raumlicht aus (oder kein Gerät eingetragen), sind die drei
ausgegraut, und auf der Karte steht, warum; Sätze, die sie schon nutzen, bleiben und warten (ihre Wirkungs-Hälfte ist
gestrichelt).

### Wenn etwas nicht geht

- **Gar kein Licht:** Ist WLED eingeschaltet (Power-Knopf in der WLED-App) und im selben WLAN wie der Mac? Sagt der
  Status „Live“? Ist „Receive UDP realtime“ an? Ab macOS 15 braucht das Programm, das Dream gestartet hat (Terminal,
  iTerm), **Systemeinstellungen → Datenschutz & Sicherheit → Lokales Netzwerk** – ohne das erreicht nichts die Geräte
  im WLAN. Verkabelung prüfen: Daten am Eingangsende der Kette, GND gemeinsam.
- **Falsche Farben** (Rot zeigt Grün, …): Farbreihenfolge in WLEDs LED Preferences (siehe oben).
- **Nur ein Teil der Kette leuchtet:** Length in LED Preferences; bei „das Gerät antwortet nicht“ schickt Dream 480
  Pixel, eine längere Kette braucht die Antwort der JSON-API.
- **Flackern oder Ruckeln:** in WLED **WiFi sleep** ausschalten (Config → WiFi Setup → „Disable WiFi sleep“), den
  Controller näher an den Router, prüfen, dass GND gemeinsam ist und das Netzteil reicht (ein dunkles, gelbliches Ende:
  Einspeisung). Dream gleitet von Farbe zu Farbe, kurze WLAN-Aussetzer halten nur die Farbe an.
- **Zu dunkel im Vergleich zum Traum:** „Force max brightness“ in WLEDs Sync-Einstellungen, Lichtstärke und Master hoch.
- **WLED bleibt nach dem Ende von Dream auf Dreams Farbe:** es kehrt nach seinem Realtime-Timeout zu seinem Programm
  zurück (Sync Interfaces, ab Werk 2500 ms); ein viel längerer Timeout dort hält die letzte Farbe so lange.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Hue-Lampen träumen mit

Philips-Hue-Lampen (eine Hue Signe, eine Play-Leiste, gewöhnliche Farblampen) nehmen die Farbe des Traums als
**Stimmung** auf: die Lampen und Räume, die du wählst, gleiten sanft in die geglättete Farbe dessen, was das Publikum
sieht – dieselbe Farbe, die die WLED-Kette bekommt, ohne ihren Takt und ihr Aufblitzen –, so hell, wie das Bild, die
**Lampenstärke** und der Master-Regler sagen; **Blackout** schaltet sie sofort aus. Ein Drop oder eine neue Szene ist
ein weicher Farbwechsel, nie ein Sprung.

Alles bleibt zu Hause: Dream spricht mit der **Hue Bridge** in deinem Netz über ihre eigene lokale Schnittstelle
(Hue-API v2, https im Heimnetz) – kein Hue-Konto, keine Cloud, nichts verlässt das Haus.

**Die Grenze: Stimmung, kein Takt.** Die Bridge nimmt für alle Lampen zusammen etwa zehn Befehle pro Sekunde an und
für Räume einen, darum ändert sich jede Lampe höchstens einmal pro Sekunde und gleitet dorthin. Licht, das jedem
Schlag folgt, braucht die Hue-Entertainment-API (ein Strom an einen Entertainment-Bereich) – das ist eine eigene
Story; für den Takt gibt es die WLED-Kette.

### Einmal einrichten

1. Die Bridge (quadratisch, mit dem runden Knopf oben) hängt per Kabel am Router und ist im **selben Netz wie der
   Mac**. Die Lampen sind wie gewohnt in der Hue-App eingerichtet (Räume und Zonen eingeschlossen).
2. **Der Bridge im Router eine feste IP geben**, damit Dream sie jedes Mal gleich findet – z. B. in der FRITZ!Box:
   Heimnetz → Netzwerk → die Bridge (Name wie `Philips-hue`) → bearbeiten → „Diesem Netzwerkgerät immer die gleiche
   IPv4-Adresse zuweisen“.
3. Panel → Karte **Ausgabe** → **„Hue-Lampen träumen mit“**: die **IP-Adresse** der Bridge eintippen und Enter – oder
   **„🔍 Suchen“**: Dream fragt im Netz nach Hue Bridges (mDNS `_hue._tcp`, etwa zwei Sekunden) und zeigt sie als
   Knöpfe; ein Tipp übernimmt sie. Dream spricht nur mit Adressen im Heimnetz.
4. **Koppeln:** **„🔗 Koppeln“** tippen, dann innerhalb von 30 Sekunden den **runden Knopf auf der Bridge** drücken.
   Solange Dream wartet, sagt der Status „Jetzt den runden Knopf auf der Bridge drücken … 27 s“, danach „Gekoppelt
   mit …“. Den App-Schlüssel der Bridge behält Dream nur auf diesem Mac, in `~/.config/dream/hue.json` (nur für dich
   lesbar, Modus 0600) – nie im Repository, in einem Log oder auf einer Seite; die Seiten erfahren nur „gekoppelt“
   oder nicht. Der Schlüssel geht nur an die Bridge, zu der er gehört (ihr Zertifikat muss die Kennung dieser Bridge
   tragen).

### In Dream

- Die **Räume, Zonen und Lampen** der Bridge stehen als Liste da, jede mit ihrem Schalter: was angehakt ist, träumt
  mit (ein Raum heißt: alle seine Lampen). Lampen, die nur Weiß können, folgen der Helligkeit.
- Den Schalter **„Hue-Lampen träumen mit“** an – die Lampen nehmen die Farbe des Traums an, sobald die Bühne zeichnet
  (sie muss offen und sichtbar sein). Die kleine Lampe neben dem Schalter leuchtet in der Farbe, die die Lampen bekommen.
- **Lampenstärke:** wie hell die Lampen höchstens werden (Master-Regler und Blackout wirken obendrauf). Ein
  MIDI-Controller kann sie lernen („Hue-Lampen: Stärke“).
- **Danach bekommen die Lampen ihr eigenes Licht zurück:** Wenn eine Lampe dazukommt, merkt sich Dream, was sie zeigte
  (an oder aus, Helligkeit, Farbe oder Weiß), und gibt genau das zurück, wenn sie geht – du nimmst den Haken weg,
  schaltest die Lampen aus, die Bühne schließt oder Dream endet. Blackout verdunkelt nur; die Lampen bleiben bei Dream.
- Bis zu zehn Lampen bekommen ihre Befehle einzeln (jede in den Farben, die sie zeigen kann); mehr Lampen in gewählten
  Räumen bekommen sie als Raum, ein Befehl pro Sekunde.
- **Entkoppeln** lässt Dream den Schlüssel vergessen (vorher bekommen die Lampen ihr eigenes Licht zurück).
- Gäste (Dream Remote) können nichts davon ändern; Dream Control kann es.

### Wenn etwas nicht geht

- **„im Netz nicht zu finden“ / „antwortet nicht wie eine Hue Bridge“:** Adresse prüfen (die Hue-App zeigt sie:
  Einstellungen → Mein Hue-System → die Bridge). Ab macOS 15 braucht das Programm, das Dream gestartet hat (Terminal,
  iTerm), **Systemeinstellungen → Datenschutz & Sicherheit → Lokales Netzwerk** – ohne das erreicht nichts die Geräte
  im Netz.
- **„Der Knopf auf der Bridge wurde nicht rechtzeitig gedrückt“:** nochmal „Koppeln“ und den Knopf innerhalb von 30
  Sekunden drücken.
- **„Die Bridge kennt Dream nicht mehr“:** der App-Schlüssel wurde entfernt (in der Hue-App bei den Apps der Bridge,
  oder die Bridge wurde zurückgesetzt) – neu koppeln.
- **„Das Gerät unter … ist nicht die gekoppelte Bridge“:** unter der Adresse antwortet ein anderes Gerät (die Bridge hat
  eine neue IP bekommen – gib ihr eine feste) oder es ist eine neue Bridge: die richtige Adresse eintragen oder neu
  koppeln.
- **„… antwortet nicht – Dream versucht es von selbst wieder“:** die Bridge ist aus oder das Netz weg. Sonst bremst
  nichts in Dream; Dream fragt immer seltener wieder nach und macht weiter, sobald sie antwortet.
- **Die Lampen reagieren spät oder gar nicht:** eine andere App oder die „Synchronisierung“ der Hue-App (ein
  Entertainment-Bereich) steuert sie mit – das beenden. Eine Lampe, die in der Hue-App nicht erreichbar ist (am
  Wandschalter aus), kann nicht mitträumen.
- **Die Lampen sind in Dreams Farbe geblieben:** wurde Dream hart beendet (nicht gestoppt), konnte es den Lampen ihr
  Licht nicht zurückgeben – in der Hue-App einstellen.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Sternprojektoren träumen mit

Aurora- und Sternprojektoren der **Smart-Life**-App (Tuya-Geräte, z. B. SK20-ähnliche Galaxy-Projektoren) lassen ihren
**Nebel** die Farbe des Traums annehmen – dieselbe geglättete Farbe dessen, was das Publikum sieht, die auch die
Hue-Lampen bekommen –, so hell, wie das Bild, die **Projektorstärke** und der Master-Regler sagen; **Blackout** schaltet
sie sofort aus. Ihr **Laser** (die Sterne) ist an oder aus nach dem Schalter „Laser (Sterne) an“, und eine Szene der
Playlist kann ihn schalten (`laser=on`, `laser=off`). Ein **Drop**, eine Trance der Dreamy Eyes oder eine **neue Szene**
dreht die Farbe des Nebels sofort um ein Drittel des Farbkreises; in etwa acht Sekunden gleitet sie zur Farbe des
Traums zurück.

Alles bleibt zu Hause, solange Dream läuft: Dream spricht direkt im WLAN mit den Projektoren, mit
[tinytuya](https://github.com/jasonacox/tinytuya) (Tuyas lokales Protokoll) – keine Cloud. Nur die einmalige Einrichtung
fragt die Tuya-Cloud einmal nach den **Local Keys** der Projektoren (der eigene Schlüssel jedes Geräts für das lokale
Protokoll).

**Die Grenze: Stimmung, nicht Takt.** Die Projektoren reagieren etwa eine halbe bis eine Sekunde später, deshalb ändert
sich die Farbe höchstens einmal pro Sekunde; Laser und ein Drop oder eine neue Szene kommen spätestens nach einer halben
Sekunde, ein Blackout sofort. Für den Takt gibt es die WLED-Kette.

### Einmal einrichten (etwa 30 Minuten)

1. Die Projektoren wie gewohnt in der **Smart-Life**-App einrichten, im WLAN zu Hause – **2,4 GHz**, nicht das Gäste-WLAN
   (der Mac muss sie erreichen).
2. **Jedem Projektor eine feste IP geben** im Router – z. B. in einer FRITZ!Box: Heimnetz → Netzwerk → der Projektor →
   bearbeiten → „Diesem Netzwerkgerät immer die gleiche IPv4-Adresse zuweisen“.
3. **Tuya-Entwicklerkonto:** kostenlos registrieren auf [iot.tuya.com](https://iot.tuya.com).
4. **Cloud-Projekt anlegen:** Cloud → Development → **Create Cloud Project**; Entwicklungsmethode **„Smart Home“**,
   Rechenzentrum **Central Europe**. **Access ID** und **Access Secret** notieren (Reiter Overview) – nie weitergeben.
5. **API-Dienste:** das Projekt braucht **„IoT Core“** und **„Authorization Token Management“** (Service API → Go to
   authorize; die kostenlose Testphase reicht – die Schlüssel braucht es nur dieses eine Mal).
6. **App verknüpfen:** im Projekt → Devices → **Link App Account** → Add App Account → den QR-Code mit der Smart-Life-App
   scannen (Ich → das Scan-Symbol oben). Die Projektoren stehen dann in der Geräteliste des Projekts.
7. **Schlüssel holen:** im Dream-Ordner

   ```bash
   uv run python tuya.py
   ```

   Es fragt nach Access ID, Access Secret (wird beim Tippen nicht angezeigt) und Rechenzentrum (`eu`; es nimmt nur Tuyas
   Rechenzentren: `eu`, `eu-w`, `us`, `us-e`, `in`, `sg`, `cn`), holt die Geräte
   deines Smart-Life-Kontos mit ihren Local Keys und horcht etwa sieben Sekunden im WLAN nach ihren Adressen. Dream
   behält das Ergebnis nur auf diesem Mac, in `~/.config/dream/tuya.json` (nur für dich lesbar, Modus 0600) – nie im
   Repository, in einem Log oder auf einer Seite. Das Access Secret wird nirgends gespeichert; das Cloud-Projekt kannst
   du danach löschen (Dream braucht es im Betrieb nicht). Kennt die Cloud kein Gerät (das App-Konto ist noch nicht
   verknüpft), bleibt die Datei, wie sie war.
8. **In Dream:** Panel → Karte **Ausgabe** → **„Sternprojektoren träumen mit“**: die Projektoren stehen in der Liste – die
   ankreuzen, die mitträumen („träumt mit“), dann die Karte einschalten.
9. **Ein Projektor, der in der App neu eingerichtet wird** (zurückgesetzt, neues WLAN), bekommt einen **neuen Local
   Key** – Schritt 7 wiederholen. Dream liest die Datei von selbst neu.

### In Dream

- Die **Liste** zeigt jedes Gerät deines Smart-Life-Kontos (Farblampen der App können auch mitträumen; eine Steckdose
  oder ein anderes Gerät ohne Farbe sagt angekreuzt „Modell unbekannt“) und wie es antwortet: seine Adresse, „✨ träumt mit“, „verbinde …“, „keine
  Adresse“, „antwortet nicht“, „Modell unbekannt“. Ein Haken lässt es mitträumen.
- **🔍 Suchen** horcht etwa sieben Sekunden im WLAN nach den Rundrufen der Projektoren und merkt sich ihre neuen Adressen
  (wenn ein Projektor eine andere IP bekam). Dream horcht nur; es spricht nur mit Adressen im Heimnetz.
- **Laser (Sterne) an:** die Sterne leuchten oder sind aus. Eine Szene einer Playlist schaltet ihn mit `laser=on` oder
  `laser=off` hinter dem „|“, z. B. `deep space nebula | laser=off`. Die Sterne blenden nie: bei voller Stärke und
  vollem Master leuchten sie mit 60 % dessen, was der Projektor kann, und sie **atmen mit dem Traum** – ein helles Bild
  lässt sie voll leuchten, ein dunkles dimmt sie auf 40 % (dieselbe ruhige, geglättete Helligkeit wie die des Nebels,
  höchstens eine Änderung pro Sekunde).
- **Projektorstärke:** wie hell Nebel und Sterne höchstens sind (Master-Regler und Blackout wirken obendrauf). Ein
  MIDI-Controller kann sie lernen („Sternprojektoren: Stärke“). Stärke × Master folgt einer Kurve wie das Auge (Gamma
  2,2): 30 % sind wirklich gedämpft (der Nebel bei etwa 7 % der Gerätehelligkeit, nicht 30 %). Unter etwa 20 % gehen die
  Sterne aus, statt beim kleinsten Laserwert des Projektors zu bleiben, der noch hell ist; der Nebel glimmt weiter.
- **Danach bekommen die Projektoren ihren eigenen Zustand zurück:** wenn ein Projektor dazukommt, merkt sich Dream, was er
  zeigte (an oder aus, seine Farbe, Laser, Modus), und gibt genau das zurück, wenn er geht – du nimmst den Haken weg,
  schaltest die Karte aus, die Bühne schließt oder Dream stoppt. Blackout dunkelt nur ab.
- Gäste (Dream Remote) können nichts davon ändern; Dream Control kann es.

### Die DP-Zuordnung (kann je Modell Anpassung brauchen)

Tuya-Geräte werden über nummerierte **Datenpunkte (DPs)** gesteuert, und die unterscheiden sich je Modell. Dream kennt
drei Familien und nimmt die, deren DPs ein Projektor meldet, wenn er dazukommt:

| Familie | Strom | Nebel an | Modus | Nebelfarbe | Laser | Laser-Helligkeit |
|---|---|---|---|---|---|---|
| `galaxy` (SK17/SK20-ähnliche Galaxy-Projektoren) | 20 | 52 | – | 24 | 53 | 54 |
| `moes` (Moes-ähnliche Sternprojektoren) | 20 | 103 | 21 = `colour` | 24 | 102 | 22 |
| `light` (Rückfall: eine Tuya-Farblampe, kein Laser) | 20 | – | 21 = `colour` | 24 | – | – |

Die Farbe ist Tuyas `hhhhssssvvvv` (Farbton 0–360, Sättigung und Wert 0–1000, je vier Hex-Ziffern); die Helligkeit des
Nebels ist ihr Wert. Einen DP, den der Projektor nicht meldet, lässt Dream weg. **Macht dein Modell etwas anderes** (die
Liste sagt „Modell unbekannt“, der Laser schaltet nicht, die Farbe landet woanders), finde seine DPs – im Tuya-Projekt:
Devices → der Projektor → **Debug Device** listet sie mit Nummern und Namen (die Gerätelisten der Community, z. B. von
tuya-local, kennen ein Modell oft auch) – und trage dem Gerät in `~/.config/dream/tuya.json` eine eigene Zuordnung ein
(Modus 0600 der Datei lassen), z. B.

```json
{"id": "…", "name": "Decke", "key": "…", "ip": "192.0.2.10", "version": "3.3",
 "profile": "moes", "dps": {"laser": "106", "laser_bri": "107"}}
```

`profile` nennt eine Familie, `dps` überschreibt einzelne Rollen (`power`, `colour_on`, `mode` als `["21", "colour"]`,
`colour`, `laser`, `laser_bri`). Dream liest die Datei neu, wenn sie sich ändert.

### Wenn etwas nicht klappt

- **„Keiner der gewählten Projektoren antwortet“:** die Liste sagt bei jedem, warum (keine Adresse, antwortet nicht,
  Modell unbekannt) – siehe die Punkte unten.
- **„Noch keine Sternprojektoren bekannt“:** Schritt 7 ist nicht gelaufen (oder hat keine Geräte mit Local Key gefunden –
  ist das App-Konto verknüpft, Schritt 6?).
- **„keine Adresse“ / „Kein Projektor hat sich gemeldet“:** der Projektor ist aus, in einem anderen WLAN (Gästenetz,
  nur 5 GHz) oder der Mac darf nicht ins Netz: ab macOS 15 braucht das Programm, das Dream gestartet hat,
  **Systemeinstellungen → Datenschutz & Sicherheit → Lokales Netzwerk**. Bei fester IP kannst du sie auch in die Datei
  schreiben (`"ip"`).
- **„antwortet nicht – Dream versucht es wieder“:** der Projektor ist aus oder hat eine andere Adresse (🔍 Suchen), oder
  sein Local Key hat sich geändert (in der App neu eingerichtet: Schritt 7). Sonst bremst nichts in Dream; Dream fragt
  immer seltener wieder nach.
- **Smart-Life-App und Dream gleichzeitig:** viele Projektoren nehmen nur eine lokale Verbindung auf einmal – die App
  schließen, solange Dream sie steuert.
- **Die Projektoren sind in Dreams Farbe geblieben:** wurde Dream hart beendet (nicht gestoppt), konnte es ihnen ihren
  Zustand nicht zurückgeben – in der Smart-Life-App einstellen.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Fernbedienung per Handy

<p align="center"><img src="docs/images/control-de.webp" alt="Dream Control auf dem Handy" width="260"></p>

```bash
./dream.sh --lan
```

Dann ist Dream zusätzlich im Heim-WLAN erreichbar – aber nur mit einem geheimen Link. Auf der Bühne **Q** drücken
(oder „📱 Handy“): ein QR-Code erscheint in einer Ecke der Bühne, mit dem Handy scannen, fertig. Ohne `--lan` sagt
**Q** nur, wie man Dream fürs Heimnetz startet (#362). Das Handy merkt sich den Zugang.
Alles, was du am Handy änderst, passiert sofort auf der Bühne. Sprechen am Handy: Diktierfunktion der Tastatur.
Mehrere Handys gleichzeitig gehen auch.

**Die anderen QR-Codes öffnen sich in einer Lightbox:** groß auf weißem Grund – gut aus der Entfernung und mit alten
Handys zu scannen –, darunter ihre Erklärung. Das gilt für Dream Control, die Ausgabe im WLAN, das Zertifikat, Dreamy
Eyes und die Traum-Fenster, im Bedienfeld genauso wie in Dream Control. Schließen mit **Esc**, einem Klick daneben oder
„Schließen“; die Tasten der Bühne ruhen so lange. Ein Code wird nur geladen, solange seine Lightbox offen ist – sein
Schlüssel steht nie länger als nötig auf dem Bildschirm. Der Code der Gäste bleibt klein in der Ecke der Bühne (Q,
„📱 Handy“ oder „QR auf Bühne“ in Dream Control zeigen und verbergen ihn): Der Traum läuft dahinter weiter, und die
Tasten wirken wie gewohnt.

<sub>[↑ Inhalt](#inhalt)</sub>

### Dream Remote (Gäste) und Dream Control (du)

Es gibt zwei Schlüssel, damit das Publikum mitspielen kann, ohne dich Geld zu kosten oder etwas abzuschalten:
- **Dream Remote – der QR-Code auf der Bühne – ist für Gäste.** Ein Gast steuert den Traum: Prompt, Inspirationen (✦, höchstens zwei
  Wörter – ein drittes verdrängt das älteste), nächste Szene, neuer Seed, Regler (Verwandlung, Zoom, Drift …), Stile, Effekte, Musikreaktion, Muster und Tap, Bilder und
  Clips machen, Bilder aus der Galerie einsetzen. Ein Gast kann nicht: Pause, „Neu“, den QR-Code auf der Bühne, Blackout
  oder Master-Helligkeit, den Autopiloten, die Kamera am Mac (Eingänge „Kamera“ und „Lichtspuren“), dein eingesetztes
  Bild oder Video entfernen, die Playlist (Auswahl, Intervall, Zufall), die ganze Bewegungskarte (der Bewegungs-Modus,
  die Stärke der Stimmung, die Quellen, Direktheit, Spiegeln, die Tabelle, was eine Bewegung bewirkt, Pose), den automatischen Musterwechsel und
  „Drop → nächste Szene“, Hochladen, MIDI, Syphon, Modell, Qualität, Größe, die Cloud-GPU, Playlists bearbeiten oder
  behalten, in der Galerie speichern oder löschen. Die Fernbedienung
  zeigt einem Gast nur, was er darf, und der Server lehnt den Rest ohnehin ab („Das darf nur Dream Control.“).
- **Dream Control ist deine eigene Fernbedienung mit allen Einstellungen.** Im Bedienfeld unter „Ausgabe“ zeigt
  **🎛 Dream Control** ihren QR-Code – mit dem eigenen Handy oder Tablet scannen, nie vor dem Publikum (der Code
  ist wieder weg, sobald du seine Lightbox schließt). Es ist immer nur ein Gerät Dream Control: Ein zweites startet als Gast mit
  dem Knopf **„Dream Control übernehmen“**; das erste steuert dann als Gast weiter und kann es auf dieselbe Weise
  zurückholen.
- **↻ Neuer Gast-Code** (Bedienfeld, unter „Ausgabe“) fragt einmal nach und erzeugt dann einen neuen Gast-Schlüssel:
  Alle Gast-Handys und jedes mit dem alten Schlüssel geöffnete Ausgabefenster verlieren sofort den Zugang, die Bühne
  zeigt den neuen QR-Code. Dream Control behält den Zugang. Praktisch nach einer Veranstaltung oder wenn ein Link weiter
  herumging als gedacht.

Die Schlüssel liegen in `~/.local/state/dream/remote-token` (Gäste) und `control-token` (Dream Control). Einen löschen
und Dream neu starten erzeugt einen neuen. Die Ausgabe auf einem zweiten Gerät im WLAN nutzt den Gast-Schlüssel.

**Sicherheitsnetze (#175):** Jede Zahl, die ein Gerät schickt, wird geprüft (endlich, im Bereich des Reglers – nichts kann
den gespeicherten Zustand kaputt machen, und ein kaputtes `state.json` heilt beim Start). Es zählen nur Dreams eigene
Seiten: Eine Webseite einer anderen Seite, die im Browser am Mac offen ist, kann weder die Cloud-GPU starten noch Dream
steuern (der Host muss dieser Mac sein, ein Origin muss dazu passen). Ein Gast darf nur abrufen, was Dream Remote und das
Ausgabefenster brauchen – alles andere braucht Dream Control –, und nicht schneller als etwa 20 Nachrichten pro Sekunde.
Der Schlüssel verschwindet gleich nach dem Öffnen aus der Adresszeile (er bleibt im Cookie), und das Log zeigt ihn nie
(auch nicht die ständigen Abfragen von `/stats`, `/cloud`, `/health`).

### Dream Control über https und als App

Mit `--lan` hört Dream zusätzlich mit **https** auf Port 7443 (`DREAM_HTTPS_PORT`; nicht 7861, das ist der Tunnel zur Cloud-GPU). Gäste bleiben
bei einfachem http – ihr QR-Code braucht keine Einrichtung. Dream Control nutzt https: Dann kann Chrome es als eigene App
installieren („Dream Control“, Wolken-Mandala als Symbol, Vollbild), der Bildschirm bleibt über die offizielle
Wake-Lock-Schnittstelle des Browsers an, und es geht auch auf Handys mit strengen Sicherheitseinstellungen („Immer
sichere Verbindungen verwenden“).

https braucht ein Zertifikat, dem das Gerät vertraut. Dream legt beim ersten Start mit `--lan` eine eigene kleine
Zertifizierungsstelle auf dem Mac an (in `~/.local/state/dream/tls/`, auf dem Mac ist nichts zu installieren, kein
Admin-Passwort). Sie darf nur für Adressen im Heimnetz bürgen (private IP-Bereiche und `*.local`) – selbst wenn ihr
Schlüssel je herauskäme, könnte sie sich für keine Website ausgeben. Der Schlüssel verlässt den Mac nie. Das
Server-Zertifikat erneuert sich selbst, wenn sich die Adresse des Macs ändert (beim nächsten Start) und bevor es abläuft.

**Einmal pro Gerät** (Android):
1. Bedienfeld → „Ausgabe“ → **🎛 Dream Control**. Code **1** lädt das Zertifikat `dream-ca.crt` – scannen.
2. **In den Einstellungen** installieren – seit Android 11 meldet das Antippen des Downloads nur „Installation von
   CA-Zertifikaten nicht möglich“ (o. ä.). Einstellungen → Suche nach **„CA-Zertifikat“**, oder:
   - die meisten Geräte: Einstellungen → Sicherheit (und Datenschutz) → Weitere Einstellungen → **Verschlüsselung &
     Anmeldedaten** → **Zertifikat installieren** → **CA-Zertifikat**
   - Samsung: Einstellungen → Sicherheit und Datenschutz → Weitere Sicherheitseinstellungen → **Vom Gerätespeicher
     installieren** → **CA-Zertifikat**

   Dann „Trotzdem installieren“, entsperren (eine Displaysperre ist nötig) und **Downloads → `dream-ca.crt`** wählen.
   Prüfen: Einstellungen-Suche „Vertrauenswürdige Anmeldedaten“ → Reiter **Nutzer** zeigt „Dream home network CA“.
3. **„Zertifikat ist installiert → weiter“** tippen – die Lightbox zeigt die Codes nacheinander und merkt sich diesen
   Schritt (beim nächsten Mal beginnt es mit Code 2; „← Zertifikat“ geht zurück). Code **2** (Dream Control) scannen. In
   Chrome: Menü ⋮ → **App installieren** (oder der Knopf „⤓ Als App installieren“ in der Fernbedienung). Danach startet es
   vom Startbildschirm wie eine App. Ein Tablet mit Geräteverwaltung (Firma, Schule) verbietet eigene Zertifikate unter
   Umständen ganz.

Firefox auf Android nutzt eigene Zertifikate: Einstellungen → Über Firefox → fünfmal aufs Logo tippen → zurück →
Geheime Einstellungen → „Zertifikate von Drittanbietern verwenden“ an. iPhone/iPad: den Code in Safari öffnen → das
Profil unter Einstellungen → Allgemein → VPN & Geräteverwaltung installieren, dann Einstellungen → Allgemein → Info →
Zertifikatsvertrauenseinstellungen → „Dream home network CA“ einschalten.

**Koppeln in der App (#170):** Ein Gerät ohne gültigen Schlüssel – auch eine installierte App – bekommt keine weiße
„Kein Zugriff“-Seite mehr, sondern **„Mit Dream koppeln“**: Sie schaut zuerst selbst noch einmal nach (das heilt auch einen
Schlüssel von vor dem 17.11.2026, dessen Cookie für eine vom Startbildschirm gestartete App zu streng war; ein Schlüssel,
der passt, wird auf jeder Seite erneuert), bietet dann **📷 QR-Code scannen** direkt in der Seite (Chrome auf Android liest
QR-Codes selbst; sonst steht dort, die Kamera-App zu nehmen) oder das Einfügen des Links und sagt, wo welcher Code zu
finden ist. Ein Gerät, das nur den Schlüssel der Augen hat und Dream Control öffnet, bekommt diese Seite ebenfalls (statt
nur „Das darf nur Dream Control.“). Aus dem Code wird nur der Schlüssel übernommen; die Seite bleibt bei diesem Dream.

Neu anfangen (neue Zertifizierungsstelle): `~/.local/state/dream/tls/` löschen und Dream neu starten; jedes Gerät braucht
dann das neue Zertifikat. Ohne `--lan` gibt es kein https und kein Zertifikat.

### Auf dem Tablet (Android, #141)

Die Fernbedienung ist auch fürs Tablet gemacht, hochkant und quer, am besten in **Chrome** (Firefox als Ausweg, siehe
unten):
- **Hochkant:** die Karten in zwei Spalten, oben eine **Show-Leiste**, die beim Scrollen stehen bleibt: kleine
  **Live-Vorschau**, **Pause**, **Weiter**, **Autopilot**, **Blackout** und große Regler für **Verwandlung** und
  **Master-Helligkeit**. **Quer:** drei Spalten, die Leiste als Spalte links. Die Karten behalten ihre Reihenfolge und
  werden nur beim Drehen neu verteilt – Zuklappen verschiebt nichts in eine andere Spalte.
- **Live-Vorschau:** was die Bühne zeigt, etwa 4 Bilder pro Sekunde, als kleines Bild (320 px, ein Bruchteil des WLANs,
  das die WLAN-Ausgabe braucht). Antippen schaltet sie aus und an (wird gemerkt), gedrückt halten zeigt sie groß –
  solange sie groß ist, bekommt die Fernbedienung das volle Bühnenbild.
- **⛶ Vollbild:** ein Tipp füllt den ganzen Bildschirm ohne Adress- und Statusleiste (am Handy ist der Knopf oben in
  der Kopfzeile). Kommst du aus einer anderen App zurück, fragt ein Knopf „⛶ Wieder Vollbild?“ – Browser erlauben
  Vollbild nur nach einem Tipp. Eine Verknüpfung auf dem Startbildschirm (Chrome-Menü → „Zum Startbildschirm
  hinzufügen“) öffnet sie mit einem Tipp, mit Dreams Icon (dem Wolken-Mandala) und dem Namen „Dream“. Das ist
  freiwillig – die Fernbedienung bleibt eine normale Webseite.
- **Der Bildschirm bleibt an,** solange die Fernbedienung offen ist (Wake Lock, wo der Browser es anbietet, sonst eine
  winzige stumme Video-Schleife).
- **Blackout** in der Leiste (und in der Karte „Ausgabe“ neben der Master-Helligkeit) setzt Master auf 0 und zurück auf
  die Helligkeit davor – wie der Knopf im Bedienfeld und die MIDI-Taste.

### Live-Kamera und Bewegung des Control-Geräts

Dream Control (über https, siehe oben) hat eine Karte **„Dieses Gerät“**:
- **📷 Live-Kamera** schickt, was die Kamera von Handy oder Tablet sieht, an die Bühne (Rück- oder Frontkamera), etwa 12
  Bilder pro Sekunde mit 640 px – flüssig im Heim-WLAN, etwa 0,5 MB/s. Die Bühne wechselt auf den Eingang „Kamera“ mit
  „📱 Live-Kamera eines Handys“ und zeigt den Hinweis „📱 Live-Kamera: Dream Control“ (orange, wenn 2 s kein Bild
  kam). Nichts wird gespeichert; die Bilder gehen nur vom Gerät zur Bühne. Ausschalten, die Seite schließen oder eine
  abgerissene Verbindung beendet sie, und die Bühne geht zurück zum Traum – nie von selbst auf die Kamera des Macs.
- **🧭 Bewegung** schickt die Sensoren des Geräts (Beschleunigung, Drehung, Neigung) wie einen Sensor am Arm (siehe
  „Sensor-Eingang“): wählen, was sie steuert, **📡 Lernen** tippen und das Gerät 2 Sekunden bewegen; **ein Schlag** (das
  Gerät kräftig schwingen) wird zum Impuls (Blitz, Dreh-Ruck, neues Motiv, nächste Szene, Blackout); der 🧭-Knopf
  ruckt kurz, wenn der Mac einen Schlag erkannt hat. Der Blitz ist ein Lichtpuls auf der Bühne, mit und ohne Musik. Die
  Bühne zeigt „📱 Bewegung: Dream Control“; die gelernten Zuordnungen stehen im Bedienfeld unter „Steuerung (MIDI,
  Sensoren)“ wie die von OSC.
- **💡 Als Leucht-Marker leuchten** (erscheint, solange 🧭 Bewegung an ist): Das Handy, das seine Bewegung leiht, ist
  zugleich der Leucht-Marker der Hand, die es hält. Farbe wählen – **Cyan, Grün, Blau oder Magenta** (kein Rot, Orange
  oder Gelb: das ist Feuer) – und den Schalter tippen: Der ganze Bildschirm leuchtet in dieser Farbe, die Bewegung
  läuft weiter, und die Kamera am Mac verfolgt das Leuchten als diese Hand, auch im Dunkeln (siehe „Leucht-Marker“
  unter „Tanz“). Dream weiß, welche Farbe zu welchem Handy gehört: Eine Farbe, die die Marker-Farbe
  der linken oder der rechten Hand ist, macht das Handy zu dieser Hand; jede andere Farbe wird zur Marker-Farbe der
  Hand des Handys. Die Art der Erkennung und die Kamera bleiben, wie du sie eingestellt hast – das Handy sagt „sobald
  Flowtrack oder Dream Dance nach Leucht-Markern suchen“, solange sie es nicht tun („Leucht-Marker“ oder
  „Leucht-Marker neben der Hand-KI“ in der Karte Bewegung wählen). Die Bewegung des Handys und der Lichtfleck prüfen
  einander: Beide bewegen sich oder beide ruhen – der Marker gilt als sicherer; ein Licht dieser Farbe, das wandert,
  während das Handy still liegt, wird nicht für die Hand gehalten; ein Handy, das schnell schwingt, lässt seinen
  Marker sofort führen. In Dream Dance hat der leuchtende Bildschirm die **Kupplung** als einen großen Knopf; zum
  Beenden „Halten, um das Leuchten zu beenden“ **halten** (eine kurze Berührung in der schwingenden Hand bewirkt
  nichts; Esc geht auch). Die Bühne zeigt „📱 Bewegung: Dream Control · leuchtet Cyan (linke Hand)“.
  - **Helligkeit und Akku:** Die Bildschirmhelligkeit selbst auf Maximum stellen (eine Webseite kann das nicht) und
    die automatische Helligkeit ausschalten – die Kamera verfolgt den hellsten Fleck der Farbe. Der Bildschirm bleibt
    an, solange die Seite offen ist (Wake Lock; ohne ihn die automatische Sperre des Handys auf „nie“ stellen). Ein
    Bildschirm auf voller Helligkeit plus Sensoren leert einen Akku in wenigen Stunden: geladen starten oder für eine
    lange Nacht eine Powerbank nehmen.
  - **iPhone:** Safari fragt beim ersten Tipp auf 🧭 Bewegung nach dem Zugriff auf „Bewegung & Ausrichtung“ – und nach
    jedem Neuladen der Seite wieder: dann 🧭 Bewegung noch einmal tippen. Eine Ablehnung bleibt, bis die Website-Daten
    der Seite gelöscht sind (Einstellungen → Safari → Erweitert → Website-Daten) oder der Tab geschlossen und neu
    geöffnet wird.
- **Zwei Handys, zwei Hände:** Kamera und Bewegung kommen von dem Gerät, das Dream Control ist. Ein **zweites Handy**,
  mit dem QR-Code von Dream Control geöffnet, steht als Gast bereit („Dream Control ist auf einem anderen Gerät in
  Benutzung“) und bekommt die Karte „Dieses Gerät“ nur mit 🧭 Bewegung und 💡 Leuchten: Es leiht seine Bewegung und
  leuchtet in einer anderen Farbe – zwei Handys sind zwei Farben sind zwei Hände (eine Farbe, die das erste Handy
  hat, wird gegen eine freie getauscht). Seine Kanäle heißen `/device2/…`, die Bühne zeigt „📱 Bewegung: zweites
  Handy“. Sonst kann es nichts ändern, was ein Gast nicht kann. Wer Dream Control übernimmt, beendet, was beide Handys
  leihen (danach wieder einschalten). Gäste mit dem Gäste-Code können weder Kamera noch Bewegung senden und nicht
  leuchten, und kein Handy erfährt die Farbe eines anderen.
- Über einfaches http erklärt die Karte, dass der Browser Kamera und Bewegung nur über https freigibt.
- Die Kamera-Quelle der Bühne heißt „📱 Live-Kamera eines Handys“ – die des Control-Geräts oder die der Dreamy Eyes.

### Wenn das Handy nicht verbindet

1. Dream mit `--lan` gestartet? (Ohne `--lan` ist Dream nur auf dem Mac erreichbar.)
2. Handy im **selben WLAN** wie der Mac – nicht im Gast-WLAN, nicht über mobile Daten. Die IP-Adresse des Handys
   (WLAN-Details) muss mit denselben ersten drei Zahlen beginnen wie die des Macs (`ipconfig getifaddr en0`).
3. **Android:** Chrome erreichte im Test keine Geräte im Heimnetz (nicht einmal die FRITZ!Box), **Firefox
   ging sofort**. Link deshalb in Firefox öffnen. In Chrome helfen eventuell: Einstellungen → Datenschutz und
   Sicherheit → „Immer sichere Verbindungen verwenden“ aus, „Sicheres DNS“ aus; kein Arbeitsprofil (Aktentasche).
4. **iPhone:** in Safari öffnen; Chrome braucht Einstellungen → Datenschutz & Sicherheit → Lokales Netzwerk → an.
5. VPN oder Werbeblocker am Handy aus.
6. Test ohne Link: `http://<IP des Macs>:7860/health` am Handy – antwortet etwas (auch „forbidden“), steht die
   Verbindung. Die IP des Macs: `ipconfig getifaddr en0`.

**Ein Handy mit schwacher Verbindung** (am Rand des WLANs) bremst niemanden sonst: Jedes Gerät hat seine eigene kleine
Warteschlange, Bühne, Beamer und die anderen Fernbedienungen laufen weiter. Von den Bildern bekommt es nur das
neueste; bewegt sich seine Leitung 10 Sekunden lang nicht, trennt Dream es, und seine Seite verbindet sich von selbst
neu („Verbindung weg – versuche erneut …“) und bekommt alle Einstellungen frisch.

Fotos und kurze Clips gehen auch über „Bild/Video hochladen“ → Kamera. Die Live-Kamera von Handy oder Tablet: siehe den
nächsten Abschnitt.

## Dreamy Eyes – ein Handy als träumende Augen (Installation)

<p align="center"><img src="docs/images/eyes-de.webp" alt="Dreamy Eyes" width="420"> <img src="docs/images/trance-de.webp" alt="Dreamy Eyes in Trance: das dritte Auge öffnet sich" width="420"></p>

Ein eigenes Handy steht auf Augenhöhe, seine **Frontkamera** speist den Traum, und sein Bildschirm zeigt **zwei
träumende Augen**, die zum Herantreten und Mitspielen einladen:
- **In der Iris liegt der Traum**, wie ihn die Bühne gerade zeigt, gewölbt wie in einem Augapfel, mit sanftem Glanzlicht
  – und ganz schwach, wer gerade vor der Kamera steht.
- **Die Augen reagieren auf den Traum:** Die Pupillen weiten sich in dunklen, ruhigen Szenen und ziehen sich in hellen
  zusammen; viel Bewegung im Traum öffnet sie weit und macht sie lebhaft, ruhige Passagen lassen sie verträumt halb
  geschlossen. Ab und zu blinzeln sie (manchmal doppelt), schauen sich um, und ein Tipp auf den Bildschirm weckt sie ein
  wenig.
- **Sie schauen dich an:** Das Handy findet das Gesicht vor seiner Kamera (MediaPipe Face Landmarker, auf dem Handy selbst
  – davon wird nichts gesendet oder gespeichert), und die Augen folgen der Person; tritt jemand heran, öffnen sie sich,
  ganz nah werden sie groß vor Staunen, und Interesse weitet die Pupillen. Ohne jemanden davor träumen sie für sich
  herum.
- **Meist nur die Augen (#220):** Wie viel von einem Gesicht zu sehen ist, folgt einer einzigen Regel – für alles
  Gesichtsartige, das in den Dreamy Eyes und in den Traum-Fenstern gezeichnet wird (die von der KI gemalten Gesichter
  und „Du im Traum“ sind Bilder und bleiben ganz). Die meiste Zeit gibt es nur die Augen. Alle ein bis zwei
  Minuten kommen für etwa zehn Sekunden **Andeutungen**: die Brauen, das Stirnzeichen eines Gesichts aus Licht und – zurückhaltend, mit etwa halber
  Stärke – **der Umriss dieses Gesichts**. Etwa
  alle fünf bis zehn Minuten, innerhalb eines solchen Moments und nur, wenn die Augen ruhig sind, kommen **Mund, Nase und
  Haar** dazu, und der Umriss wird kräftiger – für diese wenigen Sekunden deutlich zu sehen (mit etwa vier Fünfteln der vollen Stärke, nie so fest
  wie die Augen) – und gehen wieder, bevor die Andeutungen gehen. Ein Grinsen gibt es nicht. **Immer nur ein Gesicht:**
  Wo ein Gesicht ein anderes ablöst, während es zu sehen ist (eine gehaltene Stufe wechselt ihr Gesicht, die Stilwelt
  wechselt, die Silhouette der Person hinter den Augen), blendet das alte erst ganz aus (etwa eine Sekunde), und erst
  dann blendet das nächste ein – nie ein harter Schnitt, nie zwei Gesichter übereinander; ein gemaltes Gesicht, das
  weichen muss, während es noch kommt, geht von dort, wo es gerade war. Zum Anschauen einer Stufe `?face=0`, `?face=1` oder `?face=2` an
  die Adresse der Dreamy Eyes oder eines Traum-Fensters hängen: Sie wird gehalten (0: nur die Augen, 1: mit
  Andeutungen und Umriss, 2: dazu Mund, Nase und Haar; das Gesicht wechselt alle 20 Sekunden).
- **Stilwelten (#221):** Wie das alles gezeichnet wird, ist eine *Stilwelt*. Die Dreamy Eyes und die Traum-Fenster
  bestimmen die Szene – was erscheint, wann und wo; eine Welt bestimmt das Material: das Auge, alles, was um die Augen
  lebt und durch die Fenster treibt, die Gesichter aus Licht, die großen Motive der Fenster. Die erste Welt,
  **Klassisch**, ist der bisherige Look von Dream (leuchtende Linien, weiches Licht), unverändert. Die Welt wählst du
  im Bedienfeld (unter „Trance: …“: das Weltenband, **Stilwelt**) oder in Dream Control (Karte „👀 Dreamy Eyes“) – tippe auf ihr kleines Bild, siehe „Das Weltenband“ weiter unten; eine MIDI-Taste kann
  zur nächsten weiterschalten („Taste: nächste Stilwelt“). Dream sagt es sofort jeder Dreamy-Eyes-Seite und jedem
  Traum-Fenster – sie hören es nur, mit ihren Codes lässt es sich nicht setzen. Feuer, Trance und „Du im Traum“ laufen
  in jeder Welt: Außer dem Auge, den Lebewesen, den Gesichtern und den Motiven zeichnet eine Welt auch die Nacht hinter
  den Augen, den Himmel eines Fensters, die Flammen, die Trance und das, was „Du im Traum“ umgibt (#222: die Rahmen,
  die Glühwürmchen und die Funken, die es hinterlässt, die Farben seines Leuchtens; das Bild der Person selbst und wie
  es geträumt wird – das Wabern, der Nebel am Rand mit seinem Farbsaum, die Klarheit im Höhepunkt, das Zerfallen – ist
  in jeder Welt gleich). In jeder Welt außer Klassisch gilt die Gesichts-Regel oben für alles
  Gezeichnete, und es gibt keine der heutigen Zeichen (Herzen, Sterne, „z“): Jede Welt hat dafür eine eigene Form.
  Eine Welt ist eine Datei (wie sie eingebaut wird, steht unter „Tests“). Die Welten:
  - **Klassisch** – der bisherige Look, unverändert.
  - **Biolumineszenz** (#222) – die Tiefsee: nirgends Konturen, nur Fäden aus Licht, dünne Häute und Lichtperlen, die
    an ihnen entlang pulsieren; Meeresschnee treibt durch alles. Das Auge ist eine dunkle Kammer, vom Rand her
    beleuchtet, mit einer Anemonenkrone um die Iris und Flimmerhärchen als Wimpern; die Braue ist eine Reihe kleiner
    Lichter. Um die Augen: Plankton, eine Anemone, die sich öffnet, eine Rippenqualle, ein wachsender Seefächer,
    kleine Medusen, die Lichterkette einer Staatsqualle. Die Gesichter aus Licht sind eine Meduse, ein Anglerfisch
    und eine Anemone (ein warmes Locklicht oder eine kleine Krone auf der Stirn und, zarter, die Lichter am Kiefer – der Umriss des Gesichts – mit den Andeutungen; Glocke, Arme,
    ein geschlossener Mund und die Nase – zwei feine Lichterreihen und ein Schimmer auf der Spitze – nur im seltenen Moment). Im Fenster leuchtet der Traum im Wasser um eine Meduse von oben –
    mit dem Auge oder dem gefalteten Traum in ihrer Glocke –, und die unmöglichen Figuren sind Scheiben des Traums
    mit Rändern aus Lichtfäden. Feuer ist ein glühender Schlot in der Tiefe (warme Fahnen steigen auf); wo Klassisch
    ein Herz zeigt, ist hier ein warmes Locklicht oder eine winzige warme Meduse, wo es Sterne zeigt, blitzt Plankton,
    und Schlaf sind langsame Blasen. Gemessen in einem Browser ohne Grafikkarte, der Prozessor vierfach gebremst:
    Dreamy Eyes etwa 19 Bilder pro Sekunde (Klassisch: 30), ein Traum-Fenster 6 (Klassisch: 8) bei voller Auflösung –
    beide Seiten senken ihre Auflösung wie bisher selbst, wenn ein Gerät nicht mitkommt.
  - **Tusche & Aquarell** (#223) – helle Pigmente auf schwarzem Papier. Flächen sind Lavierungen mit nassen Rändern und
    Körnung, Linien sind Pinselstriche, die anschwellen, dünner werden und trocken auslaufen; die Linien „kochen“ ein
    wenig, wie in handgezeichneter Animation. Das Auge ist eine beinfarbene Lavierung mit gepinseltem Irisring, blankem
    Papier als Glanzlicht und einem satten Lidstrich, der in einen Flügel ausläuft; die Braue ist ein Pinselstrich. Um
    die Augen: Blütenlavierungen, eine Pigmentblüte, die sich ausbreitet, ein Ensō, ein Tuschezweig, der Blatt für Blatt
    wächst, ein Vogel aus zwei Strichen, Tropfen im nassen Papier, der Zug eines breiten Pinsels. Die Lichtgesichter
    heißen *sumi*, *willow* und *plum* (ein kleines Zeichen auf der Stirn und, zarter, eine dünne Kieferlinie – der Umriss des Gesichts – mit den Andeutungen; Haarstriche und
    Lavierungen, geschlossene Lippen und die Nase – ein satter Strich an ihrer Seite, ein trockener Schwung unter der Spitze – nur im seltenen Moment). Im Fenster scheint der Traum
    durch Lavierungsflecken, um ein gepinseltes Ensō mit dem Auge oder dem gefalteten Traum darin; die unmöglichen
    Figuren sind lavierte Scheiben mit gepinselten Kanten. Feuer sind Lavierungen in Zinnober und Ocker mit
    aufsteigenden Flammenstrichen; wo Klassisch ein Herz zeigt, blüht ein Tropfen rotes Pigment, wo es Sterne zeigt, ist
    es ein Spritzer, und Schlaf sind langsame Ringe aus Lavierung. Gemessen wie oben (Prozessor vierfach gebremst):
    Dreamy Eyes etwa 20 Bilder pro Sekunde, ein Traum-Fenster 4 (Klassisch im selben Lauf: 36 und 8).
  - **Kupferstich** (#225) – eine alte Kupferplatte, die lebendig wird, mit den langen Linien des Jugendstils. Es gibt
    nur Linie – Striche, die an- und abschwellen, Schraffur, Punktierung – in knochenfarbener Tinte mit Grünspan,
    Altrosa und ein wenig Goldlicht, das hin und wieder eine Linie entlangläuft. Das Auge: Das Weiße sind feine Linien,
    die dem Augapfel folgen, das Lid eine schwellende Linie, die in einer Ranke endet, einzelne Wimpern; der Traum
    selbst ist in die Iris gestochen, die Striche so dick, wie er dort hell ist. Um die Augen und durch die Fenster: ein
    Farn, dessen Wedel sich entrollt, eine Ranke, die sich selbst zeichnet und hinter deren Spitze Blätter aufgehen,
    eine Pusteblume, deren Samen davonfliegen, eine Lilie, die sich öffnet, ein Nachtfalter wie aus einer
    Naturkundetafel mit schraffierten Flügeln, schraffierte Tautropfen, Flügelsamen, die ein Auge umkreisen, eine Wolke
    aus Punkten. Die Lichtgesichter heißen *lily* (ein Edelstein an feiner Kette auf der Stirn; selten Haar in Bündeln
    mit Locken am Ende, Lilien an den Schläfen, ein offener Heiligenschein mit Teilstrichen), *fern* (ein junger
    Farnwedel auf der Stirn; selten Ranken als Haar, ein Blätterkranz) und *moth* (ein ruhender
    Falter auf der Stirn; selten ein Schleier feiner Linien, ein Heiligenschein aus Punkten) – mit den Andeutungen auch, zarter, die Kieferlinie (der Umriss des Gesichts; beim Farn gepunktet); geschlossene,
    schraffierte Lippen und die Nase (eine Seite mit anschwellender Linie gestochen und im Schatten schraffiert, die
    andere nur gepunktet) nur im seltenen Moment. Im Fenster ist der Traum
    eine Rosette, in ein Medaillon mit Teilstrichen gestochen, um dessen Rahmen Ranken wachsen; das dritte Auge sitzt
    mitten in einer Pusteblume; die unmöglichen Figuren sind Fläche für Fläche schraffiert, und ein Samen steigt die
    Treppe hinauf; der Himmel ist punktiert, in den Farben des Traums. Feuer sind gestochene Flammen mit Gold darin.
    Statt eines Herzens gibt es eine Knospe, statt Sternen eine Pusteblume und treibende Samen, und Schlaf ist eine
    Mohnkapsel, die nickt und ein paar Samen fallen lässt. Keine Linie ist feiner als etwa 1,2 px, damit die Platte auch
    auf groben Ausgaben hält. Gemessen wie oben (Prozessor vierfach gebremst): Dreamy Eyes etwa 25 Bilder pro Sekunde,
    ein Traum-Fenster 6 (Klassisch im selben Lauf: 39 und 8).
  - **Aurora** (#226) – Vorhänge aus Nordlicht über einem Sternenfeld: langsam, leuchtend, kalte Grün- und Violetttöne
    mit warmem unterem Rand; die ruhigste Welt. Ein Vorhang ist eine Linie, auf der Strahlen stehen, deren Höhe und
    Helligkeit an ihr entlangwandern. Das Auge ist ein Stück Nachthimmel, auf dessen unterem Lid Licht steht, mit
    Strahlen als Wimpern, die vom oberen Lid aufsteigen, und einer dünnen Korona um die Iris; die Braue ist ein kleiner
    Bogen aus Strahlen. Um die Augen: ein kleiner treibender Vorhang, ein Halo mit Nebenmonden, eine kleine Korona,
    Lichtsäulen über Eisstaub, eine Sternschnuppe, Diamantstaub, ein stiller Bogen. Die Lichtgesichter heißen *veil*,
    *crown* und *pillars* (ein helleres Licht auf der Stirn und, zarter, ein niedriges Band am Kiefer – der Umriss des Gesichts – mit den Andeutungen; Schleier, wo Haar fiele,
    ein warmes Licht als Mund und die Nase – eine schlanke Lichtsäule mit einem Stern auf der Spitze –
    nur im seltenen Moment). Im Fenster sieht man den Traum in großen Vorhängen, um eine Polarlicht-Korona –
    Strahlen strömen aus einer dunklen Scheibe mit dem Auge oder dem gefalteten Traum darin; die unmöglichen Figuren
    haben Kanten aus Licht. Feuer ist ein rotes Polarlicht, das vom Horizont aufsteigt; wo Klassisch ein Herz zeigt,
    steht eine kleine warme Nebensonne, wo es Sterne zeigt, glitzert Eisstaub, und im Schlaf verlöschen Lichtsäulen
    nacheinander, während Schnee sinkt. Gemessen wie oben (Prozessor vierfach gebremst): Dreamy Eyes etwa 25 Bilder pro
    Sekunde, ein Traum-Fenster 3 bei voller Auflösung (Klassisch im selben Lauf: 35 und 8) – die Fenster dieser Welt
    sind bisher die teuersten und darauf angewiesen, dass die Seite auf einem schwachen Gerät ihre Auflösung senkt.
    **Auf einem schwachen Gerät zeichnet Aurora außerdem leichter** – nur dort; ein Gerät, das mitkommt, sieht genau
    das hier beschriebene Bild: Sobald eine Seite ihre Details gesenkt hat, weil das Gerät nicht mitkommt, stehen die Strahlen
    weiter auseinander, Lichtlinien verlieren ihren breiten, zarten Schein, die Korona eines Fensters wird klein und
    nur ein paar Mal pro Sekunde gemalt und als ein Stück aufgelegt, und auf der schwächsten Stufe stehen die Sterne
    still. Genauso gemessen, ein Fenster auf der Hälfte seiner Pixel gehalten (die schwächste Detailstufe): das dritte
    Auge 23 → 32 Bilder pro Sekunde und das Mandala 23 → 39 bei vierfach gebremstem Prozessor, 15 → 23 und 15 → 25
    bei sechsfach gebremstem (das Augenpaar 33 → 40 und 21 → 25, eine unmögliche Figur 36 → 45 und 23 → 28); Dreamy
    Eyes bleiben, wo sie waren (29 → 29 und 21 → 23) – dort kostet die Seite selbst, nicht die Welt.
  - **Rauch & Wachstum** (#228) – Rauch und Flechten: Formen entstehen und vergehen. Rauch steigt auf, kräuselt sich,
    wird dünner und ist fort; Flechten wachsen – eine Kruste feiner Verzweigungen, die sich von einem Punkt ausbreitet,
    an ihren Spitzen kleine leuchtende Becher – und vergehen wieder. Gedämpftes Blaugrau, Flechtengrün, Ocker und ein
    warmes Glutlicht. Rauch besteht aus weichen Schwaden, die eine Linie entlangziehen und dabei anschwellen; Wachstum
    ist eine verzweigte Kruste, die sich zeichnet, während sie wächst. Das Auge ist eine Höhlung im Rauch: Rauch liegt
    an beiden Lidern, feine Verzweigungen wachsen als Wimpern aus dem Oberlid, ein Ring aus Wachstum steht um die Iris;
    die Braue ist ein kurzer Rauchschleier mit einem Zweig darüber. Um die Augen: eine kleine Rauchbank, eine
    Flechtenrosette, die herauswächst, ein Rauchring mit einer Rosette darin, ein Gewächs, das aus einer Kruste
    aufsteigt, ein vorbeiziehender Rauchring, aufsteigende Sporen, ein langes Rauchband. Die Lichtgesichter heißen
    *mist*, *lichen* und *incense* (ein Zeichen auf der Stirn – ein kleiner Rauchring, eine Rosette mit warmem Becher,
    ein Räucherfaden – und, zarter, Rauch oder Wachstum an der Kieferlinie – der Umriss des Gesichts – mit den
    Andeutungen; Rauch, Wachstum oder Fäden, wo Haar fiele, ein warmer Rauch als Mund und die Nase – ein feiner
    Rauchfaden den Rücken hinab mit einem kleinen Becher auf der Spitze – nur im seltenen Moment). Im Fenster scheint
    der Traum durch ziehende Rauchbänke, das dritte Auge und das Mandala sitzen in einem Kranz aus Wachstum, die
    unmöglichen Figuren haben Lichtkanten, an deren Ecken es wächst und an manchen Rauch aufsteigt, und ein warmer
    Becher steigt die Treppe hinauf. Feuer schwelt: ein warmes Glühen am Boden, dichter Rauch, wo die Flamme ist. Wo
    Klassisch ein Herz zeigt, ist ein kleiner warmer Flechtenbecher, wo es Sterne zeigt, glitzern Sporen, und Schlaf
    sind dünne Räucherfäden, die sich aufkräuseln. Alles sind gestempelte Schwaden und gezogene Linien – keine
    Unschärfe, kein Filter, nichts wird beim Zeichnen pro Pixel gerechnet; auf einem schwachen Gerät stehen die Schwaden
    weiter auseinander und Linien verlieren ihren breiten, zarten Schein. Gemessen als ein Bild nur der Szenen
    (Chromium ohne Grafikkarte, Prozessor vierfach gebremst): das Augenpaar mit seinen Lebewesen etwa 29 ms pro Bild
    (Aurora 33), ein Fenstermotiv 30–41 ms (Aurora 40–74); sechsfach gebremst 43 ms und 51–56 ms (Aurora 53 und
    60–110). Die echten Seiten kosten selbst noch etwas dazu; auf einem echten alten Handy wurde nichts gemessen.
  - **Fraktal** (#234) – selbstähnliche Formen, die scheinbar endlos weiterzoomen: die Ränder von Julia- und
    Mandelbrotmengen, Farne und Bäume, die sich wieder und wieder verzweigen, Spiralen aus Spiralen; die Farben kommen
    aus dem Traum. Die Iris ist eine Julia-Menge, die über dem Traum langsam ihre Form ändert; im Weiß des Auges zoomt
    die Mandelbrotmenge langsam in sich hinein, und ein Ring kleiner Spiralen dreht sich um die Iris; Wimpern sind
    Linien, die sich zweimal verzweigen, die Braue eine Reihe Spiralen, die von klein nach groß wachsen. Um die Augen:
    die Mandelbrotmenge treibt vorbei, eine Julia-Menge öffnet sich, Spiralen drehen sich, ein Baum wächst Ebene für
    Ebene, zwei Julia-Flügel schlagen, Cantor-Staub steigt auf, eine Koch-Linie zittert quer durch, ein Lichttropfen
    blüht dort, wo er landet, zu einer Julia-Menge auf. Die Lichtgesichter heißen *julia*, *fern* und *spiral* (ein
    Zeichen auf der Stirn – eine kleine Julia-Menge, ein Farnwedel, eine Spirale – und, zarter, Koch-Linien, kleine
    Bäume oder Spiralen an der Kieferlinie mit den Andeutungen; Julia-Mengen, Farne oder Spiralen, wo Haar fiele, und
    die Nase – eine Linie den Rücken hinab mit einer kleinen Spirale auf der Spitze – und der Mund nur im seltenen
    Moment). Im Fenster scheint der Traum durch einen endlosen Zoom der Mandelbrotmenge, das dritte Auge öffnet sich
    tief in so einem Zoom, das Mandala dreht sich in Spiralen aus Spiralen, die unmöglichen Figuren haben Kanten aus
    Koch-Linien, an deren Ecken kleine Bäume wachsen, und der warme Körper der Mandelbrotmenge steigt die Treppe
    hinauf. Feuer sind aufsteigende Flammenbäume, am höchsten, wo die Flamme ist. Wo Klassisch ein Herz zeigt, ist der
    herzförmige Körper der Mandelbrotmenge (eine Kardioide), wo es Sterne zeigt, glitzert Cantor-Staub, und Schlaf
    sind Spiralen, die in die Tiefe sinken. Beim Zeichnen wird nichts pro Pixel gerechnet: Die Mengen werden einmal
    als kleine Bilder gemacht (die Julia-Menge in 24 Schritten ihrer Veränderung, höchstens ein neuer Schritt pro Bild)
    und nur aufgelegt, gefärbt, gedreht und skaliert; ein Zoom ist dasselbe Bild in wachsenden Größen, jede Kopie
    verblasst, während sie wächst. Auf einem schwachen Gerät haben die Zooms weniger Kopien, die Bäume weniger Ebenen,
    und Linien verlieren ihren breiten, zarten Schein. Gemessen als ein Bild nur der Szenen, genauso wie bei Rauch &
    Wachstum (Prozessor vierfach gebremst): das Augenpaar etwa 6 ms, ein Fenstermotiv 4–12 ms – deutlich unter Aurora
    (36 ms und 42–83 ms im selben Lauf). Auf einem echten Handy wurde nichts gemessen.
  - **Yantra** (#227) – Rangoli und Kolam: die Farben von Pulver auf dem Boden (Safran, Zinnober, Magenta, Türkis,
    Blattgrün) mit Linien aus Gold und Reihen weißer Reismehl-Punkte; keine Götter, nur Muster (vor öffentlichem
    Einsatz von jemandem mit Kenntnis der Tradition prüfen lassen). Das Auge hat ein dünnes goldenes Lid mit
    Kajal-Schwung, einen Ring aus Blütenblättern um die Iris, goldene Ringe darin und feine goldene Wimpern mit einem
    farbigen Punkt an jeder Spitze; die Braue ist ein goldener Bogen mit Reismehl-Punkten. Um die Augen: ein Lotus, der
    sich öffnet, ein kleines sich drehendes Rangoli, eine Ranke mit Paisley-Blättern, ein schwimmendes Paisley,
    aufsteigende Ringelblumen, eine schwingende Girlande. Die Lichtgesichter heißen *lotus*, *kolam* und *paisley* (ein
    kleiner Lotus, ein Kolam aus Punkten oder zwei Paisleys auf der Stirn und, zarter, der Kiefer als goldene Linie mit
    Punkten mit den Andeutungen; ein Bogen aus Blütenblättern, Punktreihen oder Paisleys, wo Haar fiele, ein
    geschlossener Mund und die Nase – zwei feine goldene Linien und ein Punkt – nur im seltenen Moment). Im Fenster sitzt
    das dritte Auge in der Mitte eines Yantra (ein Quadrat mit vier Toren, Ringe aus Blütenblättern, Dreiecke nach oben
    und unten), das Mandala ist der Traum in einem Kreis zwischen Ringen aus Blütenblättern, die unmöglichen Figuren
    haben goldene Kanten, und auf der Treppe läuft eine Lampenflamme; Yantra und Mandala atmen mit der Musik. Die Nacht
    hinter den Augen sind treibende Lotusblüten, ein großes Rangoli oder ein Kolam; Feuer ist eine Reihe von Lampen; die
    Trance sind Ringe aus Blütenblättern, die in ein aufrecht stehendes Auge fließen. Wo Klassisch ein Herz zeigt, steht
    eine Lotusknospe, wo es Sterne zeigt, öffnen sich kleine Blüten, im Schlaf steigen Ringe aus Reismehl-Punkten auf.
  - **Unmögliche Geometrie** (#300) – ein Druck in drei Farben (Cyan, Magenta, Gelb) und Weiß auf Schwarz, jede Form
    hart und mit dem Lineal gezogen: unmögliche Figuren (das Penrose-Dreieck, die endlose Treppe, der Würfel, dessen
    Ecke nach innen und außen kippt) und die Täuschungen der Op-Art (feine Ringe übereinander, bis sie flimmern –
    Moiré –, Reihen von Kacheln, die schief wirken, obwohl sie gerade liegen – die Café-Wand –, Tunnel aus Quadraten).
    Das Auge ist mit dem Lineal gezeichnet, die Iris von einem Würfel gerahmt, der auf seiner Ecke steht, Moiré-Ringe
    über dem Traum darin, Wimpern in den drei Farben; die Braue ist ein geknickter Balken aus drei Linien. Um die Augen:
    Quadrate, die sich auffalten, ein wachsender Pythagoras-Baum, ein taumelnder Tesserakt, ein Band, das sich durch
    sich selbst dreht, aufsteigende Sechsecke, treibende kleine Würfel. Die Lichtgesichter heißen *tribar*, *necker* und
    *cafe* (ein kleines Penrose-Dreieck, ein kippender Drahtwürfel oder eine Café-Wand-Raute auf der Stirn und, zarter,
    der Kiefer als gerade Stücke mit Quadraten an den Gelenken mit den Andeutungen; Treppen, Linien oder Kachelreihen, wo
    Haar fiele, ein flacher geschlossener Mund und die Nase – zwei gerade Linien und eine kleine Raute – nur im seltenen
    Moment). Im Fenster sind die unmöglichen Figuren der Traum in drei Farben mit gezogenen Kanten (auf der endlosen
    Treppe läuft ein kleiner Würfel), das dritte Auge sitzt in einem Würfel auf seiner Ecke zwischen Moiré-Ringen, das
    Mandala ist der Traum in einem Sechseck zwischen sich drehenden Dreiecken. Die Nacht hinter den Augen sind treibende
    Würfel, Moiré oder eine Café-Wand; Feuer sind flackernde Säulen aus Dreiecken; die Trance ein Tunnel aus Quadraten
    mit einem aufrecht stehenden Rautenauge. Wo Klassisch ein Herz zeigt, steht ein Penrose-Dreieck, wo es Sterne zeigt,
    blitzen Quadrate, im Schlaf steigen Quadrate auf.
  - **Zauberpilze** (#301) – ein leuchtender Waldboden, in Trance gesehen: Pilzhüte mit Punkten und Lamellen, Fäden aus
    Myzel, Sporenwolken; Umrisse atmen und wabern, Ringe breiten sich aus, Farben laufen in Neon durch den Regenbogen
    (Magenta, Violett, Grün, Orange). Nur die Bildwelt, nichts vom Konsum. Das Auge hat ein waberndes Regenbogen-Lid,
    um die Iris die Lamellen eines Pilzhuts von unten, Wellen über dem Traum darin und Wimpern aus Myzel mit einer Spore
    an jeder Spitze; die Braue ist eine wabernde Regenbogenlinie. Um die Augen: aufsprießende Pilze, ein Hexenring, sich
    ausbreitendes Myzel, ein Hut, der wie eine Qualle schwebt, aufsteigende Sporen, eine Regenbogenwelle. Die
    Lichtgesichter heißen *amanita*, *mycel* und *ripple* (ein gepunkteter Hut, ein Knoten aus Fäden oder
    Regenbogenwellen auf der Stirn und, zarter, der Kiefer als wabernde Regenbogenlinie mit Sporen mit den Andeutungen;
    Pilze, Myzel oder Regenbogenbänder, wo Haar fiele, ein geschlossener Mund und die Nase – zwei wabernde Linien und
    eine Spore – nur im seltenen Moment). Im Fenster schaut das dritte Auge aus den Lamellen eines großen Huts, das
    Mandala ist der Traum in einem atmenden Kreis zwischen Regenbogenwellen und einem Hexenring, die unmöglichen Figuren
    laufen durch den Regenbogen, und auf der Treppe läuft ein kleiner Pilz. Die Nacht hinter den Augen sind aufsteigende
    große Pilze, Wellen oder die Punkte eines Huts; Feuer sind Farbzungen; die Trance sind Wellen, die in ein aufrecht
    stehendes Auge mit Regenbogenrand fließen. Wo Klassisch ein Herz zeigt, steht ein kleiner gepunkteter Hut, wo es
    Sterne zeigt, platzen Sporen, im Schlaf steigen kleine Hüte auf. Um „Du im Traum“ gibt es kein reines Grün (ein
    Handy könnte es für den Raum hinter der Person halten).
  - **Organisch** (#322) – Wachsendes in Neon auf Schwarz, wie in Trance gesehen: Farne, die sich aufrollen und
    wachsen, Blüten, die sich öffnen, Zellen, die sich teilen, Bäume, Blätter und ihre Adern, die atmen,
    Turing-Muster (die Streifen, die Reaktion und Diffusion hinterlassen), die wachsen und fließen, Korallen, die sich
    verzweigen, Samenkapseln, die sich öffnen. Das Auge sitzt in einer Blüte, deren Blätter sich mit seinem Atem ein
    wenig öffnen und schließen, über dem Traum in der Iris liegt der Doppelring eines Zellkerns, die Pupille ist eine
    atmende Knospe; die Wimpern sind kleine Farnspitzen, am Ende noch eingerollt, die Braue ist ein Farnwedel. Um die
    Augen: eine Blüte, die sich öffnet, neben einer Zelle, die sich teilt, ein Farn von oben, der sich rundum aufrollt,
    ein Baum mit Blättern oder eine Koralle mit sich öffnenden Polypen, eine schwebende Samenkapsel, die aufspringt,
    aufsteigende Pollen, ein Wedel, der sich entrollt, Blätter, die ein Auge umkreisen, ein Tropfen, aus dem ein Keim
    wächst. Die Lichtgesichter heißen *bloom*, *fern* und *leaf* (eine Blüte, eine Farnspitze oder ein Blatt mit Adern
    auf der Stirn und, zarter, der Kiefer als Stängel mit Knospen mit den Andeutungen; Blüten, Wedel oder Adern und
    Blätter, wo Haar fiele, ein geschlossener Mund und die Nase – zwei Linien und eine Knospe – nur im seltenen Moment).
    Im Fenster schaut das dritte Auge aus einer großen Blüte mit Farnen ringsum, das Mandala ist der Traum in einer
    atmenden Zelle in einem Kranz aus Blättern, Farnspitzen und Blüten, die unmöglichen Figuren tragen Knospen an den
    Ecken, und eine Zelle kriecht die Treppe hinauf. Die Nacht hinter den Augen sind große Zellen, die sich teilen, ein
    wachsendes Turing-Muster oder die Adern eines großen Blatts; der Himmel eines Fensters ist ein Turing-Muster mit
    Blättern; Feuer sind Zungen aus lebendiger Masse mit Pollen; die Trance sind Zellwände, die in ein aufrecht
    stehendes Auge mit Farnspitzen fließen. Wo Klassisch ein Herz zeigt, teilt sich eine Zelle, wo es Sterne zeigt,
    öffnen sich kleine Blüten, im Schlaf steigen Knospen auf. Um „Du im Traum“ gibt es kein reines Grün. Auf einem
    schwachen Gerät zeichnet die Welt weniger Punkte entlang jeder Kurve, weniger Blütenblätter, Fiedern und Adern und
    ein gröberes Turing-Muster, und wieder alles, sobald das Gerät mithält (`tests/js/worlds.test.mjs`).
- **Stilwelten überblenden (#224):** Zwei Stilwelten können gleichzeitig zu sehen sein, eine blendet in die andere über
  – dieselbe Szene wird in beiden gezeichnet und addiert, wie eine Doppelbelichtung: Augen, Lichtgesichter und das
  Motiv eines Fensters liegen genau übereinander. Die Überblendung hat eine erste Welt, eine zweite und wie weit das
  Bild auf dem Weg dazwischen ist (0 % ganz die erste, 100 % ganz die zweite; dazwischen bleiben beide gemischt,
  solange es dort gelassen wird). Die **Welten-Drift** bewegt sie von selbst, ein MIDI-Regler kann sie von Hand drehen (Regler-Ziel
  „Stilwelten: Überblendung“); die Taste „nächste Stilwelt“ schaltet zur Welt nach derjenigen, die gerade am meisten
  zu sehen ist, und zeigt sie ganz. Eine andere Welt zu wählen ist nie ein harter Schnitt: Sie kommt in einer kurzen
  Überblendung (etwa anderthalb Sekunden). **Ein Gesicht aus Licht wird nie gemischt:** Während zwei Welten gezeichnet
  werden, zeichnet eine von ihnen das Gesicht – die, die am meisten zu sehen ist; übernimmt die andere, blendet das
  Gesicht erst ganz aus, und erst dann blendet das Gesicht der anderen Welt ein (siehe „Meist nur die Augen“).
  - **Das Weltenband – so steuerst du das alles:** im Bedienfeld (unter „Trance: …“) und in Dream Control (Karte
    „👀 Dreamy Eyes“) dieselbe kleine Karte, **Stilwelt**:
    - **Eine Reihe kleiner Bilder, eines pro Welt** – jedes von der Welt selbst gezeichnet (ihr Auge), darunter ihr
      Name. Die Welt, die zu sehen ist, hat einen Ring, die, mit der gerade gemischt wird, einen gestrichelten.
      **Tippe auf ein Bild**, um zu dieser Welt überzublenden (die kurze Überblendung oben); das Wandern wartet dann
      drei Minuten. Mit der Tastatur: mit Tab in die Reihe, die Pfeiltasten gehen von Bild zu Bild, Leertaste oder
      Enter wählt.
    - **Ein Balken darunter, beschriftet „erste Welt → zweite Welt“:** wie weit die Überblendung ist – und ein
      Regler: **Zieh ihn** (Finger oder Maus; ein Tippen auf den Balken setzt die Mischung dorthin), um die beiden
      Welten von Hand zu mischen, live. Die Mischung bleibt, wo du sie lässt: Das Wandern wartet drei Minuten, wie nach
      dem Tippen auf ein Bild (ist es aus, bleibt sie dauerhaft). Mit der Tastatur: mit Tab auf den Balken, die
      Pfeiltasten bewegen ihn um 2 %, Bild auf und Bild ab um 10 %, Pos1 und Ende gehen ganz zu einer der beiden
      Welten; ein Screenreader hört ihn als „30 % Aurora“. Die Drift und der MIDI-Regler bewegen den Balken ebenfalls.
    - **Der Schalter „Von selbst durch die Welten wandern“** schaltet die Drift ein und aus, drei Knöpfe stellen ihr
      Tempo: **langsam**, **ruhig**, **lebhaft**. Aus sind die drei grau; wieder an hat die Drift das Tempo, das sie
      zuletzt hatte.
    - **Eine Zeile, die sagt, was gerade passiert:** „gerade: Klassisch → Biolumineszenz · 32 %“, während eine Welt in
      die nächste übergeht; „gerade: Klassisch · nächste Welt in 0:40“, während eine Welt allein bleibt (es zählt
      herunter); „Biolumineszenz gewählt · Wandern pausiert noch 2:40“ nach einem Tippen oder einer MIDI-Taste, „Mischung von
      Hand · Wandern pausiert noch 2:40“, nachdem du den Balken gezogen oder mit einem MIDI-Regler eine Mischung aus
      zwei Welten eingestellt hast; „Klassisch · Wandern aus“; und „Wandern ruht, solange keine Dreamy Eyes und kein Traum-Fenster an
      sind“ – die Drift läuft nur, solange jemand sie sehen kann.
    - Eine Welt, die Dream später bekommt, erscheint von selbst in der Reihe. Grenzen: Die Bilder werden einmal beim
      Öffnen der Seite gezeichnet (sie bewegen sich nicht und zeigen einen erfundenen Traum in der Iris); während du
      ziehst, hört Dream die Mischung etwa 15-mal pro Sekunde, und alte Handys – die immer nur eine Welt zeigen –
      wechseln, wenn der Balken seine Mitte überquert.
  - **Welten-Drift – in einem neuen Dream an:** Dream wandert von selbst von Welt zu Welt, durch alle in der
    Reihenfolge der Liste und wieder von vorn. Jede Welt bleibt eine Weile allein, dann kommt langsam die nächste:
    *langsam* (alle fünf Minuten eine Welt), *ruhig* (alle zwei Minuten – die Voreinstellung), *lebhaft* (alle 45
    Sekunden) oder *aus*. Der Balken der Überblendung bewegt sich sichtbar mit. Ein Griff an die Welten – ein Tippen auf
    eine Welt im Bedienfeld oder in Dream Control (auch auf die, die gerade zu sehen ist), ein Ziehen am Balken der Überblendung, ein MIDI-Regler oder eine
    MIDI-Taste – lässt die Drift drei Minuten warten; dann geht sie von dort weiter, wo die Mischung stehen blieb. Soll eine Welt oder eine
    Mischung dauerhaft bleiben, schalte das Wandern aus. Die Drift ruht, solange weder Dreamy Eyes noch ein
    Traum-Fenster verbunden sind. „Reset“ lässt all das, wie es ist (es gilt dem, was das KI-Bild formt).
  - **Alte Handys:** Zwei Welten in jedem Bild zu zeichnen kostet etwa die doppelte Zeit. Ein Gerät, das nicht
    mitkommt, zeigt deshalb nie eine Dauer-Mischung: Es zeigt die nähere der beiden Welten und wechselt mit einer
    kurzen Überblendung, sobald der Regler deutlich über die Mitte ist; die schwächsten Geräte (die schon mit den
    wenigsten Details zeichnen) gehen stattdessen durch Schwarz, zeichnen also nie zwei Bilder für eines. Das
    entscheidet jede Seite selbst an ihrer Bildrate (zwei Welten drei Sekunden lang unter etwa 33 Bildern pro Sekunde:
    ab dann eine Welt; nach anderthalb Minuten versucht sie das Mischen wieder und wartet jedes Mal länger, wenn es
    nicht hält). Dieselbe Überblendung kann also auf einem neuen und einem alten Gerät verschieden aussehen: hier ein
    langsames Ineinanderfließen, dort ein Wechsel der Welt. Um eine Art auf jedem Gerät anzusehen, häng
    `?blend=mix`, `?blend=fade` oder `?blend=dip` an die Adresse der Dreamy Eyes oder eines Traum-Fensters.
  - **Gemessen** (die echten Seiten in einem Chromium ohne Fenster, Prozessor vierfach gebremst, wie bei den Welten
    oben): Mit einer Welt zeichnen die Dreamy Eyes 34 Bilder pro Sekunde in Klassisch und 23 in Kupferstich oder
    Aurora, mit einer Dauer-Mischung zweier Welten 10–11; ein Traum-Fenster zeichnet bei voller Auflösung 8, 6 und 3
    mit einer Welt und 2–3,5 mit zweien. Eine Mischung kostet etwas mehr als beide Welten zusammen. Sich selbst
    überlassen (Prozessor sechsfach gebremst), gingen Augen und Fenster binnen weniger Sekunden zu einer Welt über.
    Auf einem echten alten Handy wurde nichts gemessen.
  - Die Augen und die Fenster hören nur von den Welten (die Welt, die zweite, wie weit die Überblendung ist); mit
    ihren Codes lässt sich nichts davon setzen, und ein Gast kann es auch nicht.
- **Weibliche Augen:** eine Mandelform mit leicht angehobenem äußerem Augenwinkel, ein zarter rosé-violetter Lidschatten
  mit etwas Schimmer, ein Lidstrich mit kleinem Flügel, volle Wimpern, die zum äußeren Winkel hin länger und geschwungener
  werden (unten ein paar feine). **Die Brauen kommen nur mit den Andeutungen** (siehe oben) und zeigen dann ein Gefühl: Staunen (jemand ganz
  nah, Aufwachen, ein Traum, der wild wird), Freude (jemand lächelt sie an), Traurigkeit (mit der Lichtträne), Zweifel (eine
  hoch, eine flach, beim Schielen), ein grimmiger Blick (selten, in einem dunklen, wilden Traum) oder Neugier – dann
  verblassen sie wieder. **Ihr Look wechselt
  sanft** etwa jede Minute: Rosé, Smoky (grau mit langem Flügel), Golden (mit Glitzer), Nymphe (türkis, lange Wimpern)
  oder Puppe (ohne Flügel, sehr lange Wimpern, runde Brauen).
- **Hinter den Augen scheint der Traum durch die Nacht** – durch treibende Wolken, eine riesige atmende Spirale aus
  weichen Lichtern oder eine kaleidoskopische Blume aus Ringen; die Masken wechseln alle ein, zwei Minuten (hochkant etwas ruhiger), der Traum
  dahinter zoomt und wandert langsam, etwas heller als auf der Bühne. Alle zwei bis vier Minuten öffnet sich für 6–10
  Sekunden ein **Traumfenster**: Die Nacht geht weit auf und der Traum ist deutlich hinter den Augen zu sehen, dann zieht er
  sich weich wieder hinter die Masken zurück. Direkt hinter den Augen bleibt es dunkler, damit sie
  klar bleiben.
- **Gesichter aus Licht, nur angedeutet:** Mit den Andeutungen erscheint um die Augen ein Gesicht aus Licht, jedes Mal
  ein anderes, und die Augen werden seine Augen – zuerst sein Zeichen und, zarter, sein Umriss: das Strahlendiadem der Göttin, die Ohren der
  Katze, die Schlangen über Medusas Stirn, die Muschelkrone der Meerjungfrau, die Blätterkrone des Waldgeists mit dem
  Blatt auf der Stirn und leuchtenden Sporen, die Sichel der Mondpriesterin. In den seltenen Momenten kommen Haar
  und ein geschlossener Mund deutlich dazu, und der Umriss wird kräftiger (wallendes Haar, zuckende Schnurrhaare, sich windende Schlangen, Haar
  wie Seetang, Ranken, ein Schleier und lange Ohrringe) – und die Nasenlinie der Göttin, das Näschen der Katze. Der
  Traum füllt die Linien. **Ein Gesicht ist nie gestaucht:** Es hat eine einzige Größe, die der Augen, hochkant wie
  quer; auf einem breiten, niedrigen Bildschirm laufen Kinn und Haarenden über den Rand, statt ins Bild gedrückt zu
  werden.
- **Du im Traum:** Wer davorsteht, spiegelt sich in der Iris – schwach die ganze Zeit, und alle zwei, drei Minuten für
  ein paar Sekunden ganz deutlich, wie in echten Augen: dann ist es die Person allein, vom Raum freigestellt (auf dem
  Handy) und am Rand weich auslaufend, das Gesicht so, wie die Kamera es sieht, und dahinter träumt die Iris weiter. Ab und zu (alle vier bis acht
  Minuten, nur solange jemand da ist) erscheint die Person als **Moment**: zuerst in den beiden Pupillen, wie durch sie
  hindurch gesehen, dann öffnen sich die Fenster und sie steht für 3–4 Sekunden in einer weichen Wolke in der
  Bildmitte, etwas kleiner und leichter als ein gemaltes Gesicht – **wie im Traum gesehen, nicht wie ein Foto** (#229):
  Das ganze Bild wabert leicht wie durch Wasser oder Hitzeflimmern (das Gesicht schwächer als das Drumherum), die
  Person hat keine Kontur, sondern **verläuft in Nebel**, mit einem zarten Farbsaum in den Farben des Traums, und sie
  kommt weich und verschwommen. **In der Mitte des Moments ist das Gesicht etwa eine Sekunde lang klar – das echte
  Kamerabild, man erkennt sich** –, dann verschwimmt es wieder. Drumherum ist der Traum: das Traumbild statt des
  Raums, ein weiches Leuchten, Glühwürmchen, und manchmal ein Kranz aus Blüten, ein Mandala hinter dem Kopf oder
  Nebelschleier. Danach blendet das Bild nicht einfach aus: In zwei, drei Sekunden **löst es sich von außen nach
  innen in den Traum auf** – seine Stücke ziehen sich zu treibenden Schlieren und hinterlassen Funken, das Gesicht
  zuletzt, die Glühwürmchen fliegen fort, und am Ende verweht der Nebel, der übrig ist –, während die Augen
  zurückkehren (insgesamt etwa 9 Sekunden). Auf einem schwachen Handy wird das Bild kleiner gezeichnet und wabert in
  gröberen Streifen; es bleibt flüssig. **Wer gerade kommt** (nachdem eine Weile niemand da war), wird sofort begrüßt – ganz deutlich in der
  Iris oder mit diesem Moment, im Wechsel.
  **Was mit dem Kamerabild passiert:** All das zeichnet das Handy selbst, aus der Live-Kamera und einer dort
  gefundenen Maske der Person (Selfie-Segmentierung, etwa 250 KB); dafür wird kein Bild und kein Wort darüber, wer
  davorsteht, gesendet, und nichts wird aufbewahrt. Auch der Traum-Look ist gezeichnet, nicht berechnet: einfaches
  Zeichnen auf dem Handy (Streifen, leicht versetzt; eine kleine Kopie, groß gezogen, für die Weichheit), kein Modell
  und keine KI. Die KI malt Menschen **nicht** um: Das Traum-Porträt, das der Mac
  früher aus dem Kamerabild der Augen gemalt hat, gibt es nicht mehr (und `DREAM_YOU_EVERY` auch nicht) – der Mac malt
  nur noch die Fantasie-Gesichter unten, aus Worten. Das Einzige, was das Handy verlässt, ist das, wofür Dreamy Eyes da
  sind: die Frontkamera, die du dem Traum leihst (unten, „Immer nur eine Kamera“), unverändert an die Bühne
  weitergereicht und nirgends aufbewahrt; Tests sichern beides ab.
- **Ab und zu spiegeln sie dich:** Für einige Sekunden, alle zwei, drei Minuten, wenn jemand davorsteht, ahmen die Augen
  dessen Ausdruck nach – Blinzeln oder Zwinkern (das passende Auge), Zusammenkneifen, weit aufgerissene Augen, gehobene
  oder gesenkte Brauen –, dann gehen sie wieder ihre eigenen Wege.
- **Deine Silhouette als Maske:** Ab und zu, nur wenn jemand da ist, scheint der Traum durch die Umrisse der Person
  davor (Selfie-Segmentierung auf dem Handy, etwa 250 KB, nichts wird gesendet oder gespeichert).
- **Dreamy liebt Feuer ❤️‍🔥 (#162, #218, #233):** Sieht die Kamera Flammen, sind die Augen verzaubert. Was als Flamme zählt, ist
  streng, damit ein warmes Zimmer kein Feuer ist: sehr helles, sattes Orange bis Gelb (nah an der Regel von #162) mit
  einem Kern, so hell, wie die Kamera es zeigen kann, das **flackert wie eine Flamme** – Größe und Form ändern sich
  beide ständig und unregelmäßig, bei einer größeren Flamme auch ihr Umriss (höher, breiter, geneigt) –, und das fast
  eine Sekunde lang (etwa 0,85 s), bevor die Augen es glauben. Erkannt auf
  dem Handy, etwa 15-mal pro Sekunde. Kein Feuer sind: eine ruhige orange Lampe, eine Lampe, während das Handy berührt
  oder getragen wird, eine Lampe, die gedimmt wird, warme Wände und ein schummriges warmes Zimmer in einer rauschenden
  Kamera, die Kamera, die ihre Belichtung sucht, warme LEDs, die mit dem Verschluss der Kamera pulsieren (sie werden
  gleichmäßig heller und dunkler und behalten ihre Form), ein Bildschirm mit warmen bewegten Bildern, ein Gesicht oder
  eine Hand in warmem Licht, auch wenn sie sich bewegt oder winkt (ihr Licht geht gleichmäßig auf und ab), ein warmes
  Licht, das mit der Musik pulsiert, und eine Lampe, die in einem Handy in der Hand leicht flackert (beide behalten ihren
  Umriss), und eine Wand in warmem Zimmerlicht, vor der sich jemand bewegt (der Kopf reißt ihr Licht auseinander und fügt
  es wieder zusammen, und eine Wand ist größer als jede Flamme: warmes Licht über mehr als ein Viertel des Bildes ist eine
  Wand). Eine Kerze, die vor so einer Wand gehalten wird, wird erkannt. Eine kleine Flamme zählt nur, wenn sie geschwungen wird (Poi); eine kleine Flamme, die weit
  weg steht, oder eine Flamme, die gar nicht flackert, ist nicht mehr als eine Lampe.
  **Sehen, was die Augen im eigenen Raum für Feuer halten:** Dreamy Eyes mit `?debug` am Ende der Adresse öffnen (nach
  einem vorhandenen `?…`: `&debug`). Eine Ecke zeigt dann die Kamera-Probe in Grau, warmes Licht in Gelb (sein heller
  Kern weiß) und das, was als Feuer zählt, in Rot, daneben die Zahlen: wie sicher sie sind (Feuer ab 0,70), die Stärke
  und für den lebhaftesten Fleck seine Größe, den Anteil seines Kerns und seine Sprünge (Feuer über 4,1).
  - **Sie folgen dem Feuer sofort.** Der Blick geht dorthin, wo die Flamme im Bild ist (innerhalb von etwa einer
    Zehntelsekunde), und bleibt an ihr, wenn sie sich bewegt. Alles folgt stufenlos seiner **Stärke**: wie weit sie sich
    öffnen, wie hoch die Flammen am unteren Bildrand stehen (am höchsten auf der Seite der Flamme), wie viel Glut
    aufsteigt, wie tief sie erröten. **Flammt es auf** (oder fängt es Feuer), weiten sich die Pupillen, ein Funkenregen
    fliegt aus der Richtung der Flamme herein und die Nacht glüht kurz auf. **Flaut es ab**, werden sie ruhig: Die Lider
    sinken, Flammen und Glut werden weniger; ist es weg (1,5 s lang keines), ein Moment der Sehnsucht – dann geht es
    weiter wie zuvor.
  - **Ihre Stimmung wechselt alle 10–20 s** bei viel Feuer oder einer tanzenden Flamme – eine einzelne Kerze nehmen sie
    sanfter (bis 20–40 s je Stimmung, nur wenige Funken) –, nie zweimal dieselbe hintereinander: **gebannt** (weit offen, eine
    hypnotische Pupille – siehe unten), **verspielt** (Sternpupillen, ein Zwinkern mal mit dem einen, mal mit dem
    anderen Auge, von dem Funken fliegen), **träumerisch** (halb geschlossen, Glut treibt in der Iris, der Blick gleitet
    der Flamme nach), **verliebt** (glühende Herz-Pupillen, die schlagen, kleine brennende Herzen, das tiefste Erröten)
    und ab und zu der **Feuergeist**: Solange das Feuer da ist, malt der Mac sie neu (höchstens einmal pro Minute, wie
    bisher), und sie kommt brennend durch die Pupillen; jedes andere gemalte Gesicht ist so lange von Flammen und Glut
    umgeben.
  - **Sie gewöhnen sich daran.** Ein Feuer, das nur weiterbrennt, wird nach etwa 30 s zum Hintergrund (über die letzten
    8 s ausklingend): niedrige Flammen, etwas Glut, Glut in der Iris – und die Augen schauen wieder umher, zu Menschen,
    haben ihre Launen und ihren Besuch. Aufflammen oder eine Flamme, die wandert (Poi), macht alles sofort wieder neu,
    mit der nächsten Stimmung, für 6 s, bevor es wieder ausklingt; ein Feuer, das sich immer bewegt, wird nie zum
    Hintergrund. Neben einem Feuer schläft niemand ein.
  - Nichts davon verlangt mehr vom Mac: Das Handy findet das Feuer selbst in einer 96 × 72 großen Probe seiner Kamera
    (etwa eine Millisekunde je Blick bei vierfach gebremstem Prozessor), und gezeichnet werden nur ein paar Punkte mehr.
- **Selten eine Trance – das dritte Auge 👁 (#172):** Wenn vieles zugleich intensiv ist – der Traum viel bewegter als
  sonst und jemand schaut die Augen eine Weile an oder war kürzlich zu sehen (oder Feuer, Spiegeln, das Traumfenster,
  Streicheln) – oder der Traum bleibt einfach etwa 8 s so bewegt (im Dunkeln sieht die Kamera vielleicht niemanden) – und höchstens etwa alle 12
  Minuten (ab und zu auch ohne Anlass): Die beiden Augen werden ruhig und schließen sich, über ihnen öffnet sich ein
  leuchtendes drittes Auge mit einer Iris aus dem Traum, ringsum drehen sich Mandala-Ringe gegeneinander, ein Tunnel aus
  Ringen fliegt darauf zu, dann wird alles spiralförmig in seine Pupille gesogen und der Traum zeigt sich groß und klar
  durch sie hindurch; es schließt sich zu einem leuchtenden Punkt, der verglimmt, und die beiden öffnen sich wieder
  (etwa 18 s, nur auf dem Handy gezeichnet). In Dream Control auf der Karte „👀 Dreamy Eyes“: **👁 Trance jetzt** und
  wie oft sie von selbst kommen darf (nur von Hand, selten ≈ 25 min, ab und zu ≈ 12 min, oft ≈ 5 min; gemerkt in
  `~/.local/state/dream/eyes.json`); am Mac dasselbe im Bedienfeld unter „Ausgabe“ (Knopf, Auswahl, Taste **E**). Schon
  vorher ist das dritte Auge zu erahnen: Beim Streicheln zeigt es sich ab etwa 4,5 s schwach und öffnet sich einen Spalt,
  immer mehr – und ab und zu schimmert es auch so für einen Moment durch.
- **Berühre den Bildschirm:** Sie schauen auf deinen Finger und folgen ihm; unter ihm leuchtet ein weiches Licht, wo er
  aufsetzt, öffnet sich ein Lichtring, und eine Funkenspur folgt ihm; tippst du
  ein Auge an, zuckt es zu (drei schnelle Stupser, und sie schauen grimmig und schielen); streichelst du über den
  Bildschirm (egal wo), schließen sie sich halb und zufrieden, mit Herz-Pupillen – streichelst du weiter, wird es immer stärker: Sie
  erröten, kleine Herzen steigen auf, ein rosiger Schimmer und ein Schnurren, nach Streichelzeit – Erröten nach etwa
  2 s, Herzen etwa 3 s, Schimmer etwa 5 s, Schnurren etwa 6 s – und nach etwa 10 s Streicheln öffnet sich das dritte Auge (die Trance, siehe unten); hörst du auf, ebbt es ab; tippst du in die Nacht, erblüht dort ein Licht, ein
  Doppeltipp lässt sie funkeln; langes Drücken verwandelt die Iris in eine andere Welt; zwei Finger auseinander oder
  zusammen weiten oder verengen die Pupillen.
- **Ein organischer Rhythmus:** Ein Temperament, das sich über Minuten langsam wandelt – mal ruhig und verträumt, mal
  verspielt –, bestimmt, wie oft Launen, Gefühle, Masken und Erscheinungen kommen; nichts folgt einem festen Takt.
- **Ab und zu nimmt ein von der KI gemaltes Gesicht den Platz der Augen ein:** Solange Dreamy Eyes zuschauen und der
  Mac selbst rechnet, malt er etwa alle 50 Sekunden ein Gesicht – 24 Traumgesichter in gemischter Runde, etwa ein
  Drittel davon Männer: Göttin, Katze, Medusa, Mondgöttin, Dryade, Sirene, Feuergeist, Eiskönigin, Sternenfrau,
  Blütenfee, Orakel, Uhrwerk-Dame, Eulenfrau, Dame mit Maske, Polarlicht, Rabenhexe, Nebel-Frau sowie Sonnengott, Grüner
  Mann, Meereskönig, Sternenweiser, Faun, Traum-Pharao und Mondritter – in der Stimmung des
  aktuellen Traum-Prompts (ein einziger schneller KI-Schritt, etwa 0,4 s, der erste einige Sekunden; die Bühne merkt
  kaum etwas). Alle vier bis acht Minuten kommt eines davon durch die Pupillen: Es taucht in ihnen wie durch Nebel auf (weich, blass, verschleiert, ohne Rand), als sähe man
  hindurch, die beiden Fenster wachsen mit leuchtendem Rand, drehen sich ein wenig und öffnen sich zu einer **Traumwolke** – das
  Gesicht in weichen Bällchen, die treiben und ihre Form ändern, ringsum ein Schimmer in der Traumfarbe, dahinter weiter der
  Traum –, bleibt dort einige Sekunden, atmend, sich wiegend und leicht treibend – und schrumpft zurück in die Pupillen,
  und die Augen sind wieder da. **Das Gesicht lebt** (wie in den Traum-Fenstern, siehe „Lebendige Gesichter“ unten):
  Es blinzelt, zwinkert ab und zu, schaut deutlich zur Seite (die Lider gehen mit), hebt oder runzelt die Brauen,
  lächelt breit mit Mund und Wangen, dreht den Kopf und nickt – alle paar Sekunden ein neuer Ausdruck – und lächelt
  mit, solange die Augen gestreichelt werden. Dafür findet die Bühne auf dem Mac (Dream oder Dream Control
  dort offen) einmal pro gemaltem Gesicht, wo Augen, Brauen, Mund und Umriss sind, und Dream gibt diese Punkte an die
  Dreamy Eyes weiter; das Handy bewegt sie nur – es lädt dafür kein Modell, und der Mac malt nichts zusätzlich. Mit
  den Punkten liegen die Augen des gemalten Gesichts beim Aufgehen genau auf den Pupillen (in den Pupillen schaut es
  gerade heraus), und es bleibt fünf bis sieben Sekunden statt drei bis fünf. Ohne Punkte – keine Bühne auf dem Mac
  offen oder ein Bild, in dem kein Gesicht gefunden wird (eine Katze, eine Maske) – ist das Gesicht das Standbild von
  früher. Ein Handy, dem die Luft ausgeht, bewegt ein kleineres Bild des Gesichts seltener, und die schwächsten
  lassen den Kopf still. Die Bilder bleiben nur im Speicher und kommen nie in die Galerie; nur die Augen
  (und Dream Control) dürfen sie abholen. `DREAM_AIMASK_EVERY=…` in `~/.config/dream/dream.env` ändert, wie oft eines
  gemalt wird (Sekunden); `DREAM_AIMASK=0` schaltet die gemalten Gesichter ganz ab (auch kein Feuergeist:
  die Dreamy Eyes lassen den Mac dann nie ein Modell laden). Mit der Cloud-GPU gibt es keine gemalten Gesichter.
- **Die Pupillen verwandeln sich:** ein Katzenschlitz, solange das Katzengesicht aus Licht zu sehen ist, Herzen, wenn jemand weiter lächelt,
  Sterne, wenn sie staunen, eine drehende Spirale, wenn sie hypnotisieren (oder von einem Feuer gebannt sind). Etwa
  jedes vierte Mal (#218) ist es statt der Spirale ein weicher Schimmer, nie zweimal derselbe hintereinander: Lichter,
  die sich wie ein Mandala drehen, Lichter, die wie Schnee sinken, Ringe, die in die Tiefe sinken, oder ein langsamer
  Strudel – halb durchsichtig, in den Farben des Traums (am Feuer wie Glut), atmend im Takt der Musik (ohne Musik: mit
  dem Traum).
- **Die Iris ist eine Welt, die wechselt**, alle ein, zwei Minuten: der Traum selbst, der Traum als Kaleidoskop gefaltet,
  ein Wirbel aus dem Traum mit gegeneinander drehenden Ringen oder eine Spiralgalaxie in den Farben des Traums.
- **Launen ab und zu:** Sie zwinkern, schielen, rollen die Augen, hypnotisieren, weinen eine Träne aus Licht, die zu
  Sternen zerplatzt, oder funkeln. Lange niemand da und ein ruhiger Traum: Sie schlafen langsam ein, kleine z's steigen
  auf – wer kommt, weckt sie mit einem Schreck (Sternpupillen, Funkeln). Lebhafter Traum: öfter.
- **Um die Augen** entstehen Wölkchen, aufblühende Lichtspiralen, Mandalas, wachsende Fraktal-Bäume aus Licht,
  flatternde Licht-Motten, schillernde Blasen, Polarlicht-Bänder und kleine Monde, die ein Auge umkreisen – alles in den
  Farben des Traums, öfter, wenn der Traum lebhaft ist. Wird das Handy knapp, fallen sie zuerst weg (nie die Kamera);
  reicht das nicht, zeichnen die Augen mit weniger Pixeln (etwas weicher), bis es wieder mitkommt – schont Akku und Wärme.
- Das Gesichtsmodell (etwa 4 MB) holt der Mac einmal mit den anderen Bewegungsdateien und legt es in
  `~/.cache/dream/mediapipe` ab.
- **Einrichten:** Dream Control → Karte **„👀 Dreamy Eyes“** → „Code fürs Augen-Handy zeigen“ (oder am Mac: Bedienfeld →
  „Ausgabe“ → **👀 Dreamy Eyes**) → mit dem Augen-Handy scannen. Einmal auf diesem Handy: Dreams Zertifikat installieren (siehe „Dream Control über https und als App“) – der
  Browser gibt die Kamera nur über https heraus. **„Augen öffnen“** tippen (Vollbild, der Bildschirm bleibt an; mit `?debug` in der Adresse bleibt die Seite ein Fenster). Damit es
  dort bleibt: Android „Bildschirmfixierung“ (Einstellungen → Sicherheit → App anpinnen, dann den Browser über die
  App-Übersicht anpinnen), das Handy am Strom, in einer Halterung auf Augenhöhe.
- **Sein Code darf nur die Frontkamera leihen** und den Traum sehen – keine Einstellungen, keine Befehle, nichts, was Geld
  kostet; es erfährt nicht einmal den Prompt. Neben dem kleinen Bild des Traums bekommt es zwei Zahlen gesagt: die
  Master-Helligkeit und (#218) den Takt der Musik, einen Puls zwischen 0 und 1 – nie das, was die Bühne ihren
  Ausgabefenstern sagt (Effekte, Überblendungen, Prompts); die Vorschau eines Gasts hört keinen Takt. Von den gemalten Gesichtern bekommt es
  die Bilder und (#230), wo jedes Augen, Brauen, Mund und Umriss hat – sonst nichts. Der Schlüssel ist ein eigener (`~/.local/state/dream/eyes-token`), mit
  eigenem Cookie – die Augen auf dem eigenen Handy auszuprobieren, ersetzt also nie Dream Control.
- **Immer nur eine Kamera:** Die Bühne zeigt „👀 Live-Kamera: Dreamy Eyes“. In Dream Control sagt die Karte „Dieses Gerät“,
  wer die Kamera leiht, **■ Beenden** stoppt sie (die Augen sagen es und warten auf einen Tipp; das Bedienfeld hat dasselbe
  **■ Beenden** unter der Kamera-Wahl), und die eigene
  Live-Kamera zu starten, übernimmt. Die Bühne geht dann zurück zum Traum, nie von selbst auf die Kamera des Macs.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Traum-Fenster – alte Handys und Tablets als Fenster zum Traum

<p align="center"><img src="docs/images/windows.webp" alt="Sechs Traum-Fenster, durch jedes wabert der Traum als Wolken: ein großes Auge, ein gemaltes Gesicht, ein Penrose-Dreieck, die endlose Treppe, das dritte Auge in seinem Dreieck und ein Mandala" width="840"></p>

Beliebig viele alte Handys und Tablets im Raum werden zu Fenstern in den Traum. Nichts zuzuordnen, keine Rollen: Jedes
Fenster zeigt **ein großes, lebendiges Motiv**, der Traum umwabert es als Wolken, und ab und zu wandert ein Motiv von
einem Gerät zum anderen.

- **Ein großes Motiv pro Fenster:**
  - ein **großes Auge** – genau das Auge der Dreamy Eyes: Iris-Fasern, Lider, Wimpern und eine Braue nur mit den
    Andeutungen (#220: alle ein, zwei Minuten, nach Dreams Uhr – beide Augen eines Paars heben ihre gemeinsam). Es schaut umher, blinzelt, seine Pupille weitet sich im dunklen Traum und mit dem Takt, und seine Iris ist
    der Traum – pur, zum Kaleidoskop gefaltet, als Tunnel oder als Galaxie; selten (etwa jedes zehnte Mal, alle 47 s) hypnotisiert seine
    Pupille für ein paar Sekunden (#218: die Spirale oder einer der weichen Schimmer reihum, atmend im Takt – in beiden
    Fenstern eines Paars dieselbe);
  - ein **Augenpaar über zwei Geräte**: je ein Auge, die gemeinsam schauen und blinzeln;
  - ein **Traumgesicht**: ein von der KI gemaltes Gesicht, lebendig (siehe unten);
  - **Impossible Shapes**: das Penrose-Dreieck, die endlose Treppe (ein Licht steigt sie hinauf und kommt nie an), die
    Teufelsgabel und der unmögliche Würfel – langsam drehend, jede Fläche mit einem anderen Stück des Traums gefüllt;
  - das **dritte Auge** in seinem Dreieck aus Licht und ein **Mandala**: der Traum zwölffach gefaltet unter sich
    drehenden Blütenblättern.
- **Der Traum als Wolke:** Der Traum ist kein Bild im Rahmen. Er scheint durch weiche Wolkenfelder, die treiben, sich
  drehen und aufreißen, mit Dunkel dazwischen – kein Rechteck, kein harter Rand. Die Wolken schwellen mit einem Atem,
  den alle Fenster teilen, und leuchten im Takt auf. Kleine Lichtwesen (Motten, Seifenblasen, Nordlicht, Wölkchen)
  treiben hindurch und weiter ins nächste Fenster.
- **Wandern:** Alle ein bis drei Minuten löst sich ein Motiv in Wolken auf und erscheint ein paar Sekunden später auf
  einem anderen Gerät; das Gerät, das es verlassen hat, bekommt ein neues. Dream verteilt die Motive von selbst, und
  nie zeigen zwei Fenster gleichzeitig dasselbe – außer dem Augenpaar, das sich ab und zu in zwei benachbarten
  Fenstern öffnet (in der Reihenfolge, in der sie sich verbunden haben) und später weiterzieht oder sich schließt.
  Nur bei mehr Fenstern als Motiven (ab neun) ist eines doppelt zu sehen. Ein einzelnes Fenster wechselt sein Motiv
  genauso. `DREAM_WANDER_EVERY=…` in `~/.config/dream/dream.env` setzt die kürzeste Pause in Sekunden (Standard 60;
  die längste ist das Dreifache) – z. B. 10, um beim Aufbauen zuzuschauen.
- **Lebendige Gesichter:** Wo ein gemaltes Gesicht Augen, Brauen, Mund und Umriss hat, wird **einmal pro gemaltem
  Gesicht auf dem Mac** bestimmt – von der Bühne, in einem Hintergrund-Worker, mit dem Gesichtsmodell, das Dream
  ohnehin hat (deutlich unter einer Sekunde pro Gesicht; das Zeichnen der Bühne wartet nie darauf) – nie von einem
  Fenster und nicht noch einmal für ein weiteres Fenster. Die 82 Punkte reisen mit dem Gesicht (unter 1 kB). Jedes
  Fenster bewegt sie selbst über ein Dreiecksnetz: Es blinzelt, lässt den Blick wandern, lächelt, hebt oder runzelt die
  Brauen, atmet und neigt und dreht den Kopf – gut zu sehen, aber natürlich, wie ein Gemälde, das lebt (dieselben
  Ausdrücke wie in den Dreamy Eyes, #230). Ein Bild, in dem kein Gesicht
  gefunden wird (eine Katze, eine Maske), oder eines, das gemalt wurde, während keine Bühne offen war, bleibt still
  sichtbar.
- **Ein Organismus:** Alle Fenster atmen gemeinsam und pulsieren im Takt, und ab und zu läuft eine Lichtwelle der
  Reihe nach durch sie. Gehen die Dreamy Eyes in Trance, öffnet sich auch in jedem Fenster das dritte Auge (und die
  gemalten Gesichter schließen die Augen); werden die Augen gestreichelt, läuft ein rosa Schimmer durch die Fenster
  und die Gesichter lächeln. Mit dem Master-Regler der Bühne werden sie dunkler.
- **Leicht für den Mac:** Dream sagt nur, welches Motiv ein Fenster zeigt (seine Art und eine Zufallszahl, etwa
  hundert Bytes pro Wechsel); jedes Fenster zeichnet selbst. Die Arbeit des Macs wächst nicht mit der Zahl der
  Fenster: Die Punkte eines Gesichts werden einmal bestimmt, egal wie viele zuschauen.
- **Alte Geräte:** Kommt ein Fenster nicht mit, zeichnet es mit weniger Pixeln (in vier Stufen, bis etwa ein Drittel),
  mit gröberen Wolken (kleineres Feld, keine feinen Schlieren, jedes zweite Bild), bewegt ein Gesicht seltener und
  faltet das Mandala achtfach – und geht wieder hoch, sobald es geht. Alles ist mit der einfachen 2D-Zeichenfläche
  gezeichnet; es braucht kein WebGL und kein Zertifikat (einfaches http im WLAN zu Hause) und hält den Bildschirm an.
- **Einrichten:** Bedienfeld → „Ausgabe“ → **🪟 Traum-Fenster** (oder Dream Control → Karte **„🪟 Traum-Fenster“**) →
  den Code mit jedem Gerät scannen und für Vollbild auf den Bildschirm tippen. Die Ausgabe-Zeile im Bedienfeld zählt
  die verbundenen Fenster.
- **Sie schauen nur zu:** Der Schlüssel der Fenster (`~/.local/state/dream/window-token`, ein eigenes Cookie) öffnet
  die Fensterseite, die Bilder des Traums und die gemalten Gesichter – keine Einstellungen, keine Befehle, keine
  Kamera, nichts, was Geld kostet. Wo ein Gesicht seine Augen hat, darf nur die Bühne auf dem Mac sagen, nie ein
  Fenster.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Bewegung

Die Bewegungserkennung ist **in Dream eingebaut** (seit #85): Die Bühne erkennt Bewegung selbst auf dem Kamerabild,
ohne zweites Programm, ohne Bildstrom und ohne OSC. Das spart viel Leistung: Das frühere flowtrack-Programm brauchte
allein mehr als einen CPU-Kern (gemessen 115–135 %), die eingebaute Erkennung im Browser etwa 7–10 % zusätzlich,
den Rest erledigt die Grafikkarte. Das flowtrack-Projekt bleibt als eigenes Werkzeug (z. B. für Resolume) bestehen.

**Eine Engine, immer nur ein Modus.** Alles, was den Traum bewegt, läuft durch eine Bewegungs-Engine: Jede Quelle
speist einen Strom von Merkmalen (Energie, Tempo, Öffnung … – siehe [Tanz](#tanz)), und eine Tabelle sagt, was eine
Bewegung bewirkt. Ein **Modus** ist nichts als eine Voreinstellung dieser Tabelle – auf welche Quellen er hört, welche
Ziele er bewegt, mit welchen Schwellen. Gewählt wird er in der Karte Bewegung (auch in Dream Control); die Modi
schließen sich aus.

**Die Karte „Bewegung“** – eine Karte für alles (sie ersetzt die früheren Karten „Bewegung“, „Tanz“ und „Direkte
Interaktion“):
- **Aus · Stimmung · Flowtrack · Dream Dance** – vier Knöpfe, immer nur ein Modus (mit den Pfeiltasten geht man
  durch). Der Teil der Karte darunter wechselt mit dem Modus und behält seine Höhe:
  - **Stimmung:** der Regler **Stärke** (0 = nichts … 3×), der **Energie**-Balken des Raums (er folgt sofort; eine
    kleine Marke hält den letzten Höchstwert einen Moment; daneben ein Wort: still, ruhig, bewegt, lebhaft, wild –
    oder „keine Quelle“) und „**auch die Mac-Kamera nutzen**“. Stimmung ein- und ausschalten ist ein Klick auf
    **Stimmung** bzw. **Aus**.
  - **Flowtrack:** was Dream gerade erkennt – die Art, Werte pro Sekunde, ob jemand da ist –, **Automatik: AN/AUS**
    und was die Automatik gewählt hat und warum (siehe [Flowtrack](#flowtrack)).
  - **Dream Dance:** die erkannte Geste mit Dreams Sicherheit und dein Tempo, die **Ampel** (was den Tanz blockiert),
    die **Kupplung**, das **Bewegungs-Set**, **wessen Maße** der Tanz liest (siehe
    [Deine Maße](#deine-maße--ruhig-und-wild)) und der Regler **Stärke** – alle Wirkungen des Tanzes zusammen
    (siehe [Dream Dance](#dream-dance-die-seite-die-kupplung-die-sets)).
- **Seite ↗** öffnet die Seite des Modus in einem eigenen Fenster, für einen zweiten Bildschirm: Flowtrack und Dream
  Dance haben eine, die Stimmung braucht keine.
- **Quellen** – ein Chip je Art, siehe unten.
- Darunter eingeklappt: **Kamera und Erkennung** (Art der Erkennung, Kamera, Licht- und Marker-Farben, Finger,
  ⚡ Schnell, Kalibrieren, Projektion abziehen, Diagnose, Pose) und **Was eine Bewegung bewirkt** (was Dream sieht, die
  Tabelle der Stimmung bzw. von Flowtrack – Dream Dance sagt es in Sätzen auf seiner Seite –, die Direktheit der Hände
  und „Spiegeln“).
- **Dream Control** hat nur die vier Modus-Knöpfe und die Stärke der Stimmung und des Tanzes („Bewegung – Stärke“). Die Art der
  Erkennung, die Kamera für Bewegung, ⚡ Schnell, die Direktheit, „Spiegeln“ und die Pose stellst du im Bedienfeld am
  Mac ein (es ist die Hauptsteuerung), und die Seiten gehören dem Mac. Was Dream Control an Bewegung anbietet, bietet
  auch das Bedienfeld (ein Test prüft das).


| Modus | Wofür | Hört auf | Mac-Kamera |
|---|---|---|---|
| **Aus** | Bewegung bewirkt nichts, keine Kamera, keine Arbeit | – | aus |
| **Stimmung** | die Energie im Raum bewegt den Traum – keine Gesten | Dreamy Eyes, ein Handy oder Armband, das seine Bewegung schickt; die Mac-Kamera nur mit „Stimmung: auch die Mac-Kamera“ | nur mit Haken |
| **Flowtrack** | eine Person mit Feuer, LEDs oder Händen: die Effekte sitzen an der Person | Mac-Kamera, Armband oder Handy am Arm | an |
| **Dream Dance** | dein Tanz steuert den Traum: Merkmale und Gesten | Mac-Kamera, Armband oder Handy am Arm | an |

Ein Wechsel des Modus blendet über: Die Wirkung des alten Modus geht aus, während die des neuen kommt (eine gute halbe
Sekunde), nie ein Ruck. Die Mac-Kamera wird nur für einen Modus geöffnet, der sie braucht, und geschlossen, wenn
keiner sie braucht. Dream merkt sich den Modus auch über einen Neustart, wie den Autopilot; eine Startoption braucht
es nicht (das frühere `--flow` gibt es nicht mehr).

**Quellen.** Die Karte zeigt als Chips, was Bewegung schicken kann, einen je Art: Sein Licht ist an, solange Werte
kommen (mit der Zahl pro Sekunde; wie sicher sie sind, steht im Tooltip), ein Tipp schaltet diese Art ab oder wieder
ein, und eine Art, auf die der gewählte Modus nicht hört, steht blass da:
- **Mac-Kamera** – Hände, Pose und Finger, Feuer und LEDs, Leucht-Marker (die Art wählst du neben dem Modus).
- **Dreamy Eyes** – jedes Handy rechnet selbst aus, wie viel sich vor seiner Frontkamera bewegt, und schickt nur
  diese Zahl (etwa fünfmal pro Sekunde); dafür wird kein Bild geschickt oder gespeichert. Mehrere Augen zählen als
  mehrere Quellen.
- **Handy (Dream Control)** – das Handy, das seine Bewegung leiht ([Live-Kamera und Bewegung](#live-kamera-und-bewegung-des-control-geräts)).
- **Armband/Handschuh (OSC)** – was Sensorwerte an Port 7020 schickt ([Sensor-Eingang](#sensor-eingang-bewegung-im-dunkeln-handy-am-arm-später-armband)).

Traumfenster sind keine Quelle. Die **Energie im Raum** ist der Mittelwert aller Quellen, auf die der Modus hört,
gewichtet danach, wie sicher jede ist – ein einzelnes lebhaftes Handy bestimmt keinen ruhigen Raum.

**Stimmung** kurz: Energie wirkt sofort auf den Puls des Bildes, das Nachleuchten und das Tempo der Effekte, sanft
(über ein, zwei Sekunden) auf die Verwandlung und auf den Prompt zwischen seinen ruhigen und seinen wilden Worten; ein
stiller Raum beruhigt den Traum. **Stärke** in der Karte bestimmt, wie viel davon (0 = nichts … 3×; ein
MIDI-Controller kann sie drehen: Ziel „Stimmung: Stärke“). Sie braucht keine Kamera am Mac: Dreamy Eyes oder ein
Handy reichen.

**Niemand da, jemand kommt** – das gehört allein den Dreamy Eyes, und nur in der Stimmung (dem Modus, der auf sie
hört): Hat sich etwa 12 Sekunden lang vor keinem Augenpaar etwas bewegt, wird der Traum ruhig (langsamer, weicher),
und kommt jemand, wacht er mit einem leichten Impuls auf. Dream liest das aus der Energie, die die Augen ohnehin
schicken – eine Zahl, sonst nichts von der Person. Die Mac-Kamera macht das nie: Tritt ein Performer aus ihrem Bild,
wird der Traum nicht ruhig, und tritt er hinein, gibt es keinen Impuls. Ohne Dreamy Eyes (oder wenn die Augen als
Quelle ausgeschaltet sind) gibt es beides nicht.

**Einstellungen früherer Versionen** werden beim ersten Start übertragen: Der Schalter „Bewegung: AN“ wird zum Modus
(Feuer/LED → Flowtrack; Hände oder Marker → Dream Dance, oder Flowtrack, wenn „Tanz steuert die Effekte“ aus war),
und was in „Direkte Interaktion“ und bei „auf Bewegung reagieren“ angehakt war, bleibt als Zeilen der Tabelle an.

Neben dem Modus die Art der Erkennung für die Mac-Kamera:
- **Hände (KI):** Ein Körpermodell (MediaPipe Pose, läuft auf der Grafikkarte) findet beide Hände, auch im Halbdunkel.
  Beim allerersten Einschalten lädt Dream das Modell einmal herunter (ca. 15 MB, nach `~/.cache/dream/mediapipe`),
  danach geht alles offline. Der Punkt folgt einer Hand: Verliert das Modell sie kurz, springt er nicht zur anderen
  Hand, und ein Punkt, der für ein einziges Bild weit weg auftaucht, zählt nicht. Das Modell braucht den Oberkörper im Bild;
  springen die Hände trotzdem, mit **D** (Diagnose) ansehen, was die Kamera sieht – ein Bildschirm oder die Projektion im
  Bild kann Figuren zeigen, die es für eine Person hält.
- **Feuer/LED/Lichtspuren:** helle Punkte im Bild, bis zu vier. Die Schwelle richtet sich nach der Raumhelligkeit:
  Im Dunkeln reicht eine Fackel, in einer hellen Halle zählen nur wirklich helle Lichter.
- **Leucht-Marker (2 Farben):** ein leuchtender Marker an jeder Hand, an seiner Farbe verfolgt, ganz ohne KI-Modell –
  siehe [Tanz](#tanz).

**Kalibrieren (Kamera ↔ Beamer):** Steht die Kamera schräg oder seitlich, landen Effekte, Malen und Licht ohne
Abgleich etwas neben der Person. **📐 Kalibrieren** in der Karte Bewegung unter „Kamera und Erkennung“ (Bewegung muss an sein, Kamera und Beamer
fest): Bühne und Ausgabefenster werden schwarz und zeigen nacheinander vier weiße Punkte; Dream findet jeden Punkt
selbst im Kamerabild (es vergleicht das Bild mit und ohne Punkt) und misst dabei die Verzögerung Beamer → Kamera.
Sieht die Kamera den Beamer nicht (Infrarot-Kamera), halte eine Lampe an den Punkt oder klicke ihn im Kamerabild der
Diagnose an (öffnet sich dafür von selbst). Danach liegen alle Bewegungswerte – Punkte, Hände, Skelett, Leuchtspuren –
im Beamer-Bild. Die Kalibrierung bleibt gespeichert, **Zurücksetzen** löscht sie, **✕ Abbrechen** beendet den Ablauf.
Nach dem Verschieben von Kamera oder Beamer neu kalibrieren.

**Projektion herausrechnen** (Haken unter Kalibrieren, braucht die Kalibrierung): Eine normale Kamera sieht auch das
Bild des Beamers – helle Stellen der Projektion hielte die Licht-Erkennung für Feuer, wechselnde Bilder für Bewegung.
Mit dem Haken zieht Dream sein eigenes Bild ab: Es kennt genau, was es zeigt, rechnet es mit der Kalibrierung ins
Kamerabild um, nimmt das Bild von vor der gemessenen Verzögerung (±40 ms Spielraum), gleicht die Helligkeit selbst ab
und zieht es von der Licht-Erkennung und der Bewegungs-Verfolgung ab. Die Hände-KI bekommt das unveränderte Bild
(sie lässt sich von der Projektion kaum stören). Die Diagnose (D) zeigt, wie viel abgezogen wird. Im Test mit
simulierter Projektion sank die Fehlerkennung von über 80 % der Bilder auf 0 %, ein Lichtpunkt wurde weiter immer
erkannt. Eine Infrarot-Kamera braucht das nicht (sie sieht den Beamer gar nicht).

**Kamera für Bewegung** (neben dem Schalter, im Bedienfeld): „wie Bild“ oder eine eigene, z. B. eine Infrarot-Kamera
mit IR-Strahler, die im Dunkeln sieht und die Projektion nicht bemerkt, während die normale Kamera das Bild liefert.
Dream merkt sich die Kameras nach Namen, auch über einen Neustart. Ist eine gewählte Kamera nicht angeschlossen,
steht sie mit „(nicht angeschlossen)“ in der Liste, Dream nimmt so lange die Standardkamera und sagt es; wird sie
eingesteckt, wechselt Dream von selbst. Die Namen erscheinen, sobald der Browser einmal eine Kamera nutzen durfte.

**Licht zuverlässiger (#117):** Im Modus Feuer/LED sucht Dream jetzt in 320×180 statt 160×90 (kleine, entfernte LEDs
werden gefunden). **Licht-Farbe:** „alles Helle“ (Feuer, jede LED) oder ein **LED-Token** in Grün, Magenta, Blau oder
Rot – dann zählt nur diese Farbe, Lampen, Fenster und weiße Wände stören nicht mehr (im Test mit hellem Raum und Fenster:
„alles Helle“ hing zu 86 % am Fenster, das grüne Token wurde in 100 % der Bilder gefunden). Am besten eine Farbe, die in
den Visuals selten vorkommt. **Kurz belichten:** Wo die Kamera es dem Browser erlaubt, stellt Dream im Licht-Modus eine
kurze, feste Belichtung ein – der Raum wird fast schwarz, nur Lichter bleiben, kaum Bewegungsunschärfe; für die Hände
wieder automatisch. Die Diagnose sagt „kurz belichtet“ bzw. „Kamera erlaubt keine feste Belichtung“ (manche Kameras,
z. B. das iPhone, lassen es nicht zu).

**Schnelle Bewegungen:** Die Kamera läuft mit bis zu 60 Bildern pro Sekunde, jedes Bild wird ausgewertet. Das
KI-Modell rechnet höchstens etwa 30-mal pro Sekunde (auf langsamer Grafik seltener); dazwischen und wenn eine schnelle
Hand nur noch ein verwischter Streifen ist, folgt Dream den bewegten Pixeln (Bildunterschied) in der Nähe der
Hand – Tempo und Richtung bleiben erhalten. Eine Vorhersage gleicht die Verzögerung aus: ohne Kalibrierung 80 ms,
mit Kalibrierung genau die gemessene Verzögerung Beamer → Kamera plus die Rechenzeit (höchstens 150 ms, damit ein
Ruck nicht überschießt).

**Verzögerung (Latenz) – wo sie entsteht und was hilft:** Die Diagnose (D) zeigt in der letzten Zeile, wie alt das
Kamerabild ist, wie lange die Erkennung rechnet, die gemessene Verzögerung Beamer → Kamera (nach dem Kalibrieren) und
die Vorhersage.
- **⚡ Schnell (Tanz/Flow)** in der Karte Bewegung unter „Kamera und Erkennung“ (nur im Bedienfeld): Die Bewegungswerte folgen sofort statt ruhig
  geglättet, Glätten aus, 1 Schritt und 384 px (mehr KI-Bilder pro Sekunde), wenig Traum-Anteil. Nochmal drücken
  stellt die vorherigen Werte wieder her; der Schalter bleibt über einen Neustart.
- **Sofort sichtbar** sind die Effekte, Anfassen und Licht (60 Bilder/s, an das Ausgabefenster jetzt 60-mal pro
  Sekunde). Alles, was die KI neu malt (Malen, Inhalt, Pose), hat immer die Zeit eines KI-Bildes Verzögerung.
- **Bewegung sofort im Bild** (#282, Karte Bewegung, direkt unter der Statuszeile): Zwischen zwei KI-Bildern verbiegt
  sich das gezeigte Bild selbst dort, wo du dich bewegst – was um eine Hand, einen Ellenbogen oder ein Knie liegt, wird
  in dessen Richtung geschoben (ein Stück voraus, damit es die Verzögerung der Kamera ausgleicht) und schwingt in etwa
  einer halben Sekunde zurück, wenn du stillhältst; die KI zieht mit ihrem nächsten Bild nach. Mit „Hände (KI)“
  schieben die Gelenke des Skeletts (Nase, Schultern, Ellenbogen, Handgelenke, Hüften, Knie, Knöchel), mit Lichtern und
  Markern die Punkte, die die Erkennung sieht. Der Regler sagt, wie weit (standardmäßig aus – es ist die Grundlage für den Datamosh, #245; zum Ausprobieren hochziehen); wann es wirkt, ist
  eine Zeile der Tabelle des Modus, „Jemand ist da → Bild bewegt sich sofort mit“ (Flowtrack und jeder Satz von Dream
  Dance – dort nur bei eingelegter Kupplung). Ein ruhiger Körper bewegt nichts (das Zittern der Erkennung zählt nicht),
  keine Verschiebung ist länger als 8 % des Bildes, und ein Punkt, der springt (ein Licht verloren und anderswo
  wiedergefunden), gilt als neuer Punkt, nicht als schnelle Bewegung. Die Ausgabefenster verbiegen sich genauso (das
  Feld reist zu ihnen, etwa 1,5 kB, höchstens 30-mal pro Sekunde, solange sich etwas bewegt). Es braucht WebGL 2; das
  Canvas-2D-Zeichnen und die Syphon-Quelle zeigen das Bild unverbogen. Zusammen mit **⚡ Schnell** (384 px, mehr
  KI-Bilder pro Sekunde) und **Schärfe beim Vergrößern** reagiert das Bild sofort und bleibt scharf. Das Feld
  (`static/motionfield.js`) hält auch die Geschwindigkeit pro Zelle – die Grundlage, entlang der ein Datamosh-Effekt
  das Bild verschmieren kann.
- **Glätten** zieht das Bild nach (bei 45 % rund eine halbe Sekunde) – für Tanz auf 0. **Verwandlung 0** zeigt das
  Kamerabild ohne KI mit voller Bildrate; schon 0,02 schickt jedes Bild durch die KI.
- **Kamera per USB** statt iPhone/Continuity (spart oft über 100 ms), am besten mit 60–120 fps (#89). **Beamer** im
  Spielmodus („Game Mode“), wenn er einen hat; die Bühne direkt auf dem Beamer spart die Übertragung ins
  Ausgabefenster.

**Schlechtes Licht:** Für die Erkennung hellt Dream das Kamerabild automatisch auf (bis ×4) und hebt den Kontrast;
die Schwellen für Hände sind niedrig, eine Glättung (One-Euro-Filter) verhindert Zittern. Am Bild auf dem Beamer
ändert das nichts.

**Aus heißt wirklich aus:** Kamera zu, keine Erkennung, Bewegung, Diagnose, Pose und Direkte Interaktion haben
keine Wirkung und kosten nichts.
Gibt es keine Kamera oder kein Modell, zeigt die Bühne oben eine rote Warnung. **Taste D** zeigt unter der Vorschau,
was die Erkennung sieht: das Kamerabild schwach im Hintergrund, die Punkte mit Spur, Tempo, Werte pro Sekunde,
Licht (wie stark aufgehellt), „schnell (verwischt)“, wenn gerade die Bildunterschied-Verfolgung hilft, und die
Rechenzeit des Modells.

**Direkte Interaktion** (Modi Flowtrack und Dream Dance): Die Hände wirken genau dort, wo sie sind – sofort und
passend zum Inhalt. Jeder der folgenden Punkte ist ein **Ziel der Tabelle** („Was eine Bewegung bewirkt“ in der Karte
Bewegung: Zeilen „Jemand ist da → Malen …“, je mit Schalter und Stärke); die Voreinstellung eines Modus bestimmt
also, was die Hände tun. „Direktheit der Hände“ und „Spiegeln“ stehen unter der Tabelle.
- **Malen:** Die Hände ziehen leuchtende Spuren in den Farben des Bildes unter der Hand (schneller = breiter und
  heller). Die Spuren erscheinen sofort und gehen ins nächste KI-Bild – die KI träumt sie passend zum Prompt weiter:
  bei Feuer zu Flammenzungen, bei Ozean zu Wellen, bei Kosmos zu Sternenschweifen. Nach etwa einer Sekunde verblassen sie.
- **Anfassen:** Die Hände schieben und verwirbeln das Bild wie eine Flüssigkeit, mit voller Bildrate; die KI malt das
  Verwirbelte weiter. Lässt du los, gleitet es zurück.
- **Inhalt reagiert auf Energie:** Zu jedem Prompt schreibt das Sprachmodell (Claude, sonst das lokale) einen ruhigen und einen wilden
  Zusatz, passend zur Szene (Ozean: „moonlit waves, soft mist“ ↔ „raging tempest, crashing waves, foam“; im Bedienfeld
  zu sehen). Je schneller die Hände, desto mehr wird der Inhalt wild – nicht nur „mehr Effekt“. Ohne Sprachmodell gelten
  allgemeine Zusätze.
- **Impulse:** Ein schneller Schlag oder ein abrupter Stopp löst genau an der Hand eine Welle mit hellem Kern aus, in
  den Farben des Bildes; die KI träumt sie mit.
- **Licht in der Dunkelheit** (standardmäßig aus): Hell und lebendig ist der Traum nur um die Hände, der Rest liegt im
  Dunkeln – je schneller, desto größer der Lichtkreis. Passt zu Feuer und Poi.
- **Direktheit** regelt alles (0 = aus), **Spiegeln** dreht links/rechts, falls die Kamera seitenverkehrt sieht.
- **Bewegung formt die Effekte** (je direkter, desto mehr; 0 = wie ohne Bewegung): Tunnel, Kaleidoskop, Mandala,
  Wellen und Rückkopplung haben ihr Zentrum an der Hand und wandern mit, schnelle Hände machen die Effekte stärker und
  schneller, ruhige lassen sie abklingen. Die Wischrichtung gibt die Drehrichtung von Kaleidoskop und Mandala und die
  Richtung des RGB-Versatzes vor. Ein Schlag oder abrupter Stopp ist ein Beat aus der Bewegung (Effekt-Stoß und kurzer
  Lichtblitz). Ist kein Effekt gewählt, bringt Bewegung ab etwa halber Direktheit einen leichten eigenen Effekt
  (RGB-Versatz und Nachleuchten), der im Stillstand verschwindet. Beamer und WLAN-Ausgabe zeigen das mit.
  Am deutlichsten mit „An: Hände per KI“ und etwas weniger Drift.

**Diagnose:** Taste **D** (oder „Diagnose unter der Vorschau“ im Bedienfeld) zeigt unter der Vorschau, was die
Erkennung sieht: eine kleine Karte (das Kamerabild schwach dahinter) im Bildformat mit dem verfolgten Punkt und seiner Spur, allen Punkten und dem
Kreuz, um das sich der Traum dreht, daneben speed, spread, Werte pro Sekunde, Licht und ob jemand da ist. Das Bild selbst
bleibt frei; die Anzeige geht nicht in die Ausgabe, nicht in Syphon und nicht an die KI. Ausgeschaltet zeichnet sie
nichts und gibt ihren Speicher frei. #282: Die letzten Zeilen zeigen die KI-Bilder pro Sekunde und die Bilder pro
Sekunde der Anzeige, wie lange eine Bewegung bis ins Bild braucht – sofort (Kamera + Erkennung + etwa zwei
Bildschirmbilder, solange „Bewegung sofort im Bild“ wirkt) und über die KI (plus die Zeit von einem KI-Bild zum
nächsten, grob geschätzt) – und wie stark das Bild gerade verbogen ist; die Karte zeigt das Bewegungsfeld als
türkise Pfeile (viermal so lang wie die Verschiebung). Bei ausgeblendetem Bedienfeld (H) ist auch die Diagnose nicht zu sehen.

Solange die Mac-Kamera läuft, gelten die Regeln unten (wer da ist – „niemand da beruhigt den Traum, jemand kommt gibt
einen Impuls“ – ist nicht Sache der Mac-Kamera, sondern der Dreamy Eyes, siehe [Bewegung](#bewegung)). Die
**Effekte** folgen der Bewegung sofort über die Tabelle (siehe
[Tanz](#tanz)). Die langsamen KI-Regler folgen nur, wenn die Zeile „**Jemand ist da → Bewegung schiebt die
KI-Regler**“ an ist (standardmäßig aus; der Regler der Zeile bestimmt, wie stark): Dann
erzeugt die Bewegung einen eigenen Sog um den verfolgten Punkt – auch im Kamera- und Video-Modus und wenn Zoom und Drehung auf 0
stehen; beim Bewegen fließt mehr vom vorigen Traumbild mit. Die Werte sind geglättet, eine ruhige Hand gibt einen
ruhigen Traum:
- **x/y** des verfolgten Punkts wird zum Zentrum von Zoom-Sog und Drehung – der Traum wirbelt um Feuer, Poi oder Hand.
- **speed** → stärkere Verwandlung, schnellere Drehung und Farbdrift.
- **spread** (Abstand der Props/Hände) → mehr Zoom.
- **Regeln** lösen auf Wunsch Szenenwechsel aus: „Feuer an“ (jemand/etwas da, 0,3 s), „Feuer aus“ (2 s nichts),
  „Schnell“ (Tempo über 1 für 0,5 s, höchstens alle 4 s; englisch „Fire on“, „Fire off“, „Fast“ gehen auch), in
  `~/.config/dream/motion.json`:

```json
{"rules": {"Fast": "next", "Fire on": {"playlist": "Fire"}, "Fire off": {"playlist": "Calm"}}}
```

(Playlists stehen dort mit ihren gespeicherten, englischen Namen – „Feuer“ ist „Fire“, „Ruhe“ ist „Calm“; die
deutschen Namen aus früheren Dateien gehen weiter.)

<sub>[↑ Inhalt](#inhalt)</sub>

### Lichtspuren träumen (Quelle „Leuchtspuren“)

Bewegung einschalten (am besten Feuer/LED) und die Quelle **„Leuchtspuren“** wählen: Dream zeichnet die Leuchtspuren
selbst (orange, glühend, verblassen nach etwa einer Sekunde), und die KI träumt auf den echten Feuer-,
Poi- oder Körperspuren weiter – Drachen, Nebel, Ranken, je nach Prompt. Tipps: Verwandlung 0,65–0,8
(die Spuren sind hell auf Schwarz, die KI braucht etwas Freiheit), Traum-Anteil 0,3–0,5 für fließende
Übergänge.

### Umrisse erhalten (ControlNet, #113)

In der Karte „Eingang & Prompt“ (bei Kamera, Bild, Video, Leuchtspuren): **Umrisse erhalten (Körper bleibt erkennbar)**.
Dream zieht aus dem Eingangsbild die Umrisse (dünne Kantenlinien) und gibt sie der KI als Führung mit: Körper, Arme,
Möbel, Bühne bleiben auch bei kräftiger Verwandlung erkennbar, nur Oberfläche und Inhalt werden geträumt – der
direkteste Bezug zwischen deiner Bewegung und dem Bild. **Umriss-Stärke** 0,6–1,0 ist ein guter Bereich (mehr = näher
am Kamerabild, weniger Freiheit für den Traum; ab etwa 1,2 bleibt selbst ein Gesicht Linie für Linie stehen). **Für viel
Traum in klaren Formen: Verwandlung 0,8–1,00, Umriss-Stärke 0,6–0,8.** Die Verwandlung wirkt über den ganzen Regler
gleichmäßig: Die KI geht von genau so viel Eingangsbild aus, wie der Regler sagt, auch mit nur einem Schritt pro Bild
(früher sah alles von 0,5 bis 0,99 gleich aus). Lässt sich mit „Pose formt die Figur“ kombinieren.

Nachteile: Beim ersten Einschalten lädt Dream ein Zusatzmodell (SD-Turbo ~0,7 GB, SDXL-Turbo in der Cloud ~2,5 GB);
jedes Bild braucht etwas mehr Rechenzeit (auf dem Mac gemessen 275 → 296–318 ms) und Speicher; die Umrisse kommen
aus dem ganzen Bild, also auch aus Raum und Möbeln, nicht nur vom Körper; im Dunkeln (verrauschte Kamera) werden sie
unruhiger. Am besten mit Cloud-GPU.

### Pose formt die Figur (ControlNet)

Mit der Bewegungsart „Hände (KI)“ kennt Dream das ganze Skelett der Person und zeichnet es im OpenPose-Stil. „Pose formt
die Figur“ einschalten: Ein ControlNet sorgt dafür, dass im Traum eine Figur
in genau dieser Haltung entsteht – sie tanzt mit. Der Prompt bestimmt, *was* für eine Figur (z. B. „dancer made of
glowing fire ribbons“). „Pose-Stärke“ regelt, wie streng die Haltung eingehalten wird (0,8–1,2 gut).

- Lokal mit SD-Turbo: ControlNet `thibaud/controlnet-sd21-openpose-diffusers` (~0,7 GB, einmaliger Download),
  etwa 0,5 s pro Bild auf dem M2 Max – ruckelig, aber deutlich sichtbar.
- In der Cloud mit SDXL-Turbo: `xinsir/controlnet-openpose-sdxl-1.0` (~2,5 GB, Apache 2.0) – flüssiger und
  schöner (noch ungetestet, kommt mit dem Cloud-Test).
- Pose hebt die Verwandlung nicht mehr an (#115): Die Figur kommt allein über die Pose-Stärke. Bei kräftiger
  Verwandlung zieht die Bühne das Ausgangsbild etwas Richtung Grau, damit die Figur gegen den bunten Traum ankommt;
  bei sanfter bleibt das Bild, wie es ist. **Die Figur zeigt sich ab einer Verwandlung von etwa
  0,7** (mit SD-Turbo gemessen), ganz ab 0,9; Pose-Stärke 0,8–1,2. Die Zeile unter dem Regler
  sagt es.

### Tiefe formt die Figur (ControlNet)

In der Karte „Eingang & Prompt“ (bei Kamera, Bild, Video): **Tiefe formt die Figur (Haltung und Platz bleiben)**. Dream
berechnet, wie nah jede Stelle des Eingangs ist, und gibt das der KI als Führung mit: Menschen, Tiere und Dinge behalten
Platz, Haltung und Größe, Oberfläche, Kleidung und Hintergrund werden neu geträumt – freier als mit den Umrissen, die
auch jede Falte und jedes Muster im Raum festhalten. Es braucht kein Skelett und geht mit jedem Motiv.

- **„Verwandlung“ auf 0,8 oder mehr stellen.** Die Tiefe formt das Bild ab etwa 0,7; bei 1.00 übernimmt die KI vom
  Eingangsbild nur noch die Tiefe. Darunter hält sich die KI ans Eingangsbild, und die Zeile unter dem Schalter sagt
  es. (Musik und Bewegung heben die Verwandlung höchstens auf 0,95 – den letzten Schritt macht nur
  die Hand.)
- **Stärke der Tiefe** 0,35–0,8 ist ein guter Bereich, 0,5 der Start. Niedrig: Aus einem Wolf darf ein Drache mit Flügeln
  werden; hoch: Er behält die Form des Wolfs.
- Lässt sich mit „Umrisse erhalten“ und „Pose formt die Figur“ kombinieren; die Umrisse halten dann auch Einzelheiten.
- **Die Tiefe** ist die des [Tiefenlichts](#tiefenlicht-licht-im-raum-des-bildes): Clips und Bilder bringen ihre mit, die
  der Kamera wird live auf der Neural Engine berechnet, nicht auf der Grafikkarte. Es braucht also einen Mac mit
  Apple-Chip, auch wenn die Cloud malt – die kleine Karte (etwa 10 KB) reist dann mit dem Bild dorthin. Gespeichert wird
  davon nichts. Ohne Tiefe läuft der Traum wie vorher, und die Zeile unter dem Schalter sagt, warum.
- **Das Modell** kommt beim ersten Einschalten im Hintergrund, der Traum läuft solange weiter: SD-Turbo
  `thibaud/controlnet-sd21-depth-diffusers` (~0,7 GB), SDXL-Turbo `xinsir/controlnet-depth-sdxl-1.0` (~2,5 GB, Apache 2.0).
- **Was es kostet** (M2 Max, SD-Turbo, 16:9 bei 512, ein Schritt): 290–300 → etwa 385–395 ms auf der Grafikkarte pro Bild;
  mit der Kamera 3,0 → 2,3 Bilder pro Sekunde, ein stehendes Bild 2,7 → 2,1; mit den Umrissen dazu etwa 490 ms.
- **Mit SDXL-Turbo** sieht es feiner aus und folgt genauso gut; dort ist 0,35–0,6 der gute Bereich, ab 0,8 werden die
  Farben hart. Auf dem Mac ausprobiert: etwa 490 → 690–720 ms pro Bild, mit der Kamera 2,0 → 1,4 Bilder pro Sekunde,
  etwa 10 GB Grafikspeicher. Wie schnell es auf einer Cloud-GPU ist, ist noch nicht gemessen.

## Flowtrack

**Flowtrack** ist der Bewegungs-Modus für die Performance **einer Person** – Flow, Feuer, Poi, Tanz: Die Effekte
sitzen an der Person (Mittelpunkt der Effekte, Malen, Anfassen, Impulse, Licht im Dunkeln), und eine **Automatik**
stellt alles darauf ein, genau dieser einen Person zu folgen.

**Die Automatik** (standardmäßig an; **Automatik: AN/AUS** in der Karte Bewegung und auf der Seite) sieht sich zweimal
pro Sekunde einen kleinen Ausschnitt des Kamerabilds an – er wird nirgends gespeichert – und trifft vier
Entscheidungen. Jede wird mit ihrer Begründung gezeigt, und jede lässt sich von Hand übernehmen:

| Entscheidung | Was die Automatik tut | Von Hand |
|---|---|---|
| **Erkennung** | zwei Leucht-Marker in zwei Farben im Bild → **LED-Marker**; dunkler Raum mit hellem Licht → **Feuer/LED** (sie sagt, ob sie es für Feuer oder für LEDs hält); Raum hell genug → **Hände (KI)**. Ein neuer Vorschlag muss drei Sekunden halten, bevor die Art wechselt – eine vorbeigetragene Fackel oder eine Lampe, die kurz ausgeht, schaltet nichts um. | die Art auf der Seite oder unter „Kamera und Erkennung“ wählen |
| **Belichtung** | kurz und fest für Lichter (der Raum wird schwarz, die Lichter bleiben scharf und behalten ihre Farbe), normal für die Hand-KI; nach 20 Sekunden ohne jedes Licht sieht sie sich den Raum mit normaler Belichtung wieder an. Eine von Hand gewählte Art bekommt die Belichtung, die sie braucht. | kurz / normal auf der Seite oder „kurze Belichtung“ in der Karte |
| **Person** | Nur was zur Person gehört, zählt: Die Automatik nimmt, wer der Mitte am nächsten ist, folgt ihm – auch bis an den Rand – und **ignoriert, was am Rand oder weit weg ist** (Zuschauer, ein hochgehaltenes Handy, eine Lampe). Ist die Person kurz weg, springt niemand anderes ein; jemand allein am Rand zählt nach drei Sekunden. | „alle zählen“ auf der Seite |
| **Kalibrierung** | Mit jeder Kalibrierung merkt sich Dream eine Signatur dessen, was die Kamera rund um das eigene Bild sah (ein Helligkeits-Raster, 144 Ziffern – kein Bild). In ruhigen Momenten vergleicht die Automatik: Passt der Blick dreimal hintereinander nicht mehr, sagt sie **neu kalibrieren**. Sie kalibriert nie selbst, und in einem Raum, der zu dunkel oder zu gleichförmig ist, sagt sie das, statt zu raten. | **📐 Kalibrieren** auf der Seite oder in der Karte |

Eine Entscheidung von Hand ist mit „von Hand“ markiert und bleibt deine, bis **↺ Auto** sie zurückgibt; die Automatik
auszuschalten macht jede Entscheidung zu deiner. Mit der Hand-KI folgt das Modell einem Skelett – wen es wählt,
entscheidet das Modell; die Automatik lässt dann eine Person am Rand weg, kann das Modell aber nicht auf jemand anderen
schauen lassen.

**Die Seite.** Im Modus Flowtrack öffnet **Seite ↗** in der Karte Bewegung (oder Taste **L**) die Seite von Flowtrack
in einem eigenen Fenster – nur an diesem Mac, für einen zweiten Bildschirm, und eine Zusatzansicht wie die Seite von
Dream Dance (sie liest die Bühne, die sie geöffnet hat; keine eigene Steuerleitung, keine eigene Kamera – und wie
diese bittet sie, ein Bühnenfenster neu zu laden, das vor einem Update von Dream geladen wurde). Darauf:
- **Automatik** – der Schalter und die vier Entscheidungen mit ihren Begründungen.
- **Wirkung** – eine Zeile je Ziel der Flowtrack-Tabelle mit Schalter, Stärke und einem Licht, solange sie wirkt:
  Malen, Anfassen, Impulse, Licht im Dunkeln, Bewegung formt die Effekte, Inhalt nach Energie, Bewegung schiebt die
  KI-Regler – und die drei Zeilen eines Armbands (unten).
- **Bewegungsmuster** – das Kamerabild mit den Spuren der Hände bzw. Props (ausklingende Bahnen, Mehrfachbelichtung),
  dem **gestrichelten Rahmen**, wo Dreams Bild im Kamerabild liegt (die Kalibrierung; die Seite sagt auch, wie viel
  der Projektion herausgerechnet wird, solange „Projektion abziehen“ an ist), und dem **grünen Kreis** um die eine
  Person; daneben die Ausgabe; und die Kurven von Energie, Tempo, Öffnung (der Abstand der Props bzw. Hände), Hände
  kreisen, Höhe und Ruhe.
- **Sessions** – **● Aufnehmen** speichert eine Session im Format des Tanz-Labors (nur Zahlen, nie ein Kamerabild;
  siehe [Tanz-Labor](#tanz-labor)) zum Abspielen, Wiederholen und Exportieren – und um daraus das Profil einer
  Person zu lernen (unten).
- **Personen** – lernen, wie sich eine Person bewegt, und Flowtrack auf sie abstimmen: siehe
  [Personen: ein Profil je Person](#personen-ein-profil-je-person).
- **Poi** – was Dream von leuchtenden Poi liest: ihre Farben auf einem Ring, der sich dreht wie sie, wie schnell und
  woraus gelesen, und der letzte Akzent: siehe [Leuchtende Poi (LED-Poi)](#leuchtende-poi-led-poi).

Im Bedienfeld: **Automatik: AN/AUS**, die Zeile darunter, die sagt, was erkannt wurde und warum, und **Person: …** –
das Profil, auf das Flowtrack abgestimmt ist.

**Die Regeln** aus dem Abschnitt Bewegung („Feuer an“, „Feuer aus“, „Schnell“ → Szenenwechsel) gelten in diesem Modus
wie bisher.

**Ein Armband als zusätzliche Quelle.** Ein Armband oder ein Handy am Arm (siehe
[Sensor-Eingang](#sensor-eingang-bewegung-im-dunkeln-handy-am-arm-später-armband)) bringt dazu, was der Arm selbst tut –
ohne Gesten-Auslöser und zusammen mit der Feuer- oder LED-Erkennung der Kamera:
- seine **Energie** macht die Bewegung im Bild schneller,
- seine **Drehung** dreht die Effekte, in beide Richtungen,
- der **Zug an einem geschwungenen Arm** (Fliehkraft; braucht einen Sender, der Beschleunigung meldet) dreht die Farben.

Das sind drei Zeilen der Flowtrack-Tabelle („Drehung des Arms (Sensor) → Drehung der Effekte“ …); sie ruhen, solange
kein Sensor sendet. Eine Flowtrack-Tabelle, die du vor dieser Version geändert hast, behält ihre Zeilen – „Eingebaute
Tabelle“ holt die neuen.

**Sicherheit mit Feuer.** Befestige Armband oder Handy so, dass es beim Schwingen nicht rutschen oder wegfliegen
kann – ein Band, das fest schließt, keine losen Enden, nichts, das sich in einer Kette oder einem Stab verfangen
kann. Nichts, das schmilzt oder brennt, gehört in die Nähe der Flamme: lieber am Oberarm oder unter einem Ärmel aus
Naturfaser tragen als am Handgelenk neben einem Docht. Halte Brennstoff weit weg von allem Elektrischen – Mac, Beamer,
Kabel, Ladegeräte – und von dort, wo das Publikum steht; ein Handy, das Brennstoff abbekommen hat, wird gereinigt und
gelüftet, bevor es wieder benutzt wird. Dream schaut nur zu: Es ersetzt keine Aufsicht, keine Löschdecke und nicht
die Regeln des Veranstaltungsorts.

### Personen: ein Profil je Person

Zwei Menschen bewegen sich nicht gleich: Die eine dreht Poi schnell und weit, der andere bewegt sich klein und
langsam. Ohne Profil misst Flowtrack alle an denselben festen Maßstäben – bei der Schnellen stehen die Effekte
dauernd auf voller Stärke, der Sanfte erreicht sie kaum. Ein **Profil** ist, was Dream über die Art **einer** Person,
sich zu bewegen, gelernt hat; ist es gewählt, reagiert Flowtrack auf diese Person: Ihr Ruhig ist ruhig, ihr Wild ist
wild.

**Eines lernen** (Seite von Flowtrack, Karte **Personen**): Gib ihm einen Namen – zum Beispiel „Anna – Poi“;
Buchstaben, Ziffern, Leerzeichen und . + - –, höchstens 32 Zeichen, wie bei einem Bewegungs-Set –, wähle, woraus
gelernt wird, und drücke **Lernen**.
- **live** – Dream nimmt auf, was die Kamera ab jetzt sieht. Lass die Person spielen wie im Auftritt, ruhig und wild,
  ein bis zwei Minuten (mindestens 15 Sekunden Bewegung; nach drei Minuten stoppt es von selbst), dann drücke den
  Knopf noch einmal. Die Aufnahme bleibt im Speicher der Seite und ist nach dem Lernen weg – sie wird nicht als
  Session gespeichert.
- **eine Session** – eine, die **● Aufnehmen** der Seite vorher gespeichert hat (mindestens 15 Sekunden lang).

Was gelernt wird und in der Liste als Zeile aus Worten steht, daneben die Energiekurve der Session:

| Gelernt | Wofür |
|---|---|
| **Geschwindigkeit** – wie schnell Hände oder Props sind, bis zur Spitzengeschwindigkeit dieser Person | die Energie: Sie ist voll bei **ihrer** Spitzengeschwindigkeit, nicht bei einer festen |
| **Größe** – wie weit die Hände auseinander und wie hoch sie sind, in ihrem eigenen Bereich | „Öffnung“ und „Höhe“ laufen von ihrem Kleinsten bis zu ihrem Weitesten |
| **Drehung** – wie schnell, in welche Richtung, wie viel der Zeit | „Drehung“ ist voll bei ihrer schnellsten Drehung |
| **Tempo** – der Tempobereich ihrer Wiederholung | „Tempo“ deckt ihren Bereich ab; die Glättung der Effekte folgt ihm (eine schnelle Person bekommt eine schnellere Antwort, zwischen dem 0,6- und dem 1,25-Fachen der Glättung der Tabelle) |
| **Ebenen** – Kreise von vorn gesehen (Wandebene), aufrechte oder liegende Linien (eine Ebene von der Kante gesehen) | steht in der Liste; live sagt die neue Quelle **Rundheit der Bahn**, wie rund die Bahn des Props gerade ist |
| **Figuren** – bis zu drei wiederholte Figuren, zu denen die Person zurückkommt (gefunden und erkannt mit dem Code der [eigenen Bewegungen](#eigene-bewegungen--eine-bewegung-lernen)) | die neue Quelle **Eine Figur der Person**: so groß, wie die Figur gemacht wird, solange sie gemacht wird |
| **der Blick** – wie weit sie im Kamerabild reicht, wie lange sie aus dem Blick gerät, mit welcher Art der Erkennung sie gelernt wurde | die Automatik (unten) |
| **das Prop** – Poi, Stab, Hoop, Fächer, Hände oder etwas anderes: Dream schlägt eines vor, du sagst, was es ist | die Drehung eines Stabs wird aus der Linie zwischen seinen zwei Enden gelesen; bei Poi und Hoop (oft hinter dem Körper) wartet die Automatik anderthalbmal so lang |

**Wählen** in der Karte Bewegung des Bedienfelds (**Person: …**, unter der Automatik) oder auf der Seite („Flowtrack
ist abgestimmt auf“ oder **Verwenden** in der Liste). Unter der Wahl sagt die Seite in Sätzen, was das Profil ändert.
„Person: kein Profil“ ist Flowtrack wie bisher. Die Wahl ist eine Einstellung von Dream: Sie übersteht einen
Neustart, und sie wirkt nur im Modus Flowtrack – Dream Dance und die Stimmung lesen sie nie.

**Die Wirkung** bleibt eine Zeile der Flowtrack-Tabelle wie alles, was eine Bewegung bewirkt. Zwei Zeilen sind neu:
„Eine Figur der Person → Mandala“ (an) und „Rundheit der Bahn → Tunnel“ (aus, bis du sie einschaltest); sie ruhen,
solange kein Profil gewählt ist, und eine Flowtrack-Tabelle, die du vor dieser Version geändert hast, bekommt die zwei
Zeilen einmal dazu.

**Die Automatik mit Profil** folgt der Person ruhiger: Sie zählt zur Person, was in **ihrer** Reichweite liegt, wartet
so lange, wie **sie** typischerweise aus dem Blick gerät (mindestens 2,5, höchstens 8 Sekunden), bevor jemand anderes
die Person werden kann, und behandelt die Art der Erkennung, mit der sie gelernt wurde, als erwartet – sie wechselt
nach einer Sekunde dorthin statt nach drei und verlässt sie erst nach acht (die Begründung endet dann mit „Wie für …
gelernt“). Jede Wahl kannst du weiter selbst übernehmen, und bei ausgeschalteter Automatik ändert ein Profil nichts
an der Erkennung.

**Umbenennen, Prop ändern, löschen** in der Liste (🗑 fragt noch einmal nach). Wird das Profil in Gebrauch gelöscht,
läuft Flowtrack ohne Profil weiter.

**Datenschutz.** Ein Profil sind persönliche Daten: der Name, den du eingetippt hast, und Zahlen, gemessen an der
Bewegung einer Person – kein Kamerabild, kein Skelett, keine Aufnahme (die Figuren sind je 24 Punkte des Wegs der
Hände durch eine Wiederholung). Es liegt in `~/.local/state/dream/dance/profiles/` auf diesem Mac; nur dieser Mac und
Dream Control können Profile auflisten oder ändern, ein Gast, Dreamy Eyes und ein Traumfenster sehen sie nie, und
nichts wird irgendwohin gesendet. Der Name erreicht nur diesen Mac und Dream Control: Die Wahl (die Einstellung
`flow_profile`), die jedes Handy mit Dream Remote hört, ist die Nummer des Profils, nie sein Name. **⬇** schreibt eine Kopie nach
`~/.local/state/dream/dance/exports/flow-profile-<id>.json` und nirgendwohin sonst – um ein Profil auf einen anderen
Mac mitzunehmen, lies diese Datei dort mit **Profil-Datei einlesen …** ein. **Echte Profile kommen nie in Dreams
Code-Ordner oder ein öffentliches Repository** (dieses enthält nur erfundene Test-Personen); bewahre einen Export an
einem privaten Ort auf.

**Grenzen.** Ein Profil passt am besten zu dem Aufbau, in dem es gelernt wurde: Bei Feuer und LEDs hat Dream keinen
Körper als Maß und nimmt die Reichweite der Lichter als Größe, „wie weit sie reicht“ setzt also etwa denselben Abstand
zur Kamera voraus. Lerne neu, wenn die Person das Prop wechselt. Eine Minute ruhige **und** wilde Bewegung gibt
bessere Bereiche als fünfzehn Sekunden; ein Profil, das nur aus ruhiger Bewegung gelernt wurde, lässt alles wild
aussehen. Bis zu 48 Profile werden gespeichert.

### Leuchtende Poi (LED-Poi)

LED-Poi (zum Beispiel Pixel-Poi mit programmierbaren Mustern) malen ihre Bilder nur im Auge: Die Kamera sieht pro Bild
einen Streifen ihrer LEDs. Dream liest, was die Kamera von ihnen sagen kann – **ihre Bahnen und ihre Farben** – und
lässt den Traum antworten: Lichtspuren und Wirbel folgen den Bahnen, der Traum nimmt ihre Farbmischung an, ein Wechsel
der Richtung, der Ebene oder der Farbe ist ein Akzent, und die zuschaltbare **Lichtmalerei** sammelt die Streifen, bis
sich das Bild aufbaut, wie es das Publikum sieht. Ein Armband am Poi-Arm (ein
[StickS3](#getragene-geräte-sticks3-am-handgelenk)) hält die Drehung, wenn die Kamera die Poi verliert. Poi haben dafür
keine offene Schnittstelle – die Kamera ist der Eingang; an die Poi wird nichts geschickt, und Dream weiß nicht, welches
Bild auf ihnen läuft.

**Einrichten**
1. **Ein dunkler Raum.** Je dunkler, desto besser: Dann sind die Poi-Köpfe die einzigen hellen Punkte. Im Dunkeln nimmt
   Dream ein Licht mit seiner eigenen Stärke, tiefblaue und rote LEDs werden also genauso gefunden wie weiße (in einem
   hellen Raum zählt wie bisher nur, was im Grau hell ist).
2. **Bewegungs-Modus Flowtrack**, Erkennung **Feuer/LED** – die Automatik wählt sie im dunklen Raum von selbst; mit
   „Licht-Farbe: alles Helle“ (eine Token-Farbe ließe jede andere Farbe der Poi weg). Kurze Belichtung hilft: Die Poi
   bleiben scharf und behalten ihre Farbe.
3. **Kamera-Ausschnitt:** die ganze Reichweite der Poi im Bild – beide Arme ausgestreckt plus Schnüre, über dem Kopf bis
   hinunter zu den Knien – mit etwas Rand; die Kamera fest, etwa auf Brusthöhe, zur Person gerichtet. Kalibrieren (📐),
   wenn die Projektion genau auf den Bahnen der Poi liegen soll.
4. **Wahlweise: den StickS3 an den Poi-Arm** (Handgelenk oder Unterarm der Hand, die dreht; bei zwei Poi die führende
   Hand). Mehr als unter [Getragene Geräte](#getragene-geräte-sticks3-am-handgelenk) ist nicht einzurichten: Seine
   Drehung kommt wie immer an.

**Was jede Wirkung tut** – es sind Zeilen der Flowtrack-Tabelle (Seite von Flowtrack → **Wirkung**, oder „Was eine
Bewegung bewirkt“ im Bedienfeld), jede mit Schalter und Stärke; sie ruhen, solange keine Poi zu sehen sind:

| Zeile | Was sie tut |
|---|---|
| **Malen, Anfassen, Impulse, Licht in der Dunkelheit** (wie bisher) | die Poi sind die „Hände“: Ihre Bahnen ziehen kurze Lichtspuren – mit Feuer/LED **in der eigenen Farbe der Poi** – und schieben und verwirbeln das Bild. Ein schneller Poi-Kreis ist kein Peitschenschlag: Solange Poi gelesen werden, lösen sie keine Impuls-Wellen und keine Stöße der Effekte aus, schieben das Bild nicht stärker als eine schnelle Hand, und die Effekte setzen sich in die Mitte ihrer Kreise, statt mit jeder Runde mitzuschwingen |
| **Drehung der Poi → Drehung der Effekte** | Richtung und Tempo, in dem die Poi kreisen, drehen Kaleidoskop, Mandala und die anderen drehenden Effekte (in beide Richtungen) – ruhig: höchstens halb so schnell, wie die Effekte drehen können, gleitend über etwa eine halbe Sekunde (kehren die Poi um, folgen die Effekte in ein bis zwei Sekunden, nie ruckartig). Gelesen daraus, wie rund ihre Bahnen sind: Ein Kreis, der von der Kante gesehen wird (eine Linie), verrät seine Richtung nicht |
| **Poi wechseln Richtung oder Ebene → Lichtblitz im Bild** | ein sanftes Aufleuchten, wenn die Poi umkehren, nachdem sie eine Weile in eine Richtung gekreist sind, oder wenn ihre Ebene kippt (ein Kreis von vorn wird zur Linie oder zurück): Das Bild wird ein wenig heller (etwa ein Drittel eines vollen Blitzes), schwillt in einer Zehntelsekunde an und klingt über ein bis zwei Sekunden ab; höchstens eines alle anderthalb Sekunden, und Umkehren und gleich wieder Zurück ist ein Aufleuchten, nie ein Flackern. Eine Acht oder eine Blume ist kein Dauerfeuer von Akzenten |
| **Farbe der Poi → Der Traum nimmt die Poi-Farbe an** | das Bild des Traums nimmt die Farbmischung der Poi an – ihre Farben addiert, wie das Auge sie addiert (Rot und Blau ergeben Violett), sanft geglättet (etwa eine Sekunde); weiße Poi lassen das Bild, wie es ist |
| **Poi wechseln die Farbe → Stoß auf den Schlag** | ein deutlicher Farbwechsel (kein Muster, das schnell durch alle Farben läuft) stößt die Effekte sanft an (höchstens einmal alle anderthalb Sekunden), und die Farbe folgt für einen Moment schnell |
| **Lichtmalerei: die Poi-Streifen bauen ein Bild auf** (aus) | einschalten: Malen mit Licht – die Bahnen der Poi werden zu langen, weichen Linien, die stehen bleiben und langsam verblassen (in fünf Sekunden auf etwa ein Drittel), so bauen sich Kreise, Blumen und die Farben der Poi zu einem Lichtbild über dem Traum auf – auf der Bühne und in den Ausgabefenstern. Die Linien laufen eine Bildzeit hinter den Poi auf einer glatten Kurve (das Zittern der Erkennung ist herausgenommen; ein Lichtpunkt weit neben seiner Bahn beginnt eine neue Linie statt eines Strichs quer durchs Bild). Solange sie malt, treten die kurzen Lichtspuren und Impulse der Hände zurück. Die Stärke der Zeile ist ihre Helligkeit; sind die Poi kurz nicht zu sehen, bleibt das Gemalte und verblasst von selbst; „Direktheit“ 0 schaltet sie mit den anderen Wirkungen der Hände aus |

Die Karte **Poi** auf der Seite von Flowtrack zeigt, was Dream liest: die Farbmischung in der Mitte, die Farben der
beiden Poi auf einem Ring, der sich so schnell und in dieselbe Richtung dreht wie die Poi, die Drehung in Umdrehungen
pro Sekunde und woraus sie gelesen wurde (Kamera, „vom Armband geschärft“ oder „Armband – die Kamera hat die Poi
verloren“), und den letzten Akzent.

**Mit dem Armband:** Solange die Kamera die Poi sieht, sagt sie, in welche Richtung und wie schnell sie drehen; Dream
lernt, wie das Band am Arm liegt und wie schnell es sich für die Drehung der Kamera dreht. Sind die Poi hinter dem
Körper oder aus dem Bild, hält das Band die Drehung (Richtung und Tempo); dreht das Band schneller, als die Bahn der
Kamera schon zeigt (ein schneller Start), schärft es die Drehung. **Es nimmt nie etwas weg:** Ein ruhender Arm lässt die
Drehung der Kamera, wie sie ist, und ohne Band geht alles mit der Kamera allein. Ohne Band bleibt die Drehung etwa eine
Sekunde, solange die Poi nicht zu sehen sind, dann klingt sie aus.

**Grenzen**
- **Keine Poi-Bilder:** Welches Bild oder Muster auf den Poi läuft, wird nicht erkannt (eine spätere Story) – nur Bahnen
  und Farben. Ein Muster, das schnell durch viele Farben läuft, liest sich als ihre Mischung.
- Bis zu **vier Lichter** malen und geben ihre Farbe; die Drehung und die Akzente lesen die beiden größten (wie die
  beiden „Hände“ von Flowtrack). Feuer-Poi gehen genauso (ihre Farbe ist die des Feuers).
- Die **Automatik** zählt, was in Reichweite der Person zwischen den Poi liegt; weit zur Seite geschwungene Poi können
  am Rand dieser Reichweite herausfallen – „alle zählen“ auf der Seite wählen oder ein
  [Profil der Person](#personen-ein-profil-je-person) mit dem Prop „Poi“ lernen (es lernt, wie weit sie reichen).
- Die Drehung des Armbands zählt bis etwa 1,3 Umdrehungen pro Sekunde; schneller hält das Band das Tempo, das die
  Kamera zuletzt sah.
- Poi werden nur in Flowtrack mit Feuer/LED gelesen (nicht mit LED-Markern oder der Hand-KI), und nicht bei „Kamera
  pur“ (Eingang Kamera mit Verwandlung 0: nichts von Dream selbst über dem Bild).

**Aufnahmen für Tests:** **● Aufnehmen** auf der Seite von Flowtrack speichert die Lichtpunkte der Poi mit ihrer Farbe
(Zahlen, nie ein Bild); eine Session in Flowtrack abzuspielen, spielt auch die Poi ab. Die Aufnahme einer echten
Person sind persönliche Daten: mit **⬇** exportieren und privat aufbewahren (siehe [Tests](#tests)) – nie in diesem
Repository.

**Wenn etwas nicht geht**
- *Die Karte Poi sagt, es sind keine Poi zu sehen:* Der Raum ist nicht dunkel genug (eine Lampe oder die Projektion ist
  heller), oder die Erkennung ist nicht Feuer/LED – mit **D** (Diagnose) nachsehen, was die Kamera sieht.
- *Nur die Farbe eines Poi erscheint:* Der andere ist aus dem Bild oder aus der Reichweite der Person (oben).
- *Die Drehung springt oder steht:* Die Kamera sieht die Poi von der Kante (als Linie) – Kamera oder Person zueinander
  drehen; mit einem Armband am Poi-Arm hält die Drehung.
- *Der Traum wird grau oder einfarbig:* Die Poi sind weiß oder laufen durch alle Farben – die Zeile „Der Traum nimmt die
  Poi-Farbe an“ leiser stellen oder ausschalten.
- *Die Lichtmalerei verschmiert das Bild:* ihre Stärke senken oder sie für einen ruhigen Teil ausschalten.
- *Die Effekte sind noch zu unruhig:* die Zeilen „Drehung der Poi“ und „Poi wechseln Richtung oder Ebene“ in der
  Flowtrack-Tabelle leiser stellen oder ihre Glättung erhöhen. Eine Tabelle von vor den ruhigeren Zeilen hat sie von
  selbst bekommen, außer eine Zeile war von Hand geändert.
- *Die Kamera hält die projizierten Spuren für Poi* (die Projektion fällt auf die Person oder die Wand dahinter):
  kalibrieren (📐) und **Projektion abziehen** ankreuzen – Dream nimmt dann sein eigenes Bild samt Lichtmalerei aus dem
  heraus, was die Kamera sieht.

<sub>[↑ Inhalt](#inhalt)</sub>

## Tanz

**Tanz steuert die Effekte** – sofort, mit voller Bildrate, ohne auf die KI zu warten. Bei eingeschalteter
Bewegungserkennung (oder mit einem Bewegungssensor am Arm) macht Dream aus dem, was es sieht, einen **Strom von
Merkmalen**, etwa so oft, wie die Kamera Bilder liefert, gemessen am eigenen Körper – wo du im Bild stehst und wie nah,
spielt keine Rolle:

| Merkmal | Was es sagt |
|---|---|
| Energie | wie viel und wie heftig du dich bewegst |
| Tempo, Phase, eigener Schlag | das Tempo deiner eigenen Wiederholung und die Stelle darin – eine **Bewegungsuhr** neben der Schlaguhr der Musik |
| Öffnung | wie weit die Hände auseinander sind |
| Hände kreisen | eine Hand läuft im Kreis, und wie herum (keine Drehung des Körpers) |
| Höhe | Hände unten … oben |
| Ruhe | du stehst still |

Obendrauf erkennt Dream **Gesten** – wiederholte, rhythmische Bewegungen: **Hochwerfen** (beide Hände oder eine),
**Ziehharmonika** (Hände auseinander und zusammen), **Schieben** (beide Hände zur Seite und zurück), **Kreisen** und
**Schlängeln** (eine Hand hoch, während die andere runtergeht). Eine Geste zählt nach zwei bis drei sauberen
Wiederholungen und endet mit etwas Nachlauf, wenn du aufhörst (Hysterese) – Gehen, jemandem Winken, Gestikulieren beim
Reden, einmal nach etwas Greifen oder Schunkeln lösen nichts aus. Ihre Größe wird zur Stärke des Effekts, ihr Tempo
zum Schlag, der die Effekte anstößt.

**Einzel-Akzente (#279): einmal genügt.** Drei der Gesten lösen auch **sofort bei einem einzelnen, deutlichen
Schwung** aus – und mit jedem weiteren wieder: **Hochwerfen** (beide Hände schnell von unten bis über die Schultern),
**Schieben** (beide Hände schnell zur selben Seite, im gleichen Abstand) und **Aufreißen** (beide Hände vorn zusammen,
dann schnell weit auseinander – die halbe Ziehharmonika). Ein Schwung wird an deinem Körper in Schulterbreiten
gemessen: Er braucht einen Weg (beim Hochwerfen der mittlere Anstieg der Hände, bei Toleranz normal 0,9
Schulterbreiten) und ein Tempo (die beste Zehntelsekunde der langsameren Hand, normal 2,4 Schulterbreiten pro Sekunde),
beide Hände zusammen, und er muss an seinem Ziel enden (Hochwerfen über den Schultern, Aufreißen weit offen). Die
Toleranz des Akzents verschiebt beides: *genau* will 25 % mehr, *locker* 25 % weniger. Gehen, Reden, sich am Kopf
kratzen, Schulterzucken, Klatschen, langsames Strecken und ein Arm allein lösen nichts aus. Ein Treffer wirkt eine
Viertelsekunde voll und klingt in einer Sekunde aus; der nächste Schwung derselben Bewegung zählt ab dort, wo der letzte
endete – zum nächsten Hochwerfen müssen die Arme also erst wieder runter. **Kreisen und Schlängeln bleiben rhythmisch**
– ein halber Kreis oder ein einzelner Schlenker ist keine deutliche Geste. Einzel-Akzente brauchen das Skelett (seine
Schultern sind ihr Maß): mit Leucht-Markern allein zählen nur die rhythmischen Gesten.

**„Was eine Bewegung bewirkt“** in der Karte Bewegung:
- Sie zeigt und ändert **die Tabelle des gewählten Modus** (Stimmung, Flowtrack oder Dream Dance; bei Bewegung aus:
  die Tabelle von Dream Dance). Der Modus ist der Schalter für alles.
- **Was Dream sieht:** die Merkmale als Balken (blasser = unsicherer, mit der Quelle, aus der jedes kommt: Kamera,
  Marker, Licht, Sensor, Hand-KI), die erkannte Geste mit ihrer Sicherheit, dein Tempo pro Minute und ein Punkt, der
  mitschlägt.
- **Was eine Bewegung bewirkt** – die Tabelle: Jede Zeile ist „eine Bewegung → was sie steuert“, mit Schalter und
  Stärke; das grüne Licht zeigt eine Zeile bei der Arbeit. **+ Zeile** fügt eine hinzu, **✕** entfernt eine,
  **Eingebaute Tabelle** holt die ursprüngliche zurück. Eingebaut: Energie → Nachleuchten und Öffnung → Kaleidoskop
  (beide immer aktiv, jede abschaltbar), Hochwerfen → Rückkopplung, Ziehharmonika → Tunnel, Schieben → RGB-Versatz,
  Kreisen → Mandala, Schlängeln → Wellen, dein eigener Schlag → der Stoß auf den Schlag, Drehung → die Drehung der
  Effekte. Ziel kann jeder Effekt sein, alle Effekte zusammen, der Stoß auf den Schlag, die Drehung – oder einer der
  langsamen **KI-Regler** (Verwandlung, Traum-Anteil, Zoom-Sog, Drehung, Farbdrift; sie folgen frühestens in einer
  halben Sekunde und kommen auf den Regler obendrauf).
  Weitere Ziele: das Tempo der Bewegung im Bild, den Traum beruhigen, die direkte Interaktion (Malen, Anfassen,
  Impulse, Licht im Dunkeln, Bewegung formt die Effekte), der Inhalt nach Energie, der Schub auf die KI-Regler und
  das Prompt-Stück einer eigenen Bewegung (siehe [Eigene Bewegungen](#eigene-bewegungen--eine-bewegung-lernen)).
  Die Tabellen – eine je Modus – liegen in `~/.config/dream/dance.json`; nur dieser Mac und Dream Control können sie
  ändern.

**Die langsamen KI-Regler bleiben ruhig:** Früher schob Bewegung Verwandlung, Zoom, Drehung und Farbdrift an – die KI
braucht ein bis zwei Bilder, bis man das sieht, zu spät zum Tanzen. Das ist jetzt aus; die Zeile „**Bewegung schiebt
die KI-Regler**“ der Tabelle holt es zurück (ihr Regler bestimmt, wie stark).

**Dream Dance hat seine eigene Erkennung:** Was die Kamera des Macs erkennt, wird je Modus gewählt. Dream Dance erkennt
mit „Tanz: Hände (KI)“ (Standard) oder „Tanz: Leucht-Marker (2 Farben)“; Flowtrack und die Stimmung behalten ihre
eigene Wahl (Hände, Feuer/LED oder Marker). Wer für Flowtrack Feuer/LED wählt und dann zu Dream Dance wechselt, tanzt
wieder mit den Händen – der Tanz läuft nie auf bloßem Licht, bei dem eine Lampe oder ein helles Fenster für die Hände
stünde. Die Karte „Bewegung“ zeigt die Wahl des Modus, der gerade läuft.

**Quellen – Kamera, Marker, Sensor, einzeln oder zusammen:**
- **Hände (KI):** die Handgelenke des Körpermodells; der Körper gibt das Maß. Eine sichtbare Hand genügt für
  Hochwerfen und Kreisen.
- **Leucht-Marker (2 Farben)** – eine eigene Art der Bewegungserkennung, ganz ohne KI-Modell: ein leuchtender Marker
  an jeder Hand (LED-Armband oder das Handy selbst: Dream Control → „Dieses Gerät“ → „💡 Als Leucht-Marker leuchten“,
  siehe „Live-Kamera und Bewegung des Control-Geräts“) in zwei festen Farben – **Cyan, Magenta, Grün oder Blau**, voreingestellt
  links Cyan und rechts Magenta; nie Rot, Orange oder Gelb, das ist Feuer. Dream verfolgt den hellsten Fleck jeder
  Farbe in jedem Kamerabild, auch im Dunkeln; Lampen, Fenster und Feuer werden übergangen. Eine schnelle Hand
  verschmiert ihren Marker zu einem Streifen: Seine Länge zählt als Tempo. Kamera-Tipps: 60 Bilder pro Sekunde und
  eine kurze, feste Belichtung (das Häkchen „kurze Belichtung“, wo die Kamera es erlaubt); Farben, die in der
  Projektion nicht vorkommen, falls die Kamera sie sieht. Ohne Skelett schätzt Dream die Größe daran, wie weit die
  Hände in den letzten Sekunden gereicht haben, und ein ganzer Körper, der seitlich schunkelt, sieht aus wie Schieben.
- **Leucht-Marker zusätzlich zur Hand-KI** (Häkchen, bei „Hände (KI)“): beides zugleich – wo sie übereinstimmen,
  bestätigen sie sich; im Dunkeln und bei schnellen Bewegungen hat der Marker Vorrang.
- **Feuer/LED:** die zwei größten Lichter zählen als zwei Hände (Energie, Tempo, Hochwerfen, Kreisen – z. B. Poi).
- **Bewegungssensor** (ein StickS3 am Handgelenk, das Dream-Control-Handy in der Hand mit „🧭 Bewegung“, eine
  Handy-App, die OSC schickt – siehe „Sensor-Eingang“ und „Getragene Geräte“): schnell und unabhängig vom Licht.
  Allein liefert er Energie, Ruhe, Tempo und Schlag, die **Drehung des Arms** („Drehung des Arms (Sensor)“, eine
  Grundbewegung der Sätze) und seinen **Ruck** – ein kurzer, harter Ruck, gelesen aus der rohen Beschleunigung, der
  Akzent „Ruck des Arms (Sensor)“ und die Quelle „Schlag (Sensor)“; Lage, Öffnung und die Gesten der Kamera brauchen
  die Kamera. Zusammen: Ein Sensor, der im Tempo schwingt, das die Kamera sieht, bestätigt eine Geste (eine kleine
  Bewegung zählt dann eher); ein Ruck macht es den Einzel-Akzenten der Kamera eine Viertelsekunde lang leichter (ihre
  Schwelle ×0,7 – der Sensor spürt den Schwung, bevor die Kamera ihn ganz gesehen hat, also löst er früher aus); und
  fällt eine Quelle aus, macht die andere weiter. Ein ruhender Sensor (auf dem Tisch oder am anderen Arm) ändert
  nichts – ohne Sensor ist alles wie mit der Kamera allein.
- **Finger (Hand-KI, 21 Punkte je Hand)** (ein zweites Modell, einmal heruntergeladen, etwa 8 MB, es kostet etwas
  Grafikchip; es läuft von selbst, solange Dream Dance mit „Hände (KI)“ erkennt, nie bei Flowtrack – das Häkchen zeigt
  es nur): je Hand **Faust ↔ offene Hand**, **Finger gespreizt**, **Greifen** (Daumen
  an Zeigefinger, gehalten, bis sie klar auseinander sind) und **Schnippen** (die Hand schnellt auf). Sie kommen in den
  Merkmal-Strom (das Tanz-Labor zeigt sie). Rechne mit Grenzen bei Abstand, Dunkelheit und schnellen Bewegungen – die
  Anzeige zeigt, wann eine Hand verloren geht.

Von der Kamera wird dafür nichts gespeichert oder irgendwohin geschickt: Die Merkmale sind Zahlen, die die Bühne
selbst rechnet.

### Dream Dance: die Seite, die Kupplung, die Sets

**Die Seite.** Im Modus Dream Dance öffnet **Seite ↗** in der Karte Bewegung (oder Taste **L** auf der Bühne) die
Seite von Dream Dance in einem eigenen Fenster – für einen zweiten Bildschirm. Sie gehört nur diesem Mac (kein Handy
oder Tablet erreicht sie) und ist eine Zusatzansicht: Alles, was den Auftritt steuert, gibt es auch im Bedienfeld.
Die Seite liest die Bühne in dem Fenster, das sie geöffnet hat; sie hat keine eigene Steuerleitung und keine eigene
Kamera (nur die Sessions des Labors gehen direkt an Dream und zurück) – öffne sie also aus dem Bedienfeld, nicht über
ihre Adresse. Wird die Bühne neu geladen, findet die Seite sie
selbst wieder. Blockiert der Browser das Fenster, erlaube Pop-ups für Dream. Auf der Seite: die Kupplung, die
Erkennung, der Takt, darunter die Sätze mit den Sets (siehe [Die Sätze](#die-sätze--was-dein-tanz-bewirkt)), deine
eigenen Bewegungen (siehe [Eigene Bewegungen](#eigene-bewegungen--eine-bewegung-lernen)), deine Maße
(siehe [Deine Maße](#deine-maße--ruhig-und-wild)) und das Tanz-Labor.

**Die Kupplung** entscheidet, ob dein Tanz wirkt. Was Regler, Bedienfeld und ein MIDI-Controller einstellen, ist die
**Grundlage**; der Tanz wirkt **obendrauf** – ein Effekt mit 30 % von Hand und 40 % vom Tanz zeigt sich mit 70 %, und
ein Fader, den du beim Tanzen bewegst, verschiebt die Grundlage, während der Tanz obendrauf bleibt. **Gelöst** bleibt
nur die Grundlage. Einlegen blendet den Anteil des Tanzes in etwa einer Drittelsekunde ein; beim Lösen gleiten die
Werte in etwa 1,5 s sanft zum Hand-Wert zurück (#291), nie mit einem Ruck – so wechselst du nahtlos zwischen Tanzen und
Bedienen. Vier Wege, alle derselbe Schalter:
- der große Knopf auf der Seite und **Kupplung: eingelegt / gelöst** in der Karte Bewegung,
- Taste **K** auf der Bühne oder auf der Seite (im Modus Dream Dance),
- ein MIDI-Knopf: „**Taste: Kupplung ein/aus**“ anlernen (siehe [MIDI-Controller](#midi-controller)),
- der Knopf in Dream Control (Karte „Dream Dance“) – das Handy in der Tasche.
- der große Knopf eines StickS3 am Handgelenk, sobald du ihn im Bedienfeld erlaubt hast (siehe [Getragene Geräte](#getragene-geräte-sticks3-am-handgelenk)).

Der Balken unter dem Knopf auf der Seite zeigt, wie weit der Tanz drin ist. **Nach jedem Start ist die Kupplung
gelöst**: Dein Tanz bewirkt nichts, bis du sie bewusst einlegst – eine eingelegte Kupplung merkt sich Dream nicht
über einen Neustart hinweg (den Modus und das Bewegungs-Set schon). Gelöst ist deutlich zu sehen: Der Knopf ist leer
mit gestricheltem rotem Rand und zeigt „Kupplung: gelöst“, und die Zeile darunter sagt, dass dein Tanz noch nichts
bewirkt – in der Karte Bewegung, auf der Seite und in Dream Control gleich. Die Taste eines Armbands über OSC bleibt das „gut/schlecht“ des Labors, ebenso
die Seitentaste des StickS3.

**Bewegungs-Sets** sagen, was deine Bewegungen bewirken – eines je Stück oder Stimmung eines Auftritts, jedes ein paar
Sätze (siehe [Die Sätze](#die-sätze--was-dein-tanz-bewirkt)). Eingebaut: **Standard**, **Fließend** und **Wild**.
Wählen kannst du
- in der Karte Bewegung (Modus Dream Dance) oder in der Set-Leiste auf der Seite,
- mit einem MIDI-Knopf: „**Taste: nächstes Bewegungs-Set**“ geht sie der Reihe nach durch,
- in Dream Control,
- in einer Playlist-Szene: `"settings": {"dance_set": "waves"}` in einer Szene einer Playlist-Datei (die Schlüssel der
  eingebauten Sets sind `standard`, `waves` für Fließend und `fire` für Wild; ein eigenes Set mit seinem Namen).

**Erkennung.** Die Karte „Erkennung“ auf der Seite wählt, womit Dream Dance erkennt – **Tanz: Hände (KI)** oder
**Tanz: Leucht-Marker (2 Farben)** – und, unabhängig davon, die **Kamera** (die Kameras, die die Bühne kennt; die benutzte ist gewählt), und sagt, was
gerade läuft. Es ist die eigene Wahl des Tanzes
(dieselbe wie in der Karte Bewegung); womit Flowtrack erkennt, bleibt Flowtracks Sache. Nur du änderst die Erkennung:
nicht der Autopilot, nicht „Entlasten“, nicht ein Wechsel des Modus. Läuft nichts, sagt die Karte, warum und was zu
tun ist: ein anderer Bewegungsmodus oder Bewegung aus (auf Dream Dance schalten), die Kamera öffnet noch, das
KI-Modell für die Hände lädt oder ließ sich nicht laden, keine Kamera oder keine Erlaubnis, die Kamera des Macs ist
unter „Quellen“ in der Karte Bewegung ausgeschaltet. Solange der Browser noch keine Kamera genannt hat (das tut er,
sobald die Kamera erlaubt wurde), steht in der Liste nur „Kamera: wie Bild“, und eine Zeile darunter sagt das.

**Nach einem Update von Dream: die Bühne neu laden.** Die Seite liest das Bühnenfenster, das sie geöffnet hat. Ein
Bühnenfenster, das vor dem Update geladen wurde, läuft noch mit dem alten Skript und kann der Seite nicht alles
sagen, was sie zeigt; die Seite zeigt dann einen Hinweis mit dem Knopf **Bühne neu laden** statt halb
funktionierender Bedienelemente (das Bild setzt kurz aus, die Seite kommt von selbst wieder).

**Takt.** Die Seite zeigt deinen Takt (das Tempo deiner Wiederholung) und den Musik-Takt
nebeneinander, je mit einem Punkt, der mitschlägt, und sagt, wer den Takt gibt: dein Tanz, die Musik, beide
zusammen (auch im halben oder doppelten Tempo) oder zwei verschiedene Takte. Effekte auf dem Schlag stoßen beide
an – „Eigener Schlag → Schub auf den Schlag“ für deine Bewegung (Dream fügt ihn jedem Set hinzu), der Schlag der Musik
wie immer.

### Die Sätze – was dein Tanz bewirkt

Die Mitte der Seite von Dream Dance sagt in ein paar Sätzen, die man laut lesen kann, was dein Tanz bewirkt – sie sind
seine einzige Bedienung: **„Wenn ich [die Arme hochwerfe] → [reißt ein Tunnel auf]“**. Dream macht daraus die Regeln,
die seine Engine in jedem Bild anwendet (Kurve, Bereich und Glättung wählt Dream), und hält dabei jede Wirkung sichtbar.

**Der Weg des Signals.** Ein schmales Band oben im mittleren Teil zeigt die Kette, durch die deine Bewegung läuft:
**Erkennung → Bewegungen → Kupplung → Wirkungen → Stärke**. Jedes Glied leuchtet, solange es deine Bewegung durchlässt –
so siehst du auf einen Blick, wo sie hängen bleibt (niemand erkannt, Stillstand, Kupplung gelöst, nichts wirkt,
Stärke 0). Daneben die **Ampel**: Die Lampe ist grün, wenn nichts blockiert; drei Symbole leuchten rot für das, was
blockiert – 🔓 die Kupplung ist gelöst (Klick legt sie ein), 👤 niemand ist erkannt, ◉ LED-Marker sind gewählt, aber
keiner ist zu sehen. Die Worte dazu stehen beim Darüberfahren (und für Screenreader).

**Sätze in drei Spuren.** Jeder Satz sagt eine Sache, z. B. **„Wenn ich [die Arme hochwerfe] → [ziehen Spuren nach]“**:
- **Grundbewegung** (warmes Gelb, *solange du dich bewegst*) – 2 Sätze. Eine fließende Bewegung (viel bewegen, die
  Arme öffnen, mit den Händen kreisen, die Arme heben, #279: den Arm mit einem Bewegungssensor daran drehen) oder eine eigene Grundbewegung (siehe
  [Eigene Grundbewegungen](#eigene-grundbewegungen--ein-regler-durch-vormachen)) steuert eine Wirkung: „Wenn ich mich
  viel bewege → werden die Wellen stärker“.
- **Akzente** (kaltes Blau, *ein kurzer Moment*) – 4 Sätze. Eine Geste (die Arme hochwerfen, die Arme aufreißen,
  beide Hände zur Seite schieben, Kreise ziehen, Wellen machen, #279: mit dem Stick einen Ruck machen) oder eine
  eigene Bewegung löst eine Wirkung aus: „Wenn ich Kreise ziehe → blüht ein Mandala auf“. Hochwerfen, Aufreißen,
  Schieben und der Ruck lösen **sofort und jedes Mal** aus (siehe [Einzel-Akzente](#tanz)); Kreise und Wellen nach
  zwei, drei hintereinander.
- **Hände im Bild** (grün, *wo deine Hände sind*) – ein Satz aus Schaltern: „Meine Hände [malen Lichtspuren]
  [rühren das Bild um] [senden Impulse] [machen das Dunkel hell]“, höchstens zwei gleichzeitig.

Ist das Raumlicht an, hat die Auswahl der Wirkungen auch die Gruppe **Raumlicht** (#270): **Aufleuchten** und
**Lauflicht** für einen Akzent, **Helligkeit** für eine Grundbewegung – die LED-Kette tanzt mit, siehe
[Raumlicht (WLED)](#die-leds-tanzen-mit-dream-dance).

Die magentafarbene Hälfte eines Satzes ist deine Bewegung, die andere (in der Farbe ihrer Effekt-Gruppe umrandet) ist
das, was im Bild passiert. **Klick auf eine Hälfte ändert sie:** Die Bewegung öffnet eine Auswahl der Bewegungen
dieser Spur; die Wirkung öffnet eine Auswahl der Wirkungen nach Gruppen – was nicht passt (Wirkung wie Bewegung),
ist ausgegraut, und auf der Karte steht, warum (schon in „Wenn ich …“ – welcher Satz sie hat, dieselbe Gruppe wie die andere
Grundbewegung, dieselbe Gruppe wie eine Grundbewegung). Esc schließt ohne Änderung. **✕** entfernt einen Satz (mit
„Rückgängig“), **＋ Satz** fügt einen hinzu, solange die Spur nicht voll ist.

**Ein Strichmännchen für jede Bewegung (#279).** Jeder Satz beginnt mit einem kleinen, bewegten Strichmännchen seiner
Bewegung, und die Bewegungsauswahl zeigt es größer, mit einer Zeile, wie die Bewegung gemeint ist – so weißt du ohne
Ausprobieren, was Dream erkennt. Das Männchen macht genau, was die Erkennung erwartet: Das **Hochwerfen** geht in
einer Sechstelsekunde von den Hüften bis über den Kopf, hält kurz und kommt langsam zurück (einmal genügt); beim
**Schieben** gehen beide Hände zusammen von vor dem Bauch zur Seite; beim **Aufreißen** fliegen die Hände von
zusammen weit auseinander; **Kreise** laufen vor der Schulter etwa einmal pro Sekunde weiter, und die **Welle** wippt
hundertmal pro Minute (rhythmisch: zwei, drei, bevor sie zählen); die Grundbewegungen gehen langsam hin und her;
**Drehung** und **Ruck des Arms** tragen den Stick am Handgelenk; eine eigene Bewegung oder Grundbewegung zeigt ein
allgemeines Männchen. Die Auswahl sagt es auch in Worten: „Einmal genügt: …“, „Rhythmisch: … – ein halber Kreis reicht
nicht“, „Braucht einen Bewegungssensor am Arm (StickS3)“ – und solange kein Bewegungssensor sendet, sagen es die beiden Bewegungen des Arms auf ihrer Karte. Mit reduzierter Bewegung (Systemeinstellung) steht das
Männchen still in der Pose der Bewegung, und Pfeile sagen, wie sie geht. Dasselbe Männchen zeigt die Schritte von
[Deine Maße](#deine-maße--ruhig-und-wild).

**Stärke: drei Stufen.** Jeder Satz hat **leicht · mittel · stark** – jede Stufe deutlich anders, und auch „leicht“
sieht man klar (ein Satz ist da oder nicht, „fast nichts“ gibt es nicht). Kurve, Bereich und Glättung wählt Dream je
Bewegung selbst. Zum Abstimmen von allem zusammen dient **Stärke** in der Karte Bewegung des Bedienfelds (es ist auch
die Stärke der Stimmung, ein MIDI-Controller bewegt sie als „Bewegung: Stärke“, und das Band zeigt sie als letztes
Glied): Sie skaliert alle Wirkungen des Tanzes (0 = nichts, 1 = wie die Stufen sagen, bis 3).

**Toleranz eines Akzents.** Unter jedem Akzent: **erkennen genau · normal · locker** und ein Balken, wie sicher Dream
diese Bewegung gerade erkennt, mit einem Strich, ab dem sie zählt. Genau nimmt nur eine deutliche Bewegung (weniger
Fehlalarme), locker schon eine Andeutung (kommt leichter, ab und zu auch aus Versehen). Der Strich wandert mit der
Toleranz. Bei einem Einzel-Akzent ist der Balken der Schwung: wie weit und wie schnell er ging, gemessen an dem, was
zählt (ein Hochwerfen erreicht den Strich bei normal mit 0,9 Schulterbreiten bei 2,4 pro Sekunde; der Ruck mit etwa
30 m/s²). Der Lern-Wizard (unten) stellt sie für dich ein.

**Sehen, wie es wirkt.** Ein Satz leuchtet in der Farbe seiner Spur, solange er wirkt, mit einem Pegel (ein Satz, den
seine Gruppe oder das Budget zurückhält, leuchtet schwächer); ein Akzent blitzt, wenn seine Geste erkannt wird – und
mit jedem Einzel-Akzent, der auslöst. Links die
Live-Figur: Skelett bzw. Marker, jede Hand leuchtet in der Farbe der Wirkung, die gerade am stärksten wirkt.

**Ein neuer Satz durch Vormachen.** **＋ Neuer Satz: vormachen** – 1. die Wirkung antippen, die passieren soll,
2. bewegen: Dream schaut vier Sekunden zu und nimmt die deutlichste Bewegung (eine Geste für einen Akzent, sonst den Wert,
der sich am meisten geändert hat, für eine Grundbewegung), 3. **„Das war: Hochwerfen → Wellen?“** mit dem, was es
ersetzt – **Ja, so** · **Nochmal** · **Andere** (die Bewegung selbst wählen). War nichts eindeutig, bietet Dream an,
**sie beizubringen (3×)**: Mach die neue Bewegung dreimal vor, und sie wird eine eigene Bewegung auf einem Akzent mit
dieser Wirkung. Eine Wirkung, die in einem anderen Satz stand, wandert in den neuen.

**Dream hält jede Wirkung sichtbar – in der Engine, nicht nur auf der Seite.** Die Effekte bilden fünf Gruppen:
Symmetrie (Kaleidoskop, Mandala, Spiegeln), Raum (Tunnel, Wellen), Nachleuchten (Nachleuchten, Rückkopplung), Störung
(RGB-Versatz, Glitch, Pixel, Raster) und Farbe (Farbrotation). Aus einer Gruppe wirkt immer nur ein Effekt stark;
höchstens drei Gruppen wirken gleichzeitig stark – kommt ein Akzent dazu, tritt die schwächste der anderen zurück,
solange der Akzent dauert, und kehrt weich zurück. (Die Tabellen der Stimmung und von Flowtrack wirken so, wie ihre
Zeilen sagen.)

**Sets als Kartenreihe.** Alle Sets stehen nebeneinander; die eingebauten (**Standard**, **Fließend**, **Wild**) tragen 🔒,
das aktive ist umrandet. Klick auf eine Karte nimmt sie. Ein eingebautes Set kannst du direkt ändern: Es wird
**● geändert** (auf der Karte und in einem gelben Band) und wirkt sofort, wird aber nie überschrieben – das Band bietet
**Als neues Set speichern** mit einem Namensfeld, das du ausfüllst (Vorschlag: „Standard – mein“; Buchstaben, Ziffern,
Leerzeichen und `. + - –`, höchstens 32 Zeichen, kein Name doppelt) und **Verwerfen**. Ein eigenes Set zeigt
**Speichern** und **Verwerfen**, solange es geändert ist; auf seiner Karte benennt **✎** es um, **🗑** löscht es –
„Rückgängig“ in der Meldung holt es zurück. Nach dem Speichern steht die neue Karte da und ist aktiv, mit einer kurzen
Bestätigung. Wechselst du zu einer anderen Karte, bleiben die Änderungen des verlassenen Sets mit ● vorgemerkt – komm
zurück, um sie zu speichern oder zu verwerfen (bis dahin hält Dream sie im Speicher, nicht in der Datei; ein Neustart
von Dream verwirft sie). Gewählt wird das Set auch in der Karte Bewegung, mit einem MIDI-Knopf, in Dream Control und
mit `dance_set` in einer Playlist-Szene. Deine Sets (höchstens 24) und das aktive stehen in
`~/.config/dream/dance.json`, neben den Tabellen der Stimmung und von Flowtrack.

**Tabellen früherer Versionen werden Sets – einmal.** Bisher hatte Dream Dance eine Tabelle, die man Zeile für Zeile
änderte, und Bewegungs-Sets, die solche Tabellen waren. Beim ersten Start nach dem Update macht Dream daraus Sets aus
Sätzen, so gut es geht: Deine eigene Tanz-Tabelle (wenn sie keines der eingebauten Sets war) wird das Set **„Meine
Tabelle“** (in der Sprache des Systems), jedes eigene Set ein Set gleichen Namens (mit einer Zahl dahinter, wenn ein
eingebautes schon so heißt). Eine Zeile einer fließenden Bewegung (Energie, Öffnung, Hände kreisen, Höhe) wird eine
Grundbewegung, eine Geste oder eigene Bewegung ein Akzent mit der Stärke, die der der Zeile am nächsten ist, und die
Hände im Bild bleiben so eingeschaltet, wie sie waren (höchstens zwei); was ein Satz nicht sagen kann (Fingerwerte, die
KI-Regler, Wirkungen, die sich gegenseitig aufheben würden), fällt weg, und ist eine Spur voll, gehen die stärksten
Zeilen vor. Das Set, das in Gebrauch war, bleibt in Gebrauch. Schau sie dir einmal auf der Seite an – und ergänze, was
verloren ging. Eine Datei, die Dream nicht lesen kann, bleibt unangetastet, und die eingebauten Sets wirken.

**Hände (KI) heißt: Hände immer dabei.** Solange Dream Dance mit **„Hände (KI)“** erkennt, lädt Dream das Handmodell
(21 Punkte pro Hand) von selbst mit dem Pose-Modell, und deine Hände gehören immer zum Tanz (die Fingerwerte kommen in
den Merkmal-Strom). Flowtrack lädt das Handmodell nie. „Finger (Hand-KI)“ im Bedienfeld (unter „Kamera und Erkennung“)
und im Labor zeigt nur, ob es läuft – zu schalten gibt es nichts.

**Im Bedienfeld** zeigt die Karte Bewegung für Dream Dance, was ein Auftritt griffbereit braucht: was Dream gerade
erkennt, die Ampel (dieselben drei Symbole wie auf der Seite, die Worte beim Darüberfahren), die Kupplung, das Set und
die Stärke. „Was eine Bewegung bewirkt“ darunter zeigt, was Dream sieht; die Sätze selbst stehen auf der Seite.

**Einführung und Hilfe.** Beim ersten Öffnen der Seite hebt eine kurze Führung ihre Teile in der Reihenfolge des
Signalwegs hervor – was Dream sieht, die Kupplung, die Sätze, der Takt, Aufnehmen und Lernen –, je ein Satz,
**Weiter** geht weiter. **Hilfe aus** beendet sie und blendet die Erklärungen der Seite aus; das **?** im Kopf holt
beides zurück und startet die Führung neu (in diesem Browser gemerkt).

**„Gut“ und „schlecht“ haben die Seite verlassen.** Das Tanz-Labor auf der Seite behält **● Aufnehmen** für Sessions;
👍/👎 (und das Feedback per Stimme) stehen nicht mehr auf der Seite – das Lernen fragt dort „richtig erkannt?“. Ein
MIDI-Knopf (oder Fußtaster) und das Armband markieren eine Session weiterhin; Bedienfeld und Dream Control haben keine
Knöpfe 👍/👎 mehr.

### Eigene Bewegungen – eine Bewegung lernen

Unter den Sätzen steht **🕺 Eigene Bewegungen**: die Bewegungen, die du beigebracht hast, und der Wizard, der Dream
eine Bewegung beibringt – eine eingebaute genauer oder eine eigene. Starten mit **🎓 Bewegung lernen …** (oder Taste
**T**), mit **＋ Eigene Bewegung …** bei den Akzenten, mit **🎓 Nachlernen** an einer Bewegung der Liste oder aus
„Das war …?“, wenn Dream nichts Bekanntes gesehen hat.

1. **Wählen:** eine eingebaute Geste, eine deiner Bewegungen oder **＋ Neue eigene Bewegung**.
2. **5× vormachen.** Eine eingebaute Geste oder eine Bewegung, die du schon hast: fünfmal machen, mit einer kurzen
   Pause dazwischen – der Zähler geht jedes Mal weiter, wenn Dream sie erkennt. Eine neue Bewegung: drei Sekunden
   Countdown, dann läuft die Aufnahme; mach deine Bewegung **fünfmal hintereinander** vor (drei reichen, gib eine mehr:
   Die erste und die letzte, bei denen die Arme hoch- und wieder heruntergehen, zählen oft nicht). Dream findet die
   Wiederholungen selbst und zeigt sie sofort, jede als kleines Skelett in Endlosschleife; **✕** verwirft eine, die
   danebenging. Gib ihr einen **Namen** (Buchstaben, Ziffern, Leerzeichen und `. + -`, höchstens 32 Zeichen) –
   **Behalten und weiter →** behält sie auf diesem Mac.
3. **Gegenprobe: 30 Sekunden frei tanzen – ohne die Bewegung.** Dream zählt, wie oft es etwas anderes dafür halten
   würde (das verhindert Fehlalarme). **Überspringen** geht früher weiter.
4. **Prüfen.** Tanz mit und ohne sie: Jedes Mal, wenn Dream sie erkennt, erscheint ein Punkt und fragt –
   **👍 richtig erkannt** (Taste **G**) oder **👎 falsch erkannt** (Taste **B**) – #279: bei Hochwerfen, Schieben und
   Aufreißen ist jeder einzelne Schwung, der auslöst, ein eigener Punkt. **Fertig → Ergebnis**, wenn du genug
   hast.
5. **Ergebnis.** Punkte für Treffer, verpasste und Fehlalarme, und die **Toleranz**, die Dream daraus gewählt hat (die
   lockerste ohne Fehlalarm; haben alle welche, die mit den wenigsten). **Behalten** setzt sie auf den Akzent mit
   dieser Bewegung – eine neue Bewegung wird dann ein Akzent, mit der vorher gewählten Wirkung oder der ersten, die
   passt (das Set ist dann „● geändert“). **Noch eine Runde** macht vor, prüft gegen und bestätigt noch einmal – je
   mehr Runden, desto genauer kennt Dream sie.

Solange der Wizard läuft, nimmt die Erkennung diese Bewegung locker (jeder Kandidat zählt – du sagst, welche stimmten);
**✕** oder **Esc** beendet ihn, und eine neue, noch nicht behaltene Bewegung wird verworfen. Der schnelle Weg
(„Beibringen (3×)“ beim neuen Satz durch Vormachen) nimmt drei Wiederholungen und setzt die Bewegung sofort auf einen
Akzent.

- **Eine Bewegung** ist eine rhythmische Bewegung deiner Hände, wie die eingebauten Gesten: derselbe Weg immer
  wieder, eine Wiederholung in einer Drittelsekunde bis gut einer Sekunde (0,3–1,25 s). Eine Hand oder beide; gemessen
  wird am eigenen Körper, es ist also egal, wo du im Bild stehst und wie nah. Es geht mit allem, was Dream Dance
  erkennt (Hände per KI oder Leucht-Marker) – lerne eine Bewegung mit der Erkennung an, mit der du sie tanzen wirst.
  Höchstens 24 Bewegungen werden gespeichert.
- **Erkennung.** Die Bühne erkennt eine Bewegung wie eine eingebaute Geste: Sie vergleicht die letzten zwei
  Wiederholungen deiner Hände per Dynamic Time Warping mit der Bewegung, so dass auch eine Variante passt – etwas
  schneller oder langsamer (etwa das 0,7- bis 1,4-Fache des angelernten Tempos), größer oder kleiner, an jeder Stelle
  der Wiederholung –, ein anderer Weg der Hände, derselbe Weg im doppelten Tempo oder eine Schulterbreite höher aber
  nicht. Sie kommt nach **zwei bis drei Wiederholungen**; immer nur eine Geste zur Zeit. Die Größe der Bewegung ist
  ihre Stärke. Eine Bewegung, die einer eingebauten Geste ähnelt, geht ihr vor. Der Balken unter jeder Bewegung in der
  Liste zeigt, wie sicher Dream sie gerade erkennt; der Rahmen wird grün, solange sie die erkannte ist.
- **Was sie bewirkt**, ist ein Akzent: „Wenn ich „Lasso“ tanze → reißt ein Tunnel auf“ – sie wirkt also **nur bei
  eingelegter Kupplung** und gehört zum Set. Ihr **Prompt-Stück** (z. B. `fire, glowing embers`) wird in den Prompt
  eingemischt, solange ihr Akzent wirkt, so stark, wie die Stärke des Akzents sagt.
- **Umbenennen, ändern, löschen** in der Liste: Name und Prompt-Stück sind Textfelder (gespeichert, wenn du das Feld
  verlässt), **🗑** löscht nach einer Rückfrage auf dem Knopf selbst. Das Löschen einer Bewegung leert ihre Akzente (in
  deinen Sets und in noch nicht gespeicherten Änderungen) und entfernt ihre Zeilen aus den Tabellen.
- **Was gespeichert wird:** je Wiederholung die Merkmale, was die Quellen von den Händen sahen, die Punkte des
  Skeletts, die Hände in Körpereinheiten und ob die Kupplung eingelegt war, jeweils mit Zeit – die Frames einer
  Tanz-Session – und der mittlere Weg der Hände als Vorlage. **Nur Zahlen, nie ein Kamerabild.** Die Bewegungen
  liegen in `~/.local/state/dream/dance/moves/` auf diesem Mac; nur dieser Mac und Dream Control können sie lesen oder
  ändern, und nichts davon verlässt den Mac.

### Deine Maße – Ruhig und Wild

Die Grundbewegungen (Energie, Öffnung, Hände kreisen, Höhe) erreichen die Sätze über Bereiche, die Dream für Tanzende im
Durchschnitt wählt – das Ruhig der einen ist das Aufwärmen der anderen. **📏 Deine Maße** (unter den eigenen
Bewegungen) misst dich ein, sodass **dein Ruhig 0 %** und **dein Wild 100 %** für jeden Satz ist. Starten mit
**📏 Mich einmessen …** (im Abschnitt, neben „🎓 Bewegung lernen …“, oder Taste **M**). Nach drei Sekunden Countdown
sagt Dream in großen Worten, was zu tun ist, und eine kleine Skelettfigur daneben macht es vor (bei reduzierter
Bewegung im System steht sie still, mit Pfeilen); jeder Schritt hat einen Balken, die ersten anderthalb Sekunden sind zum
Hinkommen, und solange Dream dich nicht sieht, wartet der Schritt:

1. **Ruhig** (10 s): still stehen, Arme hängen locker – dein Ruhig von Energie, Höhe und dem Kreisen der Hände.
2. **Wild** (10 s): so wild tanzen wie in einer Show – das Oberste deiner Energie.
3. **Arme zu** (5 s): Hände vor dir zusammen – 4. **Arme auf** (5 s): weit auf – dein Bereich der Öffnung.
5. **Arme hoch** (5 s): so hoch sie reichen – das Oberste deiner Höhe.
6. **Hände kreisen** (8 s): lass die Hände so groß und so schnell kreisen wie in deinem Tanz – das Oberste ihres
   Kreisens. (Diese Grundbewegung ist das Kreisen der Hände, keine Drehung des Körpers.)
7. **Ergebnis:** je Grundbewegung ein Balken mit dem Standardbereich (grau) und deinem (violett), ein grüner Punkt, wo
   du gerade bist, und „jetzt … %“ zwischen deinem Ruhig und deinem Wild – beweg dich und schau hin. Eine
   Grundbewegung, die Dream nicht gut genug gesehen hat oder deren Ruhig und Wild zu nah beieinander liegen, behält den
   Standardbereich (es steht dabei). Gib einen **Namen** (z. B. deinen Vornamen; dieselben Regeln wie beim Namen eines
   Sets) und **Behalten** – deine Maße gelten ab jetzt. Ein Name, den es schon gibt, wird neu eingemessen (das Feld
   sagt es). **Noch einmal messen**, **Verwerfen**, **✕** oder **Esc** ändern nichts.

- **Wählen.** Die Chips über den Balken – **Standard-Maße** und alle eingemessenen Tanzenden – wählen, mit wessen
  Maßen der Tanz liest; **Standard-Maße** holt jederzeit die eingebauten Bereiche zurück. Das Panel hat dieselbe Wahl
  unter dem Bewegungs-Set („Maße: Kim“), und eine Playlist-Szene kann sie mitbringen (die Einstellung
  `dance_profile`). **🗑** neben den Maßen in Gebrauch löscht sie nach einer Rückfrage am Knopf selbst (dann gelten die
  Standard-Maße).
- **Was es bewirkt.** Die Engine auf der Bühne liest den Tanz durch die Maße in Gebrauch, bevor irgendeine Zeile der
  Tanz-Tabelle wirkt: dein Ruhig liegt, wo das Standard-Ruhig liegt, und dein Wild, wo das Standard-Wild liegt – so
  erreicht eine sanfte Tänzerin die volle Wirkung, und ein unruhiger Tänzer löst im Stehen nicht alles aus. Nur die vier
  Grundbewegungen werden so gelesen (Gesten, Hände, der Takt bleiben, wie sie sind), nur in Dream Dance (Stimmung und
  Flowtrack lesen die Bewegung, wie sie ist), und die Regeln bleiben: ein Effekt je Gruppe, höchstens drei Gruppen,
  die Mindestwirkung.
- **Was gespeichert wird:** je Person ein Name und vier Zahlenpaare, in `~/.config/dream/dance-profiles.json` auf
  diesem Mac – nie ein Kamerabild. Nur dieser Mac und Dream Control dürfen Maße behalten oder löschen; ein Gast ändert
  nichts. Die Namen der Tanzenden und der Bewegungs-Sets erfahren nur dieser Mac und Dream Control – nie das Handy
  eines Gasts und nie eine Ausgabe (Ausgabefenster, Dreamy Eyes, Traumfenster); ein Gast kommt ohne sie aus. Eine kaputte Datei wird übergangen: dann gelten die Standard-Maße.
- **Grenzen.** Die Standardbereiche sind die eingebauten, noch nicht aus echten Sessions gelernt. Miss dich mit der
  Erkennung ein, mit der du tanzt (Hände per KI oder LED-Marker), und an dem Ort, an dem du tanzt.

### Eigene Grundbewegungen – ein Regler durch Vormachen

Neben den vier eingebauten Grundbewegungen (viel bewegen, die Arme öffnen, mit den Händen kreisen, die Arme heben) kannst du Dream
eigene Grundbewegungen beibringen: einen **Regler** zwischen Zuständen deines Körpers, die du vormachst und benennst –
z. B. „aufrecht“ ↔ „tief in den Knien“ oder „nach links gelehnt“ ↔ „nach rechts gelehnt“. Unten auf der Seite
steht **🎚 Eigene Grundbewegungen**, zugeklappt und als **Für Fortgeschrittene** markiert – die eingebauten
Grundbewegungen brauchen nichts davon; der Titel klappt es auf, und es öffnet sich von selbst, wenn das Anlernen
beginnt. Starten mit **＋ Grundbewegung anlernen …** dort, mit **＋ Eigene Grundbewegung …**
bei den Grundbewegungen oder in der Bewegungswahl eines Grundbewegungs-Satzes (dann wird sie die Bewegung dieses
Satzes).

1. **Benennen:** die Grundbewegung und ihre Zustände – den bei **0** und den bei **1**, wenn du magst bis zu drei
   **Zwischenstufen** (**＋ Zwischenstufe**; sie liegen gleichmäßig, z. B. 0 · 0,5 · 1). Namen: Buchstaben, Ziffern,
   Leerzeichen und `. + -`, höchstens 32 Zeichen; keine zwei Zustände mit demselben Namen.
2. **Zustände zeigen.** Für jeden Zustand zählt Dream drei Sekunden herunter (Haltung einnehmen), dann **hältst** du
   ihn zweieinhalb Sekunden – ein wenig wiegen ist gut, dann lernt Dream ihn stabiler. Die Chips zeigen, welche
   Zustände fertig sind. Hat Dream dich in einem Zustand nicht gesehen, sagt es das, und du zeigst diesen nochmal.
3. **Ausprobieren.** Ein **Live-Pegel** folgt dir zwischen den Zuständen, die Zustände sind darauf markiert, und eine
   Zeile sagt, woraus Dream den Regler liest (z. B. „Füße ↕ 62 % · Knie ↕ 36 %“). **Behalten** speichert ihn auf diesem
   Mac und macht ihn zu einem Grundbewegungs-Satz (mit der Wirkung des Satzes, aus dem du gestartet bist, oder der
   ersten passenden Wirkung; sind beide Grundbewegungs-Sätze belegt, ersetzt er den zweiten und sagt das – das Set ist
   wie immer „● geändert“). **Nochmal** zeigt die Zustände noch einmal. Sehen die Zustände für Dream gleich aus oder
   laufen sie ineinander, entsteht kein Regler, und Dream sagt warum – zeig sie nochmal, unterschiedlicher, oder ändere
   die Zustände.

- **Lernen** ist eine kleine Regression wie bei Wekinator, so klein, dass sie sich erklären lässt. Was der Körper
  zeigt, sind ein paar Zahlen, gemessen an deinem eigenen Körper (jeder Punkt des Skeletts in Schulterbreiten von der
  Mitte der Schultern, wie weit eine Schulter über der anderen steht, und deine Hände) – wo du im Bild stehst und wie
  nah, spielt also keine Rolle. Dream nimmt die Werte, die sich zwischen den Zuständen ändern, gewichtet jeden danach,
  wie ruhig er war, während du einen Zustand gehalten hast (so steht der Regler still, wenn du stillhältst), und passt
  ihre Summe so an, dass jeder Zustand bei seinem Wert herauskommt; der Regler bleibt zwischen 0 und 1 und gleitet ein
  wenig (etwa eine Zehntelsekunde).
- **Erkennung.** Am besten mit **Hände (KI)** und dem ganzen Körper im Bild: Aus dem Skelett wird er gelesen. Mit
  LED-Markern allein liest Dream eine Grundbewegung nur aus deinen Händen (z. B. „Arme unten“ ↔ „Arme oben“). Lern sie
  mit der Erkennung an, mit der du sie tanzen wirst. Ist außer Sicht, woraus er gelesen wird (z. B. die Füße verlassen
  das Bild), ist der Regler unbekannt und sein Satz ruht.
- **Was sie bewirkt**, ist ein Grundbewegungs-Satz: „Wenn ich Richtung „tief in den Knien“ gehe → werden die Wellen
  stärker“ – er wirkt, solange du da bist, nur bei eingelegter Kupplung und nach denselben Regeln wie jeder Satz (eine
  Wirkung je Gruppe, höchstens drei Gruppen zugleich, das Minimum). Ihr Piktogramm ist eine Figur neben einem Regler.
- **In der Liste** zeigt jede Grundbewegung ihren Namen (ein Textfeld: gespeichert, wenn du es verlässt), ihre
  Zustände, woraus sie gelesen wird, und einen Live-Pegel dessen, was die Bühne gerade liest. **🎓 Nachlernen** zeigt
  die Zustände neu (Name und Sätze bleiben); **🗑** löscht nach einer Rückfrage auf dem Knopf selbst – ihre Sätze (in
  deinen Sets und in noch nicht gespeicherten Änderungen) sind dann leer. Höchstens 12 werden gespeichert.
- **Was gespeichert wird:** die Regression – je Körperwert seine Mitte, sein Gewicht und sein Anteil –, die Namen der
  Grundbewegung und ihrer Zustände und wo jeder Zustand herauskam. **Nur Zahlen und Namen, nie ein Kamerabild, nicht
  einmal die gezeigten Frames.** Sie liegen in `~/.local/state/dream/dance/faders/` auf diesem Mac; nur dieser Mac und
  Dream Control können sie lesen oder ändern, und nichts davon verlässt den Mac.

### Tanz-Labor

Das **🧪 Tanz-Labor** ist der untere Teil der Seite von Dream Dance. Es zeigt live, was Dream aus deinem Tanz macht,
damit sich die Tanzsteuerung
beim Tanzen abstimmen lässt:

- **Kamera, Skelett und Marker:** das Kamerabild mit dem erkannten Skelett, den Händen und den Leucht-Markern;
  **Handbahnen** zeichnen den Weg jeder Hand als verblassende Linie in ihrer Markerfarbe, **Mehrfachbelichtung** legt
  mehrere Posen der letzten zwei Sekunden blass übereinander, so dass eine Abfolge auf einen Blick zu sehen ist;
  **Kamerabild** aus lässt nur die Figur auf Schwarz. Es ist die große Ansicht links, direkt neben dem Merkmal-Strom –
  so vergleichst du, was Dream erkennt, mit dem, was der Strom daraus macht. Die Zeile darunter sagt, womit Dream
  erkennt und was es in diesem Bild gefunden hat (Skelett gefunden oder verloren, jede Hand mit Quelle und
  Sicherheit); ein Bild **ohne Skelett** bekommt einen roten Rahmen und „Skelett verloren“.
- **Ausgabe mit Effekten:** was das Publikum sieht.
- **Finger (Hand-KI):** die 21 Punkte jeder Hand vergrößert als Hand-Skelett, mit feinen Spuren der Fingerkuppen
  und – bei Mehrfachbelichtung – den letzten Handposen blass dahinter (ein Schnippen wird zur sichtbaren Folge);
  darunter Faust ↔ offene Hand, Spreizung, Greifen und Schnippen mit der Sicherheit der Hand-KI. Das Häkchen
  **Finger (Hand-KI)** unter der Ansicht zeigt, ob das Handmodell läuft (von selbst bei Dream Dance mit „Hände (KI)“).
  Eine leere Ansicht sagt, warum: Finger brauchen die Erkennung „Hände (KI)“ bei Dream Dance, das Hand-Modell lädt noch
  (einmal, ca. 8 MB), oder es ist keine Hand im Bild.
- **Merkmal-Strom:** Energie, Tempo, Phase, Öffnung, Hände kreisen, Höhe und Ruhe als laufende Kurven über die letzten
  12 Sekunden, die erkannte Geste als Band darüber und – sobald eine Hand gesehen wurde – die Fingerwerte je Hand. Wo
  ein Wert nicht bekannt ist (Hand verloren, kein Rhythmus), hat die Kurve eine **Lücke**, markiert mit einer
  gestrichelten roten Linie: Dort zeigen sich die Grenzen bei Abstand, Licht und Tempo. Wo das **Skelett verloren**
  ging, läuft ein blassrotes Band durch alle Kurven. Die Tabelle unter den Kurven sagt zu jedem Merkmal, **woraus es
  berechnet wird** (z. B. Öffnung: der Abstand der beiden Hände in Schulterbreiten), seine **Quelle jetzt** (Skelett,
  Leucht-Marker, Bewegungssensor …) und **wie sicher** es ist. In einer Wiedergabe stehen die Quellen nicht da – eine
  Sitzung speichert nur Werte und Sicherheiten.
- **Eine Zeile abstimmen** (auf der Seite von Flowtrack; Dream Dance hat dafür seine Sätze): eine Zeile der Tabelle wählen und ihr Ziel, ihre Kurve (gerade, früh, spät, S), den
  Eingang von … bis (das untere Ende ist die Schwelle), den Ausgang von … bis und die Glättung ändern. Ein kleines
  Bild zeigt die Kurve mit dem Live-Wert als Punkt. Jede Änderung **wirkt sofort**, Dream speichert sie, und
  **↶ Rückgängig** nimmt sie Schritt für Schritt zurück (bis zu 30 Schritte).
- **Feedback ohne Hände – „gut“ / „schlecht“:** Jedes speichert die **letzten Sekunden** (Regler, 1–15 s,
  standardmäßig 4) als Feedback-Moment: die Merkmale, die erkannte Geste, den Stand jedes Ziels und die benutzte
  Tabelle. Eine Notiz oben auf der Bühne bestätigt es. Wege, es zu sagen (#265: keine Knöpfe mehr im Bedienfeld, in Dream Control oder auf der
  Seite – dort fragt das Lernen „richtig erkannt?“): **per Sprache** – Taste V auf der Bühne halten, solange die Seite offen ist, und „gut“
  oder „schlecht“ sagen;
  eine **MIDI**-Taste oder ein Fußpedal (Ziele „Taste: Tanz-Labor –
  gut / schlecht“); die **Taste eines Armbands** per OSC (eine Adresse mit `btn` oder `button` darin, Wert 1 solange
  gedrückt): einmal drücken ist „gut“, zweimal innerhalb einer halben Sekunde „schlecht“. Feedback zählt, solange das
  Labor im Live-Tanz offen ist oder eine Aufnahme läuft.
- **Eine Session aufnehmen** (**● Aufnehmen**, Taste **R** oder aus Dream Control; höchstens 5 Minuten): dieselben
  Zahlen Bild für Bild, 30-mal pro Sekunde, mit deinem Feedback als Marken. Eine Aufnahme läuft weiter, wenn du das
  Labor schließt.
- **Sessions und Feedback:** die Liste von allem Gespeicherten, das Neueste zuerst. **▶** spielt eine Session ab:
  **Sie steuert statt des Live-Tanzes und wird dabei neu erkannt, als käme sie live** (#196: die Punkte der Kamera und
  die Rohdaten des Sensors gehen durch die heutige Erkennung – ihre Sets, Toleranzen und gelernten Bewegungen), so lässt
  sich eine Einstellung ausprobieren, ohne noch einmal zu tanzen – Strichmännchen, Hände und Kurven laufen mit. Die
  Zeitleiste zeigt die erkannten Gesten und die Feedback-Marken: oben wie aufgenommen, unten (heller) wie jetzt erkannt –
  eine geänderte Erkennung zeigt sich am selben Tanz; Abspielen/Pause, **1× · ½× · ¼×**, ein Regler für die Stelle (ein Klick auf das Band springt
  dorthin), **[ ab hier** / **bis hier ]** spielen einen Ausschnitt in Schleife (die Mehrfachbelichtung zeigt dann die
  Posen dieses Ausschnitts), **↩ Live** beendet es. **Feedback-Momente dieser Session** listet jede Marke mit dem, was
  erkannt wurde (eine rhythmische Geste, die einen guten Teil davon an war, sonst – #279 – der letzte Einzel-Akzent
  darin) und was die Bewegung gesteuert hat; ein Klick springt dorthin und spielt ihre Sekunden in Schleife.
  **⬇** schreibt eine Session als **Testdatei** für die Erkennung nach `~/.local/state/dream/dance/exports/` auf dem Mac (echte Bewegung: privat halten, nie ins öffentliche Repository – siehe „Tests“), **🗑** löscht sie (fragt auf dem
  Knopf noch einmal nach).

**Was gespeichert wird und wo:** nur Zahlen – Merkmale, Sicherheiten, die Punkte von Skelett und Händen (normierte
2D-Koordinaten), was Sensoren und Marker gemeldet haben, die Marken und die Tabelle. **Nie ein Kamerabild**; Dream
prüft jede Session, bevor es sie schreibt, und lehnt alles ab, was nicht Zahlen und kurze Namen sind. Die Dateien
liegen in `~/.local/state/dream/dance/`, nur für dich lesbar, und verlassen den Mac nie; nur dieser Mac und Dream
Control können sie auflisten, lesen, hinzufügen oder löschen – Gäste, Dreamy Eyes und Traum-Fenster nicht. Die Seite
kostet etwas Bildrate, solange sie offen ist (sie zeichnet Kamera und Kurven): Schließe ihr Fenster, wenn du sie nicht
brauchst.

**Aus Dream Control** (Karte „Dream Dance“): die **Kupplung**, das **Bewegungs-Set**, **● Aufnehmen** und **Seite am Mac** (öffnet die Seite am Mac – der Browser dort fragt womöglich, ob er das Fenster
erlauben soll). Die Karte sagt, was das Labor gerade tut, und bestätigt, was gespeichert wurde; alles andere – die
Ansichten, das Abstimmen, die Wiedergabe – ist am Mac.

<sub>[↑ Inhalt](#inhalt)</sub>

## MIDI-Controller

Ein MIDI-Controller mit Schiebe- und Drehreglern (z. B. ein älterer USB-Controller mit 8 Fadern, Master-Fader,
24 Potis und Transport-Tasten) steuert Dream live. Dream liest ihn direkt am Mac – egal welcher Browser, auch bei
Ausgabe auf dem Beamer. USB-Controller, die macOS ohne Treiber erkennt („class compliant“), gehen sofort; prüfen
unter Audio-MIDI-Setup → Fenster → MIDI-Studio einblenden. Geräte mit runden 5-pol-Buchsen brauchen ein
USB-MIDI-Interface. Ein- und Ausstecken im Betrieb geht; Dream sucht alle 3 s nach Geräten.

**Zuordnen (MIDI-Learn):** Im Bedienfeld unter „MIDI-Controller“ (oder am Handy unter „MIDI“) ein Ziel
wählen, **🎛 Lernen** klicken, dann am Controller den Regler drehen bzw. die Taste drücken – fertig. Die Liste darunter
zeigt alle Zuordnungen, ✕ löscht eine. Gespeichert wird in `~/.config/dream/midi.json` (nicht im Repository), sie
gelten also auch nach einem Neustart. Welche Nummern der Controller sendet, hängt von seinem Preset ab – einfach
ein Preset wählen und dabei bleiben.

- **Regler-Ziele:** Verwandlung, Traum-Anteil, Zoom-Sog, Drehung, Farbdrift, Drift, Musik-Reaktion, Bewegung,
  Pose-Stärke, **Master-Helligkeit** (0 = schwarz; wirkt auf Bühne, Ausgabefenster und Syphon), Effekt-Stärke,
  die Überblendung zwischen zwei Stilwelten (#224), **Tiefenlicht**, die **Lichtmuster entlang der Konturen**, die
  **Verwandlung des Motivs**, wie weit sein Material gewachsen ist, und das **Clip-Tempo**.
- **Tasten-Ziele:** Pause/Start, nächste Szene, Neu, neuer Seed, **Blackout an/aus** (Master auf 0 und zurück),
  Tap-Tempo, Muster weiter, nächste Stilwelt (#221; #224: die nach der Welt, die am meisten zu sehen ist), jeder der zwölf Effekte an/aus, Effekte neu würfeln, Effekte aus,
  „gut“ und „schlecht“ des Tanz-Labors, die **Kupplung** von Dream Dance ein/aus, das nächste Bewegungs-Set (#251) und
  **Ausgabe aufnehmen** an/aus (#276) und **der Eingang**: je eine Taste für Nur Traum, Kamera, Bild, Video und
  Leuchtspuren und eine für den nächsten Eingang, immer reihum.
- Regler gleiten weich zum neuen Wert (keine Sprünge) und bewegen sich im Bedienfeld und am Handy mit.
  Endlos-Drehregler (die nur „mehr/weniger“ senden) erkennt Dream nach wenigen Rasten selbst.
- Vorschlag für 8 Fader + Master: Verwandlung, Traum-Anteil, Zoom-Sog, Drehung, Farbdrift, Drift, Musik-Reaktion,
  Bewegung; Master-Fader = Master-Helligkeit; Tasten ▶ Pause/Start, ▶▶ nächste Szene, ◀◀ Neu, ■ Blackout.

## Drehregler-Box (8 Knöpfe am Empfänger)

Acht echte Drehknöpfe für die Hauptregler, ohne auf den Bildschirm zu schauen (#336): eine **M5Stack Unit 8Encoder**
(U153 – acht Endlos-Drehregler, die man auch drücken kann, ein Kippschalter, ein RGB-Licht neben jedem Knopf) am
**Grove-Anschluss des USB-Empfängers** (der AtomS3 Lite aus [Getragene Geräte](#getragene-geräte-sticks3-am-handgelenk),
der am USB des Macs bleibt). Sie ist ein Controller wie ein MIDI-Controller: dasselbe Anlernen, dieselbe Liste der Ziele,
dasselbe sanfte Gleiten.

**Anschließen:** das Grove-Kabel von der Unit in den Grove-Anschluss des Empfängers (die kleine weiße Buchse an der
Seite) – An- und Abstecken im Betrieb geht, der Empfänger sucht die Unit jede Sekunde. Der Empfänger braucht die
Firmware 1.2.0 oder neuer: `firmware/flash.sh atoms3-receiver` ([Aufspielen](#aufspielen-ein-befehl)). In der Karte „Steuerung (MIDI,
Sensoren)“ des Bedienfelds steht unter „Drehregler-Box“ „angeschlossen“, die Chip-Zeile zeigt 🎚 Drehregler-Box, und das
Licht jedes Knopfs leuchtet.

**Was die Knöpfe tun** (ohne eigene Belegung: die Hauptregler des neuen Bedienfelds):

| Knopf | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| bewegt | Verwandlung | Traum-Anteil | Drehung | Zoom-Sog | Farbdrift | Drift | Effekt-Stärke | Master-Helligkeit |

- **Drehen:** jede Raststufe ist ein Schritt – 1/50 des Reglerbereichs bei langsamem Drehen, bis zum Fünffachen bei
  schnellem. Der Regler gleitet hin und bewegt sich im Bedienfeld und auf dem Handy mit.
- **Drücken** eines Knopfs setzt seinen Regler auf den Standardwert (wie „Zurücksetzen“ für einen Regler).
- **Eine Auswahl auf einem Knopf** (#350): Ein Knopf kann auch „Taste: nächste Bewegung des Lichts“ nehmen – dann schaltet
  er durch die Bewegungen des Tiefenlichts, rechts die nächste, links die vorige, Schritt für Schritt; Drücken bringt Kreisen.
- **Das Licht** jedes Knopfs zeigt den Wert seines Reglers als Helligkeit, in einer eigenen Farbe pro Ziel (die Kacheln
  im Bedienfeld zeigen dieselbe Farbe); unbelegt: aus. Nichts blinkt. Solange Dream nicht zuhört (nicht läuft), sind die
  Lichter aus.
- **Der Schalter** tut nichts, bis du ihm eine Aufgabe gibst: ein Tastenziel (z. B. „Kupplung ein/aus“ oder „Blackout
  an/aus“ – wirkt bei jedem Umlegen) oder ein Reglerziel (an = höchster Wert, aus = niedrigster). Das Licht daneben
  leuchtet in der Farbe dieses Ziels, solange er an ist.
- **Zwei Ebenen mit dem Schalter:** Bei Schalter **an** kann jeder Knopf etwas anderes bewegen. Schalter an, Ziel
  wählen, **🎛 Lernen** klicken und am Knopf drehen: Das ist die zweite Aufgabe des Knopfs, nur bei Schalter an. Schalter
  aus, und er tut wieder seine erste. Ein Knopf ohne zweite Aufgabe tut in beiden Stellungen dasselbe. Die Lichter
  folgen der Ebene, die gerade gilt; das Licht neben dem Schalter leuchtet weiß, solange eine zweite Ebene benutzt wird
  (außer der Schalter hat selbst eine Aufgabe und Farbe). Die Kachel des Knopfs zeigt beide Aufgaben, die geltende
  hell. **✕** in der zweiten Zeile entfernt sie (Schlüssel `box:k1+` … `box:k8+`).

**Einen Knopf ändern (anlernen):** in der Karte „Steuerung (MIDI, Sensoren)“ das Ziel in der MIDI-Liste wählen,
**🎛 Lernen** klicken, dann am Knopf drehen (oder den Schalter umlegen) – fertig, wie beim MIDI-Controller. Ein Knopf nimmt
ein Reglerziel, der Schalter beides. **✕** auf der Kachel eines Knopfs lässt ihn unbelegt (er behält dann auch keine
Standardbelegung; neu anlernen gibt ihm wieder eine Aufgabe). Gespeichert in `~/.config/dream/midi.json` bei den
MIDI-Belegungen (Schlüssel `box:k1` … `box:k8`, `box:sw`). Gäste (Dream Remote) können sie nicht ändern.

**Fehlersuche:**
- „Drehregler-Box: nicht angeschlossen“ – ist der Empfänger da (Karte „Getragene Geräte“)? Steckt das Grove-Kabel im
  Anschluss des Empfängers? Den Empfänger mit 1.2.0 oder neuer bespielen.
- Ein Knopf springt zwei Schritte pro Raststufe oder lässt welche aus: die Firmware zählt zwei Zählschritte der Unit als
  eine Raststufe (`COUNTS_PER_DETENT` in `firmware/lib/DreamRadio/src/DreamKnobs.h`); eine Unit, die anders zählt, braucht
  dort eine andere Zahl und den Empfänger neu bespielt.
- Die Lichter bleiben aus: Dream läuft nicht, oder der Knopf ist unbelegt.

**Grenzen:** eine Drehregler-Box (an einem Empfänger); die Box selbst hat keinen Funk – sie hängt immer am Empfänger.

<sub>[↑ Inhalt](#inhalt)</sub>

## Sensor-Eingang (Bewegung im Dunkeln: Handy am Arm, später Armband)

Bewegungssensoren am Körper funktionieren auch im Dunkeln und bei sehr schnellen Bewegungen. Dream nimmt alles, was
per OSC Zahlen schickt (UDP, Port **7020**, anderer Port: `DREAM_SENSOR_PORT=…` in `~/.config/dream/dream.env`) –
nur von Geräten im Heimnetz. **Der bevorzugte Weg braucht keine Extra-App:** Das Dream-Control-Gerät selbst schickt
seine Bewegung („🧭 Bewegung“, siehe „Live-Kamera und Bewegung des Control-Geräts“); seine Kanäle heißen `/device/…`,
und es kann dabei zugleich als Leucht-Marker leuchten. Die Sensor-Apps unten sind die Alternative – sie **können nicht
leuchten** (eine App wie Sensors2OSC oder ZIG SIM zeigt ihren eigenen Bildschirm, und Dream wüsste ihre Farbe nicht):
Für ein Handy, das Sensor und Marker in einem ist, Dream Control nehmen. Ein Browser meldet die Drehrate in Grad pro
Sekunde, die Apps in rad/s; Dream rechnet die des Handys um, damit Energie und Drehung eines Handys und eines
OSC-Sensors dasselbe bedeuten.

**Mit dem Handy am Unterarm** (Android, z. B. App *Sensors2OSC*; iPhone z. B. *ZIG SIM*):
1. Dream mit `./dream.sh --lan` starten (sonst nimmt es nur Daten vom Mac selbst an).
2. In der App als Ziel die IP des Macs (`ipconfig getifaddr en0`) und Port 7020 eintragen; Beschleunigung,
   Gyroskop und Orientierung (bzw. Rotation) einschalten, Senden starten.
3. Im Bedienfeld unter **Sensor-Eingang** erscheint „… Werte/s von …“ und darunter die Messwerte als Balken.

**Zuordnen:** Ziel wählen (z. B. Zoom-Sog), **📡 Lernen** klicken und 2 Sekunden lang genau die Bewegung machen, die
es steuern soll (z. B. Arm hoch/runter oder das Handy neigen). Dream nimmt den Messwert, der sich jetzt deutlich mehr
bewegt als im Moment davor – ein Gerät, das kurz vorher geschwungen oder gedreht wurde, lernt genauso. Ein gleichmäßiges
Drehen oder Neigen (Ausrichtung) gewinnt vor einem Schütteln, ein Winkel vor dem Beschleunigungssensor, den jeder Schlag
durchrüttelt; Drehrate und Beschleunigung ohne Schwerkraft nimmt Dream nur, wenn sich sonst nichts bewegt hat, denn sie
springen um null. Die gezeigte Bewegung ist der ganze Bereich des Reglers (mindestens etwa 10° Neigung, damit bei einer
winzigen Lernbewegung nicht das Rauschen des Sensors steuert), und eine kleine tote Zone hält den Regler still, solange
das Gerät ruht – auf den Tisch gelegt, bleibt er stehen. Ein Ziel neu lernen ersetzt seinen Messwert (ein Messwert je Ziel). ⇅ kehrt die Richtung um, ✕ löscht.
Gespeichert in `~/.config/dream/sensors.json` (nicht im Repository); mit einer früheren Version gelernte Zuordnungen
behalten den alten, selbst angepassten Bereich (jetzt nie enger als das Rauschen des Sensors) – für das ruhigste
Ergebnis neu lernen.

**Bewegungs-Modi:** Solange ein Modus darauf hört (und diese Art von Quelle nicht abgeschaltet ist), geht das Gyroskop (eine Adresse mit `gyro` oder `rotation_rate`
darin) zusätzlich unverändert an die Tanz-Erkennung – Energie, Tempo und Schlag ohne Kamera und eine zweite Meinung
mit Kamera (siehe [Tanz](#tanz)) – und mit ihm die rohe Beschleunigung des führenden Sensors, aus der die Bühne den
Ruck des Arms liest (#279: der Akzent „Ruck des Arms“, die Quelle „Schlag (Sensor)“). Zuordnen muss man dafür nichts. Das geht auch, wenn Port 7020 von einem anderen
Programm belegt ist: Die Bewegung des Dream-Control-Geräts kommt über dessen Verbindung.

**Die Taste eines Armbands:** Eine Adresse mit `btn` oder `button` darin (Wert 1 solange gedrückt, z. B.
`/band/1/btn`) ist eine Taste – Dream gibt jeden Druck einmal an die Bühne weiter, egal wie lange sie gehalten wird.
Heute gibt sie Feedback im [Tanz-Labor](#tanz-labor) (einmal „gut“, zweimal „schlecht“).

**Schlag (Peitschenschlag):** Eine kräftige, ruckartige Bewegung ist ein Impuls (höchstens alle 0,25 s). Unter
„Schlag →“ festlegen, was er auslöst: Blitz, Dreh-Ruck, neues Motiv, nächste Szene oder Blackout;
„Schlag-Empfindlichkeit“ regelt, wie kräftig er sein muss – auch ganz oben muss ein Schlag deutlich über dem eigenen
Zittern des Geräts liegen, ein Handy auf dem Tisch löst also nichts aus. Das Bedienfeld zählt die Schläge neben den
Werten/s („· Schläge 3“): blitzt die Bühne ohne Schlag, zeigt die Zahl, ob es vom Sensor kam. **Schwung** (wie schnell sich das Handgelenk dreht)
steht im Bedienfeld. Die Werte laufen über dasselbe weiche Gleiten wie beim MIDI-Controller.

Ideen: Armhöhe → Zoom-Sog oder Master-Helligkeit, Handgelenk drehen (Rollen) → Drehung, Kippen → Farbdrift,
Schlag → Blitz. Ein StickS3 am Handgelenk sendet genauso, mit seinem Knopf als Kupplung – siehe
[Getragene Geräte](#getragene-geräte-sticks3-am-handgelenk); der geplante Finger-Handschuh
(Ticket #39) ebenso.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Getragene Geräte (StickS3 am Handgelenk)

Ein **M5Stack StickS3** am Handgelenk schickt die Rohdaten seines Bewegungssensors per WLAN an Dream – ganz ohne
Handy. **Getragen braucht er keinen Handgriff:** Eingeschaltet verbindet er sich von selbst mit dem bekannten WLAN und
mit Dream, sendet und kommt nach einem Abbruch von selbst wieder – er kann in einem einfachen Band stecken, wo man sein
Display nicht sieht und seine Tasten nicht drückt. Wahlweise ist sein großer Knopf die **Kupplung** von Dream Dance,
mit Tönen, die sagen, was Dream bestätigt hat. Mit einem **M5Stack AtomS3 Lite** am USB des Macs als Empfänger (#278)
schickt der Stick **per Funk direkt an den Mac** (ESP-NOW) statt durchs WLAN – schnell und stabil auch bei vollem oder
gestörtem WLAN; ohne Empfänger fällt er von selbst aufs WLAN zurück. Die Firmware beider liegt in diesem Repository
(`firmware/`); ein Befehl spielt sie auf ein Gerät.

### Was du brauchst

- **M5Stack StickS3** (ESP32-S3, Bewegungssensor BMI270, zwei Tasten, 1,14″-Display, Lautsprecher, 250-mAh-Akku,
  USB-C). Der Akku hält mit Dream **etwa drei Stunden** (eine Schätzung: Das WLAN schickt 50 Werte pro Sekunde; miss
  selbst nach – das Bedienfeld zeigt den Akku).
- Ein **Band** dafür: ein einfaches Neoprenband, ein Sport-Armband mit Tasche oder ein M5Stack-Uhrenarmband für die
  Stick-Reihe. Es darf beim Schwingen des Arms nicht rutschen (mit Feuer: siehe den Sicherheitshinweis bei
  [Flowtrack](#flowtrack)).
- Ein USB-C-**Datenkabel** zum Aufspielen vom Mac aus.
- Wahlweise, für den Funk direkt zum Mac (#278): ein **M5Stack AtomS3 Lite** (ESP32-S3, ein Knopf, ein RGB-Licht,
  USB-C, etwa 24 × 24 mm) – er bleibt am Mac angesteckt (direkt oder mit kurzem Kabel, am besten dort, wo er die
  Tanzfläche „sieht“).

### Aufspielen (ein Befehl)

```bash
firmware/flash.sh sticks3            # der StickS3 per USB-C angesteckt
firmware/flash.sh atoms3-receiver    # der AtomS3 Lite, der USB-Empfänger (#278)
```

**Einer nach dem anderen:** Beide sind ESP32-S3-Boards mit denselben USB-Kennungen, das Skript kann sie am USB nicht
unterscheiden. Es braucht immer den Namen des Geräts, und sind zwei solche Boards angesteckt, spielt es nichts auf
(Rückgabe 4, mit einer klaren Zeile), außer du nennst den Port mit `--port` (`firmware/flash.sh --list` zeigt sie). Also:
nur das eine anstecken, aufspielen, dann das andere. Während es aufspielt, lässt ein laufendes Dream seine USB-Ports los
(das Skript legt eine Notiz `flashing` in Dreams State-Ordner) – Dream muss nicht beendet werden und findet den Empfänger
danach von selbst wieder.

Das Skript macht alles selbst und fragt nichts: Es installiert [PlatformIO](https://platformio.org) mit
`uv tool install platformio`, falls es fehlt, findet den Stick an seinen USB-Kennungen, baut die Firmware (jede
Version ist in `platformio.ini` festgeschrieben), spielt sie auf, versucht es bei einem Fehler noch einmal und endet
mit einer klaren Zeile – „Done: … has the new firmware.“ oder was schiefging. Du kannst also auch einfach Claude
bitten: „Spiel die Firmware auf den Stick.“

- `firmware/flash.sh --list` zeigt die gerade angesteckten Boards (und welche Firmware zu welchem passt).
- `firmware/flash.sh sticks3 --port /dev/cu.usbmodem1101` nimmt diesen Port, statt zu suchen (mehrere Boards
  angesteckt).
- Rückgabewerte: 0 fertig · 1 Bauen oder Aufspielen gescheitert (zweimal) · 2 falscher Aufruf · 3 kein solches Board
  gefunden · 4 mehrere gefunden (eins mit `--port` wählen) · 5 PlatformIO fehlt und ließ sich nicht installieren.

Wird der Stick nicht gefunden oder scheitert das Aufspielen: seinen **Ein-/Aus-Knopf** (seitlich) etwa zwei Sekunden
halten, bis das grüne Licht innen blinkt (Download-Modus), dann den Befehl wiederholen. Der AtomS3 Lite: seinen Knopf
(die ganze Oberseite ist der Knopf) beim Anstecken halten. Nach dem Aufspielen startet der AtomS3 von selbst neu (#303:
über seinen Watchdog); bleibt sein Licht dunkel, ihn einmal ab- und wieder anstecken.

**Versionen** (#303, fest in jeder `platformio.ini`): PlatformIO-Plattform `espressif32` 9.0.0 (Arduino-Kern 3,
ESP-IDF 5), M5Unified und M5GFX 0.3.1, WiFiManager 2.0.17; Firmware 1.2.0 auf dem StickS3 und auf dem Empfänger (#336: die Drehregler-Box braucht sie). Ein Stick und ein Empfänger mit älterer Firmware
verstehen sich weiter, auch mit Dream – Funk und serielle Leitung sind unverändert –, aber erst beide neu aufgespielt
haben die Fehlerbehebungen. `pio device monitor` zeigt, was ein Board beim Laufen schreibt
(beim Empfänger vorher Dream beenden: Solange Dream läuft, gehört sein Port Dream). Bei einem Funkproblem mit `PLATFORMIO_BUILD_FLAGS=-DDREAM_RADIO_LOG`
vor dem Befehl flashen: Der Stick schreibt dann alle zwei Sekunden, was er gesendet und empfangen hat, der Empfänger eine
Zeile `# radio …` mit dem, was bei ihm ankam (Dream übergeht diese Zeilen).

### WLAN einrichten (kein WLAN-Passwort im Code)

Einmal, bevor der StickS3 ins Band kommt. Der erste Start (oder ein Start mit **gehaltener Taste B**) öffnet fünf
Minuten lang einen Einrichtungs-Hotspot – kennt der Stick sein WLAN, öffnet er ihn nie von selbst und wartet auf
niemanden:

1. Das Display zeigt den Namen des Hotspots (`Dream-StickS3-…`) und ein eben ausgedachtes **Passwort**.
2. Mit Handy oder Mac in diesen Hotspot gehen; die Einrichtungsseite öffnet sich von selbst (sonst http://192.168.4.1).
3. Dein WLAN wählen und sein Passwort eingeben. Das Feld **„Dream: address of the Mac“** bleibt leer – Dream wird von
   selbst gefunden. Nur wenn das nicht klappt (ein Netz, das mDNS sperrt): die Adresse des Macs eintragen
   (`ipconfig getifaddr en0`), mit `:Port`, falls Dreams Sensor-Port nicht 7020 ist.
4. Speichern. Der Stick behält das WLAN in seinem eigenen Speicher und verbindet sich ab jetzt von selbst – bei jedem
   Start und wieder, wann immer das WLAN eine Weile weg war.

Dream muss mit `./dream.sh --lan` laufen (sonst hört es nur auf diesem Mac); dann kündigt es seinen Sensor-Port im
WLAN an (mDNS `_dream-osc._udp`, mit dem Bonjour von macOS). Das Bedienfeld sagt unter **Steuerung → Getragene Geräte**,
welcher Port das ist.

### Koppeln: den Knopf des StickS3 erlauben

Die Bewegung eines StickS3 zählt sofort (wie jeder Sensor im Heimnetz, als Quelle **Armband** in der Karte Bewegung).
**Sein Knopf bewegt die Kupplung erst, wenn du es erlaubst** – so legt ein verirrtes Paket im WLAN nie deinen Tanz ein:

1. StickS3 einschalten. Im Bedienfeld unter **Steuerung → Getragene Geräte** erscheint er („StickS3 E5F6 – da · 50
   Werte/s · Akku 80 %“).
2. **Kupplung erlauben** klicken. Dream gibt dem Stick einen eigenen Schlüssel; sein Display wechselt von „allow in
   Dream“ zur Kupplung. Ab jetzt ist der Knopf eine Kupplung wie Taste K oder ein MIDI-Knopf – auch nach einem
   Neustart von Dream oder Stick.
   Sagt die Zeile, der Stick habe seinen Schlüssel nicht bekommen (er war eine halbe Minute nicht erreichbar):
   zurücknehmen und neu erlauben.
3. **Zurücknehmen** nimmt es zurück (jederzeit wieder erlaubbar; ein neu bespielter Stick braucht die Erlaubnis neu).

### Der USB-Empfänger: Funk direkt zum Mac (AtomS3 Lite, #278)

Der AtomS3 Lite am USB des Macs nimmt die Pakete des Sticks per Funk an (**ESP-NOW**: vom Handgelenk direkt zum Mac,
kein Router, kein WLAN dazwischen) und reicht sie über seine USB-Leitung an Dream weiter. Dream findet ihn von selbst
(keine Einstellung, kein `--lan` nötig dafür) und gibt die Pakete in denselben Weg wie übers WLAN: dieselbe Bewegung,
dieselbe Kupplung, dieselbe Zeile im Bedienfeld. Die **Verzögerung** steht in der Zeile („per Funk · 50 Werte/s ·
≈ 3 ms“) – Ziel ist unter 10 ms; übers WLAN sind es oft 5–50 ms, und sie springt, wenn das WLAN voll ist.

**Einrichten (einmal):**

1. Beide aufspielen, nacheinander (oben): `firmware/flash.sh atoms3-receiver`, dann `firmware/flash.sh sticks3`.
2. Den AtomS3 Lite an den Mac stecken und Dream starten (oder laufen lassen). Im Bedienfeld unter **Steuerung →
   Getragene Geräte** erscheint eine Zeile „📡 AtomS3 receiver …“, sein Licht wird **rot** (noch kein Armband).
3. **Koppeln** – blind, am Stick nichts zu drücken: den Knopf des Empfängers **2 Sekunden** halten (sein Licht blinkt
   weiß; oder im Bedienfeld **Armband koppeln** klicken), dann den **StickS3 einschalten**, nahe am Empfänger, innerhalb
   von 30 Sekunden. Bei jedem Start fragt der Stick zuerst auf allen Kanälen, ob ein Empfänger auf ihn wartet (etwa
   zwei Sekunden); der Empfänger gibt ihm einen eigenen Schlüssel und blinkt **dreimal grün**, der Stick spielt zwei
   steigende Töne und zeigt „paired“. Seine Bewegung zählt sofort, und weil du den Knopf des Empfängers gedrückt hast –
   das Wort des Besitzers, wie das Erlauben im Bedienfeld –, ist sein Knopf sofort die Kupplung (**Zurücknehmen** im
   Bedienfeld nimmt das zurück wie bei jedem Stick).
4. Fertig: Ab jetzt findet der Stick seinen Empfänger bei jedem Start von selbst.

**Das Licht des Empfängers:** **grün** = ein Armband ist per Funk da und die Kupplung **eingelegt** · **blau** = da,
Kupplung **gelöst** · **rot** = kein Armband (per Funk) · **gelb** = Dream hört nicht zu (läuft nicht) · **weiß
blinkend** = Koppeln (30 s). Dreimal grün geblitzt: gekoppelt; dreimal rot: alle vergessen.

**Der Knopf des Empfängers:** kurz gedrückt schaltet er die **Kupplung** um – wie Taste K, ein MIDI-Knopf oder das
Handy (ein kurzes weißes Blitzen sagt, dass es bei Dream ankam; zweimal gelb: Dream hört nicht zu, nichts geändert).
Das Bedienfeld zeigt „📡 Kupplung am Empfänger eingelegt“. 2 s gehalten: Koppeln. 10 s gehalten: **alle gekoppelten
Armbänder werden vergessen**.

**Zurück aufs WLAN:** Bekommt der Stick keine Antwort von seinem Empfänger (abgesteckt, Mac schläft, außer Reichweite),
sucht er ihn einmal auf allen Kanälen (etwa zwei Sekunden) und geht dann wie bisher ins WLAN (wenn eins eingerichtet
ist) – die Zeile im Bedienfeld sagt „über WLAN“. Ist der Empfänger wieder da, sagt Dream es dem Stick übers WLAN, und er
wechselt von selbst auf Funk (ein Stick, der ihn nicht erreicht, wartet eine Minute, bevor er es wieder versucht, nach
jedem weiteren Fehlschlag doppelt so lange – so wird er nicht immer wieder aus dem WLAN geholt); ist er eine halbe
Minute im WLAN ohne Dream, versucht er es auch selbst wieder beim Empfänger. Ein Stick, der seinen Empfänger kennt, aber kein WLAN, sucht einfach weiter den Empfänger. Zu drücken ist
in keinem Fall etwas.

**Der Kanal:** Der Empfänger ist nie in einem WLAN, er bleibt auf einem festen Funkkanal – **1**, außer du setzt
`DREAM_ESPNOW_CHANNEL=6` (1 … 13) in `~/.config/dream/dream.env`; Dream sagt es dem Empfänger. Ein Stick auf Funk ist
auch nicht im WLAN (ein Funkteil, ein Kanal zur Zeit), lernt den Kanal beim Koppeln und findet einen geänderten Kanal
von selbst. Wähle einen abseits deines WLANs (die Einstellungen des Routers zeigen es; WLAN auf 1: nimm 6 oder 11, auf
6: nimm 1 oder 11) – der Funk geht auf jedem, aber je weniger dort los ist, desto stabiler. **WLED** (#212) und die
Hue-Lampen sind nicht betroffen: Sie bleiben im WLAN, Dream spricht mit ihnen wie bisher.

**Sicherheit:** Gehört werden nur Sticks, die mit dem Empfänger gekoppelt sind – der Empfänger führt seine eigene Liste
(höchstens sechs; ein siebter verdrängt den am längsten gekoppelten) und verwirft jedes andere Paket, Dream prüft es noch
einmal und dass ein Paket den Stick nennt, von dem es kam. Alles zwischen einem Stick und dem Empfänger ist
**verschlüsselt**, mit einem eigenen Schlüssel dieses Sticks (beim Koppeln zufällig erzeugt; er geht einmal, im
30-Sekunden-Fenster, unverschlüsselt vom Empfänger zum Stick). Die Kupplung braucht weiterhin das Token des Sticks aus
#277. Dem Empfänger selbst wird vertraut, weil er am USB des Macs steckt, wie Taste K.

**Akku:** Auf Funk hört der Empfangsteil des Sticks ständig zu (ESP-NOW kann zwischen den Paketen nicht schlafen wie das
WLAN im Modem-Schlaf), der Akku hält deshalb womöglich **kürzer als übers WLAN** – noch nicht gemessen; das Bedienfeld
zeigt den Akku.

### Anlegen und benutzen

StickS3 einschalten, ins Band an Unterarm oder Handgelenk stecken – das ist alles: Er sendet seine Bewegung, sobald er
Dream gefunden hat, und das Bedienfeld zeigt ihn (unten). **Die Kupplung** kommt wie bisher aus dem Bedienfeld, von
Taste K, einem MIDI-Knopf oder aus Dream Control (das Handy in der Tasche) – dafür braucht der Stick keine Hand.

**Taste A** (die große vorne) ist wahlweise eine eigene Kupplung, sobald erlaubt (oben). Weil man das Display oft
nicht sieht, **sagt** der Stick, was Dream bestätigt hat: **zwei steigende Töne** = eingelegt, **zwei fallende Töne** =
gelöst, **ein tiefes Brummen** = Dream hat nicht bestätigt (keine Verbindung oder der Stick ist nicht erlaubt) – dann
hat sich nichts geändert. Das Display zeigt, wo man es sieht, dasselbe: eine volle grüne Scheibe „IN“ (eingelegt),
einen Ring „OUT“ (gelöst) und ein **„?“**, solange Dream einen Moment nicht geantwortet hat (es zeigt nie einen Zustand,
den es nur vermutet; ein Druck, während „?“ steht, bewirkt nichts). Die Zeile unter dem Kupplungsknopf im Bedienfeld
sagt „der Knopf am Handgelenk legt ein und löst“, und beim Drücken erscheint kurz „⌚ Kupplung am Handgelenk
eingelegt“. **Taste B** (die kleinere – nicht der Ein-/Aus-Knopf) gibt dem [Tanz-Labor](#tanz-labor) sein Feedback:
einmal „gut“, zweimal schnell „schlecht“.

**Mit leuchtenden Poi** am Arm, der dreht, hält er die Drehung der Poi, während die Kamera sie verliert (siehe
[Leuchtende Poi](#leuchtende-poi-led-poi)).

Seine Bewegung geht in den [Sensor-Eingang](#sensor-eingang-bewegung-im-dunkeln-handy-am-arm-später-armband) als
`/sticks3/<id>/accelerometer` und `/sticks3/<id>/gyroscope` – lernbar auf Regler, Schläge, Schwung und die
Tanz-Erkennung, genau wie ein Handy am Arm – und, mit ihren eigenen Zeitstempeln, in die Sessions des Tanz-Labors
(unten).

**In Dream Dance (#279)** gibt der Stick den Sätzen zwei eigene Bewegungen: **„Wenn ich den Arm mit dem Stick drehe →
…“** (eine Grundbewegung: die Drehung des Arms um seine lebhafteste Achse, in beide Richtungen) und **„Wenn ich mit
dem Stick einen Ruck mache → …“** (ein Akzent: ein kurzer, harter Ruck – er geht im Dunkeln und kommt schneller als
die Kamera). Sein Ruck hilft auch der Kamera: eine Viertelsekunde danach zählt ein Hochwerfen, Schieben oder Aufreißen
schon ab 70 % seiner Schwelle und löst so früher aus. Wähle sie in der Bewegungsauswahl eines Satzes (ihr
Strichmännchen trägt den Stick). Ohne Stick werden sie angeboten, tun aber nichts; ein Stick, der ruht – auf dem
Tisch oder am Arm, der sich nicht bewegt –, ändert nichts an dem, was die Kamera erkennt.

**Was das Bedienfeld von ihm zeigt** (Steuerung → Getragene Geräte und ein Abzeichen in der Statuszeile): ob der Stick
da ist (Werte pro Sekunde) oder weg (seit wann), seinen Akku – ab 15 % als Warnung, Zeile und Abzeichen rot – und
seinen letzten Druck („Zuletzt gedrückt: eingelegt, vor 12 s“).

**Wenn der Stick weg ist** (Akku leer, aus dem WLAN): Dream merkt es nach drei Sekunden; das Bedienfeld zeigt ihn als
weg, und in der Statuszeile steht ein rotes „⌚ StickS3 … weg“. **Die Kupplung bleibt, wie sie war** – dein letztes
Wort gilt; der Kupplungsknopf im Bedienfeld, Taste K oder ein MIDI-Knopf ändern sie weiterhin. (Löste sie sich von
selbst, spränge das Bild mitten im Stück, weil ein Akku leer ist.)

**Akku:** Das Funkteil schläft zwischen den Paketen, das Display wird nach vier Sekunden ohne Änderung dunkler, ruht
der Arm 20 Sekunden, schickt der StickS3 zehn statt 50 Werte pro Sekunde, und nach einer halben Stunde ohne Dream
schaltet er sich selbst aus. Laden per USB-C; der Ein-/Aus-Knopf seitlich: einmal klicken an, doppelt klicken aus.

### Sessions behalten die Rohdaten des Sensors (#196)

Eine Session des [Tanz-Labors](#tanz-labor) behält jetzt auch die **Rohdaten des Bewegungssensors mit ihren Zeiten** –
Beschleunigung (mit und ohne Schwerkraft), Drehrate und Ausrichtung des führenden Sensors (ein StickS3, ein Handy, das
seine Bewegung leiht, jeder OSC-Sensor), jeden Wert, wie er kam, nicht nur einen je Bild. Eine Testdatei aus einer
Session trägt sie mit. **Beim Abspielen speisen sie die Erkennung, als kämen sie live:** jedes Bild,
über das die Wiedergabe läuft, geht genau einmal und der Reihe nach durch die Erkennung der Bühne, bei jeder
Geschwindigkeit – die Punkte der Kamera und die Rohdaten auf der Uhr der Session, genau das, was die Live-Quellen ihr
geben. So feuert der Ruck des Armbands (#279) wieder dort, wo er aufgenommen wurde, und was sich seitdem geändert hat –
eine lockerere oder strengere Toleranz eines Satzes, ein anderes Set, eine inzwischen gelernte Bewegung – wirkt auf
denselben Tanz. Eine Session erkennt ein eigener Erkenner, eingestellt wie der live – die Live-Erkennung behält
derweil Takt und Gedächtnis, und **↩ Live** übergibt sofort wieder an sie. Ein Sprung (der Regler für die Stelle)
beginnt die Erkennung der Session eine Sekunde vor der neuen Stelle neu; eine Schleife speist ihren Ausschnitt bei jeder
Runde wieder von vorn. Grenzen: Die
Rohdaten gehen in die Erkennung des Tanzes, nicht in die im Bedienfeld gelernten Sensor-Regler (#240) – eine Session
behält die Art eines Werts, nicht Adresse und Kanal des Geräts, denen ein gelernter Regler folgt.

### Das Protokoll (für eigene Geräte)

OSC über UDP an den Sensor-Port – oder per Funk über den USB-Empfänger (#278: dieselben Pakete; `receiver.py` und
`firmware/lib/DreamRadio/src/DreamRadio.h` beschreiben die Funkrahmen und die serielle Leitung des Empfängers) –, alles
unter `/dream/wear/` (`wearables.py` beschreibt es vollständig): Ein Gerät
schickt `hello` einmal pro Sekunde (Kennung, Art, sein Schlüssel, Akku, Firmware), `imu` 50–100-mal pro Sekunde
(Kennung, seine Uhr in ms, Beschleunigung in g, Drehrate in °/s) und `clutch` bei einem Druck (Kennung, Schlüssel, der
gewünschte Zustand, eine Nummer – wiederholt, bis Dream antwortet). Dream antwortet mit `state` (Kupplung, erlaubt, die
übernommene Nummer) an die Adresse, von der es kam, und mit `pair` (dem Schlüssel), sobald du es erlaubt hast. #278:
Dream schickt einmal pro Sekunde `ping` (eine Nummer), das Gerät antwortet sofort `pong` (Kennung, diese Nummer) – die
Hälfte dieses Wegs ist die Verzögerung im Bedienfeld; an einen Stick im WLAN, dessen Empfänger angesteckt ist, `radio`
(der Kanal).

### Wenn etwas nicht geht

- **Der Stick erscheint nicht im Bedienfeld:** Läuft Dream mit `--lan`? Stick und Mac im selben WLAN (kein Gastnetz,
  das Geräte trennt)? Zeigt der StickS3 lange „looking for Dream“: die Adresse des Macs in der Einrichtung eintragen
  (beim Einschalten B halten). Eine Firewall auf dem Mac muss Dream (Python) empfangen lassen.
- **Der StickS3 zeigt „no Wi-Fi“:** Das WLAN hat sich geändert – beim Einschalten B halten und neu einrichten.
- **Ein tiefes Brummen nach Taste A:** Dream hat nicht bestätigt – noch nicht erlaubt (Bedienfeld: **Kupplung
  erlauben**) oder keine Verbindung; die Kupplung hat sich nicht geändert.
- **„?“ auf dem Display:** Dream antwortet nicht – Dream beendet, der Mac schläft, oder Dream hat eine neue Adresse
  (der Stick sucht es nach zehn Sekunden neu).
- **„allow in Dream“ auf dem Display, die Kupplung bewegt sich nicht:** im Bedienfeld **Kupplung erlauben** klicken
  (die Zeile dort zählt die abgewiesenen Drücke).
- **`flash.sh` findet keinen Stick (Rückgabe 3):** ein reines Ladekabel oder der Stick ist aus – ein Datenkabel nehmen,
  einschalten oder in den Download-Modus bringen (oben). **Mehrere gefunden (Rückgabe 4):** die anderen abstecken oder
  einen mit `--port` nennen.
- **Das Aufspielen scheitert zweimal (Rückgabe 1):** Ein anderes Programm hält den USB-Port (seriellen Monitor
  schließen), dann der Download-Modus oben.
- **Zwei Boards angesteckt (Rückgabe 4, „the same ids“):** StickS3 und AtomS3 Lite sehen am USB gleich aus – das
  abstecken, das nicht bespielt werden soll, oder den Port mit `--port` nennen.
- **Der Empfänger erscheint nicht im Bedienfeld:** ein Datenkabel? Sein Licht **gelb** heißt: Dream hört ihm nicht zu –
  Dream hört nach wenigen Sekunden zu, sobald eine Seite offen ist (sein Sensor-Teil startet mit dem ersten Bedienfeld
  oder Dream Control); bleibt es gelb: neu anstecken. Ein anderes Programm, das seinen Port hält (ein serieller
  Monitor), sperrt Dream aus.
- **Das Licht des Empfängers bleibt rot, der Stick zeigt „looking for receiver“ oder läuft „über WLAN“:** nicht mit
  diesem Empfänger gekoppelt (koppeln: Knopf 2 s halten, dann den Stick daneben einschalten), zu weit weg, oder gerade
  wurde der Kanal geändert (der Stick findet ihn in Sekunden). Den Empfänger höher setzen (USB-Verlängerung) hilft durch
  Körper und Wände.
- **Die Verzögerung im Bedienfeld ist über Funk hoch** (deutlich über 10 ms): ein anderer Funk auf demselben Kanal –
  mit `DREAM_ESPNOW_CHANNEL` einen anderen wählen.

<sub>[↑ Inhalt](#inhalt)</sub>

---

## Cloud-GPU

Eine gemietete GPU rechnet viel schneller als der Mac, vor allem SDXL-Turbo und die Stil-Modelle. Dream mietet sie bei
**RunPod** (Rechenzentren in Europa, Abrechnung in $ pro Sekunde): Unter „Rechnen“ → **Cloud-GPU** stehen in der Liste
die GPUs von RunPod, die RTX 4090 ist vorgewählt. Einrichten: siehe „[RunPod-GPU](#runpod-gpu)“. **Scaleway** (Paris,
in €) ist zurzeit nicht verfügbar – Scaleway nimmt vorübergehend keine neuen GPU-Instanzen an – und steht nicht in der
Liste; auf der Kommandozeile geht es weiter, siehe
„[Scaleway-GPU (zurzeit nicht verfügbar)](#scaleway-gpu-zurzeit-nicht-verfügbar)“.

<sub>[↑ Inhalt](#inhalt)</sub>

### Benutzen

In der App „Cloud-GPU“ wählen, GPU-Typ aussuchen, **Starten**, die Kostenabfrage bestätigen. Nach jedem Neustart
von Dream rechnet es zunächst wieder lokal auf dem Mac – die Cloud wird nicht gemerkt, damit sie nie versehentlich
gewählt ist. Nach einigen
Minuten (Maschine anlegen, Python und Modell laden) rechnet Dream in der Cloud. **Löschen** beendet sofort.

#### Wer gerade rechnet

Eine Cloud-GPU kostet ab dem Start, malt aber erst Minuten später. Das **Abzeichen** oben in der Karte Rechnen, dasselbe in Dream Control, sagt, was in diesem Moment gilt:

| Abzeichen | Bedeutung |
|---|---|
| **Rechnet gerade: Mac** | „Lokal“ ist gewählt. Läuft daneben eine Cloud-GPU, steht darunter, bei welchem Schritt sie ist und dass sie kostet. |
| **Mac überbrückt – Cloud: … · noch ca. X Min. (kostet schon)** | „Cloud-GPU“ ist gewählt, die Cloud liefert aber noch keine Bilder: Solange malt der Mac. |
| **Cloud bereitet vor: … · bis dahin keine Bilder** | Dasselbe mit ausgeschaltetem Überbrücken: Das Bild steht. |
| **Rechnet gerade: Cloud ✓** | Die Cloud-GPU malt. |
| **Rechnet gerade: Cloud · unoptimiert (etwas langsamer)** | Die Cloud-GPU malt, aber diese Art Bild wurde bei ihrem Start nicht vorbereitet (siehe unten): gleicher Look, keine Pause, etwas weniger Bilder pro Sekunde. |
| **Cloud nicht erreichbar – Mac rechnet** | Eine Maschine ist da (und kostet), antwortet aber nicht. „Starten“ verbindet neu, „Löschen“ beendet die Kosten. |
| **Keine Cloud-GPU gestartet – Mac rechnet** | „Cloud-GPU“ ist gewählt, es läuft keine. |

- **Die Schritte eines Starts**, der aktuelle markiert: *GPU startet → Modell wird heruntergeladen (mit Prozent) →
  Modell lädt → Wird optimiert → Bereit*, dazu eine grobe Restzeit, bis Bilder kommen. Eine frische Maschine lädt das
  Modell bei jedem Start neu herunter (SD-Turbo etwa 2,6 GB, SDXL-Turbo etwa 7 GB). Eine Log-Zeile wird nirgends
  gezeigt; was `dream-cloud` zuletzt gemeldet hat, steht im Tooltip der Zeile unter den Tasten, solange es arbeitet.
- **„Wird optimiert“ gibt es nur beim Start, nie auf der Bühne.** Vor ihrem ersten Bild übersetzt die Cloud-GPU das
  Modell für die üblichen Bilder (512 und 384 px, je quadratisch und 16:9 – 896×512 und 704×384; mit der Technik fürs Referenzbild, wenn beim Start ein
  Referenzbild gewählt war) – dabei kann sie nicht malen, das ist also ein Schritt des Starts, und der Mac überbrückt
  ihn. Danach wird nichts mehr übersetzt: Kommt etwas, wofür das Modell nicht vorbereitet wurde – eine andere Größe,
  das Format 16:9, Pose oder Konturen, das erste Referenzbild, ein auf der Bühne gewechseltes Modell –, **malt die
  Cloud unübersetzt weiter**: keine Pause, gleicher Look, etwas langsamer, und der Mac springt **nicht** ein. Das
  Abzeichen sagt dann „Cloud · unoptimiert (etwas langsamer)“. Es kann das auch bei einer Größe sagen, die in
  Wahrheit noch übersetzt läuft (PyTorch entscheidet das Bild für Bild und verrät es nicht). **Grenze:** Eine nicht
  vorbereitete Art Bild bleibt unoptimiert, bis die Maschine gelöscht wird; sie zu optimieren, während die Cloud
  malt, geht auf einer Maschine nicht (gemessen auf einer RTX 4090: dabei nur 0,2–0,4 Bilder/s und kaputte Bilder).
- **Automatisch lokal überbrücken** (Schalter in der Karte und in Dream Control, an, solange du ihn nicht ausschaltest):
  Solange die gewählte Cloud-GPU nicht malen kann – sie startet, lädt herunter, lädt, optimiert vor ihrem ersten Bild
  oder antwortet nicht –, malt der Mac (nie, während die Cloud malt, ob optimiert oder nicht), und
  die Cloud übernimmt von selbst, sobald sie Bilder liefert. Beachte: Der Mac ist **langsamer** (SDXL-Turbo sehr viel
  langsamer), und er **lädt dafür sein eigenes Modell** (Sekunden bis eine Minute; beim allerersten Mal ein Download) –
  es bleibt danach geladen, das nächste Überbrücken beginnt sofort. Der Look kann zwischen beiden etwas abweichen. Mit
  ausgeschaltetem Schalter wird nichts gemalt, bis die Cloud bereit ist.
- **Der Wechsel auf „Lokal“ stoppt die Cloud-GPU nicht:** Sie bereitet weiter vor (und kostet weiter) – nur „Löschen“
  oder das automatische Löschen beendet sie. Die bisherigen Kosten bleiben sichtbar, auch während der Mac rechnet: in
  der Zeile unter den Tasten und als roter Chip unter der Vorschau.
- **Wenn die Cloud-GPU bereit ist**, meldet Dream das dreifach: als Chip und in der Statuszeile im Bedienfeld, als
  **Mac-Benachrichtigung** mit dem Titel „Dream“ (sie kommt vom „Skripteditor“; dessen Mitteilungen einmal in den
  Systemeinstellungen erlauben – abschalten mit `DREAM_NOTIFY=0` in `dream.env`) und in Dream Control mit der Taste
  **„☁ Cloud bereit – wechseln?“** (auch im Bedienfeld), solange noch der Mac rechnet. Ist „Cloud-GPU“ gewählt,
  wechselt es von selbst.
- Eine Maschine, die mit einer früheren Dream-Version gestartet wurde, kennt diese Meldungen nicht: Sie zeigt „GPU
  startet“, bis ihr Modell geladen ist, dann „Bereit“.

- Empfohlen: RTX 4090 (etwa 0,70 $ pro Stunde; für Dream so schnell wie teurere Karten). Die Preise stehen in der
  Liste und in der Frage vor dem Start.
- **Turbo (#100, #131):** Auf der Cloud-GPU wird das Modell vor dem ersten Bild für die Karte übersetzt
  (torch.compile, TF32), schlank in einer Variante. Den übersetzten Code bringt `dream-cloud` als **Cache** auf den Mac
  (`~/.cache/dream/compile`, je GPU-Typ, PyTorch-Version und Modell) und beim nächsten Start wieder mit: Der **erste**
  Start auf einem GPU-Typ dauert etwa 7 Minuten bis zum ersten Bild, jeder weitere etwa 1,5 (gemessen RTX 4090,
  2026-11-24, SDXL-Turbo, quadratisch und 16:9 mit 512 und 384 px: „Wird optimiert“ dauerte ohne Cache etwa 5 Minuten,
  mit Cache eine halbe; der erste Start nach dieser Änderung übersetzt neu, der frühere Cache enthält die 16:9-Bilder
  nicht). Die Karte
  Rechnen zeigt, was gerade läuft. **Stil-Referenzbild in der Cloud:** Die Technik dafür kommt erst mit dem ersten
  Referenzbild; danach malt die Cloud unübersetzt weiter (gemessen etwa 4,5 statt 5 Bilder/s) – ist beim nächsten Start ein
  Referenzbild gewählt, wird gleich mit ihr übersetzt. (Malen, während im Hintergrund übersetzt wird, war ausprobiert
  und taugt nicht: 0,2–0,4 Bilder/s.) Scheitert das
  Kompilieren, läuft das Modell einfach normal weiter (abschalten: `DREAM_COMPILE=0`). Bei Live-Quellen (Kamera,
  Video, Leuchtspuren) sind zwei bis drei Bilder gleichzeitig unterwegs, damit die GPU nicht auf den Weg übers
  Internet wartet; bei „Nur Traum“ und „Bild“ baut jedes Bild auf dem vorigen auf, dort bleibt es eins. Unter der
  Vorschau steht „… Bilder/s · GPU … ms · Weg … ms · überlappend“: GPU = Rechenzeit pro Bild, Weg = Übertragung.
  Lokal auf dem Mac bringt das Überlappen kaum etwas (die Mac-GPU ist schon voll ausgelastet, der Weg nur ~5 ms);
  bei 150 ms Weg (simuliert) hielt es die Bildrate von 4,9 statt 2,9 Bildern/s.
- Die Maschine wird **spätestens nach 2 Stunden automatisch gelöscht** (lokaler Zeitgeber auf dem Mac;
  zusätzlich schaltet sie sich selbst ab). Ist der Mac in der Zeit ausgeschaltet, bitte selbst
  prüfen: `./dream-cloud status`.
- Bedienfeld und Dream Control zeigen den Zustand der GPU, ohne ständig nachzufragen (#176): Dream schaut selbst nach –
  alle paar Sekunden, solange eine GPU startet, stoppt oder in Gebrauch ist, sonst alle halbe Minute, ohne eingerichteten
  Anbieter nur selten – und sagt es ihnen. Gäste sehen von der Cloud nichts.
- Kamera-, Bild- und Videobilder und der Prompt gehen dann an die eigene Maschine beim Anbieter. Sprache
  und Musik-Analyse bleiben auf dem Mac.

Auch im Terminal:

```bash
./dream-cloud status
./dream-cloud start --type runpod:RTX-4090 --model sdxl-turbo
./dream-cloud stop
```

`stop` löscht Maschine, Festplatte und IP. Danach kostet nichts mehr.

## RunPod-GPU

**RunPod** vermietet GPUs (RTX 4090, RTX 5090, H100) pro Sekunde – empfohlen RTX 4090 (für Dream so schnell wie teurere Karten, siehe unten), Dream nimmt
Rechenzentren in **Europa** (kurzer Weg). Unter „Rechnen“ → **Cloud-GPU** stehen in der Liste „RunPod (Europa,
eigene Rechenzentren)“ und die günstigere „RunPod Community“ (private Rechner), beide in $. Der Pod löscht sich zusätzlich selbst, falls der Mac aus ist.

**Einmal einrichten:**
1. Konto auf runpod.io, unter **Billing** Guthaben aufladen (ab 10 $ für viele Stunden). Ohne Guthaben startet nichts.
2. Unter **Settings → API Keys** einen Schlüssel anlegen: REST API → **Pods lesen und schreiben** (optional Billing
   lesen), sonst nichts. Auf dem Mac in den Schlüsselbund (fragt nach dem Schlüssel; nie in Dateien oder Chat):
   ```bash
   security add-generic-password -a dream -s runpod-api-key -w
   ```
3. Ein SSH-Schlüssel auf dem Mac (`~/.ssh/id_ed25519.pub` oder `id_rsa.pub`) genügt – Dream gibt ihn dem Pod mit,
   bei RunPod muss nichts hinterlegt werden. In der RunPod-Oberfläche selbst nichts anlegen („Deploy“ kostet sofort).

**Ausweichen (#110, #135):** „Starten“ öffnet eine Frage mit Preis und drei Knöpfen (Bühne und Handy): **„Starten –
falls nicht frei: RTX 5090 …“** (weicht auf die andere RTX aus, 4090 ↔ 5090, jeweils in derselben Art Secure bzw.
Community), **„Nur RTX 4090 versuchen“** und **„Abbrechen“** – Abbrechen (oder Esc) startet nichts. Die Statuszeile
sagt, welche GPU es geworden ist. Eine laufende GPU wird nie gewechselt, die H100
hat kein Ausweichen. Abgerechnet wird sekundengenau, eine gestartete GPU gehört dir bis „Löschen“ (keine Spot-Rechner).

Fehlermeldungen in der Karte: kein Guthaben, gerade keine passende GPU in Europa frei (andere GPU wählen oder später),
Schlüssel ohne Rechte. Dreams PyTorch braucht CUDA 13 – Dream fragt nur Rechner mit passendem Treiber an.
Im Terminal: `./dream-cloud start --type runpod:RTX-5090`, `./dream-cloud status`, `./dream-cloud stop`.

**Gemessen (RTX 4090 in Rumänien, 2026-11-16):** Start bis „bereit“ etwa 20 Minuten beim ersten Mal (Pod, Python,
PyTorch, Modell, Vorkompilieren). Die GPU rechnet ein Bild (512 px, 1 Schritt) in **26 ms** – siebenmal schneller als
der Mac (≈ 190 ms). Die Bildrate lag trotzdem nur bei **3,6 Bildern/s** (eins nach dem anderen) bzw. **5,2** (überlappend):
Engpass ist die Leitung, nicht die GPU – jedes Bild muss als JPEG hoch (≈ 80 KB) und zurück, der Weg zum Rechenzentrum
kostet ~35 ms. Was hilft: schnellerer Upload (Kabel statt WLAN, Glasfaser), **384 px** statt 512 (Bilder halb so
groß), Dream schickt in die Cloud inzwischen etwas stärker komprimiert. Unter der Vorschau zeigt „Weg … ms“, wie viel
die Leitung kostet.

**Leitung sparen (#108, automatisch nur mit Cloud-GPU):** Bilder gehen in beide Richtungen als WebP statt JPEG, Live-Quellen
(Kamera, Video, Leuchtspuren) gehen auf 5/8 der Größe hoch, die Cloud rechnet sie vor dem Träumen wieder auf volle
Größe; zurück kommt das Bild in voller Größe, der Beamer bleibt scharf. „Nur Traum“ und „Bild“ bleiben in voller Größe
(sie bauen auf dem letzten Bild auf und würden sonst von Runde zu Runde weicher). Mit einem Kamerabild sank der Upload
von etwa 57 auf 25 KB pro Bild, der Download von 79 auf 46 KB. Unter der Vorschau steht „↑ … KB ↓ … KB“.

<sub>[↑ Inhalt](#inhalt)</sub>

## Scaleway-GPU (zurzeit nicht verfügbar)

Scaleway nimmt vorübergehend keine neuen GPU-Instanzen an; deshalb bieten Bedienfeld und Dream Control seine GPUs
zurzeit nicht an. Der Weg bleibt in `dream-cloud` und geht weiter auf der Kommandozeile:
`./dream-cloud start --type L4-1-24G` (auch `L40S-1-48G`, `H100-1-80G`); Status, `stop`, Kostenanzeige und das
automatische Löschen funktionieren wie bei RunPod. Ohne `--type` nimmt `dream-cloud start` die RTX 4090 von RunPod.
Preise: L4 (24 GB) etwa 0,79 € pro Stunde, L40S (48 GB) etwa 1,47 €, H100 (80 GB) etwa 2,87 €; jeder Typ braucht bei
Scaleway ein eigenes GPU-Kontingent.

**Einmal einrichten:**

```bash
brew install scw
scw init
```

`scw init` fragt Access Key und Secret Key ab (sie bleiben in `~/.config/scw/config.yaml` auf dem Mac),
Standard-Zone **fr-par-2** wählen, Telemetrie **no**, den lokalen SSH-Schlüssel **hinzufügen**. `dream-cloud`
legt Instanzen nur im Standard-Projekt dieser Konfiguration an (`scw config get default-project-id`).

**SSH-Schlüssel:** Scaleway-Konsole → IAM → SSH-Schlüssel – dort muss der Schlüssel aus `~/.ssh/id_rsa.pub` stehen,
sonst kommt Dream nicht auf die Instanz (sie kostet dann trotzdem, bis `dream-cloud stop`).

**GPU-Kontingent (Quota):** Neue Konten dürfen oft keine GPU anlegen („quota exceeded … 0/0“). Prüfen unter
Scaleway-Konsole → Organisation → Organization Dashboard → Reiter **Quotas**, Produkt „Instances“, Suche „L4“:
steht bei L4-1-24G mindestens 1, geht es. Sonst freischalten lassen: oben **„Verify ID“** (Ausweis) oder
**„Contact support“** mit „Instances, L4-1-24G, fr-par-2, Quota 1“.

---

## Claude

Dream kann **Claude** (die KI von Anthropic) fragen, wo Urteil wichtiger ist als Tempo: einen Wunsch in Worten in
Einstellungen oder ein neues Bild übersetzen, herausfinden, warum das Bild ruckelt, und Fragen zu Dream aus diesem
Handbuch beantworten. Das ist freiwillig und wird pro
Anfrage über dein eigenes Anthropic-Konto bezahlt; ohne Claude läuft alles wie bisher (das kleine lokale Modell über
Ollama, einfache Regeln).

Alles, was Claude tut, steckt in **einer Karte, „Claude“**, oben im Bedienfeld (und dieselbe Karte in Dream Control):
der Schalter **„Dream darf Claude fragen“**, eine Lampe (grün: bereit · gelb: wartet · rot: geht nicht · grau: aus) mit
einem Satz, was Claude gerade tut oder warum es nicht geht, das **Claude-Feld** und was es diesen Monat gekostet hat.
Budgets und die Anmeldeprüfung sind unter **Feinheiten** eingeklappt.

### Einmal anmelden

Entweder (empfohlen) die Anmeldung von Anthropics Kommandozeilen-Werkzeug – nichts muss irgendwohin kopiert werden:

```sh
brew install anthropics/tap/ant     # einmalig (andere Wege: platform.claude.com/docs)
ant auth login                       # öffnet den Browser; das SDK findet die Anmeldung selbst
```

oder ein API-Key aus der [Claude Console](https://platform.claude.com/) als Zeile in `~/.config/dream/dream.env`
(die Datei mit `chmod 600` schützen):

```sh
DREAM_ANTHROPIC_API_KEY=sk-ant-…
```

Danach **🔌 Anmeldung prüfen** (unter **Feinheiten**): fragt bei Anthropic, ob die Anmeldung klappt, **kostenlos** (es
liest nur die Liste der Modelle, keine Tokens). Der Key wird nie angezeigt, geloggt, ins Kassenbuch geschrieben oder an
eine Seite geschickt.

### Budget und was es gekostet hat

- **Budget pro Monat** und **pro Tag** (unter **Feinheiten**; Standard 20 $ und 5 $): Eine Anfrage geht nur raus,
  solange das bisher in diesem Monat und heute Ausgegebene plus das, was laufende Anfragen noch kosten können, plus der
  **schlimmste Fall** dieser Anfrage (jedes Zeichen ein Token, die volle Antwortlänge) unter beiden bleibt. Passt sie
  nicht, wird sie nicht gestellt – die Lampe wird rot, „Das Budget ist aufgebraucht“.
- Jede beantwortete Anfrage steht sofort im **Kassenbuch** `~/.local/state/dream/claude/ledger.jsonl` (Zeit, wofür,
  Modell, Tokens, Dollar – nie ein Text, ein Bild oder der Key). Die Summen auf der Karte kommen daraus; ein neuer Monat
  beginnt von selbst bei null. Eine Testkopie (`--test-copy`) hat ihr eigenes Kassenbuch und eigene Budgets.
- Das Modell (Stand 2026-12): **Claude Haiku 5.5** mit wenig Aufwand – etwa 0,1 ct pro Anfrage. Ein anderes Modell per
  Umgebungsvariable in `dream.env`: `DREAM_CLAUDE_WORDS` (das Feld) und `DREAM_CLAUDE_LIVE` (die Anmeldeprüfung); ein
  Modell, das Dream nicht kennt, wird wie das teuerste berechnet, damit das Budget sicher bleibt.
- Derselbe Systemtext wird zwischengespeichert (Prompt Caching): Wiederholte Anfragen kosten nur einen Bruchteil.

### Das Claude-Feld

Eine Zeile für alles: Tippe, was du willst – und **Los** (oder Enter), oder halte **🎙** und sprich – oder tippe
darauf, sprich und tippe nochmal (Whisper auf diesem Mac; das 🎙 ist rot, solange es aufnimmt). In Dream Control sprichst du mit dem Mikrofon der Handy-Tastatur. Claude entscheidet, was die Worte sind:

- **Eine Änderung** – „langsamer und blauer, mehr Tusche“, „schneller hineinfliegen“, „dunkler, der Wellen-Effekt im
  Takt“: Claude (etwa 0,1 ct) bekommt die Einstellungen, die ein Wunsch ändern darf – die Zahlen des Bilds (Verwandlung,
  Zoom, Drehung, Farbwandern, Drift, Glättung, Morph, Musik- und Bewegungs-Empfindlichkeit), den Prompt, die Effekte und
  ihre Stärke, Stil, Stilwelt und Überblendung, die Master-Helligkeit – und jede andere Einstellung, die man gefahrlos
  per Wort ändern kann: den Eingang („schalte auf Kamera“), Qualität und Format, Musik an/aus und ihre Muster,
  das Tempo der Playlist, den Bewegungsmodus und die Kupplung, den Autopiloten, Umrisse und Pose, Syphon, LED-Kette und
  Hue-Lampen an/aus und ihre Helligkeit – jeweils mit Bereich und aktuellem Wert – und ändert nur, was der Wunsch
  braucht. Dream prüft jeden Wert gegen seinen Bereich, bevor er übernommen wird. Nie dabei: Cloud, Modell, Größe,
  Geräte und Adressen, Dateien (Playlists, Referenzbilder, Kalibrierung), Namen, die Art der Bewegungserkennung und
  Claudes Budget. Was Claude will, aber per Wort nicht geht, sagt die Zeile („Per Wort nicht möglich: …“). **Pause und Blackout bleiben deine Knöpfe:** Per Wort wird der
  Traum nie angehalten, und die Master-Helligkeit geht per Wort nie unter 10 % – auch nicht, wenn Claude einen Wunsch
  ablehnt.
- **Ein neues Motiv** – „ein Leuchtturm bei Nacht“, „schwarz-weiß, Film noir“: Außer dem Prompt **malt Dream ein frisches
  Bild** davon (wie **✨ Bild**) und träumt von dort weiter – so ist das neue Motiv sofort wirklich zu sehen, statt nur
  ins alte Bild hineingeschoben zu werden. „Mal ein neues Bild“ malt ein frisches vom selben Prompt.
- **Ein Problem** – „es ruckelt“, „kein Bild“: Claude liest Dreams eigene Zahlen von jetzt und antwortet, was am
  wahrscheinlichsten nicht stimmt, mit der Zahl, die es zeigt, und dem einen Schritt, der jetzt hilft; die Lampe neben
  der Antwort zeigt, wie schlimm es ist (grün gut, gelb knapp, rot schlecht). Die Zahlen: Bilder pro Sekunde, GPU-Zeit
  und Weg eines Bilds, Last, Speicher und Auslagerung dieses Macs, Modell, Größe, Qualität, lokal oder Cloud und der
  Zustand der Cloud, wie viele Bühnen offen sind, ob ein Modell lädt, und was in der letzten halben Stunde schiefging
  (30 s keine Bilder, Bühne weg, Claude oder Cloud weg – nur im Speicher). Nur Zahlen und Namen von Einstellungen – nie
  ein Bild, eine Adresse oder ein Name. Flüssig ist etwa ab 2 Bildern pro Sekunde lokal und ab 6 in der Cloud.
- **Eine Frage** – „wie kommt die Ausgabe auf den Beamer?“, „wo nehme ich auf?“: Claude liest dieses Handbuch (in der
  Sprache der Bühne) und antwortet in ein, zwei Sätzen, mit dem Namen des Abschnitts, der mehr sagt. Kann Dream es
  selbst – Einstellungen, die ein Wunsch ändern darf, oder das Ausgabefenster, die Seite von Dream Dance oder von
  Flowtrack auf diesem Mac öffnen –, zeigt die Antwort als Chips, was sie setzen würde, und einen Knopf **✓ Machen**;
  **↶ Rückgängig** holt die Werte zurück. Was Geld kostet (die Cloud-GPU, Claudes Budget) oder deine Dateien ändert
  (speichern, löschen, aufnehmen), wird nie angeboten – der Satz nennt es nur. Dream Control bietet nur Einstellungen an,
  nie eine Seite. Das Handbuch geht zwischengespeichert an Claude (Prompt Caching): Die erste Frage kostet etwa 1 ct,
  weitere innerhalb von fünf Minuten etwa 0,1 ct (geschätzt aus der Länge des Handbuchs; das Kassenbuch zeigt die
  echten Kosten).

Zurück kommt ein Satz (in der Sprache, in der du gesprochen hast) und ein Chip pro geänderter Einstellung: ▲ hoch,
▼ runter, von → nach. **↶ Rückgängig** holt die Werte – und nach einem frischen Bild auch den Eingang – von vor dem
letzten Wunsch zurück.

- **Ohne Claude:** Worte über ein Problem beantworten einfache Regeln auf dieselben Zahlen (die Zeile sagt „nach
  Regeln“): mehr als eine Bühne offen, keine Bühne, pausiert, das Modell lädt, der Speicher geht aus, ein langer Weg zur
  Cloud, oder Größe, Qualität oder Modell zu groß für die Bilder pro Sekunde. Eine Frage (ein Fragezeichen oder Wörter
  wie wie, wo, kann) bekommt die Titel der Abschnitte, deren Wörter am besten passen („vielleicht im Handbuch: …“). Alle
  anderen Worte werden wie bisher der
  Prompt (vom kleinen lokalen Modell über Ollama ins Englische übertragen); die Zeile sagt, warum. Mit „Sprache nur
  lokal“ fragt das Feld Claude nie.
- Nur dieser Mac und Dream Control können das Feld nutzen; ein Gast (Dream Remote) nie.

### Sprache: zuerst Claude, dann das lokale Modell

Drei Dinge brauchen ein Sprachmodell: der **gesprochene Prompt** (🎙 oder Taste V), die **✨ KI-Playlist** aus einem
Stichwort und die Wörter für **ruhig und wild** („Inhalt reagiert auf Energie“). Sie fragen zuerst **Claude** (Haiku mit
wenig Aufwand, etwa 0,1 ct pro Anfrage; dieselben Budgets und dasselbe Kassenbuch wie oben – dort als `voice`,
`playlist`, `energy`). Kann Claude nicht antworten (ausgeschaltet, nicht angemeldet, kein Netz, Budget aufgebraucht)
oder ist **„Sprache nur lokal“** an, fragt Dream das kleine **lokale Modell** über Ollama (`llama3.2:3b`).

- **Ollama startet von selbst:** Antwortet es nicht, startet Dream `ollama serve` im Hintergrund, wartet bis zu 15 s
  und fragt dann – die Bilder laufen solange weiter, die Karte sagt „Sprachmodell startet …“. Ein Ollama, das schon
  läuft (die Ollama-App, ein anderes Programm), lässt Dream in Ruhe; beendet wird nur ein Ollama, das Dream selbst
  gestartet hat, beim Beenden von Dream.
- **Das Modell wird nach 2 Minuten** ohne Anfrage freigegeben (`keep_alive` von Ollama): warm für mehrere Anfragen
  hintereinander, danach gehört der Speicher wieder den Bildmodellen. Eine andere Zeit mit `DREAM_OLLAMA_KEEP_ALIVE` in
  `dream.env` (z. B. `10m`; `0` gibt es sofort frei).
- **Antwortet keiner:** wie bisher ohne Sprachmodell – die gesprochenen Worte werden so, wie gesagt, der Prompt, ruhig
  und wild bekommen allgemeine Wörter, die KI-Playlist sagt, dass niemand geantwortet hat.
- Die Zeile unter dem Schalter zeigt, **welcher Weg zuletzt geantwortet hat** – „Sprache über: Claude“, „… lokales
  Modell (Ollama)“ oder „… keinen“ (rote Lampe) – und was fehlt: „Ollama ist nicht installiert (brew install ollama)“,
  „Das lokale Modell fehlt: ollama pull llama3.2:3b“.

**Datenschutz:** Die Tonaufnahme verlässt den Mac nie (Whisper läuft hier). Mit Claude gehen aber der **Text** dessen,
was du sagst, das Stichwort einer Playlist und der aktuelle Prompt an **Anthropic** (die Claude-API; es gilt die
[Datenschutzerklärung von Anthropic](https://www.anthropic.com/legal/privacy)). **„Sprache nur lokal“** (Karte „Claude“,
im Bedienfeld und in Dream Control; standardmäßig aus; ein Gast kann ihn nicht ändern) hält sie hier: Sie gehen nur an
das lokale Modell, nie an Claude. Das Claude-Feld nimmt dann ebenfalls seine Wege ohne Claude („Sprache nur lokal –
deine Worte sind jetzt der Prompt“).

### Ohne Claude

Ausgeschaltet, nicht angemeldet, kein Netz, Claude ausgelastet, Budget aufgebraucht, eine abgelehnte Anfrage: Dream
macht ohne Claude weiter – das Feld nimmt seine Wege ohne (siehe oben), und die Karte sagt, warum. Auf der Bühne
wartet nichts auf Claude.

**Bilder:** Claude bekommt nie ein Bild – nur Worte, Einstellungen, Dreams eigene Zahlen und dieses Handbuch.

### Wenn etwas nicht klappt

| Die Karte sagt | Was tun |
|---|---|
| „Das Claude-SDK fehlt auf diesem Mac“ | `uv sync` im Dream-Ordner, dann Dream neu starten. |
| „Nicht angemeldet“ | `ant auth login` im Terminal (oder der Key in `dream.env`), dann **Anmeldung prüfen**. |
| „Claude ist nicht erreichbar“ | Kein Internet (Hallen-WLAN?). Dream macht weiter; später erneut prüfen. |
| „Das Budget ist aufgebraucht“ | Budget auf der Karte erhöhen – oder bis morgen / nächsten Monat warten. |

<sub>[↑ Inhalt](#inhalt)</sub>

## Wenn etwas hakt

- **Das Bild dreht, rast oder flackert, und du weißt nicht, warum:** Such die orangen und roten Regler und
  Kartenstreifen (siehe „Was die Regler zeigen“), oder tipp auf **↺ Zurücksetzen** – es gleitet auf die Standardwerte
  zurück und lässt sich 10 s lang rückgängig machen.
- **🔮 Entlasten** (Titelleiste des Bedienfelds und von Dream Control, nicht für Gäste): wenn Dream langsam wird und du
  nicht nach der Ursache suchen willst. Das Gesicht auf dem Knopf ist die Auslastung gerade – 😌 viel Luft, 🔮 träumt
  flüssig, 😬 wird eng, 🥵 überlastet, 🤯 stark überlastet, 😴 pausiert (flüssig heißt etwa 3 KI-Bilder pro Sekunde auf
  dem Mac, 4 in der Cloud). Ein Tipp nimmt Schritt für Schritt zurück, was am meisten kostet: Diagnose → Stil-Modell und
  Stil-Referenzbild (nur bei SDXL, erst ausgeblendet – der Stil geht früh) → Qualität „Flüssig“ → Umrisse, Tiefe und Pose (die
  Stärke gleitet erst auf null, dann gehen sie aus) → Auflösung 512 px. Das
  Modell wechselt es nie und die Bewegungserkennung ändert es nie – das bleibt deine Wahl. Nach jedem Schritt wartet es ein paar Sekunden und misst;
  sobald Dream flüssig läuft, hört es auf, der Rest bleibt, wie er war. Während es arbeitet, atmet das Gesicht aus (😮‍💨),
  und der Knopf zählt die Schritte mit einem Balken darunter. Der Hinweis „🐢 entlastet: …“ sagt, was zurückgenommen
  wurde; **↶** stellt alles wieder her. **Auch der Autopilot drückt ihn**, wenn Dream 15 Sekunden lang überlastet ist
  (🥵/🤯), höchstens alle zwei Minuten („🤖 Autopilot hat entlastet: …“).
- **„⚠ Speicher knapp“ (roter Chip, rote Kachel „lagert aus“):** Der Mac schiebt Arbeitsspeicher auf die Platte, alles
  wird zäh. Häufigster Grund: ein großes Sprachmodell in Ollama, das noch geladen ist (z. B. von einem anderen
  Programm). `ollama ps` zeigt es, `ollama stop <name>` gibt es frei (es lädt beim nächsten Gebrauch neu). Außerdem
  hilft: nicht gebrauchte Programme und Browser-Tabs schließen, SD-Turbo statt SDXL-Turbo, 512 px statt mehr.

- **Bühne bleibt schwarz oder dunkel:** Dream neu starten und aktualisieren (siehe oben). Im Prompt-Modus hilft
  Drift; ein ganz schwarzes Bild nach einem Update heißt meist, dass noch der alte Stand läuft.
- **Das Bild auf der Bühne oder im Ausgabefenster sieht falsch aus (Streifen, schwarz, falsche Farben), ruckelt,
  oder die KI malt deutlich weniger Bilder als sonst:** Das Bild zeichnet die Grafikkarte (WebGL 2), und sie teilt
  ihre Zeit mit der KI. Die Seite mit `?render=canvas` am Ende der Adresse öffnen
  (http://127.0.0.1:7860/?render=canvas, http://127.0.0.1:7860/output?render=canvas): Dann zeichnet sie mit
  Canvas 2D. Hilft das, bitte mit Browser und Mac melden. In den ersten Sekunden nach einem Start ist die KI so oder
  so langsamer (das Modell läuft warm) – erst danach vergleichen. Der Chip „Das Zeichnen auf der Grafikkarte
  (WebGL 2) ist ausgefallen …“ heißt, dass der Browser seinen Grafik-Kontext verloren hat; Dream macht mit Canvas 2D
  weiter und kehrt von selbst zurück.
- **Bedienung extrem langsam:** Läuft ein zweites Dream, eine zweite Bühne oder ein anderes GPU-Programm? Nur
  eine Bühne offen lassen.
- **„site can't be reached“ am Handy:** siehe „Wenn das Handy nicht verbindet“. Die macOS-Firewall war es im
  Test nicht; Firefox statt Chrome auf Android half.
- **„Nicht genug Speicher für dieses Bild“** (#177): Der Grafikspeicher des Macs ist voll – kleinere Größe oder
  SD-Turbo wählen oder andere Programme und KI-Modelle schließen (z. B. Ollama). Dream protokolliert jedes misslungene Bild
  und träumt mit dem nächsten weiter.
- **„Seit einer Weile keine Antwort von der KI – verbinde neu …“** (#177): Die Bühne bekam 10 s keine Antwort (beim
  ersten Bild einer Verbindung 3 Minuten) und baut die Leitung selbst neu auf; ein einzelnes kaputtes Bild hält sie nie an.
- **Spracheingabe zeigt einen Fehler:** Dream neu starten; Taste V wirklich gedrückt halten (zu kurz → „Zu kurz“).
- **Scaleway „quota exceeded“** (zurzeit nur Kommandozeile): GPU-Kontingent fehlt, siehe „Scaleway-GPU (zurzeit nicht
  verfügbar)“. Dream sagt das in
  der Karte Rechnen („Start fehlgeschlagen: kein GPU-Kontingent für … – … Quotas“) und schaltet von selbst auf
  „Lokal“ zurück; es entstehen keine Kosten. Die Freigabe der Ausweis-Prüfung allein reicht nicht – das Kontingent
  muss zusätzlich beim Support angefragt werden.
- **Anzeige „☁ …“ unter der Vorschau:** rot heißt, eine GPU läuft oder startet (kostet Geld); neutral
  „nicht gestartet“ heißt, die Cloud ist nur als Rechner gewählt. „Löschen“ ist nur aktiv, wenn etwas läuft, und
  zeigt „Wird gelöscht …“ und „Gelöscht ✓“.
- **Bewegungs-Warnung oben rot:** Keine Kamera (Zugriff im Browser erlauben, Kamera anschließen) oder das KI-Modell
  ließ sich nicht laden (beim allerersten Einschalten von „Hände (KI)“ ist Internet nötig). Taste D zeigt, was die
  Erkennung sieht.

**Hängt es weiter, oder ein Fehler?** Ein Issue auf GitHub öffnen (das Formular fragt, was hilft; Schlüssel, QR-Codes
und eigene Pfade bitte weglassen). Eine Sicherheitslücke bitte privat melden – siehe `SECURITY.md`. Pull Requests sind
willkommen, siehe `CONTRIBUTING.md`; wer einen schickt, unterschreibt einmal die Contributor License Agreement
(`CLA.md`) mit einem Kommentar, um den der CLA-Bot bittet.

<sub>[↑ Inhalt](#inhalt)</sub>

## Platz und Entfernen

Lokal: Python-Umgebung `.venv` im Dream-Ordner (etwa 1,2 GB) und die Modelle im Hugging-Face-Cache (SD-Turbo etwa 2,6 GB,
SDXL-Turbo etwa 7 GB, falls lokal benutzt, das Tiefenmodell etwa 50 MB). Die Tiefe von Clips und Bildern (#344) liegt in
`~/.local/state/dream/depth/`, etwa 10 MB pro Minute Clip. Gespeicherte
Bilder und Clips liegen in `~/Pictures/Dream/`, die Clip-Library in `~/Pictures/Dream/Library/`. Entfernen:

```bash
rm -rf <Dream-Ordner> ~/.cache/huggingface/hub/models--stabilityai--sd-turbo ~/.cache/huggingface/hub/models--stabilityai--sdxl-turbo ~/.cache/huggingface/hub/models--madebyollin--taesd*
```

Lizenzen: SD-Turbo und SDXL-Turbo stehen unter der Stability AI Community License (private Nutzung frei).

<sub>[↑ Inhalt](#inhalt)</sub>

## Abnahme

Mit `./acceptance/run 282` begleitet dich der Presenter Schritt für Schritt durch die Abnahme einer Story – mehrere nacheinander mit
`./acceptance/run 282 279 284`. Es ist ein Werkzeug neben Dream, nur für Abnahmen: Dream selbst wird dafür nicht
geändert, und es braucht nur ein laufendes Dream auf diesem Mac (Port `DREAM_PORT`, sonst 7860).

**Was passiert**
- Neben Dream öffnet sich ein kleines Fenster: der **Presenter** (ein eigenes Fenster – Google Chrome, wenn es da ist,
  sonst dein Standard-Browser – nie ein Tab neben der Bühne). Jede Story beginnt mit **„So soll es wirken“**: was das
  Feature erreichen soll, in ein, zwei Sätzen, und was du dafür brauchst (Geräte, dunkler Raum, Musik). Dann folgen 3–6
  kurze Schritte, jeder mit einer Zeile **Tu** und einer Zeile **Du siehst**, groß; Hintergrund, was zu tun ist, wenn
  es nicht klappt, und die Liste der gestellten Einstellungen stehen hinter **Mehr …**. Oben ein Punkt je Schritt (ein
  Klick springt dorthin) und ob Dream verbunden ist.
- **Zuerst der Showcase:** Der erste Schritt jeder Story stellt Dream so ein, dass das Feature seine stärkste,
  überzeugendste Wirkung zeigt (Eingang, KI an mit passendem Prompt und passender Verwandlung, Modus, Effekte,
  Raumlicht) – danach nur die wenigen Prüfungen, auf die es ankommt, wo es hilft mit einer kurzen Gegenprobe.
- **Jeder Schritt stellt Dream selbst ein:** Der Runner verbindet sich mit Dreams Steuerleitung wie das Panel und
  schickt die Einstellungen des Schritts – Eingang, Bewegungs-Modus, Erkennung, Regler, Schalter. Du suchst keine
  Einstellungen, und kein Schritt hängt davon ab, wie du Dream hinterlassen hast: Was ein Schritt vergleicht, wirkt mit
  allem, was es braucht, vom Flow gestellt (z. B. Drehung nur mit KI an). Schritte mit **Vergleichen** haben Knöpfe (A,
  B, …), um live zwischen Varianten zu wechseln, z. B. ein Regler auf 0 und auf 0,6. Gehst du zurück, nimmt das auch die
  Einstellungen späterer Schritte zurück.
- **Was neu ist**, zeigt ein Bildschirmfoto des Panels (oder von Dream Control) mit dem neuen
  Element pink umrahmt – im Hintergrund in einem unsichtbaren Chrome gemacht, das das Panel mit deinen
  aktuellen Einstellungen zeigt, aber mit niemandem sonst spricht (es ist keine zweite Bühne; dein Dream merkt nichts
  davon). Ein Klick zeigt es größer.
- **✓ Passt / ✗ Passt nicht** und eine **Notiz** je Schritt. „Passt“ geht zum nächsten Schritt; „Passt nicht“ setzt
  den Cursor in die Notiz. ← und → auf der Tastatur blättern.
- **Schritte ohne Urteil** listet der Presenter vor dem Ende („Fertig ✓“ oder **Beenden**) auf: einen antippen, um
  zu ihm zurückzugehen, oder **✓ Alle ohne Notiz: passt** – ein Schritt mit Notiz bleibt offen, die Notiz sagt, dass
  etwas nicht ganz stimmt.
- **Am Ende** – „Fertig ✓“ im letzten Schritt, **Beenden** oben, das Fenster schließen oder Ctrl-C im Terminal –
  stehen Dreams Einstellungen wieder wie vor der Abnahme – auch was Dream unterwegs selbst geändert hat (z. B. die
  Werte, die „⚡ Schnell“ ersetzt) und was du während der Abnahme von Hand geändert hast. Was du beim Befolgen eines Schritts eingerichtet hast, bleibt: Adressen und Auswahl
  der Geräte (WLED, Hue, Sternprojektoren), die Kalibrierung, Kameras, Profile und Bewegungs-Sets, die Marker-Farben,
  Cloud und Claude-Budget und die Stilwelten. Beginnt die nächste Story, wird Dream auch zuerst zurückgestellt – jede
  Story beginnt beim selben Dream.
- **Das Ergebnis** steht in `~/.local/state/dream/acceptance/<Datum>-<Uhrzeit>-<Stories>.md` (zum Lesen) und `.json`
  (für Claude), nach jedem Urteil neu geschrieben: jede Story „passt“, „passt nicht“ (ein Schritt passte nicht) oder
  „offen“, jeder Schritt mit Urteil und Notiz, der Stand von Dream (git-Commit, Fingerabdruck des Codes). Die
  Bildschirmfotos liegen daneben.
- **Wenn etwas schiefgeht:** Startet Dream während einer Abnahme neu (z. B. weil #262 darum bittet), wartet der
  Presenter und macht weiter. Wurde der Runner selbst abgewürgt (beendet, abgestürzt), stellt der nächste
  `./acceptance/run` zuerst zurück, was er eingestellt hatte und was noch so steht – nichts, was du seitdem geändert
  hast. `./acceptance/run --restore` stellt alles dieser Abnahme zurück, wie das Ende eines normalen Laufs.
  `./acceptance/run --list` nennt die Stories, die einen Flow haben.

Schritte, die du selbst machst – Schlüssel holen, ein Gerät flashen, Poi halten, den Raum abdunkeln –, sind Schritte
nur mit Text. Was der Runner nicht einstellen kann (Zeilen der Tabelle eines Modus, Knöpfe wie Blackout), ist auch ein
Textschritt und sagt das.

**Flow-Dateien.** Der Branch jeder Story bringt ihren Flow mit, `acceptance/flows/<Story>.json` (Schema:
`acceptance/flow.schema.json`): Nummer und Titel der Story, `effect` (was das Feature erreichen soll – ein, zwei Sätze,
gezeigt als „So soll es wirken“), `needs` (wahlweise: was der Runner nicht stellen kann) und 3–6 Schritte – `title`,
`showcase` (`true` beim ersten Schritt und nur dort), `do` (was du tust, eine Zeile mit höchstens 180 Zeichen), `see`
(was du sehen solltest, höchstens 220; ein Schritt ohne ist eine Anleitung), `more` (Hintergrund hinter „Mehr …“),
`set` (Schlüssel und Werte von Dreams Einstellungen, genau wie das Panel sie schickt, gültig auch für die späteren
Schritte der Story), `compare` (2–4 Varianten, je mit `label` und `set`, nur für diesen Schritt) und `new` (`selector`:
ein CSS-Selektor des neuen Elements – jeder Treffer wird umrahmt; `label`; `page`: `/` oder `/remote` – die Seiten von
Flowtrack und Dream Dance leben nur von der Bühne, die sie geöffnet hat; ihre neuen Elemente nennt der Text).
**Schritte für sich:** Jede Story beginnt bei `BASE`
in `acceptance/flow.py` (nicht pausiert, Master oben, kein Autopilot, keine Playlist, kein Stil, kein Bewegungs-Modus,
kein Effekt – ein Flow stellt seinen eigenen Wert, wo er einen braucht), und ein Schritt oder eine Variante, die eine
Einstellung ändert, die nur über andere wirkt, stellt diese mit (in sich oder in einem früheren Schritt) und verlässt
sich nie auf Dreams aktuellen Zustand – die Tabelle `NEEDS` dort (z. B. braucht Drehung die KI an: einen Eingang, einen
Prompt und Verwandlung > 0), sonst das `needs` der Einstellung in `settings.SETTINGS`. Die
Texte eines Flows sind deutsch (sie sind das Drehbuch des Besitzers); alles andere ist englisch.
`tests/test_acceptance.py` prüft jede Flow-Datei gegen das Schema, gegen Dreams Einstellungstabelle (ein Schlüssel, den
Dream nicht hat, oder ein Wert, den Dream begrenzen oder ablehnen würde, fällt durch) und gegen `NEEDS` (ein Schritt,
der vom Zustand des Besitzers abhinge, fällt durch), dass er 3–6 Schritte hat und mit seinem Showcase beginnt, und lässt den Runner gegen eine nachgebaute Steuerleitung
auf 127.0.0.1 laufen (nie ein echtes Dream): die Einstellungen jedes Schritts, vor und zurück, Varianten, die nächste
Story beginnt beim alten Dream, ein Dream, das neu startet, Ctrl-C, ein abgewürgter Lauf, ein Dream, das am Ende nicht
antwortet, und ein Bildschirmfoto im eigenen Chrome (ohne Chrome übersprungen).

## Tests

`uv run pytest -n auto` startet die automatischen Tests auf allen Kernen des Macs (etwa eine halbe Minute; `uv run pytest`
nacheinander; kein Modell, keine GPU, kein Netz – sie nehmen einen
Ersatz für torch und einen temporären Home-Ordner, deine Einstellungen, Schlüssel und Bilder bleiben unberührt). Sie
prüfen, wer was darf (jede Route des Servers für diesen Mac, Dream Control, Gäste, Dreamy Eyes und Geräte ohne
Schlüssel), die Herkunftsprüfung, die Grenzen jeder Einstellung (eine Bildgröße, die Dream nicht kennt, wird für Bühne,
Dream Control und den Absender zur nächstgelegenen: `tests/test_size.py`; `node --test tests/js/size.test.mjs`: das Bild
der Bühne hat immer eine Größe, was auch in ihrer Liste steht), die Ordner, die Zertifikate fürs Heimnetz, die
MIDI-, Sensor- und Playlist-Helfer, die Traum-Fenster (jedes Fenster sein eigenes Motiv, das Wandern, die Punkte eines
gemalten Gesichts nur einmal erfragt), die Übersetzungen und was Dream flüssig hält (der Prompt wird einmal je Prompt
kodiert, niemand wartet auf ein ladendes Modell oder ein langsames Gerät, der Zustand wird erst geschrieben, wenn die
Hände ruhen, die kleine Vorschau). `node --test tests/js/morph.test.mjs` (#215) spielt die Bewegung zwischen den Bildern als reine
Zahlen durch (`static/morph.js`) – 1 bis 8 Bilder pro Sekunde, ungleichmäßige und verspätete, mehrere Anfragen
gleichzeitig, eine Pause – und prüft, dass sich auf der Bühne nie etwas zurückbewegt.
`node --test tests/js/beat.test.mjs` prüft die Takterkennung
(#195) an synthetischer Musik (House mit Raumgeräusch, punktierte Kick bei 100 BPM, ein Halftime-Teil, ein Break über
4 Takte mit Drop, Drum & Bass mit Tippen, Musik ohne Schlagzeug, ein 120-Hz-Bildschirm; #377: ein ausklingender Break
mit einem einzelnen leisen Kick darin, eine trockene Kick, bevor die Bassline einsetzt, ein Break über 8 Takte mit
seinem erwarteten Drop, ein leiserer Drop als vorher, die Lautstärke dauerhaft heruntergedreht) und das Taktraster.
`tests/js/drops.test.mjs` (#377) lässt die Erkennung über echte elektronische Tracks laufen, deine eigenen – sie kommen
nie in dieses Repository: `DREAM_DROP_TRACKS=<Ordner> node --test tests/js/drops.test.mjs` mit den Audiodateien
(`<Name>.mp3`, `.wav`, `.flac` oder dekodiert `.f32`; ffmpeg dekodiert sie) und daneben einer `reference.json`, die Tempo
und Breaks jedes Tracks nennt (`{"<Name>": {"bpm": 138, "breaks": [{"start": 210.0, "drop": 240.1, "bars": 17.3}]}}`,
Sekunden im Track; Zielwerte optional unter `"expect"`). Jeder Track läuft `DREAM_DROP_RUNS`-mal (Voreinstellung 3) mit
leicht ungleichmäßigen Bildern wie live; der Test sagt, wie viele Haupt-Drops (nach 8 Takten oder mehr) erkannt wurden,
wie viele ohne Fehl-Drop davor und wie spät. Ohne die Variable wird er übersprungen.
`node --test tests/js/director.test.mjs` (#366, #374) spielt die Regie des Autopiloten ohne Browser: Kapitel als Thema
mit Variationen, Kontrast, Lebendigkeit, Pläne von anderswo; #374: Im Break steht das Kapitel (kein Teil verbraucht,
nichts gesetzt), und das Bild wird karg und spannt sich bis zum Drop an – ruhig kaum –, ein großer Drop bringt in der
ersten Hälfte eines Kapitels den nächsten Teil und später das nächste Kapitel, mit dem Motiv, das er im Break
angekündigt hat, und einem Höhepunkt, der nach ein paar Sekunden vorbei ist, ein kurzer Drop ändert nichts, und ein
neuer Abschnitt der Musik dreht im Break nichts weiter.
`node --test tests/js/soft.test.mjs` (#211) prüft die Anteile der weichen Wechsel (altes Eingangsbild, alter und
neuer Prompt, ein Wechsel während einer laufenden Überblendung). `node --test tests/js/keyframe.test.mjs` (#355) prüft, wann das Schlüsselbild eines neuen Motivs erbeten wird (erst wenn das Motiv steht, nur bei „Nur Traum“, ein verspätetes für ein altes Motiv verworfen) und wie es in den Eingängen an- und abschwillt. `tests/test_wled.py` und `node --test tests/js/roomlight.test.mjs` (#212) prüfen das Raumlicht gegen einen nachgebauten WLED-Empfänger (ein UDP-Socket auf 127.0.0.1): die DDP-Pakete (Kopf, Push-Flag, LED-Zahl, mehrere Pakete für eine lange Kette), die geglättete Farbe, Stärke, Master und Blackout, den Takt-Puls und das Aufblitzen, #270 das Dimmen, Aufleuchten und Lauflicht des Tanzes (einmal pro Geste, seine Richtung, unter Master und Blackout, Pakete am nachgebauten Empfänger), dass ein Gerät, das nicht antwortet, nichts bremst, dass Licht nur ins Heimnetz geht, dass Gäste nichts davon ändern, und die mDNS-Antworten (`tests/test_mdns.py`); `tests/test_roomlight_mood.py` (#274) das Licht mit der Stimmung des Autopiloten (ruhig: kein Blitz beim Drop, sanfter Puls, langsame Farbwechsel; wild: kräftiger Puls und hellerer Blitz; in der Mitte und ohne Autopilot wie bisher; der Blitz einer Trance bleibt; die Einstellungen des Raumlichts unberührt). `tests/test_hue.py` und `node --test tests/js/huecard.test.mjs` (#272) prüfen die Hue-Lampen gegen eine nachgebaute Hue Bridge (ein https-Server auf 127.0.0.1 mit eigenem Zertifikat): Koppeln mit und ohne Knopfdruck, den Schlüssel (nur im Konfigurationsordner, Modus 0600, nie in einem Log oder einer Nachricht an eine Seite, nie an ein Gerät, dessen Zertifikat nicht das der Bridge ist), Räume, Zonen und Lampen, die Farbe im Farbraum jeder Lampe, höchstens eine Änderung pro Sekunde und Lampe und zehn pro Sekunde insgesamt, Master und Blackout, den vorherigen Zustand nach jeder Art von Ende, dass eine langsame oder verschwundene Bridge nichts bremst, und dass Gäste nichts davon ändern. `tests/test_stars.py` und `node --test tests/js/starcard.test.mjs` (#271) prüfen die Sternprojektoren gegen nachgebaute Tuya-Geräte (Tuyas lokales Protokoll 3.3 auf einem TCP-Port von 127.0.0.1, verschlüsselt mit dem Local Key jedes Geräts – das echte tinytuya spricht mit ihnen – und ihre Rundrufe nur an 127.0.0.1): die Gerätedatei (nur im Konfigurationsordner, Modus 0600, wieder privat gemacht, wenn jemand sie gelockert hat), die DP-Familien und eine eigene Zuordnung, die Farbe mit Stärke, Master und einer Wendung der Stimmung, die Stärkekurve wie das Auge, die Obergrenze des Lasers, sein Ausschalten bei zu wenig Stärke und sein Atmen mit dem Bild, höchstens eine Änderung pro Sekunde und Projektor, Blackout und Laser sofort, das `laser=…` einer Szene, den vorherigen Zustand nach jeder Art von Ende, dass ein langsamer Projektor oder einer mit anderem Schlüssel nichts bremst, dass die Local Keys nie in einem Log (auch nicht mit jedem Logger auf DEBUG), der Ausgabe eines Tests oder einer Nachricht an eine Seite stehen, dass nichts an eine Adresse außerhalb des Heimnetzes geht, das Finden der Geräte an ihren Rundrufen, und dass Gäste nichts davon ändern. `tests/test_recording.py` und `node --test tests/js/recorder.test.mjs` (#276) prüfen das Aufnehmen der Ausgabe: die Stücke in der richtigen Reihenfolge angehängt (ein doppelt geschicktes nicht doppelt, ein fehlendes abgewiesen), das Ende nach 15 Minuten – durch die Bühne, sonst durch Dream –, eine weggefallene Bühne (die Datei bleibt und spielt), die Plattengrenze (Stopp vor dem Vollwerden, kein Start mit zu wenig Platz), Größe und Bitrate, sichere Dateinamen, die Dream selbst vergibt, dass nur die Bühne an diesem Mac Video abgibt und nur dieser Mac und Dream Control starten oder stoppen (Gäste weder starten noch davon hören), und – wenn ffmpeg da ist – ein echtes WebM und MP4, in Stücke geschnitten, zusammengesetzt und mit ffprobe geprüft, ganz und abgebrochen; die Aufnahme der Bühne mit nachgebautem MediaRecorder und nachgebautem Dream (Formatwahl, das letzte Stück beim Stopp, die 15 Minuten, Dreams Stopp, ein scheiterndes oder nachhinkendes Hochladen) und die Worte des Knopfes (ein Knopf: die Laufzeit, die letzte Minute, was gespeichert wurde; keine Einstellungen, keine Taste). `tests/test_library.py` und `node --test tests/js/clipplay.test.mjs` (#316, #329) prüfen die Clip-Library und ihren Player mit Ersatz (kein Modell, keine GPU): jedes Video im Ordner gelistet (Titel aus dem Dateinamen, Bild und Länge einmal von Dream gemacht, nichts neben das Video des Besitzers geschrieben, versteckte, halb geschriebene und geschärfte Kopien ausgelassen), eine Szene des Unterbewusstseins mit Titel, Welt und Szenentext, nur die eigenen Dateien der Library ausgeliefert, Favoriten und Sammlungen (im Konfigurationsordner nach Dateiname, eine Auswahl auf einmal, was abgewiesen wird), Löschen (überall, die Bühne träumt weiter), ein Clip aus dem Traum vorläufig oben, bis er behalten wird (Bild und Prompt mit, alte verschwinden), der Finder nur auf diesem Mac, alte Testordner einmal ohne Doppelte einsammeln, dass keine Seite einen Clip macht, dass Gäste nie hören, was gespielt wird, und – wenn ffmpeg da ist – eine echte Szene, mit ffprobe geprüft; der Player an einem nachgebauten Video (die Listen, die Suche, was in jeder Reihenfolge folgt, die Welt-Clips des Autopiloten mit Favoriten dreimal so oft, jeder Wechsel überblendet, standardmäßig ein Clip im Loop, der gehaltene Positionsregler, das stufenlose Tempo (bis zum Standbild, unter dem langsamsten des Browsers Bild für Bild), ±2 s, zurück in den Traum, ein behaltener Clip spielt weiter, die Befehle von Dream Control) und das Deck in einem echten Browser (Mini-Player, Fenster, Suche, Sammlungen, der gehaltene Regler, Auswahl mit ⌘/⇧ und ⌘A auf einmal in eine Collection, Esc und ein Tipp daneben). `tests/test_journey.py` (#317) prüft die Traumreise: den Weg durch die Stationen und zurück, die Farbdrift, die endet, wo sie begann, das Zurückziehen zum ersten Bild, dass Prompt und Rauschen von Motiv zu Motiv blenden, mit mehr Schritten als live (mit Ersatz für das Malen eines Bildes), die feinere Größe, Neu würfeln einer Reise, und – wenn ffmpeg da ist – eine Reise durch die ganze Warteschlange: 120 Bilder bei 24 fps, deren letztes neben dem ersten liegt. `tests/test_motion.py` (#318) prüft die echte Bewegung mit Ersatz für das Videomodell: seine Größe, dass der Text-Encoder geht, bevor das Modell geladen wird, dass ein Schritt, der anhält, es beendet und die GPU freigibt, dass jedes Bildmodell geht, bevor das Videomodell kommt, und (#327) dass die Warteschlange keine echte Bewegung mehr annimmt – sie entsteht nur im Unterbewusstsein: ein alter Auftrag fällt weg, ein früherer Clip wird dort nicht neu gewürfelt. `tests/test_autodream.py` (#334) prüft, dass das Unterbewusstsein selbst Träume plant: erst nach der Sammelzeit, nur ohne wartende Szene und nur, wenn es rechnen dürfte, ein Planer zur Zeit, eine Stunde Pause nach einem Fehler, den Befehl `dream`, den Schalter und die Menüleiste. `tests/test_diary.py` (#332) prüft das Traumtagebuch mit Ersatz: Eindrücke sofort so gespeichert, wie gegeben (ein Foto ohne EXIF kopiert, nur seine Kennung gespeichert), ihre gemeinsame Deutung mit der Traumarbeit (Claude und die Regel; Archetypen am Namen erkannt, keiner aus Pflicht; unbekannte Archetypen, Träume und Fotos verworfen), `add --write` aus dem Tag und dem Gedächtnis, Eintrag und letztes Bild eines fertigen Traums, ein Traum, der am letzten Bild eines früheren weitergeht (kein neues Startbild), Notizen zu Bedeutsamem, Wiederkehr und Verblassen, die Befehle des Tagebuchs (nie ein Foto darin) und das Bild, das ein Pod braucht. `tests/test_loratrain.py` (#342) prüft ein eigenes Stil-LoRA mit einem gemalten Film und einem nachgebauten Pod: Schwarzbilder, Überblendungen, Unschärfe, Untertitel, Doppelte, abgeschnittene Balken und ein Logo, die verschiedensten Bilder, eine einzelne Szene, eigene Bilder ohne EXIF, die Auswahlseite (nur mit dem Schlüssel dieses Macs, nur die Dateien des Sets), die Bildunterschriften mit kleinen Bildern (und von Ollama auf diesem Mac, wo Claude keine liefert oder ablehnt, oder mit `--local` nur von dort), den Plan, den Start des Trainings nur mit Obergrenze und dem Wort des Besitzers, den gelöschten Pod nach einem Training, bei der Obergrenze (das Gelernte behalten), bei einem Fehler und einer langsamen Leitung, das LoRA unter den eigenen, Probebilder pro Look; der Trainer selbst lief von Hand mit einem winzigen SDXL. `tests/test_styleloras.py` (#338) prüft die Stil-LoRAs mit Platzhaltern: die kuratierte Liste (benannt, mit Lizenz, keine Datei im Repository), deine eigenen aus dem Konfigurationsordner, die Grenzen der Stärke, das Laden in den Hugging-Face-Cache (ein Platzhalter), die Wahl des Traumdeuters (höchstens eines, nie eines der letzten Träume, die Regel ab und zu), jedes neue Bild damit gemalt (das realistische erste Bild ohne, der Durchgang eines Gesichts schwächer), Malen ohne, wenn es sich nicht laden lässt, das eigene LoRA des Archetyps daneben, die Kommandozeile und was zu einem Pod geht. `tests/test_interpreter.py` (#331) prüft den Traumdeuter und den Feinschliff mit Ersatz: den Plan (eine Idee, Looks, Aktlängen, höchstens 20 s, nur bekannte Archetypen, zwei Figuren links und rechts), die Prompts (ruhige Enden, Zeichen, schwarz-weiß), die Schätzung bei `add`, Gesichtsausschnitte (512 px, ohne EXIF), Startbilder zur Auswahl mit einem eigenen Gesichtsdurchgang pro Person nur mit ihren Ausschnitten, eine weitere Runde, wenn Claude alle verwirft, dass Claude nur kleine Bilder sieht, das erste Bild ohne Claude, ein Stilbild, ein Lookwechsel an einer Aktgrenze, die Farbstimmung (LUT) und die ffmpeg-Kette, RIFEs Zwischenbilder und seine Installation, die Zustände der Menüleiste und was auf einen RunPod-Pod geht. `tests/test_zimage.py` (#339) prüft den zweiten Maler: das Modell im Plan (nie mit Figuren oder einem Stilbild), den Wechsel der Regel, den Schalter, Z-Image malt die Varianten des Startbilds und das Bild eines Schnitts mit seinen wenigen Schritten, SDXL, wann immer es nicht malen kann (einmal versucht, geloggt, die Lizenz des Clips dann die von SDXL), die Absage, bevor etwas geladen wird (ein altes diffusers, zu wenig freier Speicher, auf dem Pod abgeschaltet), das Videomodell zuerst freigegeben, und dass ein RunPod-Traum seine Z-Image-Bilder auf dem Mac bekommt. `tests/test_subconscious.py` (#326) prüft das Unterbewusstsein mit Ersatz-Maler, Ersatz-Abfragen des Macs und Ersatz-Workern: wann der Dienst startet, einfriert, auftaut und stoppt (Akku, Dream, deine Aktivität, Nachtfenster, Speicher, zu langes Einfrieren, Pause, Stopp, „Jetzt starten“), `yield` aus dream.sh, ein echter Prozess per Signal eingefroren und gestoppt, die Teile einer Szene in Reihenfolge und nur vorwärts zusammengefügt, ein Stopp mittendrin ohne Verlust eines fertigen Akts, das Videomodell macht ab seinem letzten Schritt mit dem Zustand des Solvers weiter (gleiches Ergebnis wie ohne Stopp), das Porträt eines Archetyps einmal gemalt, Claude schreibt die Akte (oder die Regel), Warteschlange, Plan, Zeilen der Menüleiste und die launchd-Agenten; #327 nur
mit erfundenen Bildern: mehrere Referenzbilder pro Archetyp (ohne EXIF, private Dateien, pro Szene neu gewichtet, der
Adapter schwächer als 0,6), Einflüsse mit Art und Foto (ohne EXIF gespeichert, mit dem Einfluss gelöscht, das Format von
#326 übernommen), Claude liest das Foto verkleinert und schreibt daraus, der Schritt Erinnerung (das Foto als erstes Bild
des Videos, ein spätes Bild als Grund des Startbilds, das Foto nie im Clip, nach einem Stopp nicht doppelt gemacht) und
der Befehl. `tests/test_subconscious_cloud.py` (#319) prüft den RunPod-Lauf mit einem Schein-Pod (keine GPU, kein SSH, kein
Geld): nur Szenen für RunPod gehen dorthin und der Dienst auf dem Mac nimmt sie nie, der Plan (Anzahl, Stunden, Dollar,
Obergrenze), nichts ohne `--cap` und `--ok`, ein Lauf zur Zeit, Name und Frist des eigenen Pods, nur die Bilder, die die
Szenen brauchen, Clips in die Library und Szenen als fertig markiert, der Pod gelöscht nach dem Stapel, an der
Obergrenze, bei Stopp und bei Fehlern (und laut gesagt, wenn er nicht geht), keine neue Szene über die Obergrenze, der
Stapel auf dem Pod, das gelernte Tempo und das Videomodell über `DREAM_MOTION_MODEL`; #333: das Volume (Pods in seinem
Rechenzentrum, einmal gefüllt, danach kein Download und kein Test; vergessen, wenn in der Konsole gelöscht; anlegen und
löschen nur mit `--ok`), der Geschwindigkeitstest (ein langsamer Pod sofort gelöscht, ein anderer versucht, seine
Kosten mitgezählt), die günstigste Karte pro Szene zuerst, das Startbild auf dem Mac und nur das Video auf dem Pod, der Stapel-Auftrag (nur mit `--ok`, ab `--min` Szenen, die
Monatsgrenze, die Pausen nach einem Lauf, der nicht arbeiten konnte) und der Dienst auf dem Mac, der ihn ansieht. `node --test tests/js/gl-stage.test.mjs` (#204) öffnet `tests/js/gl-stage.html` in einem Chrome oder Chromium ohne
Fenster (findet ihn selbst, oder `CHROME_BIN` nennt ihn; ein WebGL in Software genügt) und vergleicht Bild für Bild,
was die WebGL-2-Kette und das Canvas-2D-Zeichnen aus jedem Effekt und jedem Schritt der Kette machen (Überblendung,
Bewegung, Glättung, Berührungs-Ebenen, Farben, Master; #215: dass das geglättete Bild an seinem Platz bleibt, wenn
ein neues Bild übernimmt), dazu den Rückfall, wenn der Grafik-Kontext verloren geht,
dass die Kette sparsam zeichnet (#210: nichts, solange sich nichts bewegt, die Zeichenfläche nicht feiner als das
Bild), und #205: dass der Morph entlang eines Flussfelds auf halbem Weg ein verschobenes Bild zeigt, wo die
Überblendung es doppelt zeigt – auch innerhalb der Bewegung der Kamera –, und dass die stärkste Glättung beim neuen
Bild ankommt; #282: dass das Feld der Bewegung das Bild dorthin verschoben zeigt, wohin es schiebt, in Ruhe nichts verbiegt und beim selben Feld nichts neu zeichnet, und dass das Schärfen ein Bild verändert, ein glattes aber genau so lässt. `uv run pytest tests/test_depth.py` und `node --test tests/js/depthlight.test.mjs` (#344) prüfen das Tiefenlicht ohne Modell (Helligkeit steht für Nähe): die Karten und ihre Dateien, Schnitte, Flackern, was vorab gerechnet und was aufgeräumt wird, die Live-Route, den Weg der Lichter und welche Tiefe ein Bild bekommt; `gl-stage.test.mjs` prüft im echten Shader, dass das Licht um eine Figur scheint, die Figur dunkel davor steht und jede Kante im Bild bleibt, wo sie ist, und dass die Muster einer runden Form folgen, wandern und ohne Tiefe fehlen; #350: die vier Bewegungen des Lichts (ein Ring bei jedem Beat und in eigenem ruhigem Takt, der Atem, der anschwillt und stehen bleibt, der Fächer von Seite zu Seite, die vom Drop weitergeschalteten Farben, kein Sprung beim Wechsel – `depthlight.test.mjs`), und im Shader, dass ein Ring den Raum in seiner Farbe beleuchtet, der Schatten der nahen Figur ihn dahinter abdunkelt, der Fächer die Seite beleuchtet, zu der er zeigt, keine Kante wandert und die Muster aufleuchten, wo ein Ring durchläuft. `node --test tests/js/motionfield.test.mjs` (#282) spielt simulierte Bewegungen Bild für Bild in das Bewegungsfeld (eine Kamera mit 30, ein Bildschirm mit 60 Bildern pro Sekunde): Eine Hand schiebt das Bild um sich herum in ihre Richtung und nichts weit weg, keine Verschiebung länger als die Grenze, da schon in den ersten Kamerabildern und nach einem kurzen Nachlauf wieder genau nichts, das Zittern eines ruhigen Körpers bewegt nichts, ein springender Punkt ist ein neuer, Punkte ohne Namen werden verfolgt, zwei Gelenke eines Arms addieren sich nicht, das Raster nimmt das Bildformat an, und das gepackte Feld für die Ausgabefenster passt durch die Weiterleitung und kommt gleich wieder heraus; mit `KEEP=1` bleibt die Seite offen und zeigt beide Bilder nebeneinander. `node --test tests/js/window.test.mjs` (#214)
öffnet vier Traum-Fenster verschiedener Größe im selben Browser und ist selbst ihr Dream (es spricht ihren Bilderstrom):
je ein großes Motiv, der Traum als Wolken mit Dunkel dazwischen, das Augenpaar, das gemeinsam schaut, ein gemaltes
Gesicht, das sich über seine Punkte bewegt, und eines ohne Punkte, das still bleibt, ein Motiv, das von einem Fenster ins
andere wandert, Welle, Streicheln und Trance, und ein schwaches Gerät, das weniger Pixel zeichnet; mit `KEEP=1` bleiben
die Fenster offen. `node --test tests/js/vis.test.mjs` (#220) prüft die Regel selbst als reine Zahlen (`static/dreamvis.js`): mehr als vier Fünftel der Zeit nur die Augen, Andeutungen im Abstand von 60–120 s (der Umriss mit ihnen, mit halber Stärke), Mund, Nase und Haar im Abstand von 4–11 min, dann deutlich zu sehen und nie über vier Fünftel, kein Sprung von einem Bild zum nächsten, immer nur ein Gesicht (die Uhr läuft durch Gesichtswechsel: das gezeigte blendet ganz aus, bevor das nächste einblendet, kein Bild mit einem Sprung, nie zwei zugleich), dasselbe für beide Fenster eines Paars, eine Nase nur auf der seltenen Stufe – und dass die Seiten jede Linie eines Gesichts durch die Regel zeichnen (kein Grinsen; eine Nase nur in den Gesichtern aus Licht und nur nach der Regel; kein Gesicht wird an die Bildschirmhöhe angepasst; kein Vollbild mit `?debug`). `node --test tests/js/style.test.mjs` (#221) prüft die Stil-Schicht: die Registrierung in Node (eine Welt über ihren Namen, der heutige Look bei unbekanntem Namen, ein Teil, den eine Welt nicht selbst zeichnet, kommt aus der ersten Welt; jede Welt aus `settings.WORLDS` ist eine Datei `static/world-<name>.js`, die sich selbst anmeldet, und Bedienfeld und Dream Control bieten sie an), und im selben Browser ohne Fenster zeichnet `tests/js/style.html` den heutigen Look durch die Schicht, mit festem Zufall und stehender Uhr – Augen mit jedem Look, jeder Iris-Welt und Pupille, alles Lebendige, die sechs Gesichter aus Licht mit Andeutungen und im seltenen Moment, die sechs Fenster-Motive – und vergleicht kleine Kopien mit den Bildern in `tests/js/style-ref.json` (`STYLE_REF=write` behält die jetzt gezeichneten, nur wenn sich der Look ändern soll). Er zeichnet auch, was mit #222 hinter die Schicht gewandert ist (die Nacht hinter den Augen, den Himmel eines Fensters, Flammen, Trance, das Drumherum von „Du im Traum“). `node --test tests/js/worlds.test.mjs` (#222) prüft jede andere Welt (`tests/js/worlds.html`, dieselben Szenen aus `tests/js/style-scenes.js`): Jede Szene wird ohne Fehler gezeichnet und sieht nicht aus wie Klassisch; die Welt zeichnet jeden Teil und jedes Fenster-Motiv selbst; ihre Gesichter zeigen nichts, solange nur die Augen zu sehen sind, lassen den Platz der Nase bei den Andeutungen leer, zeigen im seltenen Moment eine Nase und fragen die Gesichts-Regel nur nach Teilen, die sie kennt; wo Klassisch ein Herz, einen Stern oder einen Buchstaben zeichnet, zeichnet die Welt eine eigene Form (nichts von Klassisch geliehen, kein Text); Aurora (#226) zeichnet weniger, je schwächer das Gerät gemeldet wird – weniger Zeichenschritte für dieselben Szenen, das Motiv eines Fensters aus einem aufbewahrten Bild –, und jede Szene ist wieder dasselbe Bild, sobald das Gerät mitkommt; und keine Welt-Datei spricht mit dem Netz oder gibt ein Bild heraus. `you.test.mjs` prüft das Gesicht in jeder Welt. **Eine neue Welt:** `static/world-<name>.js` schreiben (Muster: `world-deepsea.js`; jeden Teil registrieren), den Namen in `settings.WORLDS`, ihren Namen, Kurznamen und ein paar Worte über sie in `static/worldband.js` (`NAMES`, `SHORT`, `ABOUT` – das Weltenband im Bedienfeld und in Dream Control; ihr Bild dort zeichnet die Welt selbst) mit dem Deutschen in `static/i18n/de.json`, das Skript in `eyes.html`, `window.html` und die drei Testseiten – die Tests nennen, was fehlt. `node --test tests/js/brush.test.mjs` prüft die gemeinsamen Pinsel als Zahlen (`static/dreambrush.js`: Zufall und Rauschen aus einem Startwert, eine Rausch-Kachel, die sich wiederholt, glatte Linien und anschwellende Bänder, die Helligkeit des Traums, die Lider, das Skelett eines Gesichts – eine einzige Größe, die der Augen, nie an einen Bildschirm angepasst; zwischen Augen und Mund liegt seine Nase und sonst nichts, und die Nase gehört zur seltenen Stufe). **Eine neue Stilwelt** ist eine Datei `static/world-<name>.js`, die `DreamStyle.register('<name>', { eye, life, face, motif })` mit den Teilen aufruft, die sie zeichnet (der Rest kommt aus Klassisch), ein Name in `settings.WORLDS`, ein Script-Tag in `eyes.html` und `window.html` und ihr Name in `static/worldband.js` mit dem Deutschen (#224: Bedienfeld und Dream Control bekommen die Liste der Welten von Dream und zeigen jede mit einem Bild, das sie selbst zeichnet). `node --test tests/js/eyes-face.test.mjs` (#230) öffnet die Dreamy Eyes im selben Browser und ist auch ihr Dream: Ein gemaltes Gesicht mit seinen Punkten kommt durch die Pupillen und bewegt sich (Blinzeln, Lächeln, Brauen, leichtes Kopfdrehen), seine eigenen Augen liegen auf den Pupillen, ein Handy, dem die Luft ausgeht, bekommt ein kleineres Netz und kein Kopfdrehen, und ein Gesicht ohne Punkte bleibt still. `node --test tests/js/worldband.test.mjs` (#224) prüft das Weltenband: als reine Werte in Node, was die Einstellungen bedeuten, was ein Tippen verlangt, Schalter und Tempo und jeden Text der Statuszeile auf Deutsch; und im selben Browser ohne Fenster (`tests/js/worldband.html`) ein Bild pro Welt mit Namen, die Markierung der Welt, die zu sehen ist, und der, mit der gemischt wird, Tippen und Tastatur, die Überblendung als Regler (ein Ziehen schickt die Mischung höchstens etwa 15-mal pro Sekunde und endet, wo die Hand loslässt, ein spätes Echo zieht sie nicht zurück, ein Tippen auf den Balken, die Tasten, die Zeile „Mischung von Hand“), den Schalter und die drei Tempi, die Statuszeile, dass jede Welt ein eigenes Bild zeichnet, dass es in eine breite und eine schmale Spalte passt und dass nur transform und opacity animiert sind. `node --test tests/js/blend.test.mjs` (#224) prüft die Überblendung: den Plan eines Bildes als reine Zahlen (`static/dreamstyle.js`: eine Welt oder zwei, deren Gewichte zusammen 1 ergeben; einer Hand am Regler wird weich gefolgt; eine andere Welt kommt in einer kurzen Überblendung; ein Gerät, das nicht mitkommt, zeigt immer nur eine Welt und pendelt nicht, das schwächste geht durch Schwarz) und die echten Seiten – Dreamy Eyes und ein Traum-Fenster, je in einem Rahmen von `tests/js/blend.html` mit einer Uhr, die der Test weiterstellt (`tests/js/still.js`) – im selben Browser: Was Dream sagt, kommt in der Stil-Schicht an, halb und halb ist das Mittel der Bilder beider Welten, jedes Paar von Welten zeichnet mit Feuer, Trance und Gesicht, ein schwaches Gerät zeichnet nie zwei Bilder für eines, und ein Gesicht aus Licht, das im Bild gehalten wird, wechselt immer einzeln (nach 20 Sekunden ein anderes Gesicht, beim Weltwechsel das Gesicht der anderen Welt: Bild für Bild kein Sprung, und das nächste Gesicht erst, wenn das vorige weg ist – von zwei zugleich gezeichneten Welten zeichnet nur eine das Gesicht). `node --test tests/js/you.test.mjs` (#219, #229) zeichnet „Du im Traum“ für eine erfundene Person im selben Browser: Die Person läuft weich aus, statt in einer Linie zu enden, in der Mitte des Moments ist das Gesicht genau das Kamerabild und nichts liegt darüber, davor und danach ist es weich und wabert, der Raum ist nie zu sehen, und das Bild geht, indem es sich in Schlieren auflöst, das Gesicht zuletzt, bis nichts mehr übrig ist; und der Code der Zeichnung benutzt kein Netz, kein Modell, keinen Weichzeichner-Filter und keine Schleife über ein großes Bild. `node --test tests/js/remote.test.mjs` (#256) ist der Dream von Dream Control: Er liefert die echte Seite aus, begrüßt sie als Gast und als Dream Control, und eine Sonde (`tests/js/remote-probe.js`) berührt jedes Bedienelement, das man sieht – dieselben wie vor dem Zeichnen aus dem Einstellungsschema, jedes mit Beschriftung und mit Bereich und Werten aus der Tabelle, ein Gast nur die eines Gastes; eine Berührung schickt Dream dieselbe Nachricht wie vorher, und jedes Element zeigt, was Dream sagt (`tests/js/remote-before.json` ist der Bericht der Sonde über die Seite vor #256; Zahlen gehen jetzt als Zahlen). `node --test tests/js/statusbar.test.mjs` (#358) prüft die Statuszeile: ein Symbol je Platz (die stärkste Stufe, alle Worte), und im selben Browser, dass die Zeile mit allen Zuständen an Höhe und Breite behält, nichts abgeschnitten wird, die Worte im Tooltip stehen und ein kurzes Ereignis nichts verschiebt; und dass altes und neues Bedienfeld und Dream Control sie mit dem einen Modul zeichnen. `node --test tests/js/ui.test.mjs` (#256) prüft die Bausteine der Bedienseiten: den Store in Node (ein gezogener Regler schickt seinen letzten Wert, sobald er ruht, 70 ms, ein Tippen sofort; was ein Gast ändern darf; wie ein Wert angezeigt wird) und jede Art Bedienelement im selben Browser (`tests/js/ui.html`: Beschriftung, Senden, Anzeigen, ein Text wird beim Tippen nie überschrieben, eine Karte klappt zu und merkt es sich, die Chips) – und dass eine Änderung nur ihr eigenes Element neu zeichnet, ein schneller Live-Wert nur sein eigenes; und dass die mitgelieferten Module mit ihren Lizenzen aufgeführt sind und nur einander importieren. `node --test tests/js/sliders.test.mjs` (#216) prüft die Regler: die Regeln (Wirkung, Füllung, Einrasten, Farben) in
Node und `tests/js/sliders.html` im selben Browser ohne Fenster (Null-Marke und -Knopf, Doppeltipp, Schimmern,
Kartenstreifen, der Zurücksetzen-Knopf). `node --test tests/js/signs.test.mjs` (#217) prüft die bewegten Zeichen und
die Form: Regler → Zeichen (Art, Stärke, Richtung, das echte Tempo, Stillstand bei 0) und Regler → Achsen in Node, und
`tests/js/signs.html` im Browser (Zeichen neben den Namen, Pause im Verborgenen, die Form). `node --test tests/js/fire.test.mjs`
(#218) prüft, wie die Dreamy Eyes Feuer finden (`static/dreamfire.js`), an gemalten Kamerabildern
(`tests/js/fire-frames.mjs`; keine echten Bilder): Flammen vom Lagerfeuer bis zum Feuerzeug und zum geschwungenen Poi
zählen; je eine Minute lang still bleiben Lampen (ruhig, klein in einer rauschenden Kamera, eine Lichterkette, gedimmt,
bei berührtem oder getragenem Handy), ein schummriges warmes Zimmer und warme Wände in einer rauschenden Kamera, die
pumpende Belichtung der Kamera, pulsierende warme LEDs (langsam, schnell, mit durchlaufenden Streifen, als Kette), ein
Bildschirm mit warmen bewegten Bildern, eine orange Jacke und Haut von hell bis dunkel in warmem Licht; dazu die
Stärke, Aufflammen, Abflauen, der Blick, der binnen zwei Proben folgt, der Wechsel der Stimmungen und die Gewöhnung an
ein ruhiges Feuer. `node --test tests/js/eye.test.mjs`
prüft, wie oft welche hypnotische Pupille kommt. `node --test tests/js/dance.test.mjs` (#235) prüft die Tanz-Erkennung
(`static/dance.js`) an einem simulierten Tänzer (`tests/js/dance-sim.mjs`): jede Geste in 144 Varianten von Größe,
Tempo, Ort und Größe des Körpers, Zittern und Bildrate (er gibt die Trefferquote aus und wie schnell eine Geste erkannt
wird), die Fehlalarme bei Stehen, Gehen, Winken, Gestikulieren, einmal Greifen, langsamem Strecken und Schunkeln
(keine); #279: einzelnes Hochwerfen, Schieben und Aufreißen in 90–108 Varianten von Weg, Tempo, Höhe, Körpergröße,
Zittern und Bildrate (jedes muss einmal auslösen, binnen 0,75 s nach Beginn des Schwungs), wiederholte Schwünge (jeder
löst aus), die Schwellen der Toleranz, Alltagsbewegungen, die bei keiner Toleranz einen Einzel-Akzent auslösen dürfen
(Gehen, Reden, Kratzen, Schulterzucken, Klatschen, Strecken, ein Arm), ein halber Kreis und ein einzelner Schlenker
(nichts), der Ruck des Arms aus roher Beschleunigung (ein scharfer Ruck löst aus, ein aufschaukelnder Schwung und ein
ruhender Arm nicht) und wie er den Schwung der Kamera erleichtert; die
Bewegungsuhr an bekannten Tempi, Marker allein, eine Hand allein, den Sensor allein und mit der Kamera, Leucht-Marker
in gemalten Bildern (Lampen und Feuer sind keine) und die Fingerwerte an gemalten Händen jeder Größe und Drehung.
`node --test tests/js/dancemap.test.mjs` prüft die Zuordnungstabelle (`static/dancemap.js`: Kurve, Bereiche, Glättung,
Loslassen, wenn eine Quelle nicht bekannt ist) und was die Anzeige der Tabelle aus einer Hand an einer Zeile macht.
`node --test tests/js/flowauto.test.mjs` (#252) prüft die Automatik von Flowtrack (`static/flowauto.js`) an gemalten
Kamerabildern: Feuer, LEDs und Marker im dunklen und im hellen Raum, jede Art mit ihrer Begründung; ein Vorschlag, der
halten muss, bevor die Art wechselt; die Belichtung (auch dass eine kurze Belichtung die Automatik einen hellen Raum
nicht für einen dunklen halten lässt); die eine Person, der bis an den Rand gefolgt wird, während Zuschauer dort
ignoriert werden; und die Kalibrierung – derselbe Blick in anderem Licht ist derselbe Blick, eine gedrehte Kamera
nicht, ein dunkler Raum behauptet nichts.
`node --test tests/js/flowprofile.test.mjs` (#253) prüft die Profile der Personen (`static/flowprofile.js`) an
synthetischen Personen – erfundenen Menschen mit einer eigenen Art, sich zu bewegen (`tests/js/flow-sim.mjs`; niemand
Echtes): Ein Profil wird aus einem Auftritt gelernt und bei einem anderen derselben Person verwendet (anderer Ort im
Bild, andere Größe, anderes Rauschen). Gemessen: Die Wirkung folgt einer großen, schnellen und einer kleinen, sanften
Person mit ihrem Profil in mindestens 90 % der Bilder und ohne in höchstens 60 %; was gelernt wird (Geschwindigkeit,
Drehung, Ebenen, Tempo, die Energiekurve, der Blick, ein Vorschlag fürs Prop); eine Figur, zu der die Person
zurückkommt, wird in mindestens 90 % ihrer Bilder beantwortet, und andere Bewegung wird nicht dafür gehalten; ein
Profil enthält nur Zahlen und den gewählten Namen; was kein Profil ist, wird abgelehnt.
`tests/js/flowprofiles.test.mjs` prüft, was die Seite über ein Profil sagt und dass ihr Teil nur die Profile und die
Sessions des Labors erreicht; `tests/js/flowauto.test.mjs` auch, dass eine auf eine Person abgestimmte Automatik auf
sie wartet und ihre Art der Erkennung hält; `tests/test_flowprofiles.py`, was Dream von einem Profil speichert, wer es
erreicht, wohin ein Export geht, dass ein gelöschtes Profil nicht mehr in Gebrauch ist und dass ein Gast die Wahl nur
als Nummer hört, nie den Namen der Person.
`node --test tests/js/reloadnote.test.mjs` und `tests/test_build.py` (#262) prüfen den Hinweis nach einem Update: den
Fingerabdruck des Codes (nur Code ändert ihn; jede Rolle darf fragen), den Hinweis auf einer bedienten Seite (nie ein
Neuladen von selbst, „Später“), das ruhige Neuladen einer unbedienten Seite (erst wenn Dream wieder da ist, nach eigener
Wartezeit, nie unter einer Hand; `DREAM_RELOAD=manual`), dass jede Seite ihn lädt, und dass die Bewegungsseiten die
Bühne nach ihrem Code fragen.
`node --test tests/js/movepage.test.mjs` (#251) prüft, was die Seiten der Modi teilen (`static/movepage.js`): Die
Seite findet die Bühne, die sie geöffnet hat, und merkt, wenn sie neu geladen wird; wer den Schlag gibt, wenn die Uhr
des Tanzes und die der Musik verglichen werden; und dass die Seite von Dream Dance keinen eigenen Socket und keine
eigene Kamera öffnet. `tests/js/movement.test.mjs` spielt auch die Kupplung (ein in einer Drittelsekunde, aus gleitend in 1,5 s,
ohne Sprung) und den Tanz auf der Grundlage. Das neue Bedienfeld (#291): `node --test tests/js/consolecore.test.mjs` prüft
seine Regeln (die Hauptregler und ihre Einstellungen, höchstens drei Effektgruppen, wer einen Regler
bewegt und die Balken von Musik und Körper), `tests/test_looks.py` die Looks (die festen stellen nur die Regler und die
Kamera, eigene merken den Stand und holen ihn zurück, eine kaputte Datei, der Übergang, und dass nur dieser Mac und Dream
Control einen Look spielen, merken oder löschen). `tests/test_dance.py` prüft die Tabellen (in der Datei, wer sie ändern darf –
die des Tanzes nie zeilenweise) und wie ein Set gewählt wird (MIDI, Szene).
Die Sätze von Dream Dance (#265): `node --test tests/js/dancemap.test.mjs` prüft die Regeln der Engine (ein Effekt je
Gruppe, höchstens drei Gruppen gleichzeitig – die schwächste tritt für einen Akzent zurück und kehrt weich zurück – und
jeder Satz sichtbar; nur für die Tabelle des Tanzes), `tests/js/danceslots.test.mjs`, was an welche Stelle passt, die
leuchtenden Sätze und die Einführung, `tests/js/movecard.test.mjs` die Ampel; `tests/test_slots.py`, wie aus Sätzen
Zeilen werden, dass sich ein eingebautes Set nicht ändern lässt (auch nicht über `/ctl`), Umbenennen, Löschen und
Rückgängig, und die einmalige Übernahme der Tabellen und Sets früherer Versionen (eine typische Datei, eine leere, eine
kaputte und eine übervolle, Namen, die mit den eingebauten Sets zusammenstoßen).
`node --test tests/js/movecard.test.mjs` (#250) prüft die Karte Bewegung (`static/movecard.js`): dieselben Modi in
beiden Seiten, die Energie als Wort, die Chips der Quellen, die Zeile, die sagt, was Dream erkennt, und dass ihre
Stile nur transform und opacity bewegen; `tests/test_movecard.py`, dass die eine Karte alles enthält, was die drei
Karten hatten, und dass Dream Control an Bewegung nichts anbietet, was dem Bedienfeld fehlt.
`node --test tests/js/movement.test.mjs` (#249) prüft die Bewegungs-Engine (`static/movement.js`): welcher Modus die
Mac-Kamera öffnet, die Energie im Raum als nach Sicherheit gewichteter Mittelwert, Dreamy Eyes allein oder mit der
Kamera in einem Strom, ein Modus als nichts als seine Tabelle, der Moduswechsel ohne Sprung von einem Bild zum
nächsten und die Energie, die Dreamy Eyes aus zwei kleinen Bildern rechnen (Rauschen ist keine Bewegung, heraus
kommen nur zwei Zahlen). `tests/test_movement.py` prüft Dreams Teil: das Quellen-Register, dass Dreamy Eyes eine Zahl
melden können und sonst nichts, dass „niemand da / jemand kommt“ nur von den Dreamy Eyes gelesen wird und nie von der
Mac-Kamera, und dass die Einstellungen früherer Versionen einmal übertragen werden.
`node --test tests/js/dancemoves.test.mjs` (#236) prüft die eigenen Bewegungen (`static/dancemoves.js`, erkannt in
`static/dance.js`) auf dieselbe Art: Der simulierte Tänzer lernt vier Bewegungen an, die keine eingebaute Geste sind,
und tanzt jede in 108 Varianten (Größe, Tempo, Ort, Körpergröße, Zittern, Bildrate) – die Trefferquote, die
Fehlalarme bei Gehen, Winken, redenden Händen und Ähnlichem (keine), die eingebauten Gesten neben den angelernten,
Wiederholungen und Hysterese, die Grenzen der Toleranz und wie eine Aufnahme in ihre Wiederholungen geschnitten wird.
`node --test tests/js/moveteach.test.mjs` prüft die Teile der Anlern-Karte ohne Seite (eine Aufnahme, die Datei, die
gespeichert wird, die Zeile der Tabelle, die Kupplung); `tests/test_dancemoves.py`, was Dream von einer Bewegung
speichert, wer sie erreicht und dass das Löschen ihre Zeilen entfernt.
`node --test tests/js/dancecal.test.mjs` (#266) misst den simulierten Tänzer ein (ruhig, wild, Arme zu und auf, Arme
hoch, drehen) und prüft die Grenzen, die herauskommen, dass Ungesehenes oder zu Nahes beim Standard bleibt und dass die
Engine den Tanz durch die Maße liest – eine sanfte Tänzerin erreicht die volle Wirkung, nur in Dream Dance, die Gruppen
gelten weiter; `tests/test_danceprofiles.py`, was ein Profil sagen darf, eine kaputte Datei (dann gelten die
Standard-Maße), Wählen, Behalten und Löschen, und dass nur dieser Mac und Dream Control das dürfen.

`node --test tests/js/dancefaders.test.mjs` (#267) prüft die eigenen Grundbewegungen (`static/dancefaders.js`,
gelesen in `static/dance.js`) an einem simulierten Körper: Ein Regler, gelernt aus zwei gezeigten Zuständen (aufrecht ↔
tief in den Knien), wird aus den Beinen gelesen und läuft gleichmäßig zwischen ihnen – weiter weg, näher, an anderer
Stelle im Bild; hält man einen Zustand mit dem Zittern des Posenmodells, hält der Merkmalstrom ihn still; drei Zustände
mit Zwischenstufe (Lehnen), zwei Regler, die sich nicht ins Gehege kommen, Marker allein (die Hände), ein Regler, der
keiner sein kann, sagt warum, ein Skelett außer Sicht ist kein Wert, eine Session spielt ihn wieder ab, und ein kaputtes
Modell wird abgelehnt. `node --test tests/js/faderteach.test.mjs` prüft die Teile der Anlern-Karte ohne Seite und den
Satz einer eigenen Grundbewegung; `tests/test_dancefaders.py`, was Dream davon speichert (nur Zahlen und Namen), wer es
erreicht, eine kaputte Datei und dass das Löschen ihre Grundbewegungs-Sätze leert.
`node --test tests/js/dancerec.test.mjs` (#243) prüft die Sessions des Tanz-Labors (`static/dancerec.js`): Ein
aufgenommener simulierter Tanz gibt beim Abspielen genau die Merkmale wieder, aus denen er gemacht wurde, und enthält
nichts als Zahlen; seine Eingaben, einem frischen Erkenner gefüttert, ergeben dieselben Gesten; ein Feedback behält
genau seine Sekunden; die Wiedergabe (Pause, Zeitlupe, Sprünge, Schleife), die Liste der Feedback-Momente und die
Testdateien: Jede Datei in `tests/js/dance-sessions/` läuft durch die Erkennung und muss tun, was sie erwartet.
In diesem Ordner liegen **nur synthetische Sessions** (vom simulierten Tänzer gemacht, mit Namen `synthetic….json`;
der Test und `.gitignore` weisen alles andere ab). **Eine Testdatei aus deinem eigenen Tanz:** Im Labor schreibt **⬇**
an einer Session `~/.local/state/dream/dance/exports/dance-<id>.json` auf dem Mac, auf dem Dream läuft (das Labor zeigt
den Pfad; nichts wird heruntergeladen, und Dream schreibt sie nie in seinen Code-Ordner oder sonst wohin) – was der
Erkenner bekommen hat, und je Feedback-Marke, was erwartet wird: nach einem „gut“ die Geste, die dort erkannt wurde
(oder `none`), nach einem „schlecht“ `"want": null` mit dem Erkannten in `was` – trag in `want` die Geste ein, die es
hätte sein sollen (oder `"none"`). Die Datei enthält die echten Bahnen deiner Hände und deines Körpers (kein Bild):
**Sie gehört nie ins öffentliche Repository.** Leg sie an einen privaten Ort – bei diesem Projekt ins private
Board-Repository, Ordner `testdaten/dance-sessions/` – und lass denselben Test über diesen Ordner laufen, indem du ihn
nennst: `DREAM_DANCE_SESSIONS=/pfad/zu/dream-board/testdaten/dance-sessions node --test tests/js/dancerec.test.mjs`
(ohne die Variable wird dieser Test übersprungen; eine Datei, in der noch kein `want` steht, wird genannt, nicht als
Fehler gezählt). Der Ordner darf Ordner enthalten (einen je Tag etwa), und #279: neben Testdateien auch die Sessions
des Labors, wie es sie ablegt (`<id>.json` mit seiner `.meta.json`): Jede wird durch die Erkennung gespielt, die die
ausgelösten Einzel-Akzente nennt (Geste und Sekunde) – um die Schwellen an echtem Tanz abzustimmen.
`node --test tests/js/dancefigure.test.mjs` (#279) prüft die Strichmännchen: eines für jede Bewegung, nur transform und
opacity animiert, und der Schwung jedes Einzel-Akzents so weit und so schnell, wie die Erkennung ihn will. `node --test tests/js/poi.test.mjs` (#284) prüft die Poi mit einem simulierten
Poi-Spieler (`tests/js/poi-sim.mjs`: Kreise, ein Wechsel von Richtung oder Ebene, Blumen, Achten, eine oder zwei Farben,
Farbwechsel, ein schneller Regenbogen, Aussetzer, ein Armband, das dreht oder ruht): Richtung und Tempo der Drehung, ein
Akzent je Wechsel und keiner für gleichbleibende Figuren, das Armband, das die Drehung durch einen Aussetzer hält und
nie schwächt, wie ruhig alles ist (die Drehung, die die Effekte bekommen, ändert sich höchstens um 1,2 pro Sekunde, ein
Akzent schwillt an und ab ohne Sprung und stapelt sich nie, die Zeilen der Tabelle halten den Blitz sanft und die
Drehung bei der Hälfte), die Farbmischung und ihre Wechsel, die Streifen der Lichtmalerei (eine glatte Bahn, ruhiger
als die Lichtpunkte, kein Strich zu einem verirrten Punkt), eine tiefblaue oder rote LED, die im
Dunkeln mit ihrer Farbe gefunden wird, und eine aufgenommene Session, die die Poi wieder abspielt. Aufnahmen echter
Poi bleiben privat wie die des Tanzes: eine Session der Seite von Flowtrack mit **⬇** exportieren, zum Beispiel in
`testdaten/poi-sessions/` des privaten Board-Repositorys ablegen und `DREAM_POI_SESSIONS=/pfad/zu/dream-board/testdaten/poi-sessions
node --test tests/js/poi.test.mjs` laufen lassen – er liest jede Session dort als Poi, prüft, dass jeder Wert in seinem
Bereich bleibt und Akzente höchstens etwa einmal pro Sekunde kommen, und sagt, was er gelesen hat. Die Augen mit Feuer sehen, ohne eines anzuzünden:
`node scripts/fire_video.mjs fire.y4m` schreibt einen 70-s-Film desselben gemalten Feuers (etwa 90 MB), und ein Chrome
oder Chromium, gestartet mit `--use-fake-device-for-media-stream --use-fake-ui-for-media-stream
--use-file-for-fake-video-capture=fire.y4m`, zeigt ihn den Dreamy Eyes als Kamera (ein nur dafür gestartetes Dream:
mit `DREAM_AIMASK=0`, sonst lassen die Augen es für ihre gemalten Gesichter das Bildmodell laden). GitHub lässt die Tests alle auf Linux
und macOS bei jedem Pull-Request auf `main` und nach jedem Merge laufen (`.github/workflows/tests.yml`); ein
Pull-Request lässt sich erst mergen, wenn beide grün sind. Alle JavaScript-Tests auf einmal, nebeneinander:
`node --test tests/js/*.test.mjs` (die CI lässt die Dateien ohne Browser auf allen Kernen laufen und die in Chrome zu
zweit; #304: etwa 5 Minuten auf GitHubs macOS-Runner, unter 4 auf Linux, vorher 9–15 und 7; eine neue Datei in
`tests/js/` läuft mit, ohne irgendwo genannt zu werden). Die gemalten Kamerabilder des Feuertests sind dieselben Pixel
wie vor #304, nur schneller gemalt (ein Ding sagt, in welchem Kasten es bleibt, Stillstehendes wird einmal gemalt), und
eine eigene Bewegung wird mit denselben Zahlen verglichen, jeder Abstand nur einmal gerechnet – nichts ist dafür
kürzer, übersprungen oder abgeschwächt. Die echte KI auf einer Grafikkarte und die 📏-Messungen
gehören nicht dazu – die laufen auf dem eigenen Mac, wie unten.

Was das Zeichnen die KI kostet, wird von Hand gemessen (#210), mit dem echten Modell: ein zweites Dream in einem
Sandbox-HOME auf einem eigenen Port starten (nie das eigene Dream – das Skript verstellt die Effekte), es so
einstellen, wie verglichen werden soll (z. B. sd-turbo, 1 Schritt, Verwandlung 0,5), dann
`PORT=7885 node scripts/measure_stage.cjs <playwright>` (der Ordner eines installierten Playwright). Es öffnet die
Bühne in einem Chromium ohne Fenster auf der echten Grafikkarte und zählt die KI-Bilder, die zurückkommen, in
Fenstern von 20 s nach 8 s Warmlaufen – gezeichnet mit Canvas 2D und mit WebGL 2, für die Bühne allein und das
Bedienfeld mit Ausgabefenster, bei Geräte-Skalierung 1 und 2, abwechselnd und je dreimal – und gibt Mittelwert,
Streuung und den Unterschied aus, dazu, wie viele Durchgänge und Megapixel pro Sekunde die WebGL-Kette gezeichnet
hat. `SECONDS`, `WARMUP`, `RUNS`, `SCENES`, `SCALES`, `FX` (Effekte an) und `HEADED=1` (echte Fenster) ändern den
Lauf. Das Modell erst warmlaufen lassen: Die ersten Sekunden nach einem Start sind langsamer, egal was zeichnet.

Was ein Startbild des Unterbewusstseins kostet (#339), wird ebenfalls auf dem Mac gemessen – die Cloud kann das nicht:
Dream und das Unterbewusstsein anhalten (`./dream-subconscious stop`; danach `resume`), dann
`uv run python scripts/measure_still.py --model zimage` und `uv run python scripts/measure_still.py --model sdxl`
(`--look woodcut`, `--size 1344x768`, `--prompt …`). Es malt ein Bild mit genau den Funktionen des Unterbewusstseins
und gibt die Sekunden insgesamt aus, die Sekunden bis zum ersten Schritt (Laden; der erste Z-Image-Lauf lädt auch etwa
33 GB herunter), die Schritte, den höchsten Speicher des Prozesses und der GPU und den geringsten freien Speicher des
Macs; Bild und Zahlen landen in `~/.local/state/dream/measure/` (`still-<model>-<time>.png`, `still.jsonl`). Die
Schätzung des Unterbewusstseins für ein Z-Image-Bild (`ZIMAGE_S` in `subconscious.py`, 60 s) und seine
Speichergrenze (`models.ZIMAGE["need_gb"]`, 16 GB) sind bis dahin geschätzt. Lehnt Z-Image ab, sagt das Skript warum
(das Unterbewusstsein würde dann mit SDXL malen).

Wo der Code liegt, falls du etwas ändern willst: `server.py` ist das, was `./dream.sh` startet, und setzt nur die Teile
zusammen – je eine Datei für das Malen (`render.py`, `render_api.py`, `flow.py` für das Flussfeld zwischen zwei Bildern), die Rechte (`rights.py`: die Rollen und was jede
darf), die Einstellungen (`settings.py`: eine Tabelle mit jeder Einstellung, ihrem Bereich und ob ein Gast sie ändern
darf), den gemeinsamen Zustand (`hub.py`), die Steuerleitung (`ctl.py`), Playlists (`scenes.py`), MIDI und Sensoren
(`inputs.py`), die Tanz-Zuordnungstabelle (`dance.py`; die Erkennung selbst ist `static/dance.js`, die Zuordnung
`static/dancemap.js`, die Karte `static/dancepanel.js`), das Tanz-Labor (`dancelab.py` hält die Sessions;
`static/dancerec.js` ist ihr Format, Aufnahme und Wiedergabe, `static/dancelab.js` das Labor), die Ausgaben (`output.py`), Dreamy Eyes (`eyes.py`), Traum-Fenster (`windows.py`), das Raumlicht (`roomlight.py` die Farbe des Traums, `wled.py` die LED-Kette, `hue.py` und `static/huecard.js` die Hue-Lampen, `stars.py`, `tuya.py` und `static/starcard.js` die Sternprojektoren, `mdns.py` das Finden von Geräten, `static/roomlight.js` der Teil der Bühne), die Cloud-GPU
(`cloud.py`), das Messen (`measure.py`), Uploads und die Galerie (`media.py`), Sprache (`voice.py`) und die Seiten mit
ihren Links (`pages.py`, `net.py`). Die Seiten liegen in `static/`; was sie teilen, steht in `static/common.js`. Die Regler des
Bedienfelds und von Dream Control zeichnet `static/sliders.js` (aus der Einstellungstabelle: Standard, Bereich und
`weight` einer Einstellung), ihre bewegten Zeichen und die Form des Bildcharakters `static/signs.js`. Die getragenen
Geräte (#277) sind `wearables.py` (das Protokoll, das Koppeln, die Antworten), `receiver.py` (#278: der USB-Empfänger –
ihn finden, seine serielle Leitung, sein Licht) und `static/wearcard.js` (ihre Zeilen im
Bedienfeld), ihre Firmware liegt in `firmware/`.

**Getragene Geräte (#277):** `tests/test_wearables.py` spielt einen nachgebauten StickS3 – OSC-Pakete,
im Test gebaut, die Antworten aufgefangen, und einmal die echte Sensor-Schleife auf einem freien Port von 127.0.0.1 mit
dem Socket eines nachgebauten Geräts: das Hello und seine Antwort, die Rohbewegung in den Einheiten des Sensor-Eingangs
mit dem eigenen Takt des Geräts (verspätete Pakete verworfen, ein Neustart), das Gerät als Quelle Armband, der Knopf
abgewiesen ohne Erlaubnis, mit geratenem Schlüssel oder der Kennung eines anderen Geräts, ein Druck einmal übernommen,
wie oft er auch wiederholt wird, Erlauben und Zurücknehmen (der Schlüssel nur im State-Ordner, Modus 0600, nie an eine
Seite), die Kupplung bewegt wie auf jedem anderen Weg und jedes Gerät benachrichtigt, ein Gerät, das weg ist (die
Kupplung bleibt), der Schlüssel nie an eine andere Adresse, nur das Heimnetz, und dass Gäste und Dreamy Eyes nichts
erlauben. `tests/test_flash.py` lässt `firmware/flash.sh` gegen ein nachgebautes `pio` (und `uv`) laufen: der Stick an
seinen USB-Kennungen zwischen anderen Ports gefunden, keiner oder mehrere (Rückgabe 3, 4), `--port`, `--list`, ein
gescheitertes Aufspielen noch einmal versucht, falsche Aufrufe (Rückgabe 2) und PlatformIO installiert, wenn es fehlt –
kein Gerät, kein Netz.
`tests/test_firmware_osc.py` übersetzt das OSC der Firmware (`firmware/lib/DreamWear/src/DreamOsc.h`) für diesen
Rechner und prüft es in beide Richtungen gegen python-osc (ohne C++-Compiler übersprungen). `node --test
tests/js/wearcard.test.mjs` prüft die Zeilen im Bedienfeld, `tests/js/dancerec.test.mjs` und `tests/test_dancelab.py`
die Rohdaten in den Sessions (#196): ein simuliertes Armband (`tests/js/dance-sim.mjs` `wristband`) wird aufgenommen,
mit mehreren Geschwindigkeiten und Bildraten abgespielt, und seine Rucke müssen wiederkommen – nur aus den Rohdaten und
mit geänderter Toleranz so, wie die Erkennung jetzt ist; `tests/js/dance-sessions/synthetic-wristband.json` macht
dieser Test (`DREAM_WRITE_SESSIONS=1` schreibt sie neu). Mit `DREAM_DANCE_SESSIONS` sagt der Test für jede private Session
mit Rohdaten, wie viele ihrer aufgenommenen Rucke wiederkamen (eine mit lockererer Toleranz aufgenommene kann mehr haben).
**Der USB-Empfänger (#278):** `tests/test_receiver.py` spielt einen nachgebauten Empfänger an einem Pty – seine Zeilen im
Test geschrieben, Dreams Zeilen zurückgelesen: wer er ist (seltsame Zeilen abgewiesen), die Bewegung eines gekoppelten
Sticks im einen Weg der getragenen Geräte, ungekoppelte Sticks und ein Stick, der einen anderen nennt, abgewiesen, ein
per Knopf gekoppelter Stick bei seinem ersten Hello erlaubt (und nur dann; zurückgenommen bleibt er zurückgenommen),
die Kupplung von seinem Knopf, das Licht grün/blau/rot und nur, solange er antwortet, der Kanal, das Koppelfenster aus
dem Bedienfeld, die Verzögerung (die Hälfte von hin und zurück, auch übers WLAN), der Hinweis zurück auf Funk und das
Zurückfallen aufs WLAN, ein Port, der nichts sagt, nie beschrieben, Finden und Loslassen (abgesteckt, `flash.sh` läuft,
ein Port von einem anderen gehalten). `tests/test_firmware_radio.py` übersetzt die serielle Leitung und die
Kopplungsliste des Empfängers (`firmware/lib/DreamRadio/src/DreamRadio.h`) für diesen Rechner und prüft sie gegen
`receiver.py`; `tests/test_flash.py` deckt `flash.sh atoms3-receiver` und zwei angesteckte ESP32-S3-Boards ab. #336, die
Drehregler-Box: `tests/test_knobs.py` (Hauptregler als Standard, Anlernen, Drücken setzt zurück, der Schalter, die
Beschleunigung, die Lichter, ihre Zeilen über einen nachgebauten Empfänger, das Gleiten in die Einstellung, Löschen),
`tests/test_firmware_knobs.py` (die Zählschritte der Unit als ganze Raststufen, aus `DreamKnobs.h` übersetzt) und
`tests/js/knobbox.test.mjs` (die Kacheln im Bedienfeld). **Die
Firmware** wird in der CI übersetzt (#303, `.github/workflows/firmware.yml`, nur für einen Pull Request, der
`firmware/` ändert): `pio run` für `firmware/sticks3` und `firmware/atoms3-receiver` – gebaut, nie aufgespielt. Von Hand
genauso: `pio run -d firmware/sticks3`.

**Sprachmodelle im Vergleich** (`scripts/llm_bench.py`, optional, kostet etwas Geld): welches Claude-Modell gute
Live-Anweisungen fürs Bild schreibt (Prompt, Ruhig/Wild-Wörter, Welt, Effekt, Regler als JSON), wie schnell und zu
welchen Kosten – Methode, Tabelle und Empfehlung stehen (englisch) in [docs/llm-comparison.md](docs/llm-comparison.md).
Kurz: Haiku 5.5 mit Aufwand „low“ für den Live-Betrieb (etwa 2 s, wenige Cent pro Stunde), Sonnet 5.5, wenn die
Qualität mehr zählt, Opus 5.5 für die Planung vorab. Braucht `ant auth login` (oder `DREAM_ANTHROPIC_API_KEY` in
`dream.env`) und hört vor seinem Budget auf (`--budget`, Standard 30 USD, über alle Läufe gezählt).

<sub>[↑ Inhalt](#inhalt)</sub>

## Eine Einstellung hinzufügen

Eine Einstellung ist ein Eintrag in `settings.SETTINGS` (`settings.py`): ihr Standardwert (der auch ihren Typ festlegt),
Bereich und Schrittweite einer Zahl, die Werte einer Auswahl mit ihren Namen, ob ein Gast sie ändern darf, ob ein
MIDI-Controller oder ein Sensor sie bewegen kann, wie stark sie das Bild prägt und (#256) ihre Beschriftung, ein Satz
Hilfe und wie ihr Wert angezeigt wird (`fmt`, `off`). Das Deutsche zu Beschriftung, Hilfe und Wertnamen kommt in
`static/i18n/de.json` (`python3 scripts/i18n_check.py` nennt, was fehlt). Mehr braucht Dream Control nicht: Der Server
schickt die Tabelle als Schema an die Seiten (`settings.page_schema()`), und `static/ui/` zeichnet daraus jedes
Bedienelement – einen Regler für eine Zahl, eine Liste für benannte Werte, einen Schalter für Ja/Nein, ein Textfeld für
einen Text (`<Setting name="…">`, `<Card>` und `<Chips>` in `static/ui/setting.js`; der gemeinsame Zustand als Signals in
`static/ui/store.js`).

Damit eine Einstellung in Dream Control erscheint, steht sie in einer Markierung von `static/remote.html`, z. B.
`<div data-ui="strength mix"></div>` (`data-as="seg"` eine Reihe Knöpfe, `toggle` ein großer Knopf, `number`, `area`;
der Kopf von `static/ui/remote.js` nennt alle). Ein Gast sieht sie nur, wenn die Tabelle es erlaubt, und der Server prüft
die Rechte ohnehin. Das Bedienfeld am Mac ist bis #257/#258 noch von Hand verdrahtet: Jedes Bedienelement von Dream
Control braucht seinen Zwilling im Bedienfeld (`tests/test_panel_parity.py` nennt, was fehlt).

Die Bedienseiten nutzen Preact, htm und Preact Signals als einfache Module aus `static/vendor/` – kein npm, kein
Build-Schritt, kein CDN, läuft offline (Versionen und wie man sie aktualisiert: `static/vendor/README.md`). Bühne,
Ausgabefenster, Dreamy Eyes und Traum-Fenster bleiben einfaches JavaScript.

<sub>[↑ Inhalt](#inhalt)</sub>

## Lizenzen

**Dreams eigener Code** ist freie Software unter der **GNU Affero General Public License v3.0 oder später** (`LICENSE`).
Du darfst ihn nutzen, ändern und weitergeben; wer eine veränderte Fassung weitergibt oder andere sie über ein Netzwerk
nutzen lässt (Dream Remote zählt dazu), muss ihnen den Quelltext unter derselben Lizenz anbieten. Die Fernbedienung zeigt
dafür einen Link „Quelltext“ (`DREAM_SOURCE_URL=…` in `~/.config/dream/dream.env` lässt ihn auf die eigene Kopie zeigen).

Die Lizenz gilt nur für den Code. **Die KI-Modelle liegen nicht in diesem Repository** – Dream lädt sie beim ersten
Gebrauch herunter, und jedes hat seine eigene Lizenz:

| Modell | Wofür | Lizenz | Gewerbliche Nutzung |
|---|---|---|---|
| [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo), [SDXL-Turbo](https://huggingface.co/stabilityai/sdxl-turbo) | der Traum | [Stability AI Community License](https://stability.ai/community-license-agreement) | frei unter 1 Mio. US-Dollar Jahresumsatz, nach [Registrierung](https://stability.ai/community-license); darüber eine Enterprise-Lizenz von Stability AI |
| [TAESD](https://huggingface.co/madebyollin/taesd), [TAESDXL](https://huggingface.co/madebyollin/taesdxl) | schneller Decoder | MIT | ja |
| [ControlNet SD 2.1 openpose/canny/depth](https://huggingface.co/thibaud/controlnet-sd21-openpose-diffusers) (lokal) | Pose, Umrisse, Tiefe | „other“ – die Karte verweist auf die Lizenzen der Vorverarbeitung (OpenPose: nicht gewerblich) | selbst prüfen; für Gewerbliches die SDXL-Varianten |
| [ControlNet SDXL openpose/canny/depth](https://huggingface.co/xinsir/controlnet-openpose-sdxl-1.0) (Cloud) | Pose, Umrisse, Tiefe | Apache 2.0 | ja |
| [IP-Adapter](https://huggingface.co/h94/IP-Adapter) | Stil-Referenzbild; ein Archetyp im Unterbewusstsein (IP-Adapter plus, Plus Face für Gesichter) | Apache 2.0 | ja |
| [ControlNet SDXL canny](https://huggingface.co/xinsir/controlnet-canny-sdxl-1.0) (xinsir) | Unterbewusstsein: ein realistisches Bild übermalen oder den Look wechseln, Kanten bleiben | Apache 2.0 | ja |
| [RIFE](https://github.com/hzwer/ECCV2022-RIFE) / [rife-ncnn-vulkan](https://github.com/nihui/rife-ncnn-vulkan) | Unterbewusstsein: Zwischenbilder für die Zeitlupe (auf Wunsch installiert) | MIT | ja |
| Stil-LoRAs: Aquarell, Wachsmalstift ([ostris](https://huggingface.co/ostris)), Illustration | Stile | Apache 2.0 | ja |
| Stil-LoRAs: Pixel-Art, Scherenschnitt | Stile | CreativeML OpenRAIL-M | ja, mit deren Nutzungsbeschränkungen |
| Stil-LoRA: Sticker | Stil | MIT | ja |
| [Wan 2.2 TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers) (Alibaba) | Akte und Erinnerungen des Unterbewusstseins (Bild → Video, beim ersten Mal: 34 GB) | Apache 2.0 | ja |
| [Wan 2.2 I2V-A14B](https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B-Diffusers) (Alibaba) | Unterbewusstsein auf RunPod, wahlweise (`--model a14b`, H100) | Apache 2.0 | ja |
| Stil-LoRAs des Unterbewusstseins (#338): [the-point](https://huggingface.co/alvdansen/the-point), [haunted-linework](https://huggingface.co/alvdansen/haunted-linework), [colorized-blockprints](https://huggingface.co/alvdansen/colorized-blockprints), [wood-block-xl](https://huggingface.co/alvdansen/wood-block-xl), [m3lt](https://huggingface.co/alvdansen/m3lt), [paintinglight](https://huggingface.co/alvdansen/paintinglight), [dimension-w](https://huggingface.co/alvdansen/dimension-w) (alvdansen) | die Bildsprache eines Traums (beim ersten Gebrauch) | CreativeML OpenRAIL-M | die Karten bitten, vor dem Einsatz in einem kommerziellen Dienst den Autor zu fragen; frei für private und nicht-kommerzielle Nutzung |
| Stil-LoRA des Unterbewusstseins (#338): [embroidery](https://huggingface.co/ostris/embroidery_style_lora_sdxl) (ostris) | die Bildsprache eines Traums | Apache 2.0 | ja |
| Stil-LoRA des Unterbewusstseins (#338): [Chinese ink](https://huggingface.co/ming-yang/sdxl_chinese_ink_lora) (ming-yang) | die Bildsprache eines Traums | CreativeML OpenRAIL-M | ja, mit deren Nutzungsbeschränkungen |
| Ein eigenes Stil-LoRA (#342): mit Dreams eigenem Trainer (`lorafit.py`) auf SDXL 1.0 base trainiert | die Bildsprache eines Traums | Dreams Code AGPL; das LoRA ist von SDXL (CreativeML OpenRAIL++-M) und deinen Bildern abgeleitet – der Stil eines Films nur privat | wie SDXL; die Rechte an den Bildern bleiben bei ihren Inhabern |
| [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) (Tongyi-MAI, Alibaba) | das Unterbewusstsein: die neuen Bilder eines Traums, wenn gewählt (beim ersten Mal ca. 33 GB) | Apache 2.0 | ja |
| [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) (Black Forest Labs) | das Musikvideo: neue Bilder auf einer gemieteten GPU (dort 16 GB, nichts auf dem Mac) | Apache 2.0 | ja |
| [SDXL 1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) + [Refiner](https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0) | das Startbild einer Szene des Unterbewusstseins (beim ersten Mal ca. 13 GB) | CreativeML Open RAIL++-M | ja, mit seinen Nutzungsbeschränkungen |
| [ffmpeg](https://ffmpeg.org/legal.html) `minterpolate` (installierst du selbst, Dream lädt es nicht herunter) | Zwischenbilder der Traumreise | LGPL 2.1+ (Homebrew-Build: GPL) | ja, als eigenes Programm |
| [Whisper large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo) (MLX) | Sprache | MIT | ja |
| [Llama 3.2 3B](https://www.llama.com/llama3_2/license/) über Ollama (optional) | Prompt-Ideen, Playlists | Llama 3.2 Community License | ja (unter 700 Mio. Nutzern im Monat; „Built with Llama“) |
| [Claude](https://www.anthropic.com/legal/commercial-terms) über die Anthropic-API (optional, kein Download) | das Claude-Feld: Wünsche, neue Motive, Warum ruckelt es, Fragen | Anthropics Commercial Terms (bezahlter Dienst, pro Anfrage) | ja (das Ergebnis gehört dir; Anthropics Nutzungsrichtlinien gelten) |
| [Depth Anything V2 Small](https://huggingface.co/apple/coreml-depth-anything-v2-small) (Apples Core-ML-Paket) | das Tiefenlicht: wie nah jede Stelle eines Bildes ist (die größeren Varianten sind nicht kommerziell und werden nicht benutzt) | Apache 2.0 | ja |
| [MediaPipe](https://ai.google.dev/edge/mediapipe)-Modelle (Pose, Hände, Gesicht, Freistellen) | Bewegung, Dreamy Eyes | Apache 2.0 | ja |

Die Python-Bibliotheken (PyTorch, diffusers, transformers, FastAPI, uvicorn, Pillow, NumPy, cryptography, qrcode,
python-osc, mido, python-rtmidi, syphon-python, mlx-whisper, psutil, anthropic, tinytuya, pyobjc, …) stehen unter freizügigen Lizenzen (BSD, MIT,
Apache 2.0, MIT-CMU, Unlicense). Die Firmware der getragenen Geräte (`firmware/`, AGPL wie der Rest) baut auf dem
Arduino-Kern für den ESP32 (LGPL 2.1) und den Bibliotheken M5Unified, M5GFX und WiFiManager (alle drei unter der MIT-Lizenz).
Mit den Sternprojektoren (#271) spricht Dream über [tinytuya](https://github.com/jasonacox/tinytuya) (MIT-Lizenz,
kommerzielle Nutzung erlaubt; es bringt requests, Apache 2.0, und colorama, BSD, mit). Die Bedienseiten werden
mit Preact und Preact Signals (MIT) und htm (Apache 2.0) gezeichnet, die mit ihren Lizenzen in `static/vendor/` liegen (#256). Diese Liste ist eine Orientierung, keine Rechtsberatung; maßgeblich sind die Modellkarten.

<sub>[↑ Inhalt](#inhalt)</sub>
