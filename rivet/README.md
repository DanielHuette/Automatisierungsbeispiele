# Rivet – KI-Vertriebsassistent mit n8n

Rivet ist ein KI-Agent für den Vertriebsinnendienst eines Industriehändlers. Er beantwortet Fragen des Vertriebsteams zu Kunden, Bestellungen, Lagerbestand und Produkten, bereitet Kundengespräche vor und prüft jeden Morgen die wichtigsten Kunden auf offene Tickets.

Entstanden ist er im Kurs **AI201 „Introduction to Agents“ der n8n Academy** (abgeschlossen im Dezember 2026 mit 100 %). Die Firma „Buchholz Industrial“ und ihre Daten sind die Übungsumgebung des Kurses. Der Agent selbst läuft auf meinem eigenen Server.

![Gesprächsvorbereitung für einen Kunden](screenshots/01-call-brief.jpg)

## Was Rivet kann

| Fähigkeit | Umsetzung |
|---|---|
| Kunden, Bestellungen und Tickets nachschlagen | Anbindung an das Kundenservice-System über das Model Context Protocol |
| Produkte, Preise und Lagerbestand abfragen | Anbindung an den Produktkatalog über das Model Context Protocol |
| Lieferzeiten nennen | Eigener n8n-Workflow mit fester Regel, damit die Zusage jedes Mal gleich ausfällt |
| Jede Anfrage protokollieren | Werkzeug, das eine Zeile in eine n8n-Datentabelle schreibt (wer, Thema, beantwortet ja/nein) |
| Kundengespräche vorbereiten | Fähigkeit („Skill“) mit festem Format und Hinweisen je Kundengröße |
| Interne Team-Updates schreiben | Öffentliche Fähigkeit für interne Kommunikation |
| Morgendlicher Kunden-Check | Zeitplan, jeden Tag um 8:00 Uhr |
| Erreichbar für das Team | Telegram und n8n Chat |

![Aufbau des Agenten in n8n](screenshots/02-aufbau.jpg)

## Sicherheit: Freigabe vor jeder Änderung

Rivet darf vier Dinge tun, die bei Kunden etwas verändern: Bestellung stornieren, Geld erstatten, Rechnung erneut senden und Ticket schließen. Für alle vier muss vorher ein Mensch zustimmen. Lesende Abfragen laufen ohne Rückfrage.

Eine Regel in den Anweisungen allein reicht dafür nicht, denn ein Sprachmodell kann sie übersehen. Die Freigabe ist deshalb technisch am Werkzeug eingestellt.

![Freigabe-Einstellung](screenshots/03-freigaben.jpg)

![Rivet fragt vor einer Erstattung um Erlaubnis](screenshots/04-freigabe-abfrage.jpg)

## Welche Aufgabe wohin gehört

| Was | Wo | Warum |
|---|---|---|
| Regeln für jede Antwort (Ton, nicht raten) | Anweisungen | Liest Rivet bei jeder Nachricht |
| Ablauf für eine bestimmte Aufgabe | Fähigkeit („Skill“) | Wird nur bei Bedarf geöffnet und hält die Anweisungen schlank |
| Berechnungen mit fester Regel | Workflow als Werkzeug | Liefert jedes Mal dasselbe Ergebnis |
| Zugriff auf Firmendaten | Werkzeuge und MCP-Server | Ohne Werkzeug kann ein Agent nur raten |
| Wiederkehrende Aufgaben | Zeitplan | Ein Agent fängt nie von selbst an |

## Fehlersuche an einem defekten Agenten

Teil des Kurses war ein absichtlich kaputter Agent mit drei versteckten Fehlern. Ich habe sie über die Sitzungsprotokolle gefunden und behoben:

1. **Dokumentsuche fand nichts:** Der Agent suchte mit der ganzen Frage, die Suche verlangt aber, dass jedes Wort im Artikel vorkommt. Lösung: in den Anweisungen mit zwei, drei Stichwörtern suchen und bei null Treffern mit weniger Wörtern erneut suchen.
2. **Ticketnummern fehlten:** Das Werkzeug lieferte sie, eine Zeile in den Anweisungen verbot sie aber. Die Zeile ist gelöscht.
3. **Erstattungen ohne Rückfrage:** `refund_order` fehlte in der Freigabeliste und ist jetzt ergänzt.

## Dateien

- `agent/rivet.json` – Export des fertigen Agenten
- `agent/broken-rivet-repariert.json` – der reparierte Übungsagent

Die Exporte enthalten keine Passwörter oder Schlüssel, nur Verweise auf gespeicherte Zugangsdaten. Wer sie importiert, verbindet Modell, Zugangsdaten und Workflow im eigenen n8n neu.

## Technik

n8n 3.4 (selbst betrieben mit Docker auf einem eigenen Server), n8n Agents, Model Context Protocol, Anthropic Claude Sonnet 5, n8n-Datentabellen, Telegram
