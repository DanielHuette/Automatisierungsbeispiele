# Automatisierungsbeispiele

Automatisierungen von RepoCity: zwölf n8n-Abläufe, die im eigenen Betrieb laufen, 35 n8n-Demos und sieben Make-Szenarien für typische Büroaufgaben kleiner Betriebe, dazu der KI-Agent Rivet.

**Ansehen:** [automatisierung.repocity.io](https://automatisierung.repocity.io). Dort gibt es zu jedem Ablauf ein Ablaufbild, eine kurze Erklärung und zu den Demos einen Erklärfilm.

## Inhalt

| Ordner | Inhalt |
|---|---|
| `n8n/betrieb/` | 12 Abläufe aus dem Betrieb von RepoCity: Postausgang, Postfach, Einordnen von Mails mit KI, Fristen, Monatsrückblick, Kosten, Morgenüberblick, Tagesroutine der Kundenverwaltung, Terminerinnerungen, Belege |
| `n8n/demos/` | 35 Demo-Abläufe, zum Beispiel Anfragen, Angebote, Rechnungen, Mahnungen, Newsletter, Termine, Bewertungen und Datenschutz-Auskunft |
| `make/` | 7 Make-Szenarien als Blueprint-Dateien (Exportformat von Make) |
| `rivet/` | KI-Agent Rivet aus dem Kurs AI201 der n8n Academy, mit eigener Beschreibung |
| `web/` | Die Seite automatisierung.repocity.io |
| `werkzeuge/` | Erzeugt die Ablaufbilder und die Seite aus den Ablaufdateien |

## Was die Abläufe gemeinsam haben

- **Freigabe vor dem Versand:** Was nach außen geht (Angebot, Mahnung, Antwort auf eine Bewertung), wartet auf eine Freigabe durch einen Menschen.
- **Fehlerweg:** Antwortet ein Dienst nicht, gibt es einen zweiten Versuch. Danach landet der Fall in einer Prüfliste und es kommt eine Nachricht, statt dass der Lauf still abbricht.
- **Keine Zugangsdaten in den Dateien:** Passwörter und Schlüssel liegen in der Datenbank beziehungsweise in den gespeicherten Zugangsdaten von n8n. Die Exporte enthalten keine.

## Abgrenzung

- Die **Betriebsabläufe** sind echte, laufende Abläufe. Sie greifen auf die Datenbank von RepoCity zu; die dort aufgerufenen Datenbankfunktionen sind nicht Teil dieses Repositorys.
- Die **n8n-Demos** laufen mit Beispieldaten. Mailversand und andere externe Dienste sind darin nachgestellt, damit jeder Ablauf ohne fremde Zugangsdaten vorführbar ist.
- Die **Make-Szenarien** zeigen den Aufbau mit Verzweigungen, Fehlerwegen und Freigaben. Die einzelnen Schritte sind als Platzhalter angelegt, damit die Szenarien im kostenlosen Tarif von Make laufen.

## Importieren

- **n8n:** Im Editor „Import from File“ wählen und die JSON-Datei laden. Danach die eigenen Zugangsdaten zuordnen.
- **Make:** Neues Szenario anlegen, im Menü „Import Blueprint“ wählen und die `.blueprint.json` laden.

## Seite neu erzeugen

```bash
python3 werkzeuge/seite.py
```

Das Werkzeug liest `web/inhalt.json`, zeichnet aus jeder Ablaufdatei ein Ablaufbild nach `web/ablaufbilder/` und schreibt `web/index.html`. Die Erklärfilme liegen nur auf dem Server.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
