# NASA-Kennungen: gesicherte Erkenntnisse (Stand 29.12.2026)

Alles ist an einer EHS Mono (AE260RNWMGG / AE140BXYDGG) beobachtet. **Vermutet** heißt: aus Korrelation abgeleitet, nicht belegt.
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
| 0x24FB | Gegenstück zu 0x24FC | seit der letzten Meldung empfangene Telegramme |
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

Geprüft mit laufendem Heizstab: 4387 W = 1355 W + 3032 W. Backup-Heater und Heizstab sind in 0x8413 und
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
| 0x24FC | Telegramme, die das Gerät seit seiner letzten Meldung gesendet hat; **keine Spannung** |
| 0x420C | Außentemperatur, wie die Inneneinheit sie verwendet, gleich 0x8204 |
| 0x440F | Fehlercode in den unteren 16 Bit, darüber ein Zusatzwert (Bedeutung offen) |
| 0x8229, 0x822E, 0x82FC | Stellung von Haupt-, EVI- und EVI-Magnetventil in Schritten, 0 bis 2000 |
| 0x8247 | Abtauschritt, 255 = keine Abtauung |
| 0x82A8, 0x82A9 | angeforderte Gesamtkapazität, 0 oder 120, immer gleich 0x8233; / 8,6 = 13,95 kW |
| 0x821C, 0x82DE, 0x8283 | derselbe Fühler am Plattenwärmetauscher (0x8283: Rohwert / 10 = °C) |
| 0x824C | zählt mit dem Verdichter und beginnt an jeder Abtauung neu (285 von 287 Neubeginnen), Einheit offen |
| 0x8405 | Betriebsstunden des Verdichters |

0x824C und 0x8405 liegen im EEPROM-Modul: Mit einem Ersatzmodul standen beide auf 0, nach dem Rücktausch wieder auf dem
alten Stand. Für die Laufzeit der Anlage nach einem Modultausch deshalb nicht verwenden.

**Messnachweise und berichtigte Zuordnungen**

Ausgewertet wurden Busaufzeichnungen und Verläufe aus zehn Wochen Betrieb.

| Kennung | Messnachweis | Ergebnis |
|---|---|---|
| 0x24FC | 131 vollständig aufgezeichnete Abstände (rund 190 s, 306–985 Telegramme): Abweichung zur gezählten Zahl im Median 0, in 90 % höchstens 1, größte 14. Innengerät, das weit weniger sendet: 0–24 | bestätigt: Telegrammzähler. Der Sensorname mit „Spannung“ ist falsch |
| 0x440F | E438 = 438, E202 = 202, E919 = 66455 (0x10397), E101 = 65637 (0x10065) | bestätigt: Code = Rohwert & 0xFFFF. Bits 16–23 waren 1 bei E919 und E101, sonst 0; **Bedeutung unbestätigt** |
| 0x8234 | nur 25,0 / 30,0 / 33,0. 25,0 nur rund 50 s nach dem Einschalten; 33,0 nur bei rund 4–9 °C Außentemperatur, Umschaltung zwischen 9,0 und 9,1 °C (je 196 Wechsel). Verdampfungstemperatur 0x82A0 gleichzeitig 1–5 °C | widerlegt: keine Verdampfertemperatur. Gestufter Vorgabewert. Rohwerte 250 / 300 / 330; Rohwert / 10 = °C ist plausibel (ganze Gradstufen, passender Bereich), **Einheit, Skalierung und Bedeutung aber unbestätigt** |
| 0x823F | 80.370 Empfänge, immer 200, während 0x8229 243 Werte von 0 bis 2000 annahm; auch in einer Aufzeichnung einer zweiten Anlage 200 | widerlegt: kein Ventilschritt. Vermutet: 200 + Nummer des führenden Außengeräts (passt zum Fremdnamen CONTROL_PRIME_UNIT), **an nur einem Außengerät nicht prüfbar** |
| 0x8405 | Vergleich mit der Laufzeit aus 0x8238: 94 / 94,5, 90 / 90,7, 125 / 125,3 und 288 / 288,4 h | bestätigt: Betriebsstunden |
| 0x420C | gleich 0x8204 in 1450 von 1452 Vergleichen, auch bei allen 7 negativen Werten | bestätigt |
| 0x82A8, 0x82A9 | 0 oder 120, gleich 0x8233 | Umrechnung siehe unten. 0x8233 heißt in der YAML „Regelzustand Code“, ist aber dieselbe Kapazität als Rohwert |

- **0x8405 und `total_increasing`:** geeignet. Der Zähler fiel nur dreimal: einmal um 1 h nach Aus- und Einschalten (Home Assistant
  wertet das nicht als Neubeginn) und zweimal auf 0 beim Tausch des EEPROM-Moduls. Springt er nach dem Rücktausch wieder
  hoch, zählt Home Assistant diesen Sprung als Zuwachs mit. Der Stand gehört zum EEPROM-Modul, nicht zum
  Verdichter: Ein neues Modul beginnt bei 0, ein altes bringt seinen Stand mit. Wer das Modul tauscht oder eine bestehende
  Langzeitstatistik behalten will, bleibt bei `state_class: measurement`, so wie diese YAML.
- **Faktor 8,6 der Kapazitäten:** plausibel, aber noch nicht modellübergreifend bestätigt. Er passt zu einem Rohwert in
  100 kcal/h (1 kW = 860 kcal/h) und wäre dann eine reine Einheitenumrechnung. Gegenprobe an dieser Anlage: 0x82E3 meldet die Leistung dieses Außengeräts
  als 140 (14,0 kW); 140 × 0,86 = 120,4, abgerundet genau der gemeldete Rohwert 120. Mit 8,5 ergäbe sich 119. Messwerte
  anderer Baugrößen liegen nicht vor.
- **65535** ist bei Temperaturen zugleich der gültige Rohwert für −0,1 °C und darf dort nicht ausgefiltert werden.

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

**Andere Gerätemodelle** (hier nicht vorhanden und nicht geprüft, daher nicht in der YAML; Skalierung wie beim ersten Modul angenommen):

| Kennung | Bedeutung | Wie | Annahme |
|---|---|---|---|
| 0x823E | Drehzahl Lüfter 2 | 0x823D | Rohwert = U/min |
| 0x8277 | Strom zweites Invertermodul | 0x8217 | Rohwert / 10 = A |
| 0x82B3 | Zwischenkreisspannung zweites Invertermodul | 0x823B | Rohwert = V |
| 0x8255 | IPM-Temperatur zweites Invertermodul | 0x8254 | Rohwert / 10 = °C |
| 0x8279 | OCT-Temperatur zweites Invertermodul | 0x8278 | Rohwert / 10 = °C |
