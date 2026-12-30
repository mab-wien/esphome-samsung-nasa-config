# NASA-Kennungen

- [`erkenntnisse.md`](erkenntnisse.md): gesicherte und vermutete Bedeutungen einzelner Kennungen, Dauersender.
- [`busadressen-wifi-kit.md`](busadressen-wifi-kit.md): Adressklassen, Anmeldung des WiFi-Kits (PnP, 0x4612-FSV-Abfrage), bestätigte Strukturen.
- [`diagnose-803f-8404.md`](diagnose-803f-8404.md): Bitfeld 0x8404 und NASA 0x803F rund um E438.

Fremdnamen sind Hinweise, keine bestätigten Zuordnungen.
Kennungen ohne gesicherte Bedeutung heißen in der YAML „NASA 0x…“. „Bedeutung unbestätigt“ heißt: Der Name ist aus Messreihen
oder Quellen abgeleitet, aber nicht belegt.

## Einordnung der Werte

Jeder Wert hat zwei Merkmale, ermittelt aus zwei Wochen Busverlauf an dieser Anlage:

| Merkmal | Ausprägungen |
| --- | --- |
| Art | statisch (Einstellungen, Gerätedaten, Versionen), dynamisch (Mess- und Zustandswerte), Zähler, nie gesehen |
| Relevanz | relevant (benannte Werte, Bedienung), Diagnose (Rohwert, ändert sich im Betrieb, Bedeutung unbestätigt), ohne Funktion (in dieser Anlage konstant oder nie gesendet) |

Rohwerte „ohne Funktion“ sind im YAML `internal: true`: keine HA-Entität, der ESP empfängt sie weiter, im Debug-Mitschnitt bleiben sie sichtbar.
Werte, auf die diese Anlage gar nicht antwortet (65535), sind ebenfalls `internal` (Liste in [`../firmware.md`](../firmware.md)).
Gerätedaten werden nach dem Start gelesen, FSV zusätzlich stündlich.
