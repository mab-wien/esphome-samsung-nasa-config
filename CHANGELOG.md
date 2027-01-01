# Änderungsprotokoll

**Deutsch** · [English](CHANGELOG.en.md)

Nur Änderungen, die bestehende Nutzer betreffen. Alles Weitere steht im Verlauf der Commits.

## Aktuell

**Voraussetzung:** ESPHome ab 2026.12.0. Eine Rückkehr auf ältere Versionen setzt die Zähler „Backup-Heater Energie“ und „Heizstab
Energie“ zurück.

- **Module von GitHub einbinden:** `samsung-ehs-mono-ht-quiet.yaml` enthält jetzt alle Module mit Schaltern, auf Deutsch oder Englisch, und
  lässt sich in eine eigene Konfiguration einbinden, auch in eine vorhandene. Vorlage ist `local.example.yaml`, siehe
  [Module einbinden](README.md#module-einbinden)
- **Wer aus einem Klon baut,** nimmt statt `samsung-ehs-mono-ht-quiet.yaml` jetzt `complete.yaml`. Entitäten und Werte bleiben gleich.
  Die Einzeldateien heißen wie bisher
- **Neuer Sensor „Anlagenzustand“:** Heizen, Warmwasser, Kühlen, Abtauen, Nur Pumpe oder Ruhe
- **Board und Pins** stehen in der eigenen Konfiguration, für `complete.yaml` unter `packages/boards/`. Wer sie angepasst hat, überträgt
  die Werte dorthin
- **Komponente direkt von Beormund** statt aus dem Fork. Entitäten und Werte bleiben gleich. Wer in eigenen Ergänzungen `preset: true`
  verwendet, entfernt diese Zeile: Die Umrechnung ist jetzt immer aktiv
- **Spannung des Durchflusssensors (0x42E8):** Der eigene Filter `multiply: 0.1` entfällt, die Bibliothek rechnet jetzt selbst richtig um.
  Der angezeigte Wert bleibt gleich
- **Drei Bedienfunktionen:** Die Konfiguration ist nicht mehr nur lesend. Heizung Ein/Aus, Warmwasser Ein/Aus und Heizkurvenversatz
  (−5 bis +5 K) liegen im neuen Gerät „WP Steuerung“ und wirken auf die Anlage, siehe [Sicherheit](README.md#sicherheit). Die bisherigen
  Anzeigen dieser drei Werte ersetzt Home Assistant durch neue Entitäten (`switch` und `number` statt `binary_sensor` und `sensor`).
  Wer weiter nur lesen will, setzt `enable_control: false`
- **`esphome-samsung-hvac-bus_ro.yaml` entfällt** ohne Ersatz, siehe [Umstellung auf Module](#umstellung-auf-module)
- **Werte ohne Funktion an der getesteten Anlage** legt Home Assistant neu als deaktivierte Entitäten an, bisher fehlten sie ganz
- **Vier Werte neu standardmäßig deaktiviert** (NASA 0x4206, NASA 0x422B, NASA 0x4284, NASA 0x42D4): Die getestete
  Anlage liefert hier nur die Platzhalter −50 °C oder 65535. Das gilt für neue Installationen, bestehende Entitäten bleiben, wie sie sind
- **Neuer Name des Repositorys:** `esphome-samsung-nasa-config`, vorher `home-assistant-samsung-ehs-control`. GitHub leitet alte Links
  weiter. Eigene Klone umstellen: `git remote set-url origin https://github.com/mab-wien/esphome-samsung-nasa-config.git`
- **Module statt einer großen YAML:** siehe [Umstellung auf Module](#umstellung-auf-module)
- **Einzeldateien:** vollständige YAML ohne Module als Download, auf Deutsch und neu auf Englisch, siehe
  [Schnellstart](README.md#schnellstart)
- **Firmware-Version:** Home Assistant zeigt beim Gerät den Commit der Konfiguration, zum Beispiel `5a5ceff (ESPHome 2026.12.3)`, und
  statt des Boards das Projekt `samsung-ehs-mono-ht-quiet` von `mab-wien`
- **Neutrale Namen:** Kennungen ohne bestätigte Bedeutung heißen „NASA 0x…“, siehe [Umbenannte Entitäten](#umbenannte-entitäten)
- **FSV-Texte auf Deutsch**, zum Beispiel „Nur Thermostat“ statt „Thermostat On/Off Only“. Automationen, die solche Texte vergleichen,
  anpassen. Mit `language: en` gibt es englische Texte
- **FSV 5011 bis 5019** heißen „Abwesenheit (Outing-Modus)“ statt „Smart Grid“, der alte Name war falsch. Die Werte sind gleich
- **FSV 4054, 4062, 4063, 5033 und 6041** zeigen den Text der Einstellung statt einer Codezahl. Home Assistant legt sie
  deshalb als neue Text-Sensoren an, die alten Sensoren können gelöscht werden
- **Dokumentation** auf Deutsch und Englisch, Kommentare in der YAML auf Englisch. `energie_toepfe.h` heißt jetzt
  `components/energy_buckets/energy_buckets.h`, die alte Datei löschen

## Umstellung auf Module

Die Aufteilung selbst ändert keine Entitäten, Namen oder Abfragen.

- **Mit `git`:** nach `git pull` mit `complete.yaml` bauen. Diese Datei enthält die drei Bedienfunktionen
- **Einzeln geladene Dateien:** die deutsche Einzeldatei aus dem [Schnellstart](README.md#schnellstart) verwenden und die eigene
  `secrets.yaml` behalten, oder den ganzen Ordner `esphome/` samt `packages/` neu übernehmen. Die Hauptdatei allein reicht nicht
- **Eigene Änderungen:** in das passende Modul übertragen, die Aufteilung steht in der [README](README.md#modulare-struktur)
- **ESPHome Device Builder:** die alte YAML-Datei löschen, sonst erscheint das Gerät doppelt

## Stand 30.12.2026 und früher

- Die öffentliche Fassung liest nur noch. Bedienung, einstellbare FSV sowie Reset- und Servicetasten sind entfallen; Sollwerte,
  Betriebsarten und Ein/Aus gibt es als Anzeige
- Entitäten auf Untergeräte verteilt. entity_ids und Verlauf bleiben erhalten, wenn Home Assistant beim Aufspielen läuft. Das leere Gerät
  „NASA Rohwerte (Diagnose)“ erst mit einem späteren Aufspielen entfernen, sonst löscht Home Assistant noch zugeordnete Entitäten
- Leistung, Energie und Laufzeit für Backup-Heater und Heizstab
- Hoch- und Niederdruck in bar (Überdruck)
- „Durchflusssensor Messsignal (NASA)“ zeigt Rohwert / 100 statt Rohwert / 10, ältere Werte sind zehnmal so groß
- 0x440F zeigt nur den Fehlercode, der ganze Wert steht in „NASA 0x440F Rohwert“
- OTA verwendet den API-Schlüssel, `ota_password` entfällt
- Lizenz: Apache License 2.0

## Umbenannte Entitäten

Home Assistant legt für einen neuen Namen eine neue Entität an, die alte ist dann nicht mehr verfügbar. Es gibt zwei Wege:

- **Verlauf weiterführen:** nach dem Aufspielen die alte Entität löschen und der neuen in ihren Einstellungen die alte entity_id geben.
  Dashboards und Automationen laufen weiter
- **Alten Namen behalten:** vor dem Aufspielen in der eigenen YAML den bisherigen `name:` wieder eintragen, bei geänderten Werten auch
  Einheit und Filter

| Bisher | Jetzt | Werte |
|---|---|---|
| Raum Solltemperatur | NASA 0x4201 | Rohwert, zehnmal so groß |
| Raumtemperatur | NASA 0x4203 | ohne Korrektur von −1,4 K |
| Inneneinheit Wärmetauscher Austrittstemperatur | NASA 0x4206 | |
| Zone 2 Raumtemperatur | NASA 0x42D4 | |
| Warmwasser Betriebsart | NASA 0x4066 | |
| Vorlauftemperatur als Regelreferenz aktiv | NASA 0x406F | |
| NASA 0x4069 IN_THERMOSTAT1 | NASA 0x4069 | |
| FSV Laden und Speichern Status | NASA 0x4125 | |
| Leistung absolut Innengerät | NASA 0x4212 | |
| FSV 5011 bis 5019 - Smart Grid … | FSV 5011 bis 5019 - Abwesenheit (Outing-Modus) … | |
| FSV 5071 Rohwert (0x4280) | NASA 0x4280 | |
| Fehlerhistorie Innengerät | NASA 0x461E | |
| Fehlerhistorie … lesen (Taste) | NASA 0x461E lesen | |
| Außeneinheit Servicebetriebsart Code | NASA 0x8000 | |
| Außeneinheit Servicebetriebsart | NASA 0x8000 Text | Texte der Komponente |
| Kältemittel Flüssigkeitsventil Status | NASA 0x8019 | |
| Plattenwärmetauscher Zusatzheizung Status | NASA 0x80D7 | |
| Außeneinheit gemeldete Leistung | NASA 0x8240 | |
| Ölausgleich Schritt | NASA 0x8245 | |
| Installationsleistung Außengerät | NASA 0x8287 | |

Schon mit dem Stand vom 30.12.2026 umbenannt:

| Bisher | Jetzt | Werte |
|---|---|---|
| Verdichter Last | Verdichter Frequenzobergrenze | Hz, war nie eine Last |
| Außeneinheit Spannung | Außengerät gesendete Telegramme | war nie eine Spannung |
| Automatische Reinigung | NASA 0x4111 | |
| Leisebetrieb Status | NASA 0x4046 | |
| Angeforderte Austrittstemperatur | NASA 0x4202 | |
| Heißgas Soll Heizen Innengerät Rohwert | NASA 0x422B | |
| Inneneinheit Leistungsaufnahme (NASA) | NASA 0x4284 | |
| Heizanteil Außengerät | NASA 0x8231 | |
| Regelzustand Code | NASA 0x8233 | |
| Verdampfer Temperatur | NASA 0x8234 | Rohwert, zehnmal so groß |
| Haupt-EEV Schritt | NASA 0x823F | |
| Sicherheitsstart Schritt | NASA 0x8248 | |
| Innengeräte Gesamtkapazität 1 und 2 | NASA 0x82A8, NASA 0x82A9 | |
| HR-Bypass-EEV | NASA 0x82E8 | |
