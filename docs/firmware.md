# Firmware-Stand

Gebaut und geprüft mit (Stand 30.12.2026):

| | |
|---|---|
| ESPHome | 2026.12.3 |
| Komponente `samsung_nasa` | [mab-wien/esphome-samsung-nasa](https://github.com/mab-wien/esphome-samsung-nasa) @ `ee01146` (Fork von [Beormund](https://github.com/Beormund/esphome-samsung-nasa), `test` @ `0bca5f0` plus #180, lesende `fsv:`-Sensoren, globales `delta`, optionale Vorgaben `preset: true` und `request_read` in `on_value`) |
| Absenderadresse | `80.ff.02` (`source_address`) |
| Druckwerte | Hoch-/Niederdruck in bar (Überdruck) |
| Flashen | OTA, siehe [README](../README.md#bauen-und-flashen) |

Der Thermostat-Eingang Zone 1 (NASA 0x4069, Klemmen B20/B22: 0 aus, 1 Kühlen, 2 Heizen) ist in HA sichtbar, um den
Thermostatbetrieb (FSV 2091) zu kontrollieren.

Nicht übermittelte Werte: Zone 1/2 Vorlauf-Soll, EVI SOL1/2, Heißgas-Solltemperatur und FSV 6041 sind in der YAML
`internal`, weil diese Anlage darauf keinen Wert liefert (65535 bzw. keine Antwort).

## Umstellung auf Beormund

Der Fork ist Beormunds `test` plus diese Pull Requests, empfohlen in dieser Reihenfolge:

| PR | Inhalt | Braucht |
|---|---|---|
| [#180](https://github.com/Beormund/esphome-samsung-nasa/pull/180) | `structure_reads`, `request_read` für Gerätedaten | – |
| [#181](https://github.com/Beormund/esphome-samsung-nasa/pull/181) | nur Protokollbeschreibung | – |
| [#182](https://github.com/Beormund/esphome-samsung-nasa/pull/182) | `preset: true` für 16 weitere Kennungen | – |
| [#183](https://github.com/Beormund/esphome-samsung-nasa/pull/183) | 0x24FC ist ein Telegrammzähler | #182 |
| [#184](https://github.com/Beormund/esphome-samsung-nasa/pull/184) | `fsv:` nur lesend | #180 |
| [#185](https://github.com/Beormund/esphome-samsung-nasa/pull/185) | `delta` für alle Sensoren | – |
| [#186](https://github.com/Beormund/esphome-samsung-nasa/pull/186) | `request_read` und `climate.action` in Auslösern mit Wert (`on_value`) | – |

Erst wenn #180 und #182 bis #186 übernommen sind (sonst fehlen Optionen und die YAML lässt sich nicht bauen):

1. In der YAML nur die Zeile unter `external_components` ändern:
   `github://mab-wien/esphome-samsung-nasa@ee01146…` → `github://Beormund/esphome-samsung-nasa@<Commit>`
2. `esphome config` und `compile`, Entitäten mit dem bisherigen Stand vergleichen (gleiche Namen, Einheiten, Filter)
3. Hat Beormund beim Übernehmen etwas geändert (Namen von Optionen, Vorgaben), hier zuerst die YAML angleichen
4. Aufspielen, Tabelle oben und [README](../README.md#software) aktualisieren

Der Commit `ee01146` im Fork bleibt erhalten, solange die YAML darauf zeigt.

## Kennungen, die nur auf Anfrage kommen

Die EVI-Magnetventile 0x8022 und 0x8023 sendet das Außengerät nicht von sich aus. Der ESP liest sie alle 10 Minuten gezielt
(`request_read` mit `addressed: true` an 10.00.00, nur lesend).
