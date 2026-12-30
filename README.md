# Samsung EHS – ESPHome & Home Assistant

ESPHome-Konfiguration für eine Samsung-EHS-Wärmepumpe (ClimateHub Mono, Inneneinheit AE260RNWMGG, Außeneinheit
AE140BXYDGG) am internen NASA-Bus (RS485) – Messwerte und FSV-Anzeigen in Home Assistant, nur lesend.

> ⚠️ **Sicherheitshinweis**
>
> Diese Konfiguration liest nur: Sie enthält keine Entität und keinen Befehl, der Einstellungen der Wärmepumpe ändert. Der
> ESP sendet aber Leseanfragen auf dem internen Bus, Nutzung daher auf eigene Verantwortung. Siehe [Warnung](#warnung) und
> die Sicherheitshinweise im [README der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme) – beide vor
> der Nutzung lesen. Mit der Komponente lassen sich auch schreibende Entitäten anlegen (`number`, `select`, `switch`,
> `climate`), hier sind sie bewusst nicht enthalten.
>
> Die Konfiguration ist auf genau diese Anlage abgestimmt und als Beispiel gedacht. Andere Geräte, Firmware-Stände
> und Installationen (Zusatzheizung, mehrere Zonen, weitere Pumpen, externe Zähler) unterscheiden sich in
> Kennungen, Wertebereichen, Skalierung und Busadressen; manche Werte liefert nicht jede Anlage. Vor dem Übernehmen
> jede Entität an der eigenen Anlage prüfen; was hier fehlt, steht unter [Nicht enthalten](#nicht-enthalten).
> Energie- und COP-Werte stammen aus den Zählern der Wärmepumpe und sind teils berechnet; genauer sind ein echter
> Strom- und Wärmemengenzähler.

## Aufbau

| Pfad | Inhalt |
|---|---|
| [`esphome/esphome-samsung-hvac-bus_ro.yaml`](esphome/esphome-samsung-hvac-bus_ro.yaml) | Gerätekonfiguration, nur lesend (ESP32 M5Stack Atom) |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | Vorlage für `secrets.yaml` (echte Werte nie ins Repo) |
| [`docs/entitaeten.md`](docs/entitaeten.md) | alle Entitäten mit Name, entity_id (`wp_*`), Quelle und Einheit |
| [`docs/diagnose.md`](docs/diagnose.md) | Debug-Mitschnitt, Rohbytes, Syslog-Format, Geräte- und Fehlerdaten |
| [`docs/firmware.md`](docs/firmware.md) | aktueller Firmware-Stand (ESPHome-Version, Komponente) |
| [`CHANGELOG.md`](CHANGELOG.md) | Änderungen im Überblick |
| [`docs/nasa/`](docs/nasa/) | Erkenntnisse zu NASA-Kennungen, Busadressen, Diagnose E438 |
| [`LICENSE`](LICENSE) | Apache License 2.0 |

## Hardware

- ESP32 (M5Stack Atom) mit RS485-Modul, UART 9600 Baud, gerade Parität (GPIO19 TX, GPIO22 RX)
- Anschluss am NASA-Bus der Inneneinheit

## Software

- ESPHome 2026.12.3
- Komponente `samsung_nasa` von [Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa),
  in der YAML auf einen festen Commit gesetzt – Builds sind reproduzierbar. Eigene Erweiterungen sind als Pull Requests
  dort eingeflossen (#123, #124, #130–#135, #138, #139, #141–#143, #145, #146, #150, #151, #154–#156, #158, #160, #176,
  #178, #179).
- Bis #180 bis #185 dort übernommen sind, kommt die Komponente aus dem
  [Fork](https://github.com/mab-wien/esphome-samsung-nasa). Danach ändert sich nur die Quelle, siehe
  [`docs/firmware.md`](docs/firmware.md#umstellung-auf-beormund).
- Aktueller Stand: [`docs/firmware.md`](docs/firmware.md)
- Home Assistant über die ESPHome-API (verschlüsselt)

### Verwendete Funktionen der Komponente

| Funktion | Zweck hier | Pull Request |
|---|---|---|
| `source_address: 80.ff.02` | eigene Absenderadresse, kein Vermischen mit anderen Geräten auf 80.ff.00 | übernommen |
| `address: 62.xx.xx` | Busadresse des WLAN-Moduls wird selbst erkannt | #178, übernommen |
| `structure_reads: true` | Gerätedaten (Modell, Seriennummern, Micom, MAC) nach dem Start lesen, `request_read` auch dafür | #180, offen |
| `preset: true` | geprüfte Einheit und Umrechnung für weitere NASA-Kennungen | #182, offen |
| `preset: true` bei 0x24FC | Telegrammzähler statt Spannung | #183, offen |
| `fsv:` bei `sensor`, `text_sensor`, `binary_sensor` | FSV nur lesen, auch solche ohne eigene Kennung (z. B. 1061–1064) | #184, offen |
| `delta: 0` | nur Änderungen senden, einmal für alle NASA-Sensoren | #185, offen |

## Bauen und flashen

Maßgeblich ist dieses Repository. Kompiliert wird in einem ESPHome-Container (gleiche Version wie oben), geflasht per OTA
über WLAN; im Notfall per USB. Vor jedem Flash: `esphome config` und `compile`, danach
[`docs/firmware.md`](docs/firmware.md) aktualisieren.

```bash
docker run --rm -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 compile esphome-samsung-hvac-bus_ro.yaml
docker run --rm --network host -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 upload esphome-samsung-hvac-bus_ro.yaml --device <IP>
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
Entitäten erweitert, kann Einstellungen verstellen, den Betrieb stören, Störungen auslösen oder die Anlage beschädigen. Die
Sicherheitshinweise und Warnungen im [README der Komponente](https://github.com/Beormund/esphome-samsung-nasa#readme)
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
