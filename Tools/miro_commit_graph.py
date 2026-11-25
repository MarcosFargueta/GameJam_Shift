"""
Genera el grafo de commits (estilo SourceGit) en formato Canvas Composer SVG
para el tablero de Miro SHIFT_WORK.

Uso:
    git fetch --all --prune
    python Tools/miro_commit_graph.py [--max 40] [--x 0] [--y 5660] > grafo.svg

Solo muestra lo que está subido a GitHub (refs/remotes/origin/*), que es
"lo que el equipo va subiendo". Cada commit se coloca en el carril de la
primera rama (main > dev > art > resto) en cuya cadena first-parent aparece.
"""

import argparse
import datetime
import subprocess
import sys
from xml.sax.saxutils import escape

PRIORITY = ["main", "dev", "art"]

# (relleno círculo, píldora clara, tinta oscura) de la paleta del tablero
COLORS = {
    "main": ("#2dc75c", "#adf0c7", "#067429"),
    "dev": ("#659df2", "#c6dcff", "#305bab"),
    "art": ("#8f7fee", "#dedaff", "#6631d7"),
}
OTHER = ("#fe9f4d", "#f8d3af", "#9b4a08")

# Orden de los carriles en pantalla (la asignación de commits usa PRIORITY)
DISPLAY = ["main", "art", "dev"]

ROW = 64
HEADER_Y = 236
PILLS_Y = 276       # cabeceras de rama encima de cada carril
ROWS_Y = 330
LANE_X0 = 112
LANE_W = 100
COL_MSG, COL_AUTHOR, COL_SHA, COL_DATE = 440, 2080, 2500, 2720
FRAME_W = 3200


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def remote_branches():
    out = git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin")
    heads = {}
    for line in out.splitlines():
        ref, sha = line.split()
        name = ref.split("/", 1)[1] if "/" in ref else ref
        if name == "HEAD" or ref == "origin":
            continue
        heads[name] = sha
    ordered = [b for b in PRIORITY if b in heads] + sorted(b for b in heads if b not in PRIORITY)
    return ordered, heads


