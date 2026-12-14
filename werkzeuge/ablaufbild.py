import json
import sys
from html import escape
from pathlib import Path

NODE_W = 210
NODE_H = 74
GAP_X = 56
GAP_Y = 30
PAD = 40
LINE_CHARS = 21
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"

COLORS = {
    "trigger": "#e6be7a",
    "ki": "#b59cf0",
    "daten": "#7fb3e8",
    "code": "#a8a39a",
    "freigabe": "#f0a35e",
    "mail": "#86c99a",
    "weiche": "#6fc7c0",
    "fehler": "#e07a6f",
    "unterablauf": "#c4a6d6",
    "web": "#8fc3d9",
    "schritt": "#a8a39a",
}

LABELS = {
    "trigger": "Auslöser",
    "ki": "KI",
    "daten": "Datenbank",
    "code": "Code",
    "freigabe": "Warten / Freigabe",
    "mail": "E-Mail",
    "weiche": "Verzweigung",
    "fehler": "Fehlerweg",
    "unterablauf": "Unterablauf",
    "web": "Webanfrage",
    "schritt": "Schritt",
}


def n8n_kind(node_type):
    t = node_type.lower()
    if "trigger" in t or t.endswith(".webhook") or "manualtrigger" in t:
        return "trigger"
    if "langchain" in t:
        return "ki"
    if "postgres" in t:
        return "daten"
    if t.endswith(".wait"):
        return "freigabe"
    if "email" in t or "smtp" in t:
        return "mail"
    if t.endswith((".if", ".switch")):
        return "weiche"
    if "stopanderror" in t:
        return "fehler"
    if "executeworkflow" in t:
        return "unterablauf"
    return "code"


def make_kind(module):
    if module.startswith("gateway:"):
        return "trigger"
    if module == "builtin:BasicRouter":
        return "weiche"
    if module == "builtin:Resume":
        return "fehler"
    if module.startswith("http:"):
        return "web"
    return "schritt"


def wrap(text):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if len(candidate) > LINE_CHARS and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    if len(lines) > 2:
        lines = [lines[0], " ".join(lines[1:])[: LINE_CHARS - 1] + "…"]
    return lines


def from_n8n(workflow):
    nodes = {
        n["name"]: (n["position"][0], n["position"][1], n8n_kind(n["type"]))
        for n in workflow["nodes"]
        if n["type"] != "n8n-nodes-base.stickyNote"
    }
    edges = []
    for source, outputs in workflow["connections"].items():
        for kind, groups in outputs.items():
            for group in groups:
                for target in group or []:
                    if source in nodes and target["node"] in nodes:
                        edges.append((source, target["node"], kind != "main"))
    return nodes, edges


def from_make(blueprint):
    nodes, edges = {}, []

    def walk(flow, previous):
        for module in flow:
            name = module["metadata"]["designer"]["name"]
            x, y = module["metadata"]["designer"]["x"], module["metadata"]["designer"]["y"]
            nodes[name] = (x, y, make_kind(module["module"]))
            if previous:
                edges.append((previous, name, False))
            error_previous = name
            for handler in module.get("onerror", []):
                h = handler["metadata"]["designer"]
                nodes[h["name"]] = (h["x"], h["y"], "fehler")
                edges.append((error_previous, h["name"], True))
                error_previous = h["name"]
            for route in module.get("routes", []):
                walk(route["flow"], name)
            previous = name

    walk(blueprint["flow"], None)
    return nodes, edges


def render(nodes, edges):
    xs = [x for x, _, _ in nodes.values()]
    ys = [y for _, y, _ in nodes.values()]
    min_x, min_y = min(xs), min(ys)
    points = list(nodes.values())
    dx = [abs(a[0] - b[0]) for a in points for b in points if a[0] != b[0] and abs(a[1] - b[1]) < NODE_H]
    dy = [abs(a[1] - b[1]) for a in points for b in points if a[1] != b[1] and abs(a[0] - b[0]) < NODE_W]
    scale_x = (NODE_W + GAP_X) / min(dx) if dx else 1.0
    scale_y = (NODE_H + GAP_Y) / min(dy) if dy else 1.0
    place = {
        name: ((x - min_x) * scale_x + PAD, (y - min_y) * scale_y + PAD, kind)
        for name, (x, y, kind) in nodes.items()
    }
    width = max(x for x, _, _ in place.values()) + NODE_W + PAD
    height = max(y for _, y, _ in place.values()) + NODE_H + PAD
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'font-family="{FONT}" role="img">',
        '<defs><marker id="pfeil" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a97b8"/></marker></defs>',
        '<rect width="100%" height="100%" rx="14" fill="#0a1430"/>',
    ]
    for source, target, dashed in edges:
        x1, y1, _ = place[source]
        x2, y2, _ = place[target]
        if x2 >= x1 + NODE_W + 20:
            sx, sy, tx, ty = x1 + NODE_W, y1 + NODE_H / 2, x2, y2 + NODE_H / 2
            bend = max(30, (tx - sx) / 2)
            path = f"M{sx:.0f},{sy:.0f} C{sx + bend:.0f},{sy:.0f} {tx - bend:.0f},{ty:.0f} {tx:.0f},{ty:.0f}"
        else:
            down = y2 > y1
            sx, sy = x1 + NODE_W / 2, y1 + (NODE_H if down else 0)
            tx, ty = x2 + NODE_W / 2, y2 + (0 if down else NODE_H)
            lift = 40 if down else -40
            path = f"M{sx:.0f},{sy:.0f} C{sx:.0f},{sy + lift:.0f} {tx:.0f},{ty - lift:.0f} {tx:.0f},{ty:.0f}"
        style = ' stroke-dasharray="6 5"' if dashed else ""
        parts.append(f'<path d="{path}" fill="none" stroke="#5a6a92" stroke-width="2"{style} marker-end="url(#pfeil)"/>')
    for name, (x, y, kind) in place.items():
        color = COLORS[kind]
        parts.append(f'<g transform="translate({x:.0f},{y:.0f})">')
        parts.append(f'<rect width="{NODE_W}" height="{NODE_H}" rx="10" fill="#0f1d42" stroke="{color}" stroke-width="1.5"/>')
        parts.append(f'<rect width="6" height="{NODE_H}" rx="3" fill="{color}"/>')
        parts.append(f'<text x="18" y="21" font-size="12" font-weight="600" fill="{color}" letter-spacing=".05em">{escape(LABELS[kind].upper())}</text>')
        for i, line in enumerate(wrap(name)):
            parts.append(f'<text x="18" y="{43 + i * 19}" font-size="16.5" fill="#f4efe6">{escape(line)}</text>')
        parts.append("</g>")
    parts.append("</svg>")
    return "\n".join(parts), width


def main(source, target):
    data = json.loads(Path(source).read_text(encoding="utf-8"))
    nodes, edges = from_make(data) if "flow" in data else from_n8n(data)
    Path(target).write_text(render(nodes, edges)[0], encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Aufruf: python3 ablaufbild.py <ablauf.json> <bild.svg>")
    main(sys.argv[1], sys.argv[2])
