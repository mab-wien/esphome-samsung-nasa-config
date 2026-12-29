# NASA-Kennungen: gesicherte Erkenntnisse (Stand 29.12.2026)

Kurzfassung früherer Arbeitsdateien (Bestandsabgleich 22.10., Bewertung 23.10., nächtliche Deutung). Alles ist an
einer EHS Mono (AE260RNWMGG / AE140BXYDGG) beobachtet. **Vermutet** heißt: aus Korrelation abgeleitet, nicht belegt.
Fremdnamen (Beormund-Labels, EHS-Sentinel) sind Hinweise, keine bestätigten Zuordnungen.

## Darstellung

- Zahlenwerte (Typ VAR/LVAR, Kennungs-Bits 9–10 = 1/2) mit `state_class: measurement`, Codes (ENUM) als Statusband.
- 65535 bzw. 255 bedeuten meist „nicht vorhanden“.

## Dauersender (gedrosselt)

| Kennung | Verhalten | Bewertung |
|---|---|---|
| 0x8224, 0x82B2 | ~850 bzw. ~270 Updates/h | identisch mit DSH1 (0x827A) × 10, r = 1,000 |
| 0x8278 | springt sekündlich | OCT1-Temperatur, Rohwert / 10 (bestätigt) |
| 0x0202 | alle ~2,2 min kurz 0, sonst 65535 | Fehlercode der Anzeige; 65535 ausgeblendet |

## Deutungen (vermutet)

| Kennung | Abgleich | Vermutung |
|---|---|---|
| 0x420C | Außentemperatur × 10, r = 0,996 | Außentemperatur, wie die Inneneinheit sie verwendet |
| 0x4202 | Heizkurve Vorlauf Soll 1:1, r = 0,993 | aktueller Vorlauf-Zielwert |
| 0x22FC | steigt stetig | Zähler der Bus-Statistik |
| 0x4125 | 1/2 beim Laden/Speichern im FSV-Menü | FSV laden (1) / speichern (2) |
| 0x4038 | konstant 255 | kein Feuchtefühler |

Weitere vermutete Bedeutungen stehen als Kommentar direkt bei den Rohwerten in der YAML.

## Bestätigt

**Leistung und Energie – was enthalten ist**

| Kennung | Inhalt |
|---|---|
| 0x8411 | nur Außengerät |
| 0x4401 | Schätzung Innengerät: Pumpe, Regelung und Nennleistung eingeschalteter Heizer (FSV 3081–3083), keine Messung |
| 0x8413 | 0x8411 + 0x4401 |
| 0x8414 | aufgezähltes 0x8413, liegt durch Abrunden etwa 1 % darunter |

Geprüft am 25.12.2026 mit laufendem Heizstab: 4387 W = 1355 W + 3032 W. Backup-Heater und Heizstab sind in 0x8413 und
0x8414 also schon enthalten, ihre eigenen Energiesensoren nicht noch einmal dazuzählen.

**DSH1 (0x827A)** ist kein Fühler, sondern eine berechnete Überhitzung in K. Mit Hauptsoftware 260310 gilt:

DSH1 = max(Heißgas 0x820A, TOP1 0x8280) − Hochdruck-Sättigung 0x829F

Meist liegt TOP1 höher, DSH1 ist dann etwa 7 K größer als die Heißgasüberhitzung. In den 138 Minutenwerten mit höherem
Heißgas folgte DSH1 dem Heißgas (Median der Abweichung in beiden Fällen unter 0,1 K).

Mit Hauptsoftware 220706 entsprach DSH1 in den Messungen der Heißgasüberhitzung. TOP1 lag dort aber immer unter dem Heißgas,
die Formel mit max() ergäbe also dasselbe. Eine andere Berechnung ist deshalb nicht belegt. Werte beider Stände trotzdem
nicht direkt vergleichen.

