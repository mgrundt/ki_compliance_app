# Prüfung LG MVP

**Stand:** 21. Dezember 2026  
**Grundlage:** `docs/mvp-spec.md`, `docs/constitution.md`, `plans/lg-mvp.plan.md`

Geprüft wurde gegen Spec und Constitution, nicht gegen die Absicht der Umsetzung.

## Was läuft

- Smartphone-Oberfläche LG, Deutsch, pinkartige Farben
- Ein Elternkonto, Einwilligung, Kinderzugang mit PIN
- API-Schlüssel nur im Elternkonto
- Startfächer Mathematik und Englisch
- Kamera bzw. Bildwahl, Hinweis zum eigenen Stoff
- Textprüfung, solange das Foto da ist
- Foto danach lokal gelöscht
- Quiz, Lückentext, kleines Spiel, Probeklausur als Übung
- Hinweise ohne fertige Lösung, Melden-Knopf
- Eltern-Stichprobe, Herkunft, Verwerfen, Löschen
- Wiederholen und neue Variante
- Fehler: falsche PIN, fehlender Schlüssel, Buchseite, unleserliches Foto, leerer Stoff, Abbruch

## Was geprüft wurde

- `npm test` in `lg/`
- Browserdurchlauf am schmalen Smartphone-Viewport: Einrichten, PIN, Fach, Foto, Prüfung, Quiz, Hinweis, Melden, Wiederholen, Variante, Lückentext, Spiel, Probeklausur, Buchseite, Elternsicht, Verwerfen, Textlöschen
- Ohne Schlüssel: keine Übung aus neuem Material
- Unscharfes Foto: Markierung, keine Übung bei zu kurzem Stoff

## Was bewusst nicht geprüft oder nicht festgelegt wurde

- kein echter API-Schlüssel und kein benannter Anbieter
- keine technische Prüfmethode für das Löschen der Kopie beim Anbieter
- PIN-Länge, Wechsel, Wiederherstellung
- Stufen der Englisch-Toleranz
- Verfahren zum Unkenntlichmachen von Gesichtern und Namen
- Schicksal eines Fotos bei Abbruch vor abgeschlossener Prüfung
- echte Kameraaufnahme auf einem physischen Smartphone
- ein produktiver Cloud-Dienst; lokal lief ein Prüfstand ohne Anbieternamen

## Bleibende Risiken

- Die Qualität der Erkennung und der Übungen hängt vom später eingetragenen Dienst ab.
- Ohne Dienst-Adresse und Schlüssel entstehen keine Übungen aus neuem Material.
- Der lokale Prüfstand ersetzt keinen echten Verarbeitungsdienst.
