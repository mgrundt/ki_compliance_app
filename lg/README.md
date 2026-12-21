# LG

Private Lernapp für die Familie. Lea übt fotografierten Stoff aus Heften und Arbeitsblättern.

Die bestehende KI-Compliance-App in diesem Repository bleibt unverändert. LG liegt nur in diesem Ordner.

## Start

```bash
cd lg
node mock-dienst.js
node server.js
```

LG läuft dann auf `http://127.0.0.1:4173`. Der lokale Prüfstand für die Verarbeitung läuft auf `http://127.0.0.1:4174`. Der Prüfstand ist kein KI-Anbieter.

## Einrichten

1. Elternkonto anlegen, einwilligen, Leas PIN setzen.
2. API-Schlüssel eintragen. Es gehört kein echter Schlüssel in den Code.
3. Adresse des Verarbeitungsdienstes eintragen. Für die lokale Prüfung: `http://127.0.0.1:4174`.
4. Bestätigen, dass der Dienst das Löschen der Kopie zulässt.

Ohne Einwilligung und ohne Schlüssel entstehen keine Übungen aus neuem Material.

## Speicherung

Fotos, erkannter Text und Übungen liegen im Browser auf dem Gerät. Fotos werden nach der Textprüfung gelöscht. Es gibt keine automatische Löschfrist für Text und Übungen.

## Prüfung

```bash
cd lg
npm test
```
