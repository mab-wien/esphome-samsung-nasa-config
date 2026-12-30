# Firmware-Stand

Aktuell auf dem ESP (Stand 30.12.2026):

| | |
|---|---|
| ESPHome | 2026.12.3 |
| Komponente `samsung_nasa` | [mab-wien/esphome-samsung-nasa](https://github.com/mab-wien/esphome-samsung-nasa) @ `2269430` (Fork von [Beormund](https://github.com/Beormund/esphome-samsung-nasa), `test` @ `0bca5f0` plus #180, lesende `fsv:`-Sensoren, globales `delta` und optionale Vorgaben `preset: true`) |
| Absenderadresse | `80.ff.02` (`source_address`) |
| Druckwerte | Hoch-/Niederdruck in bar (Überdruck) |
| Flashen | OTA, siehe [README](../README.md#bauen-und-flashen) |
| Schreibbare FSV | FSV 3026 (max. Heizzeit zwischen WW, 0,5–10 h), FSV 3032 (Heizstab-Verzögerung, 20–95 min), FSV 4013 (Heizgrenze außen, 10–35 °C), FSV 4024 (Außentemperaturschwelle der Zusatzheizung) und FSV 4052 (Inverterpumpe Sollspreizung, 2–8 K) als Zahl, FSV 2093 (Raumtemperaturregelung Betriebsart, 1–4) und FSV 2091 (Externer Raumthermostat Zone 1, 0–4, deutsche Texte nach MIM-E03EN-Handbuch S. 28) als Auswahl in HA |

Der Thermostat-Eingang Zone 1 (NASA 0x4069, Klemmen B20/B22: 0 aus, 1 Kühlen, 2 Heizen) ist in HA sichtbar, um den
Thermostatbetrieb (FSV 2091) zu kontrollieren.

Nicht übermittelte Werte: Zone 1/2 Vorlauf-Soll, EVI SOL1/2, Heißgas-Solltemperatur und FSV 6041 sind in der YAML
`internal`, weil diese Anlage darauf keinen Wert liefert (65535 bzw. keine Antwort).

## Nächster Stand (noch nicht aufgespielt)

Die YAML in diesem Repository ist weiter als der ESP: auskommentierte Einträge entfernt, Gerätedaten und Fehlerhistorie über
`request_read`. Komponente unverändert `2269430`, Namen und Einstellungen aller Entitäten unverändert.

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

Erst wenn #180 und #182 bis #185 übernommen sind (sonst fehlen Optionen und die YAML lässt sich nicht bauen):

1. In der YAML nur die Zeile unter `external_components` ändern:
   `github://mab-wien/esphome-samsung-nasa@2269430…` → `github://Beormund/esphome-samsung-nasa@<Commit>`
2. `esphome config` und `compile`, Entitäten mit dem bisherigen Stand vergleichen (gleiche Namen, Einheiten, Filter)
3. Hat Beormund beim Übernehmen etwas geändert (Namen von Optionen, Vorgaben), hier zuerst die YAML angleichen
4. Aufspielen, Tabelle oben und [README](../README.md#software) aktualisieren

Der Commit `2269430` im Fork bleibt erhalten, solange die YAML darauf zeigt.

## Kennungen, die nur auf Anfrage kommen

Diese Kennungen sendet das Außengerät nicht von sich aus. Der ESP liest sie alle 10 Minuten gezielt (`request_read` mit
`addressed: true` an 10.00.00, nur lesend): 0x808A, 0x80B7, 0x823A, 0x824A, 0x8257, 0x826A, 0x827B, 0x827D, 0x8283, 0x8289 bis
0x8292, 0x8297, 0x8299, 0x829E, 0x82AB, 0x82AC, 0x82AD, 0x82B0, 0x82B1, 0x82C6, 0x82F3 und 0x840D.

- In HA heißen die ungeklärten „Neu 0x… (unbekannt)“: Rohwerte ohne Skalierung, Bedeutung unbestätigt.
- Sie haben `force_update: true` und keinen Änderungsfilter, damit HA auch unveränderte Antworten mit Empfangszeit speichert.
- 0x840D ist ein Text mit `numeric_format: hex`, weil ein Gleitkommawert die unteren Bits von 32 Bit verliert.
- Eine Abfrage vieler Kennungen auf einmal per Rundsendung brachte keine Antworten und kostete viel freien Speicher.