**Wärmeleistung (0x4426) und Wärmezähler (0x4427)** sind berechnet: Volumenstrom × (Tw2 − Tw1) × 4,18 × 0,995 / 60 in kW,
dazu die Nennleistung eingeschalteter Heizer. Negative Spreizung (Abtauung) zählt als 0. Nachgerechnet über 3 Tage:
Median der Abweichung unter 0,1 %, der Zähler liegt durch Abrunden etwa 0,6 % unter der aufsummierten Leistung.

**Regelung und Zustände**

| Kennung | Inhalt |
|---|---|
| 0x8225 | Sollwert der Kondensationstemperatur im Heizen, Rohwert / 10 = °C. Meist max(min(Tw2 + 4,5 K, 0x4202), Tw1 + 2,0 K); bei hohem Saugdruck begrenzt die Sättigungstemperatur zum doppelten Saugdruck nach unten |
| 0x4204 | Tw2 − 2,0 K, interne Regelgröße des Innengeräts |
| 0x408A | 3 = Warmwasser, 2 = Heizen (Betriebsart Heizen), 0 = Heizen in Betriebsart Auto oder Ruhe |
| 0x440E | Bitfeld Innengerät: Bit 0 = ein, Bit 1 = Verdichterbetrieb, Bits 8–11 = Betriebsart (4 = Heizen, 14 = Auto-Heizen) |
| 0x800D | Lüfter: Normal bei laufendem, Stop bei stehendem Verdichter |
| 0x22F7 | Auslastung des Busses in % |
| 0x821C, 0x82DE, 0x8283 | derselbe Fühler am Plattenwärmetauscher (0x8283: Rohwert / 10 = °C) |
| 0x824C | zählt mit dem Verdichter und beginnt an jeder Abtauung neu (285 von 287 Neubeginnen), Einheit offen |
| 0x8405 | Betriebsstunden des Verdichters |

0x824C und 0x8405 liegen im EEPROM-Modul: Mit einem Ersatzmodul standen beide auf 0, nach dem Rücktausch wieder auf dem
alten Stand. Für die Laufzeit der Anlage nach einem Modultausch deshalb nicht verwenden.

**Grenzkennlinien des Außengeräts** (Ta = Außentemperatur in °C, geprüft von 2 bis 14 °C, r = −1,000, Einheit offen)

| Kennung | Kennlinie | Formel |
|---|---|---|
| 0x8289 | Kühlen leise | 680 − 13 × Ta |
| 0x828A | Heizen leise | 446 − 13 × Ta |
| 0x828B | Kühlen normal | 560 − 9 × Ta |
| 0x828C | Heizen normal | 422 − 11 × Ta |

0x828D–0x8291 sind feste Grenz- und Prozentwerte (60, 50, 85, 100, 65), einzeln nicht zugeordnet. 0x8292 ändert sich
(65–89) und war in allen sechs Vergleichen gleich der Verdichterlast 0x8239; die Bedeutung ist offen.

**Gerätedaten (nur auf Anfrage)**

| Kennung | Inhalt |
|---|---|
| 0x0025 | Multi-Tenant-Adresse; 255 bei WLAN-Modul, Innen- und Außengerät, also nicht verwendet |
| 0x860A | Basisoptionen des Außengeräts, 35 Byte; blieb bei Software- und EEPROM-Wechsel gleich |
| 0x860F | Ausstattung des Außengeräts, 40 Byte (hier: Vierwegeventil ja, EVI-EEV ja, zweites Haupt-EEV nein); blieb bei Software- und EEPROM-Wechsel gleich |
| 0x860D | Modellinformation, 5 Byte, EHS-Gerätetyp 1; Byte 5 wechselte mit der Hauptsoftware (0x33 → 0xFE), nicht mit dem EEPROM |

**Andere Gerätemodelle** (hier nicht vorhanden, in der YAML auskommentiert, Skalierung vom ersten Modul übernommen):
0x823E Lüfter 2, 0x8277 Strom, 0x82B3 Zwischenkreisspannung, 0x8255 IPM-Temperatur und 0x8279 OCT-Temperatur des
zweiten Invertermoduls.

Laufende Auswertung (Verläufe, neue Kennungen): Analyse-Server, nicht in diesem Repository.
