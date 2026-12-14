import json
import re
from html import escape
from pathlib import Path

import ablaufbild

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
REPO_URL = "https://github.com/DanielHuette/Automatisierungsbeispiele"
FILM_URL = "/filme/"
MIN_SHARE = 0.8
DESKTOP_CARD = 1100

GROUPS = {
    "betrieb": (
        "betrieb",
        "Im Betrieb bei RepoCity",
        "Diese n8n-Abläufe laufen jeden Tag für die Firma RepoCity. Sie arbeiten mit der Kundenverwaltung, "
        "dem Postfach und dem Cockpit. Zugangsdaten liegen in der Datenbank, nicht in den Abläufen.",
    ),
    "demo": (
        "demos",
        "n8n-Demos mit Erklärfilm",
        "Abläufe für typische Aufgaben kleiner Betriebe. Sie laufen mit Beispieldaten; Mailversand und andere "
        "Dienste sind darin nachgestellt, damit jeder Ablauf ohne fremde Zugangsdaten vorführbar ist. Jeder Film "
        "zeigt einen echten Lauf im n8n-Editor, mit Fehlerweg und Freigabe.",
    ),
    "make": (
        "make",
        "Make-Szenarien",
        "Dieselben Aufgaben in Make gebaut. Der Aufbau mit Verzweigungen, Fehlerwegen und Freigaben ist echt; "
        "die einzelnen Schritte sind als Platzhalter angelegt, damit die Szenarien im kostenlosen Tarif laufen.",
    ),
}


def slug(text):
    return re.sub(r"[^0-9A-Za-zÄÖÜäöüß]+", "-", text).strip("-")


def diagram(entry):
    source = ROOT / entry["datei"]
    data = json.loads(source.read_text(encoding="utf-8"))
    nodes, edges = ablaufbild.from_make(data) if "flow" in data else ablaufbild.from_n8n(data)
    name = f"{slug(entry['name'])}.svg"
    svg, width = ablaufbild.render(nodes, edges)
    (WEB / "ablaufbilder" / name).write_text(svg, encoding="utf-8")
    return f"ablaufbilder/{name}", len(nodes), width


def card(entry):
    picture, count, width = diagram(entry)
    title = escape(entry["name"])
    wide = " breit" if width * MIN_SHARE > DESKTOP_CARD else ""
    image = (
        f'<p class="schieben{wide}">Seitlich schieben, um den ganzen Ablauf zu sehen</p>'
        f'<a class="bild" href="{picture}" target="_blank" rel="noopener">'
        f'<img src="{picture}" alt="Ablaufbild: {title}, {count} Schritte" style="min-width:{width * MIN_SHARE:.0f}px" '
        f'loading="lazy" decoding="async"></a>'
    )
    film = ""
    if entry["film"]:
        url = FILM_URL + escape(entry["film"])
        film = (
            f'<video controls preload="none" playsinline poster="{url}.jpg" '
            f'aria-label="Erklärfilm: {title}"><source src="{url}" type="video/mp4"></video>'
        )
        image = f"<details><summary>Ablaufbild ansehen</summary>{image}</details>"
    return (
        f'<article class="karte" id="{slug(entry["name"]).lower()}">'
        f"{film}<div class=\"karte-text\"><h3>{title}</h3>"
        f'<p class="ausloeser"><span>Auslöser</span> {escape(entry["ausloeser"])}</p>'
        f'<p>{escape(entry["text"])}</p>{image}'
        f'<p class="datei"><a href="{REPO_URL}/blob/main/{escape(entry["datei"])}">Ablaufdatei auf GitHub</a></p>'
        f"</div></article>"
    )


def section(key, entries):
    anchor, heading, intro = GROUPS[key]
    cards = "\n".join(card(e) for e in entries)
    layout = "liste" if key == "betrieb" else "raster"
    return (
        f'<section id="{anchor}" aria-labelledby="{anchor}-titel">'
        f'<div class="kopf"><h2 id="{anchor}-titel">{heading} <span>{len(entries)}</span></h2>'
        f"<p>{intro}</p></div><div class=\"{layout}\">{cards}</div></section>"
    )


RIVET = f"""<section id="rivet" aria-labelledby="rivet-titel">
<div class="kopf"><h2 id="rivet-titel">Rivet: KI-Agent für den Vertrieb</h2>
<p>Ein KI-Agent in n8n, gebaut im Kurs „AI201 Introduction to Agents“ der n8n Academy. Rivet beantwortet Fragen des
Vertriebsteams zu Kunden, Bestellungen, Lagerbestand und Produkten, bereitet Kundengespräche vor und prüft jeden Morgen
die wichtigsten Kunden auf offene Tickets. Bevor er etwas bei Kunden ändert, etwa eine Bestellung storniert oder Geld
erstattet, muss ein Mensch zustimmen. Diese Freigabe ist technisch am Werkzeug eingestellt, nicht nur als Satz in den
Anweisungen.</p></div>
<div class="rivet">
<figure><a href="bilder/rivet/02-aufbau.jpg" target="_blank" rel="noopener"><img src="bilder/rivet/02-aufbau.jpg" alt="Aufbau des Agenten Rivet im n8n-Editor" loading="lazy" decoding="async"></a><figcaption>Aufbau in n8n</figcaption></figure>
<figure><a href="bilder/rivet/01-call-brief.jpg" target="_blank" rel="noopener"><img src="bilder/rivet/01-call-brief.jpg" alt="Rivet bereitet ein Kundengespräch vor" loading="lazy" decoding="async"></a><figcaption>Gesprächsvorbereitung</figcaption></figure>
<figure><a href="bilder/rivet/04-freigabe-abfrage.jpg" target="_blank" rel="noopener"><img src="bilder/rivet/04-freigabe-abfrage.jpg" alt="Rivet fragt vor einer Erstattung um Erlaubnis" loading="lazy" decoding="async"></a><figcaption>Freigabe vor einer Erstattung</figcaption></figure>
</div>
<p class="datei"><a href="{REPO_URL}/tree/main/rivet">Rivet auf GitHub: Agent, reparierter Übungsagent und Beschreibung</a></p>
</section>"""


def page(entries):
    groups = {key: [e for e in entries if e["gruppe"] == key] for key in GROUPS}
    sections = "\n".join(section(key, items) for key, items in groups.items())
    total = sum(len(items) for items in groups.values())
    template = (ROOT / "werkzeuge" / "vorlage.html").read_text(encoding="utf-8")
    return (
        template.replace("{{ABSCHNITTE}}", sections + "\n" + RIVET)
        .replace("{{ANZAHL}}", str(total))
        .replace("{{BETRIEB}}", str(len(groups["betrieb"])))
        .replace("{{DEMOS}}", str(len(groups["demo"])))
        .replace("{{MAKE}}", str(len(groups["make"])))
        .replace("{{REPO}}", REPO_URL)
    )


def main():
    entries = json.loads((WEB / "inhalt.json").read_text(encoding="utf-8"))
    folder = WEB / "ablaufbilder"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.svg"):
        old.unlink()
    (WEB / "index.html").write_text(page(entries), encoding="utf-8")


if __name__ == "__main__":
    main()
