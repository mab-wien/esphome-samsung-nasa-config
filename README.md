# Samsung EHS – ESPHome & Home Assistant

ESPHome-Konfiguration für eine Samsung-EHS-Wärmepumpe (ClimateHub Mono, Inneneinheit AE260RNWMGG, Außeneinheit
AE140BXYDGG) am internen NASA-Bus (RS485) – Messwerte und FSV-Anzeigen in Home Assistant, nur lesend.

> ⚠️ **Sicherheitshinweis**
>
> Diese Konfiguration liest nur und ändert keine Einstellungen der Wärmepumpe. Sie sendet aber Leseanfragen auf dem internen
> Bus. Nutzung auf eigene Verantwortung; zuerst die [Warnung](#warnung) und die Sicherheitshinweise im
> [README der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme) lesen.
>
> Die Konfiguration ist auf diese Anlage abgestimmt und als Beispiel gedacht. Kennungen, Wertebereiche, Skalierung und Busadressen
> unterscheiden sich je nach Gerät, Firmware und Installation: vor dem Übernehmen jede Entität an der eigenen Anlage prüfen. Was
> fehlt, steht unter [Nicht enthalten](#nicht-enthalten). Energie- und COP-Werte sind teils berechnet und ersetzen keinen Strom-
> und Wärmemengenzähler.

## Aufbau

| Pfad | Inhalt |
|---|---|
| [`esphome/esphome-samsung-hvac-bus_ro.yaml`](esphome/esphome-samsung-hvac-bus_ro.yaml) | Gerätekonfiguration, nur lesend (ESP32 M5Stack Atom) |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | Vorlage für `secrets.yaml` (echte Werte nie ins Repo) |
| [`docs/entitaeten.md`](docs/entitaeten.md) | alle Entitäten mit Name, entity_id (`wp_*`), Quelle und Einheit |
| [`docs/diagnose.md`](docs/diagnose.md) | Debug-Mitschnitt, Rohbytes, Syslog-Format, Geräte- und Fehlerdaten |
| [`docs/firmware.md`](docs/firmware.md) | Versionen, Komponente mit Pull Requests, Umstellung |
| [`CHANGELOG.md`](CHANGELOG.md) | Änderungen im Überblick |
| [`docs/nasa/`](docs/nasa/) | Erkenntnisse zu NASA-Kennungen, Busadressen, Diagnose E438 |
| [`LICENSE`](LICENSE) | Apache License 2.0 |

## Hardware

- ESP32 (M5Stack Atom) mit RS485-Modul, UART 9600 Baud, gerade Parität (GPIO19 TX, GPIO22 RX)
- Anschluss am NASA-Bus der Inneneinheit

## Software

- ESPHome mit der Komponente `samsung_nasa` von [Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa),
  in der YAML auf einen festen Commit gesetzt, damit Builds reproduzierbar sind
- Home Assistant über die ESPHome-API (verschlüsselt)
- Versionen und Stand der Komponente: [`docs/firmware.md`](docs/firmware.md), Änderungen: [`CHANGELOG.md`](CHANGELOG.md)

## Bauen und flashen

Kompiliert wird in einem ESPHome-Container, geflasht per OTA über WLAN, im Notfall per USB. `<Version>` steht in
[`docs/firmware.md`](docs/firmware.md). Vor jedem Flash `esphome config` und `compile` ausführen.

```bash
docker run --rm -v "$PWD/esphome:/config" esphome/esphome:<Version> compile esphome-samsung-hvac-bus_ro.yaml
docker run --rm --network host -v "$PWD/esphome:/config" esphome/esphome:<Version> upload esphome-samsung-hvac-bus_ro.yaml --device <IP>
```

## Namensschema

Deutsche Anzeigenamen ohne Geräte-Präfix; entity_ids einheitlich `wp_<name>`, FSV-Anzeigen `wp_fsv_NNNN`.
Namen in der YAML nicht ändern: Home Assistant erkennt die Entitäten daran, ein neuer Name wäre eine neue Entität ohne
Verlauf. Andere Anzeigenamen nur in Home Assistant vergeben.
FSV sind reine Anzeigen (`sensor`, `text_sensor` oder `binary_sensor` mit `fsv:`), Einstellungen erfolgen am Bedienteil.

## Nicht enthalten

Diese Konfiguration deckt nur ab, was diese Anlage nutzt. Für andere Installationen kann Folgendes fehlen; die
Komponente unterstützt es, siehe [README der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme):

- **Bedienung aus Home Assistant** (Ein/Aus, Sollwerte, Betriebsarten, FSV, Climate-Kacheln, Reset- und Servicebefehle) –
  bewusst nicht enthalten. Diese Fassung liest nur.
- **Zone 2** (Sollwerte, Ein/Aus, Raum- und Vorlauftemperatur) – hier nur als interne Rohwerte, da nicht verbaut.
- **Kühlbetrieb** und Klimageräte-Werte (z. B. Luftfeuchte) – nicht genutzt.
- **Fremdthermostate** (Anforderungssignale Zone 1/2) – nur als Rohwerte.
- **Ungeklärte Kennungen gezielt abfragen** – bewusst nicht enthalten.

## Warnung

Das Projekt kommuniziert direkt mit dem internen Bus der Wärmepumpe. Diese Konfiguration sendet dort nur Leseanfragen. Auch
damit sind Störungen der Buskommunikation nicht ausgeschlossen, zum Beispiel durch falschen Anschluss. Wer sie um schreibende
Entitäten (`number`, `select`, `switch`, `climate`) erweitert, kann Einstellungen verstellen, den Betrieb stören, Störungen
auslösen oder die Anlage beschädigen. Die Sicherheitshinweise und Warnungen im [README der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme)
gelten ebenso und sind vor der Nutzung zu lesen. Nutzung auf eigene Verantwortung.

## Quellen und Dank

- [Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa) (Apache-2.0): die Komponente mit den meisten
  Kennungen, Bezeichnungen und Umrechnungen. Sie wird beim Bauen geladen und ist hier nicht enthalten; dort sind auch die
  Vorarbeiten von [esphome_samsung_hvac_bus](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus) genannt.
- [EHS-Sentinel](https://github.com/echoDaveD/EHS-Sentinel) (MIT): Vergleich von Bezeichnungen einzelner Kennungen
- [ESPHome](https://esphome.io) (MIT, C++-Teil GPLv3): Firmware und Bauwerkzeug
- Namen und Wertebereiche der FSV: Bedienungsanleitung des Herstellers, mit eigenen Worten wiedergegeben

## Lizenz

Copyright 2026 Mark Abe. Diese Konfiguration und ihre Dokumentation stehen unter der [Apache License 2.0](LICENSE)
(SPDX: `Apache-2.0`). Sie werden ohne Gewährleistung bereitgestellt, die Haftung ist im gesetzlich zulässigen Umfang
ausgeschlossen (Abschnitte 7 und 8 der Lizenz). Die [Warnung](#warnung) gilt zusätzlich. Beim Bauen geladene Projekte und
Bibliotheken behalten ihre eigenen Lizenzen. Rechte an Marken werden nicht eingeräumt.

## Hinweis zu Samsung

Unabhängiges Community-Projekt, keine Verbindung zu Samsung und keine Freigabe durch Samsung. „Samsung“ und Modellnamen dienen
nur zur Beschreibung der Geräte, Marken gehören ihren Inhabern. Das Repository enthält keine Handbücher, Service-Unterlagen
oder Firmware des Herstellers; diese bitte über den offiziellen Samsung-Support beziehen.