def color(branch):
    return COLORS.get(branch, OTHER)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=40)
    ap.add_argument("--x", type=int, default=0)
    ap.add_argument("--y", type=int, default=5660)
    a = ap.parse_args()

    branches, heads = remote_branches()

    lane_of = {}
    for b in branches:
        for sha in git("rev-list", "--first-parent", f"origin/{b}").split():
            lane_of.setdefault(sha, b)

    fmt = "%H%x1f%P%x1f%an%x1f%ad%x1f%s"
    log = git("log", "--remotes=origin", "--topo-order", f"-n{a.max}",
              f"--format={fmt}", "--date=format:%d/%m %H:%M")
    commits = []
    for line in log.splitlines():
        sha, parents, author, date, subject = line.split("\x1f")
        commits.append(dict(sha=sha, parents=parents.split(), author=author,
                            date=date, subject=subject))
    index = {c["sha"]: i for i, c in enumerate(commits)}

    shown = [b for b in DISPLAY if b in branches] + [b for b in branches if b not in DISPLAY]
    lanes = shown + sorted({lane_of.get(c["sha"], "?") for c in commits} - set(branches))
    lane_x = {b: LANE_X0 + i * LANE_W for i, b in enumerate(lanes)}

    n = len(commits)
    frame_h = ROWS_Y + n * ROW + 64
    now = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    o = []
    w = o.append
    w('<svg xmlns="http://www.w3.org/2000/svg">')
    w(f'<g id="fgraph" transform="translate({a.x},{a.y})" data-frame="7. Historial de commits">')
    w(f'<rect data-type="frame" x="0" y="0" width="{FRAME_W}" height="{frame_h}" fill="#ffffff" data-title="7. Historial de commits" />')
    w('<textArea id="g_title" x="64" y="53" width="1600" fill="#1a1a1a" font-family="noto_sans" font-size="67" text-align="left" font-weight="bold">7. Historial de commits</textArea>')
    w(f'<textArea id="g_sub" x="64" y="150" width="3072" fill="#595959" font-family="noto_sans" font-size="22" text-align="left">Lo que el equipo ha subido a GitHub, del más nuevo al más antiguo. Actualizado el {escape(now)}. Para refrescarlo, pide a Claude: actualiza el grafo de commits.</textArea>')

    for label, x in (("RAMAS", 64), ("MENSAJE", COL_MSG), ("AUTOR", COL_AUTHOR), ("SHA", COL_SHA), ("FECHA", COL_DATE)):
        w(f'<textArea id="h_{label}" x="{x}" y="{HEADER_Y}" width="400" fill="#595959" font-family="noto_sans" font-size="18" text-align="left" font-weight="bold">{label}</textArea>')

    for i, c in enumerate(commits):
        top = ROWS_Y + i * ROW
        cy = top + ROW // 2
        if i % 2 == 0:
            w(f'<rect id="band{i}" x="32" y="{top}" width="{FRAME_W - 64}" height="{ROW}" rx="12" fill="#f7f7f7" stroke="none" />')
        lane = lane_of.get(c["sha"], "?")
        fill = color(lane)[0]
        w(f'<circle id="c{i}" cx="{lane_x[lane]}" cy="{cy}" r="14" fill="{fill}" stroke="none" />')

        x = COL_MSG
        subject = c["subject"] if len(c["subject"]) <= 110 else c["subject"][:107] + "..."
        w(f'<textArea id="s{i}" x="{x}" y="{top + 16}" width="{COL_AUTHOR - 40 - x}" fill="#1a1a1a" font-family="noto_sans" font-size="22" text-align="left">{escape(subject)}</textArea>')
        w(f'<textArea id="a{i}" x="{COL_AUTHOR}" y="{top + 16}" width="380" fill="#595959" font-family="noto_sans" font-size="22" text-align="left">{escape(c["author"])}</textArea>')
        w(f'<textArea id="h{i}" x="{COL_SHA}" y="{top + 16}" width="200" fill="#595959" font-family="noto_sans" font-size="22" text-align="left">{c["sha"][:7]}</textArea>')
        w(f'<textArea id="d{i}" x="{COL_DATE}" y="{top + 16}" width="400" fill="#595959" font-family="noto_sans" font-size="22" text-align="left">{escape(c["date"])}</textArea>')

    # Cabecera de cada rama encima de su carril, unida a su último commit
    for b in shown:
        _, light, dark = color(b)
        pw = 32 + 12 * len(b)
        w(f'<rect id="pill_{b}" x="{lane_x[b] - pw // 2}" y="{PILLS_Y}" width="{pw}" height="36" rx="18" fill="{light}" stroke="none" data-content="{escape(b)}" data-text-color="{dark}" data-font-family="noto_sans" data-font-size="18" data-font-weight="bold" />')
        if heads[b] in index:
            j = index[heads[b]]
            tlane = lane_of.get(heads[b], "?")
            if tlane == b:
                side, shape = "top", "straight"
            else:
                side, shape = ("right" if lane_x[tlane] < lane_x[b] else "left"), "elbowed"
            w(f'<line x1="{lane_x[b]}" y1="{PILLS_Y + 36}" x2="{lane_x[tlane]}" y2="{ROWS_Y + j * ROW + ROW // 2}" stroke="{dark}" stroke-width="3" data-start="pill_{b}" data-end="c{j}" data-start-side="bottom" data-end-side="{side}" data-shape="{shape}" />')

    for i, c in enumerate(commits):
        lane = lane_of.get(c["sha"], "?")
        for p in c["parents"]:
            if p not in index:
                continue
            j = index[p]
            plane = lane_of.get(p, "?")
            stroke = color(lane if lane != "main" else plane)[2]
            shape = "straight" if plane == lane else "elbowed"
            end_side = "top" if plane == lane else ("right" if lane_x[plane] < lane_x[lane] else "left")
            y1 = ROWS_Y + i * ROW + ROW // 2 + 14
            y2 = ROWS_Y + j * ROW + ROW // 2 - 14
            w(f'<line x1="{lane_x[lane]}" y1="{y1}" x2="{lane_x[plane]}" y2="{y2}" stroke="{stroke}" stroke-width="3" data-start="c{i}" data-end="c{j}" data-start-side="bottom" data-end-side="{end_side}" data-shape="{shape}" />')

    w("</g>")
    w("</svg>")
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(o))


if __name__ == "__main__":
    main()
