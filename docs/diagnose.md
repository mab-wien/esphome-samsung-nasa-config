# Diagnose: Busmitschnitt und Rohbytes

## Schalter in Home Assistant

| Entität | Wirkung |
|---|---|
| `switch.wp_debug_syslog` („Debug & Syslog“) | sendet die NASA-Logzeilen per Syslog (UDP) an den Empfänger aus `secrets.yaml` (`syslog_server_ip`, `syslog_server_port`). Startet nach jedem Neustart **AUS** und schaltet sich nach **20 min** oder bei **< 30 kB freiem Speicher** selbst ab (Grund im Log). Bei < 12 kB frei oder größtem freien Block < 2 kB wird der Versand sofort gesperrt. Stabil bei viel Busverkehr nur im Rohbyte-Modus. |
| `switch.wp_nasa_rohbytes_protokollieren` | Rohbyte-Modus: statt dekodierter Einzelzeilen nur noch die unveränderten Telegramme (eine Zeile je Telegramm, ~90 % weniger Verkehr); dekodiert wird beim Empfänger. Wirkt nur bei eingeschaltetem Debug |
| `sensor.wp_freier_speicher` | freier Heap des ESP (Byte) |
| `sensor.wp_syslog_verworfene_zeilen` | am ESP verworfene Logzeilen (Sender war belegt) |

Außerhalb der Debug-Fenster werden nur die eingebundenen Sensoren erfasst, unbekannte Buswerte nicht.

## Logformat

Jede Syslog-Zeile beginnt nach dem Tag mit `q=<Laufnummer>`. `q` zählt jede erzeugte Zeile, auch
solche, die der ESP verwerfen musste: jede Lücke in `q` ist ein Verlust, am ESP oder im WLAN. Zeilenarten:

| Zeile | Bedeutung |
|---|---|
| `Src:10.00.00 Dst:b0.00.ff 0x8204 = 64 n=1234` | bekannter Wert, `n` = Empfangsnummer des Telegramms |
| `Undefined s:… d:… Enum 80CE = 0 n=…` | Wert ohne eingebundenen Sensor |
| `Response #Packet Src:… Dst:… {PacketType…; DataType…; PacketNumber…} n=…` + ` > Variable 4xxx = …` | Paketkopf und Inhalt (Read/Response/Write/Ack) |
| `RAW s=<Sitzung> n=<Nr> ok len=<Bytes> p=1/2 <Hex>` | Rohbytes, in Teile zu max. 160 Byte zerlegt |
| `invalid end byte (n=…, Länge …)` / `invalid crc …` | verworfenes Telegramm (Rohbytes als `RAW … end`/`crc`) |
| `STATS s=… n=… ok=… size=… end=… crc=… uart=…` | minütliche Zähler seit Start |

## Vorgehen bei einem gezielten Mitschnitt

1. Debug (und bei Bedarf Rohbytes) einschalten.
2. Uhrzeit und Aktion notieren, z. B. „FSV 6031 am Bedienteil geöffnet, angezeigt 0“.
3. Aktion am Bedienteil ausführen.
4. Alle Wertänderungen und Leseanfragen rund um diese Uhrzeit ansehen. Zeitliche Nähe ist ein Hinweis, kein Beweis.

## Fehlerdaten des Außengeräts (0x860B, 0x461E)

Tasten in Home Assistant (je Taste mindestens 5 min Abstand). Die Antworten erscheinen nur im
Rohbyte-Mitschnitt: vorher „Debug & Syslog“ und „NASA Rohbytes“ einschalten.

| Taste | Anfrage | Antwort |
|---|---|---|
| `button.wp_zyklusdaten_vor_fehler_0x860b_abrufen` | 0x860B Betriebsart 1 an 10.00.00 | 30 Datensätze (1/min) vor dem letzten Fehler, je 13 Pakete |
| `button.wp_fehlercodes_aussengeraet_0x860b_abrufen` | 0x860B Betriebsart 3 | Fehlercode-Historie, 200 Einträge ohne Zeiten |
| `button.wp_fehlerhistorie_0x461e_lesen` | 0x461E an 20.00.00 | Fehlerhistorie Innengerät (bisher immer leer); wird zusätzlich bei jeder Änderung des Fehlercodes automatisch gelesen |
| `button.wp_geraetedaten_lesen` | Strukturen 0x0600–0x0608, 0x061F (innen), 0x061A/0x0605/0x0607/0x8601/0x860A/0x860F (außen), 0x061C und 0x0025 (WLAN-Modul) | Modell, Ausstattung, Seriennummern, Standort, Micom-Versionen, MAC; ebenso nach dem Start (fehlt danach ein Wert, die Taste einmal drücken) |
| `button.wp_fsv_info_lesen` | 0x4612 an 20.00.00 | FSV, die die Anlage nur über die FSV-Info liefert (z. B. 1061–1064, 4054, 6022, 6031); ebenso stündlich |

Verwendet werden nur die Betriebsarten 1 und 3 (die Speicher 2, 4 und 6 waren hier leer). 0x860B wird mit
Datentyp Write abgerufen, weil das Außengerät nur so antwortet; es ist ein Abrufbefehl und änderte an dieser Anlage keine
Einstellung. Alle anderen Tasten der Tabelle senden reine Leseanfragen.
Aufbau der Antworten: README der Komponente, Abschnitte „0x860B layout“ und „0x860B request modes“.

## Fehler zurücksetzen

`button.wp_e438_reset_0x8065_wert_2_write` („Fehler zurücksetzen (E438)“, unter Steuerung): NASA Write 0x8065 = 2 an 10.00.00, nur bei E438 und stehendem Verdichter, 60 s Abstand, nur manuell. Die ältere Taste „E438 Reset-Test 0x8065“ (Wert 1) setzte beim Reset auch Einstellungen zurück und bleibt als Reserve unter Diagnose.
