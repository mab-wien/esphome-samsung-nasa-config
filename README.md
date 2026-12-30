# esphome-samsung-nasa-config

**Deutsch** · [English](README.en.md)

ESPHome-Beispielkonfigurationen für Samsung-Geräte am NASA-Bus (RS485), lokal in Home Assistant: Messwerte lesen und drei
grundlegende Bedienfunktionen.

Grundlage ist die ESPHome-Komponente **[Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa)**. Dieses
Repository enthält nur Konfigurationen dafür, die Komponente selbst wird beim Bauen geladen.

> [!WARNING]
> Die Konfiguration sendet auf dem internen Bus des Geräts und kann Heizung und Warmwasser ausschalten. Nutzung auf eigene Verantwortung,
> vorher [Sicherheit](#sicherheit) lesen.

## Beispielkonfigurationen

| System | Status | YAML DE | YAML EN |
|---|---|---|---|
| [Samsung EHS Mono HT Quiet](#samsung-ehs-mono-ht-quiet) | ✅ Tested | [Download](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-de.yaml) | [Download](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-en.yaml) |
| Samsung EHS Mono R290 | Contributions welcome | – | – |
| Samsung EHS Split | Contributions welcome | – | – |
| Samsung Air Conditioner | Contributions welcome | – | – |

| Status | Bedeutung |
|---|---|
| Tested | erfolgreich an realer Hardware getestet |
| Review requested | Konfiguration vorhanden, Prüfung erwünscht |
| Testers wanted | Hardwaretests ausständig |
| Contributions welcome | noch keine Konfiguration, Beiträge willkommen |

Die Downloads sind vollständige Einzeldateien. Sie werden bei jeder Änderung aus den Modulen im Ordner [`esphome/`](esphome/) neu erzeugt,
kompiliert und als [Latest-Release](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest) veröffentlicht. Dazu gehört
nur eine eigene `secrets.yaml`, siehe [Schnellstart](#schnellstart).

> [!IMPORTANT]
> Die Sprache vor dem ersten Aufspielen wählen. Beide Dateien enthalten dieselben Werte, aber andere Entitätsnamen. Bei einem späteren
> Wechsel legt Home Assistant neue Entitäten ohne den bisherigen Verlauf an, Dashboards und Automationen sind dann anzupassen.

## Samsung EHS Mono HT Quiet

| | Getestet mit |
|---|---|
| Außeneinheit | AE140BXYDGG |
| Inneneinheit | AE260RNWMGG (ClimateHub) |
| WLAN-Modul | MIM-H04EN, nicht erforderlich |
| ESP32 | M5Stack Atom mit RS485-Modul |
| Software | ESPHome 2026.12.3 (mindestens 2026.12.0), Home Assistant 2026.12 |

In Home Assistant erscheinen Untergeräte, hier mit den Namen der deutschen Fassung:

| Untergerät | Inhalt |
|---|---|
| WP Steuerung | **Bedienung:** Heizung Ein/Aus, Warmwasser Ein/Aus, Heizkurvenversatz −5 bis +5 K |
| WP Innengerät | Vorlauf, Rücklauf, Volumenstrom, Warmwasser, Sollwerte, Betriebsart, Pumpe, Dreiwegeventil, Heizstäbe |
| WP Außengerät | Verdichter, Lüfter, Drücke, Temperaturen, Einspritzventile, Abtauung |
| WP Energie | Leistung, Strom und Wärme je Betriebsart, Laufzeiten, Verdichterstarts, COP |
| WP Service | Fehlercode, Modell, Seriennummern, Firmware-Stände |
| FSV 1xxx bis 6xxx | Feldeinstellungen, nur Anzeige |
| NASA … | Diagnosewerte und Rohwerte ohne bestätigte Bedeutung |

Energie und COP sind teils berechnet und ersetzen keinen Strom- oder Wärmemengenzähler.

Die drei Bedienfunktionen sind die einzigen Schreibzugriffe. Alles andere, auch jede FSV, wird nur gelesen. Der ESP schreibt nichts von
selbst, auch nicht nach einem Neustart, und übernimmt die Zustände vom Bus.

**Nur lesen:** in der modularen Fassung in `samsung-ehs-mono-ht-quiet.yaml` die Zeile `- !include packages/basic-control.yaml`
auskommentieren. Danach kann die Konfiguration nichts mehr an die Anlage schreiben, die Anzeige dieser drei Werte entfällt mit.

Die Komponente kommt vorerst aus einem [Fork](https://github.com/mab-wien/esphome-samsung-nasa) mit festem Commit, bis die Pull Requests
[#180 bis #186](https://github.com/Beormund/esphome-samsung-nasa/pulls) bei Beormund übernommen sind.

## Schnellstart

Voraussetzung sind Docker, ein WLAN mit WPA3 und Home Assistant.

1. **Dateien laden**, auf einem von zwei Wegen:

   **Einzeldatei**, für den Einstieg:

   ```bash
   mkdir -p samsung-ehs/esphome && cd samsung-ehs
   # Englische Fassung: -en.yaml statt -de.yaml
   curl -fL -o esphome/samsung-ehs-mono-ht-quiet.yaml https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-de.yaml
   curl -fL -o esphome/secrets.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/secrets.example.yaml
   ```

   **Module**, für eigene Anpassungen, mit deutschen Namen:

   ```bash
   git clone https://github.com/mab-wien/esphome-samsung-nasa-config.git
   cd esphome-samsung-nasa-config
   cp esphome/secrets.example.yaml esphome/secrets.yaml
   ```

   Alle weiteren Schritte sind gleich. Die deutsche Einzeldatei und die Module ergeben dieselben Entitäten, ein Wechsel zwischen ihnen ist
   jederzeit möglich.

2. **`secrets.yaml` ausfüllen:** alle Felder werden gebraucht. `name` besteht aus Kleinbuchstaben, Ziffern und Bindestrichen, den
   `api_key` erzeugt `openssl rand -base64 32`. Ohne Syslog-Server bleibt dort eine beliebige freie IP-Adresse stehen.
3. **Hardware und Busadressen prüfen:** RS485-Modul am NASA-Bus der Inneneinheit, GPIO19 TX, GPIO22 RX, 9600 Baud, gerade Parität.
   Eingetragen sind Innengerät `20.00.00` und Außengerät `10.00.00`. In der Einzeldatei stehen Pins unter `uart:`, Adressen unter
   `samsung_nasa:` und das Board unter `esp32:`, bei den Modulen in [`packages/nasa/bus.yaml`](esphome/packages/nasa/bus.yaml) und in der
   Hauptdatei.
4. **Validieren und kompilieren**

   ```bash
   docker run --rm -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 config samsung-ehs-mono-ht-quiet.yaml
   docker run --rm -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 compile samsung-ehs-mono-ht-quiet.yaml
   ```

5. **Aufspielen:** beim ersten Mal über USB, danach über WLAN (OTA)

   ```bash
   # USB
   docker run --rm --device=/dev/ttyUSB0 -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 upload samsung-ehs-mono-ht-quiet.yaml --device /dev/ttyUSB0
   # OTA
   docker run --rm --network host -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 upload samsung-ehs-mono-ht-quiet.yaml --device <IP-Adresse>
   ```

6. **In Home Assistant einbinden:** Einstellungen → Geräte & Dienste → ESPHome, mit IP-Adresse und `api_key`. Nach einem Start liest der
   ESP zuerst alle Werte vom Bus und verbindet sich erst danach mit dem WLAN, das dauert bis zu vier Minuten. Beim Gerät steht als
   Firmware der Commit der Einzeldatei. Bei den Modulen steht dort `unversioned`, außer beim Kompilieren steht vor `compile` zusätzlich
   `-s version "$(git rev-parse --short=7 HEAD)"`.

**Wiederherstellung:** Ist der ESP nach einem Update nicht mehr erreichbar, eine funktionierende Konfiguration wie bei der
Erstinstallation über USB aufspielen.

Anpassungen und Diagnose beschreibt [`docs/usage.md`](docs/usage.md).

## Modulare Struktur

| Pfad | Inhalt |
|---|---|
| [`esphome/samsung-ehs-mono-ht-quiet.yaml`](esphome/samsung-ehs-mono-ht-quiet.yaml) | Hauptdatei für EHS Mono HT Quiet, bindet alle Module ein |
| [`esphome/packages/core.yaml`](esphome/packages/core.yaml) | Betrieb des ESP: WLAN, API, OTA, Weboberfläche, Syslog |
| [`esphome/packages/basic-control.yaml`](esphome/packages/basic-control.yaml) | **die drei Bedienfunktionen**, Gerät „WP Steuerung“ |
| [`esphome/packages/energy.yaml`](esphome/packages/energy.yaml) | Leistung, Energie, Laufzeiten und COP |
| [`esphome/packages/nasa/bus.yaml`](esphome/packages/nasa/bus.yaml) | Schnittstelle, Komponente, Busadressen und Abfragen |
| [`esphome/packages/nasa/service.yaml`](esphome/packages/nasa/service.yaml) | Fehlercodes, Gerätedaten, Firmware-Stände und Tasten zum Nachlesen |
| [`esphome/packages/nasa/devices/`](esphome/packages/nasa/devices/) | Entitäten je Gerät: Innengerät mit FSV je Tausendergruppe, Außengerät, WLAN-Modul |
| [`esphome/components/energy_buckets/`](esphome/components/energy_buckets/) | Aufteilung von Strom und Wärme auf die Betriebsarten, wird von der Hauptdatei eingebunden |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | Vorlage für Zugangsdaten |
| [`scripts/`](scripts/) | erzeugt aus den Modulen die Einzeldateien, prüft die Konfiguration, enthält die englischen Texte |
| [`.github/workflows/`](.github/workflows/) | Prüfung und Release |
| [`docs/`](docs/) | Anpassung, Diagnose und bestätigte NASA-Kennungen |
| [`CHANGELOG.md`](CHANGELOG.md) | Änderungen für bestehende Nutzer |

Bearbeitet werden nur die Module, deutsch ist die Quelle. Die Einzeldateien entstehen daraus automatisch, die englische mit der
Übersetzungstabelle [`scripts/translations/en.yaml`](scripts/translations/en.yaml). Eigene Änderungen an einer heruntergeladenen
Einzeldatei sind nach jedem neuen Download erneut einzutragen.

## Sicherheit

- **Heizung aus:** Die Raumheizung bleibt aus, bis sie wieder eingeschaltet wird. Bei Frost kann das Gebäude auskühlen, Leitungen können
  einfrieren
- **Warmwasser aus:** Der Speicher wird nicht mehr geheizt. Bei längerem Abschalten an die Hygiene (Legionellen) denken
- **Heizkurvenversatz:** verschiebt das Vorlaufziel dauerhaft. Höhere Werte brauchen mehr Strom, niedrigere heizen womöglich zu wenig
- **Automationen:** Alle drei wirken sofort, auch wenn eine Automation, ein Sprachassistent oder die Weboberfläche sie auslöst
- **Leseanfragen:** Der ESP fragt laufend Werte auf dem NASA-Bus ab. Auch Leseanfragen können die Kommunikation stören, zum Beispiel bei falschem
  Anschluss
- **Nicht übertragbar:** Kennungen, Wertebereiche, Skalierung und Busadressen unterscheiden sich je nach Modell und Firmware. Alle Werte
  am eigenen Gerät prüfen
- **Eigene Erweiterungen:** Weitere schreibende Entitäten (`number`, `select`, `switch`, `climate`) können Einstellungen verstellen, Störungen
  auslösen oder das Gerät beschädigen

Die [Sicherheitshinweise der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme) gelten ebenso. Nutzung auf eigene
Verantwortung.

## Experimental-Bereich

Funktionen mit größerem Risiko gehören nicht in die Standardkonfiguration und nicht in die Downloads. Sie werden nur als eigene Module
veröffentlicht, die man bewusst selbst einbindet, und erst, wenn ihre Wirkung eindeutig geklärt ist. Derzeit ist keines freigegeben.

## Mitwirken

Konfigurationen für weitere Modelle, Verbesserungen, Reviews und Testergebnisse sind willkommen, als
[Issue](https://github.com/mab-wien/esphome-samsung-nasa-config/issues) oder Pull Request. Hilfreich sind:

- Modellnummern der Innen- und Außeneinheit und ihre Firmware-Stände
- ESPHome-Version und verwendete Hardware
- was wie geprüft wurde, zum Beispiel im Vergleich mit dem Bedienteil oder einem Zähler

Bitte keine Zugangsdaten, Seriennummern, MAC-Adressen oder personenbezogenen Daten veröffentlichen, auch nicht in Logs und Screenshots.
NASA-Kennungen ohne bestätigte Bedeutung heißen hier neutral „NASA 0x…“.

## Dokumentation und Quellen

- [Anpassung und Diagnose](docs/usage.md)
- [Bestätigte NASA-Kennungen](docs/nasa/findings.md)
- [Änderungsprotokoll](CHANGELOG.md)

Dank an:

- **[Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa)** (Apache-2.0): die Komponente mit den meisten
  Kennungen, Bezeichnungen und Umrechnungen. Dort sind auch die Vorarbeiten von
  [esphome_samsung_hvac_bus](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus) genannt
- [EHS-Sentinel](https://github.com/echoDaveD/EHS-Sentinel) (MIT): Vergleich von Bezeichnungen einzelner Kennungen
- [ESPHome](https://esphome.io) (MIT, C++-Teil GPLv3): Firmware und Bauwerkzeug

Namen und Wertebereiche der FSV stammen aus der Bedienungsanleitung des Herstellers, mit eigenen Worten wiedergegeben.

## Lizenz

Copyright 2026 Mark Abe. Konfiguration und Dokumentation stehen unter der [Apache License 2.0](LICENSE) (SPDX: `Apache-2.0`), ohne
Gewährleistung und mit Haftungsausschluss im gesetzlich zulässigen Umfang (Abschnitte 7 und 8 der Lizenz). Beim Bauen geladene
Projekte und Bibliotheken behalten ihre eigenen Lizenzen. Rechte an Marken werden nicht eingeräumt.

Unabhängiges Community-Projekt ohne Verbindung zu Samsung und ohne Freigabe durch Samsung. „Samsung“ und Modellnamen beschreiben nur
die Geräte, Marken gehören ihren Inhabern. Das Repository enthält keine Handbücher, Service-Unterlagen oder Firmware des Herstellers.
