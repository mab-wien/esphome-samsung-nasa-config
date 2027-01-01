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

**Nur lesen:** mit `enable_control: false`, siehe [Anwendungsfälle](#3-nur-lesen). Danach kann die Konfiguration nichts mehr an die Anlage
schreiben, die Anzeige dieser drei Werte entfällt mit.

Die Komponente kommt direkt von [Beormund](https://github.com/Beormund/esphome-samsung-nasa), mit festem Commit aus dem Zweig `test`.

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

   **Module**, für eigene Anpassungen:

   ```bash
   mkdir -p samsung-ehs/esphome && cd samsung-ehs
   curl -fL -o esphome/samsung-ehs-mono-ht-quiet.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/local.example.yaml
   curl -fL -o esphome/secrets.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/secrets.example.yaml
   ```

   Alle weiteren Schritte sind gleich. Danach in der YAML `language: de` eintragen und `name` und `friendly_name` anpassen. Gleiche Module
   ergeben dieselben Entitäten wie die Einzeldatei; diese enthält zusätzlich die Rohwerte, die Weboberfläche und die Diagnose per Syslog.

2. **`secrets.yaml` ausfüllen:** Die Einzeldatei braucht alle Felder, die Module nur `wifi_ssid`, `wifi_password` und `api_key`. `name`
   besteht aus Kleinbuchstaben, Ziffern und Bindestrichen, den `api_key` erzeugt `openssl rand -base64 32`. Ohne Syslog-Server bleibt dort
   eine beliebige freie IP-Adresse stehen.
3. **Hardware und Busadressen prüfen:** RS485-Modul am NASA-Bus der Inneneinheit, GPIO19 TX, GPIO22 RX, 9600 Baud, gerade Parität.
   Eingetragen sind Innengerät `20.00.00` und Außengerät `10.00.00`. Pins stehen unter `uart:` und das Board unter `esp32:`. Andere Adressen
   trägt man in der Einzeldatei unter `samsung_nasa:` ein, bei den Modulen als `indoor_address` und `outdoor_address`.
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

6. **In Home Assistant einbinden:** Einstellungen → Geräte & Dienste → ESPHome, mit IP-Adresse und `api_key`. Mit der
   Einzeldatei liest der ESP nach einem Start zuerst alle Werte vom Bus und verbindet sich erst danach mit dem WLAN, das dauert bis zu vier
   Minuten. Beim Gerät steht dann als Firmware der Commit der Einzeldatei.

**Wiederherstellung:** Ist der ESP nach einem Update nicht mehr erreichbar, eine funktionierende Konfiguration wie bei der
Erstinstallation über USB aufspielen.

Anpassungen und Diagnose beschreibt [`docs/usage.md`](docs/usage.md).

## Module einbinden

Die Module liegen auf GitHub, die eigene Konfiguration bleibt lokal. In der lokalen Datei stehen Board, Pins, WLAN, API, OTA, die
Versionen und die Auswahl der Module. Updates der Module verändern sie nicht.

Vorlage: [`esphome/local.example.yaml`](esphome/local.example.yaml). Der Kern davon:

```yaml
substitutions:
  nasa_version: "ad805b7c2f6d01ef7a7fe81e9122d997b6a1da87"  # Beormund/esphome-samsung-nasa
  config_version: "main"                                    # dieses Repository
  language: de
external_components:
  - source: github://Beormund/esphome-samsung-nasa@${nasa_version}
    components: [samsung_nasa]
packages:
  - url: https://github.com/mab-wien/esphome-samsung-nasa-config
    ref: ${config_version}
    files: [esphome/samsung-ehs-mono-ht-quiet.yaml]
```

| Schalter | Standard | Inhalt |
|---|---|---|
| `enable_base` | `true` | Komponente, Busadressen, Uhrzeit. `false`, wenn die eigene Konfiguration schon `samsung_nasa` enthält |
| `enable_indoor` | `true` | Innengerät: Wasserkreis, Warmwasser, Sollwerte, Betriebsart |
| `enable_outdoor` | `true` | Außengerät: Verdichter, Lüfter, Kältekreis, Abtauung |
| `enable_energy` | `true` | Leistung, Strom und Wärme je Betriebsart, Laufzeiten, COP, Anlagenzustand |
| `enable_service` | `true` | Fehlercodes, Gerätedaten, Firmware-Stände |
| `enable_fsv` | `true` | alle FSV, nur Anzeige |
| `enable_control` | `true` | **die drei Bedienfunktionen** |
| `enable_nasa` | `false` | rund 220 Rohwerte für die Diagnose |

Ein abgeschaltetes Modul wird nicht kompiliert und legt in Home Assistant weder Entitäten noch ein Untergerät an. Die Module sind voneinander
unabhängig: `energy` liest fehlende Werte selbst, wenn `indoor`, `outdoor` oder `fsv` abgeschaltet sind.

**Versionen:** Komponente und Module werden getrennt gewählt. `main` und `test` ändern sich, ESPHome holt sie höchstens einmal am Tag neu
(`refresh`). Wer immer denselben Stand bauen will, trägt bei beiden einen Commit ein. Gemeinsam geprüft ist:

| Module | Komponente | ESPHome |
|---|---|---|
| `main` | `ad805b7c2f6d01ef7a7fe81e9122d997b6a1da87` | 2026.12.3 |

Die letzte Version 2026.10.0 der Komponente genügt noch nicht, die Module brauchen Funktionen aus deren Zweig `test`.

## Anwendungsfälle

Jeder Ausschnitt gehört in die eigene lokale Datei. Gibt es einen Abschnitt wie `sensor:` oder `packages:` dort schon, kommen die Einträge
dazu. Alle Ausschnitte werden bei jeder Änderung mit ESPHome geprüft.

### 1. Einstieg mit allen Modulen

[`local.example.yaml`](esphome/local.example.yaml) kopieren, `secrets.yaml` mit WLAN-Zugang und `api_key` anlegen, Board und Pins prüfen, bauen.
Ohne eigene Datei geht es mit der [Einzeldatei](#schnellstart).

### 2. Anderer ESP32, andere Pins

Board, Pins und der Richtungspin eines RS485-Moduls stehen nur in der lokalen Datei:

```yaml
esp32:
  board: esp32-s3-devkitc-1
  variant: esp32s3
uart:
  tx_pin: GPIO17
  rx_pin: GPIO18
samsung_nasa:
  nasa_client:
    flow_control_pin: GPIO16  # nur für Module mit DE/RE
```

### 3. Nur lesen

Ohne das Modul `control` kann die Konfiguration nichts an die Anlage schreiben:

```yaml
substitutions:
  enable_control: false
```

### 4. Nur einzelne Module

Hier bleiben Innengerät, Außengerät und Energie:

```yaml
substitutions:
  enable_service: false
  enable_fsv: false
  enable_control: false
```

### 5. Eigene Werte und Berechnungen

Weitere NASA-Kennungen lesen oder mit vorhandenen Werten rechnen. Die ids stehen in den Modulen und bleiben stabil:

```yaml
sensor:
  - platform: samsung_nasa
    message: 0x4203  # Bedeutung laut Komponente, hier unbestätigt
    nasa_device_id: samsung_indoor
    name: 'Eigene Raumtemperatur'
    id: my_room_temperature
  - platform: template
    name: 'Eigene Wärmeleistung'
    unit_of_measurement: kW
    update_interval: 30s
    lambda: 'return id(water_flow).state * (id(water_out).state - id(water_in).state) * 0.0698f;'
```

### 6. Eigene lokale Dateien

Ergänzungen in eine eigene Datei auslagern und einbinden. Mit `!extend` und `!remove` lassen sich auch Entitäten der Module ändern oder
entfernen:

```yaml
# my/diagnostics.yaml
button:
  - platform: template
    name: 'Wassertemperaturen lesen'
    on_press:
      - samsung_nasa.request_read:
          id: [water_in, water_out]
```

```yaml
packages:
  - !include my/diagnostics.yaml
```

### 7. Mehrere Heizkreise mit einer Datei

Eine Datei, mehrfach mit anderen Werten eingebunden:

```yaml
# my/zone.yaml
sensor:
  - platform: samsung_nasa
    message: ${msg_room}
    nasa_device_id: ${indoor_id}
    name: 'Zone ${zone} Raumtemperatur'
    id: zone_${zone}_room
  - platform: samsung_nasa
    message: ${msg_outlet}
    nasa_device_id: ${indoor_id}
    name: 'Zone ${zone} Vorlauf'
    id: zone_${zone}_outlet
```

```yaml
packages:
  - !include
    file: my/zone.yaml
    vars: {zone: 1, msg_room: 0x4203, msg_outlet: 0x42D8}  # Bedeutung laut Komponente, hier unbestätigt
  - !include
    file: my/zone.yaml
    vars: {zone: 2, msg_room: 0x42D4, msg_outlet: 0x42D9}  # Bedeutung laut Komponente, hier unbestätigt
```

Fertige Pakete von Beormund, zum Beispiel eine `packages/zone.yaml` mit Klimakarte, lassen sich genauso einbinden. Sie erwarten meist
`nasa_device_1` als Innengerät: dann bei den `substitutions` `indoor_id: nasa_device_1` eintragen. Weitere ids, die ein Paket braucht, etwa
`heating_status`, gehören in die lokale Datei. Solche Klimakarten schreiben an die Anlage.

### 8. Bestehende Konfiguration ergänzen

Wer `samsung_nasa` schon eingerichtet hat, bindet einzelne Module direkt ein und übergibt die ids der eigenen Geräte. UART, Komponente und
Board bleiben, wie sie sind. Deutsche Module liegen ohne `en/` im Pfad:

```yaml
packages:
  - url: https://github.com/mab-wien/esphome-samsung-nasa-config
    ref: main
    files:
      - path: esphome/packages/en/energy/main.yaml
        vars: {indoor_id: nasa_device_1, outdoor_id: nasa_device_2, enable_fsv: true}  # FSV-Werte kommen vom zweiten Modul
      - path: esphome/packages/en/fsv/main.yaml
        vars: {indoor_id: nasa_device_1}
```

| Parameter | Gebraucht von | Vorgabe |
|---|---|---|
| `indoor_id` | allen | `samsung_indoor` |
| `outdoor_id` | `indoor`, `outdoor`, `energy`, `service`, `nasa` | `samsung_outdoor` |
| `wifikit_id` | `service`, `nasa` | `samsung_wifikit`, Gerät mit Adresse `62.xx.xx` |
| `time_id` | `service`, `nasa` | `ha_time`, eine Uhr der Plattform `homeassistant` |
| `controller_id`, `client_id` | `nasa` | `samsung_nasa_controller`, `samsung_nasa_client` |
| `enable_fsv`, `enable_indoor`, … | `energy`, `service`, `indoor`, `nasa` | `false`, auf `true`, wenn das genannte Modul ebenfalls direkt eingebunden ist |

Meldet ESPHome `ID … redefined`, gibt es eine id schon in der eigenen Konfiguration. Der doppelte Sensor des Moduls entfällt dann mit
`sensor:` und `- id: !remove fsv_2011`, die eigene Entität bleibt. Für FSV ohne eigene Kennung und für Gerätedaten bei `samsung_nasa`
zusätzlich `structure_reads: true` setzen. Werden mehrere Module direkt verwendet, ist es einfacher, die Hauptdatei mit
`enable_base: false` und den ids unter `substitutions` einzubinden.

### 9. Eigene Klimasteuerung

Das Modul `control` abschalten, damit nichts doppelt vorkommt, und die eigene Steuerung ergänzen. Sie schreibt an die Anlage, siehe
[Sicherheit](#sicherheit):

```yaml
substitutions:
  enable_control: false
switch:
  - platform: samsung_nasa
    message: 0x4065
    nasa_device_id: samsung_indoor
    id: my_dhw_power
    internal: true
number:
  - platform: samsung_nasa
    message: 0x4235
    nasa_device_id: samsung_indoor
    id: my_dhw_target
    internal: true
climate:
  - platform: samsung_nasa
    name: 'Warmwasser'
    power_switch_id: my_dhw_power
    current_temp_sensor_id: warm_water
    target_temp_number_id: my_dhw_target
```

### 10. Eigene Komponenten

Weitere Komponenten stehen neben der von Beormund. `samsung_nasa` nur einmal eintragen:

```yaml
external_components:
  - source: my_components  # lokaler Ordner oder github://…
    components: [my_component]
my_component:
```

## Modulare Struktur

| Pfad | Inhalt |
|---|---|
| [`esphome/samsung-ehs-mono-ht-quiet.yaml`](esphome/samsung-ehs-mono-ht-quiet.yaml) | Hauptdatei: alle Module mit ihren Schaltern, ohne Hardware und Netzwerk |
| [`esphome/local.example.yaml`](esphome/local.example.yaml) | Vorlage für die eigene Konfiguration, holt die Module von GitHub |
| [`esphome/complete.yaml`](esphome/complete.yaml) | vollständige Konfiguration für den M5Stack Atom aus einer lokalen Kopie, Grundlage der Einzeldateien |
| [`esphome/packages/`](esphome/packages/) | je Modul ein Ordner mit `main.yaml`: `base`, `indoor`, `outdoor`, `energy`, `service`, `fsv`, `control`, `nasa` |
| [`esphome/packages/esp/`](esphome/packages/esp/), [`boards/`](esphome/packages/boards/) | nur für `complete.yaml`: Betrieb des ESP (WLAN, API, OTA, Weboberfläche, Syslog), Board und Pins |
| [`esphome/packages/en/`](esphome/packages/en/) | englische Fassung aller Module, automatisch erzeugt |
| [`esphome/components/energy_buckets/`](esphome/components/energy_buckets/) | Aufteilung von Strom und Wärme auf die Betriebsarten, wird vom Modul `energy` geladen |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | Vorlage für Zugangsdaten |
| [`scripts/`](scripts/) | erzeugt die Einzeldateien und die englischen Module, prüft alle Varianten, enthält die englischen Texte |
| [`.github/workflows/`](.github/workflows/) | Prüfung und Release |
| [`docs/`](docs/) | Anpassung, Diagnose und bestätigte NASA-Kennungen |
| [`CHANGELOG.md`](CHANGELOG.md) | Änderungen für bestehende Nutzer |

Bearbeitet werden nur die deutschen Module. Einzeldateien und englische Module entstehen daraus mit `scripts/build-standalone.py` und der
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
