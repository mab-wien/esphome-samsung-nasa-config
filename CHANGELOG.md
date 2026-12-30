# Änderungsprotokoll

**Voraussetzungen:** ESPHome ab 2026.12.0, Home Assistant ab 2026.9. Eine Rückkehr auf ESPHome 2026.11 oder älter setzt
die Zähler „Backup-Heater Energie“ und „Heizstab Energie“ zurück.

## Neu

- Lizenz: Apache License 2.0
- Backup-Heater und Heizstab: Leistung, Energie und letzte Laufzeit (berechnet aus Ein/Aus × Nennleistung, FSV 3081/3083)
- EVI-Magnetventile werden alle 10 Minuten gelesen
- Diagnosesensoren für 0x0025, 0x860A, 0x860D und 0x860F
- NASA-Rohwerte als eigenes Untergerät, Thermostat-Eingang Zone 1 wieder sichtbar

## Geändert

- Diese Konfiguration liest nur noch und heißt jetzt `esphome-samsung-hvac-bus_ro.yaml`. Entfallen sind alle Entitäten, die an die
  Anlage schreiben (Ein/Aus, Sollwerte, Betriebsarten, einstellbare FSV, Climate-Kacheln, Reset- und Servicetasten), und die
  Abfragen ungeklärter Kennungen. Sollwerte, Betriebsarten und Ein/Aus gibt es als Anzeige mit neuer entity_id
- Backup-Heater und Heizstab: Leistung schaltet sofort mit dem Status, ohne Bus-Telegramme werden Status und Leistung nach
  10 Minuten unbekannt und die Energie zählt nicht weiter; die Laufzeit wird nur für vollständig gesehene Läufe gemeldet
- Backup-Heater mit zweiter Stufe (FSV 3082) berücksichtigt, an einer zweistufigen Anlage noch nicht geprüft
- Bedeutung vieler NASA-Rohwerte als Kommentar in der YAML, gesicherte Erkenntnisse in `docs/nasa/erkenntnisse.md`
- Busadresse des WLAN-Moduls wird selbst erkannt (`62.xx.xx`, #178); ein Sensor zeigt die aktuelle, denn sie kann wechseln
- Angepasst an ESPHome 2026.12
- Vorlauf-Soll und Vorlaufabweichung rechnen mit dem wirksamen Ziel (0x4202), auch im Thermostatbetrieb
- FSV-Anzeigen sind jetzt echte Nur-Lese-Sensoren der Komponente (`fsv:`) statt interner Einstellung plus Template-Kopie;
  Namen und entity_ids bleiben gleich, 13 FSV haben zusätzlich eine Geräteklasse (Dauer, Leistung)
- `delta: 0` gilt einmal für alle NASA-Sensoren statt je Sensor; Gerätedaten liest die Komponente nach dem Start selbst
  (`structure_reads`)
- FSV 3026 und 3046 zeigen auch Teile einer Stunde (vorher auf ganze Stunden abgeschnitten); die Zahl der angezeigten
  Nachkommastellen bleibt bei allen FSV wie bisher
- Komponente `samsung_nasa` vorerst aus dem Fork (`ee01146`), bis die Pull Requests #180 bis #186 bei Beormund übernommen sind;
  unvollständige Pakete werden sicher verworfen (#174) und nicht mehr mehrfach
  als Fehler gezählt (#176)
- Komponente mit geprüften, freiwilligen Vorgaben für 16 weitere NASA-Kennungen (`preset: true`); ohne diese Zeile bleibt
  jeder Sensor unverändert
- Berichtigt: 0x24FC („Außeneinheit Spannung“) ist keine Spannung, sondern die Zahl der seit der letzten Meldung gesendeten
  Telegramme; 0x823F („Haupt-EEV Schritt“) ist kein Ventilschritt, 0x8234 („Verdampfer Temperatur“) keine Verdampfertemperatur,
  ihre Bedeutung ist unbestätigt. Die Namen in der YAML bleiben, weil Home Assistant die Sensoren daran erkennt
- 0x440F zeigt nur noch den Fehlercode (untere 16 Bit), der neue Sensor „NASA 0x440F Rohwert“ den ganzen Wert
- Einheit und Umrechnung für 0x22F7 (%), 0x4401 (W), 0x8405 (h), 0x8225 und 0x420C (Rohwert / 10 = °C) sowie 0x82A8
  und 0x82A9 (Rohwert / 8,6 = kW). Die bisherigen Rohwerte dieser Sensoren enden mit dem Umstieg
- „OCT1 Temperatur“ und „Raumtemperatur“ kommen direkt vom Bus statt über Template-Sensoren; Werte und Namen bleiben gleich
- Rund 240 überflüssige Zeilen in der YAML entfernt
- Gerätedaten und Fehlerhistorie werden auch auf Tastendruck über `request_read` gelesen statt über einzelne
  `send_structure`-Blöcke; die Telegramme sind dieselben
- `docs/entitaeten.md` enthält jetzt alle Entitäten; übrige Dokumentation und Kommentare auf das gekürzt, was für andere
  Nutzer wichtig ist, Quellenangaben im README ergänzt

## Entfernt

- Auskommentierte Einträge: Lüfter 2 und zweites Invertermodul (Kennungen stehen in `docs/nasa/erkenntnisse.md`) sowie die
  Leseproben für FSV 1061–1064, die es inzwischen als richtige Sensoren gibt
- `ota_password` in der Vorlage `secrets.example.yaml`, OTA verwendet den API-Schlüssel
- Filter-Umgehung für den Fehlercode (0x8235), die Komponente erledigt das inzwischen selbst
