"""Build every end-to-end flow view from the data in flows/data/.

    python3 flows/tools/build_flows.py          # write all generated files
    python3 flows/tools/build_flows.py --check  # validate data, fail if a generated file is stale

Generated, never edit by hand:
    flows/README.md                   index of all 65 flows
    flows/use-cases/NN-ucK-*.md       one page per use case
    flows/svg/NN-ucK.svg              one swimlane per use case
    flows/svg/horizon-map.svg         every flight-timed flow on one time axis
    flows/app/flows-data.js           the data for the interactive page (works from file://)

Standard library only, so it runs anywhere Python 3.10+ runs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flow_schema import load_all  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FLOWS = ROOT / "flows"
DOCS = ROOT / "docs"

LOB_COLOURS = {
    1: "#1a73e8", 2: "#12857a", 3: "#5b6b7a", 4: "#e37400", 5: "#7b3fe4", 6: "#a1572a",
    7: "#188038", 8: "#d93025", 9: "#c2185b", 10: "#546e7a", 11: "#0097a7", 12: "#b8860b",
    13: "#3949ab",
}
# The time scale shared by the horizon map and the interactive page: equal spacing between ticks.
TICKS = [
    (-788400, "T-18m"), (-525600, "T-12m"), (-475200, "T-330d"), (-129600, "T-90d"),
    (-43200, "T-30d"), (-10080, "T-7d"), (-4320, "T-72h"), (-1440, "T-24h"), (-360, "T-6h"),
    (-180, "T-3h"), (-120, "T-120m"), (-60, "T-60m"), (-45, "T-45m"), (-15, "T-15m"),
    (0, "Off-block"), (420, "Arrival"), (1440, "T+24h"), (10080, "T+7d"), (43200, "T+30d"),
    (129600, "T+90d"), (259200, "T+180d"),
]
WORKLOAD_LINKS = {
    "delay": ("Delay service", "../../infrastructure/labs/lab-3-stream-and-score.md"),
    "noshow": ("No-show batch job", "../../infrastructure/labs/lab-2-train-gate-register.md"),
    "agent": ("Virtual agent and claim triage", "../../infrastructure/labs/lab-5-genai-agent.md"),
    "optimiser": ("Recovery optimiser", "../../infrastructure/labs/lab-4-recovery-optimiser.md"),
}
TIER_NAMES = {
    1: "Tier 1: flight safety, human always decides",
    2: "Tier 2: people decisions or EU AI Act high-risk",
    3: "Tier 3: customer-facing",
    4: "Tier 4: internal",
}
COSTLIER_TEXT = {
    "false_positive": "False positive is costlier",
    "false_negative": "False negative is costlier",
    "balanced": "Both errors cost about the same",
}
FONT = "Segoe UI, Inter, Roboto, Helvetica, Arial, sans-serif"

# Colour key, the same as the rest of the repo.
GREY = ("#f1f3f4", "#5f6368", "#202124")
BLUE = ("#e8f0fe", "#1a73e8", "#0b1f3a")
RED = ("#fce8e6", "#c5221f", "#3c0a07")
GREEN = ("#e6f4ea", "#137333", "#0b2e14")
AMBER = ("#fef7e0", "#b06000", "#3b2500")


def slugify(text: str) -> str:
    """GitHub's heading anchor rule, close enough for our headings."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s", "-", text)


def doc_anchors() -> dict[str, str]:
    """Map 'NN-ucK' to the docs page link with the heading anchor for that use case."""
    out = {}
    for page in sorted(DOCS.glob("[01][0-9]-*.md")):
        number = int(page.name[:2])
        if number > 13:
            continue
        for line in page.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^### (UC([1-5])\..*)$", line)
            if m:
                out[f"{number:02d}-uc{m.group(2)}"] = f"../../docs/{page.name}#{slugify(m.group(1))}"
    return out


def page_name(uc: dict) -> str:
    return f"{uc['id']}-{slugify(uc['name'].replace('/', ' '))[:60].strip('-')}.md"


def wrap(text: str, width_px: float, size: float = 12.0) -> list[str]:
    """Greedy word wrap using an average glyph width; good enough for sans-serif labels."""
    per_char = size * 0.53
    limit = max(8, int(width_px / per_char))
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if len(candidate) <= limit:
            current = candidate
        else:
            if current:
                lines.append(current)
            while len(word) > limit:
                lines.append(word[: limit - 1] + "-")
                word = word[limit - 1:]
            current = word
    if current:
        lines.append(current)
    return lines or [""]


class Svg:
    def __init__(self) -> None:
        self.parts: list[str] = []

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill, stroke="none", rx=8, sw=1.2, extra="") -> None:
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def text(self, x, y, s, size=12, colour="#202124", weight="400", anchor="start", extra="") -> None:
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{colour}" '
                 f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')

    def lines(self, x, y, lines, size=12, colour="#202124", weight="400", lh=None, anchor="start") -> float:
        lh = lh or size * 1.35
        for i, line in enumerate(lines):
            self.text(x, y + i * lh, line, size, colour, weight, anchor)
        return len(lines) * lh


# ---------------------------------------------------------------- swimlane SVG per use case

LABEL_W = 156
COL_W = 236
PAD = 24
GAP = 14


def _bullets(items: list[str], width: float, size: float = 11.5) -> list[tuple[str, bool]]:
    """Return (line, is_first_line_of_item) pairs."""
    out = []
    for item in items:
        for i, line in enumerate(wrap(item, width - 14, size)):
            out.append((line, i == 0))
    return out


def swimlane_svg(lob: dict, uc: dict) -> str:
    stages = uc["stages"]
    n = len(stages)
    colour = LOB_COLOURS[lob["number"]]
    width = PAD * 2 + LABEL_W + n * COL_W
    inner = COL_W - GAP
    s = Svg()
    y = PAD

    # Header
    s.rect(PAD, y, 6, 52, colour, rx=3)
    s.text(PAD + 16, y + 20, f"{lob['short'].upper()} · {uc['uc']}", 12, colour, "700",
           extra='letter-spacing="1.2"')
    s.text(PAD + 16, y + 46, uc["name"], 24, "#202124", "700")
    chips = [uc["maturity"], f"Wave {uc['wave']}", TIER_NAMES[uc["risk_tier"]].split(":")[0],
             "Flight timeline" if uc["anchor"] != "business" else "Business clock"]
    if uc.get("workload"):
        chips.append("Built in this repo")
    cx = width - PAD
    for chip in reversed(chips):
        w = len(chip) * 6.6 + 22
        cx -= w
        s.rect(cx, y + 6, w, 24, "#ffffff", "#dadce0", rx=12)
        s.text(cx + w / 2, y + 22, chip, 11.5, "#3c4043", "600", "middle")
        cx -= 8
    y += 64
    summary = wrap(uc["summary"], width - 2 * PAD - 16, 13)
    y += s.lines(PAD + 16, y + 12, summary, 13, "#3c4043") + 6

    # Trigger and owner strip
    trig = wrap("Trigger: " + uc["trigger"], (width - 2 * PAD) * 0.62 - 24, 12)
    owner = wrap("Decision owner: " + uc["decision_owner"], (width - 2 * PAD) * 0.38 - 24, 12)
    h = max(len(trig), len(owner)) * 16 + 18
    s.rect(PAD, y, (width - 2 * PAD) * 0.62 - 8, h, GREY[0], GREY[1])
    s.lines(PAD + 12, y + 20, trig, 12, GREY[2])
    ox = PAD + (width - 2 * PAD) * 0.62
    s.rect(ox, y, (width - 2 * PAD) * 0.38, h, RED[0], RED[1])
    s.lines(ox + 12, y + 20, owner, 12, RED[2])
    y += h + 18

    # Timeline row
    col_x = [PAD + LABEL_W + i * COL_W for i in range(n)]
    ty = y + 22
    s.add(f'<line x1="{col_x[0] + inner / 2:.1f}" y1="{ty}" x2="{col_x[-1] + inner / 2:.1f}" y2="{ty}" '
          f'stroke="{colour}" stroke-width="3" stroke-dasharray="2 6" stroke-linecap="round"/>')
    s.text(PAD, ty - 2, "Time horizon", 12, "#5f6368", "700")
    s.text(PAD, ty + 14, "anchor: " + uc["anchor"], 11, "#80868b")
    for i, st in enumerate(stages):
        cxm = col_x[i] + inner / 2
        s.add(f'<circle cx="{cxm:.1f}" cy="{ty}" r="9" fill="#ffffff" stroke="{colour}" stroke-width="3"/>')
        s.add(f'<circle cx="{cxm:.1f}" cy="{ty}" r="4" fill="{colour}"/>')
        s.text(cxm, ty - 16, f"{i + 1:02d} · {st['milestone']}", 12.5, "#202124", "700", "middle")
        s.text(cxm, ty + 26, st["horizon"], 12, colour, "600", "middle")
    y = ty + 44

    lanes = [
        ("Who acts", "actor and event", "who"),
        ("Systems", "read or written", "systems"),
        ("Data in", "arrives by now", "data"),
        ("Features", "known now / not yet", "features"),
        ("Model", "target at this horizon", "model"),
        ("Decision gate", "what the score changes", "gate"),
        ("Writes back", "into operations", "writes"),
    ]

    def lane_content(kind: str, st: dict) -> tuple[float, callable]:
        """Return (height, draw(x, y, h)) for one cell."""
        if kind == "who":
            a = wrap(st["actor"], inner - 24, 12.5)
            e = wrap(st["event"], inner - 24, 12)
            hh = len(a) * 17 + len(e) * 16 + 22

            def draw(x, y0, hgt):
                s.rect(x, y0, inner, hgt, GREY[0], GREY[1])
                s.rect(x, y0, 4, hgt, colour, rx=2)
                yy = y0 + 18 + s.lines(x + 14, y0 + 18, a, 12.5, GREY[2], "700", 17)
                s.lines(x + 14, yy, e, 12, "#3c4043", lh=16)
            return hh, draw
        if kind == "systems":
            rows = []
            for name in st["systems"]:
                rows.append(wrap(name, inner - 30, 11.5)[:2])
            hh = sum(len(r) * 14 + 12 for r in rows) + 4

            def draw(x, y0, hgt):
                yy = y0
                for r in rows:
                    bh = len(r) * 14 + 8
                    s.rect(x, yy, inner, bh, "#ffffff", "#9aa0a6", rx=bh / 2 if len(r) == 1 else 8)
                    s.lines(x + 14, yy + 15, r, 11.5, "#3c4043", "600", 14)
                    yy += bh + 4
            return hh, draw
        if kind == "data":
            bl = _bullets(st["data_in"], inner - 16)
            hh = len(bl) * 15 + 18

            def draw(x, y0, hgt):
                s.rect(x, y0, inner, hgt, AMBER[0], AMBER[1])
                for j, (line, first) in enumerate(bl):
                    if first:
                        s.add(f'<circle cx="{x + 12:.1f}" cy="{y0 + 15 + j * 15:.1f}" r="2.4" fill="{AMBER[1]}"/>')
                    s.text(x + 20, y0 + 19 + j * 15, line, 11.5, AMBER[2])
            return hh, draw
        if kind == "features":
            known = _bullets(st["features_known"], inner - 16)
            nyk = _bullets(st["not_yet_known"], inner - 16) if st["not_yet_known"] else []
            hh = 22 + len(known) * 15 + (22 + len(nyk) * 15 if nyk else 0) + 10

            def draw(x, y0, hgt):
                s.rect(x, y0, inner, hgt, "#ffffff", "#dadce0")
                s.text(x + 10, y0 + 16, "KNOWN AT THIS HORIZON", 9.5, GREEN[1], "700", extra='letter-spacing="0.6"')
                for j, (line, first) in enumerate(known):
                    if first:
                        s.text(x + 10, y0 + 33 + j * 15, "✓", 11, GREEN[1], "700")
                    s.text(x + 24, y0 + 33 + j * 15, line, 11.5, "#202124")
                if nyk:
                    yy = y0 + 22 + len(known) * 15 + 8
                    s.add(f'<line x1="{x + 10:.1f}" y1="{yy:.1f}" x2="{x + inner - 10:.1f}" y2="{yy:.1f}" stroke="#e8eaed"/>')
                    s.text(x + 10, yy + 15, "NOT YET KNOWN · LEAKAGE IF USED", 9.5, RED[1], "700", extra='letter-spacing="0.6"')
                    for j, (line, first) in enumerate(nyk):
                        if first:
                            s.text(x + 10, yy + 32 + j * 15, "✗", 11, RED[1], "700")
                        s.text(x + 24, yy + 32 + j * 15, line, 11.5, "#5f6368")
            return hh, draw
        if kind == "model":
            m = st.get("model")
            if not m:
                t = wrap("No model at this step: a rule, a review or a person decides.", inner - 24, 11.5)
                hh = len(t) * 15 + 20

                def draw(x, y0, hgt):
                    s.rect(x, y0, inner, hgt, "#ffffff", "#bdc1c6", extra='stroke-dasharray="4 4"')
                    s.lines(x + 12, y0 + 19, t, 11.5, "#80868b", lh=15)
                return hh, draw
            tg = wrap(m["target"], inner - 24, 12.5)
            tc = wrap(m["technique"], inner - 24, 11.5)
            sc = wrap(m["score"], inner - 36, 11.5)
            hh = 22 + len(tg) * 17 + 6 + len(tc) * 15 + 10 + len(sc) * 15 + 16

            def draw(x, y0, hgt):
                s.rect(x, y0, inner, hgt, BLUE[0], BLUE[1], sw=1.6)
                s.text(x + 12, y0 + 16, "PREDICTS", 9.5, BLUE[1], "700", extra='letter-spacing="0.6"')
                yy = y0 + 33 + s.lines(x + 12, y0 + 33, tg, 12.5, BLUE[2], "700", 17)
                yy += s.lines(x + 12, yy, tc, 11.5, "#174ea6", lh=15) + 2
                bh = len(sc) * 15 + 10
                s.rect(x + 8, yy - 8, inner - 16, bh, "#ffffff", "#aecbfa", rx=6)
                s.lines(x + 18, yy + 6, sc, 11.5, BLUE[2], "600", 15)
            return hh, draw
        if kind == "gate":
            q = wrap(st["gate"]["question"], inner - 96, 12)
            p = wrap(st["gate"]["pass"], inner - 40, 11.5)
            f = wrap(st["gate"]["fail"], inner - 40, 11.5)
            dh = max(54, len(q) * 16 + 30)
            ph = len(p) * 15 + 12
            fh_ = len(f) * 15 + 12
            hh = dh + 10 + ph + 6 + fh_

            def draw(x, y0, hgt):
                mx = x + inner / 2
                pts = f"{mx:.1f},{y0:.1f} {x + inner - 6:.1f},{y0 + dh / 2:.1f} {mx:.1f},{y0 + dh:.1f} {x + 6:.1f},{y0 + dh / 2:.1f}"
                s.add(f'<polygon points="{pts}" fill="{RED[0]}" stroke="{RED[1]}" stroke-width="1.6"/>')
                s.lines(mx, y0 + dh / 2 - (len(q) - 1) * 8 + 4, q, 12, RED[2], "700", 16, "middle")
                by = y0 + dh + 10
                s.add(f'<line x1="{mx:.1f}" y1="{y0 + dh:.1f}" x2="{mx:.1f}" y2="{by:.1f}" stroke="#9aa0a6" stroke-width="1.4"/>')
                s.rect(x, by, inner, ph, GREEN[0], GREEN[1], rx=6)
                s.text(x + 10, by + 17, "✓", 12, GREEN[1], "700")
                s.lines(x + 26, by + 17, p, 11.5, GREEN[2], "600", 15)
                fy = by + ph + 6
                s.rect(x, fy, inner, fh_, RED[0], RED[1], rx=6)
                s.text(x + 10, fy + 17, "✗", 12, RED[1], "700")
                s.lines(x + 26, fy + 17, f, 11.5, RED[2], "600", 15)
            return hh, draw
        # writes back
        rows = [wrap(w, inner - 24, 11.5) for w in st["writes_back"]]
        hh = sum(len(r) * 15 + 14 for r in rows) + 4

        def draw(x, y0, hgt):
            yy = y0
            for r in rows:
                bh = len(r) * 15 + 10
                s.rect(x, yy, inner, bh, GREEN[0], GREEN[1], rx=6)
                s.lines(x + 12, yy + 17, r, 11.5, GREEN[2], "600", 15)
                yy += bh + 4
        return hh, draw

    for li, (title, hint, kind) in enumerate(lanes):
        cells = [lane_content(kind, st) for st in stages]
        lane_h = max(c[0] for c in cells) + 20
        band = "#fafbfc" if li % 2 == 0 else "#ffffff"
        s.rect(PAD, y, width - 2 * PAD, lane_h, band, rx=0)
        s.add(f'<line x1="{PAD}" y1="{y:.1f}" x2="{width - PAD}" y2="{y:.1f}" stroke="#eceff1"/>')
        s.text(PAD + 10, y + 24, title, 13, "#202124", "700")
        s.text(PAD + 10, y + 41, hint, 11, "#80868b")
        for i, (hgt, draw) in enumerate(cells):
            draw(col_x[i], y + 10, hgt if kind not in ("who", "data", "features") else lane_h - 20)
        y += lane_h
    # stage-to-stage arrows on the gate lane are implied by the timeline; draw a frame
    y += 18

    # Footer: KPIs, cost of a wrong decision, human in the loop and fallback
    fw = (width - 2 * PAD - 2 * 16) / 3
    fx = [PAD, PAD + fw + 16, PAD + 2 * (fw + 16)]
    kpi_rows = [(k["name"], wrap(k["example"], fw - 28, 11.5)) for k in uc["kpis"]]
    kpi_h = 34 + sum(18 + len(r) * 15 + 8 for _, r in kpi_rows)
    wd = uc["wrong_decision"]
    fp = wrap(wd["false_positive"], fw - 28, 11.5)
    fn = wrap(wd["false_negative"], fw - 28, 11.5)
    tr = wrap(wd["threshold_rule"], fw - 28, 11.5)
    wd_h = 64 + 18 + len(fp) * 15 + 10 + 18 + len(fn) * 15 + 10 + 18 + len(tr) * 15 + 12
    hl = wrap(uc["human_in_loop"], fw - 28, 11.5)
    fb = wrap(uc["fallback"], fw - 28, 11.5)
    hf_h = 34 + 18 + len(hl) * 15 + 10 + 18 + len(fb) * 15 + 12
    fh = max(kpi_h, wd_h, hf_h)

    s.rect(fx[0], y, fw, fh, GREEN[0], GREEN[1])
    s.text(fx[0] + 14, y + 24, "KPIs THAT MOVE", 11, GREEN[1], "700", extra='letter-spacing="0.8"')
    yy = y + 46
    for name, rows in kpi_rows:
        s.text(fx[0] + 14, yy, name, 13, GREEN[2], "700")
        yy += 16 + s.lines(fx[0] + 14, yy + 16, rows, 11.5, "#1e4620", lh=15) + 8

    s.rect(fx[1], y, fw, fh, RED[0], RED[1])
    s.text(fx[1] + 14, y + 24, "COST OF A WRONG DECISION", 11, RED[1], "700", extra='letter-spacing="0.8"')
    badge = COSTLIER_TEXT[wd["costlier"]]
    bw = len(badge) * 6.4 + 20
    s.rect(fx[1] + 14, y + 34, bw, 22, RED[1], rx=11)
    s.text(fx[1] + 14 + bw / 2, y + 49, badge, 11, "#ffffff", "700", "middle")
    yy = y + 76
    for label, rows in (("False positive", fp), ("False negative", fn), ("Threshold rule", tr)):
        s.text(fx[1] + 14, yy, label, 12.5, RED[2], "700")
        yy += 16 + s.lines(fx[1] + 14, yy + 16, rows, 11.5, "#5c1a14", lh=15) + 10

    s.rect(fx[2], y, fw, fh, GREY[0], GREY[1])
    s.text(fx[2] + 14, y + 24, "HUMAN IN THE LOOP AND FALLBACK", 11, GREY[1], "700", extra='letter-spacing="0.8"')
    yy = y + 46
    for label, rows in (("Human in the loop", hl), ("Fallback", fb)):
        s.text(fx[2] + 14, yy, label, 12.5, GREY[2], "700")
        yy += 16 + s.lines(fx[2] + 14, yy + 16, rows, 11.5, "#3c4043", lh=15) + 10
    y += fh + 16
    s.text(PAD, y + 8, "Sandline Air is fictional. Numbers are illustrative. Generated from flows/data by flows/tools/build_flows.py.", 11, "#80868b")
    height = y + 24

    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:.0f}" width="{width}" '
        f'height="{height:.0f}" font-family="{FONT}" role="img" aria-labelledby="t{uc["id"]}">'
        f'<title id="t{uc["id"]}">{escape(uc["id"] + " " + uc["name"] + ": end-to-end flow")}</title>'
        f'<rect width="{width}" height="{height:.0f}" rx="14" fill="#ffffff"/>'
    )
    return head + "".join(s.parts) + "</svg>\n"


# ---------------------------------------------------------------- horizon map SVG

def scale_x(minutes: float, x0: float, x1: float) -> float:
    ticks = [t for t, _ in TICKS]
    step = (x1 - x0) / (len(ticks) - 1)
    if minutes <= ticks[0]:
        return x0
    if minutes >= ticks[-1]:
        return x1
    for i in range(len(ticks) - 1):
        a, b = ticks[i], ticks[i + 1]
        if a <= minutes <= b:
            return x0 + step * (i + (minutes - a) / (b - a))
    return x1


def horizon_map_svg(lobs: list[dict]) -> str:
    rows = [(lob, uc) for lob in lobs for uc in lob["use_cases"] if uc["anchor"] != "business"]
    width, label_w, pad, row_h = 1480, 330, 24, 24
    x0, x1 = pad + label_w, width - pad - 10
    top = 136
    height = top + len(rows) * row_h + len({l["lob"]["number"] for l, _ in rows}) * 8 + 70
    s = Svg()
    s.text(pad, 40, "Where every flight-timed AI decision sits, from a season ahead to after arrival", 22, "#202124", "700")
    s.text(pad, 64, "One row per use case, one bar per stage. Solid bar: a model scores at that horizon. Hollow bar: a rule, review or person decides.", 13, "#5f6368")
    # tick grid
    for t, label in TICKS:
        x = scale_x(t, x0, x1)
        strong = t in (0, -1440, -45)
        s.add(f'<line x1="{x:.1f}" y1="{top - 14}" x2="{x:.1f}" y2="{height - 50}" stroke="{"#9aa0a6" if strong else "#eceff1"}" stroke-width="{1.4 if strong else 1}"/>')
        s.add(f'<text x="{x:.1f}" y="{top - 22}" font-size="11" fill="#5f6368" font-weight="{"700" if strong else "500"}" text-anchor="end" transform="rotate(-35 {x:.1f} {top - 22})">{escape(label)}</text>')
    y = top
    last = None
    for lob, uc in rows:
        n = lob["lob"]["number"]
        colour = LOB_COLOURS[n]
        if n != last:
            if last is not None:
                y += 8
            last = n
        if (rows.index((lob, uc)) % 2) == 0:
            s.rect(pad, y, width - 2 * pad, row_h, "#fafbfc", rx=0)
        s.add(f'<circle cx="{pad + 8}" cy="{y + row_h / 2:.1f}" r="5" fill="{colour}"/>')
        label = f"{uc['id'].upper().replace('-', ' ')}  {uc['name']}"
        if len(label) > 52:
            label = label[:51] + "…"
        s.text(pad + 20, y + row_h / 2 + 4, label, 12, "#202124", "500")
        for st in uc["stages"]:
            a, b = st["window_min"]
            xa, xb = scale_x(a, x0, x1), scale_x(b, x0, x1)
            xa += 1.5
            w = max(xb - xa - 1.5, 6)
            if st.get("model"):
                s.rect(xa, y + 5, w, row_h - 10, colour, rx=4, extra='fill-opacity="0.85"')
            else:
                s.rect(xa, y + 5, w, row_h - 10, "#ffffff", colour, rx=4, sw=1.4)
            s.add(f'<title>{escape(uc["id"] + " · " + st["milestone"] + " · " + st["horizon"])}</title>')
        y += row_h
    s.text(pad, height - 24, "Business-clock flows (finance close, HR, data office and others) are not tied to one flight, so they are listed in the index instead. Sandline Air is fictional.", 11.5, "#80868b")
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'font-family="{FONT}" role="img" aria-label="Horizon map of flight-timed AI use cases">'
            f'<rect width="{width}" height="{height}" rx="14" fill="#ffffff"/>')
    return head + "".join(s.parts) + "</svg>\n"


# ---------------------------------------------------------------- Markdown

def lower_first(text: str) -> str:
    """Lower-case the first letter unless the word is an acronym (PNR, LLM, OCR)."""
    if len(text) > 1 and text[0].isupper() and not text[1].isupper():
        return text[0].lower() + text[1:]
    return text


def md_escape(text: str) -> str:
    return text.replace("|", "\\|")


def use_case_md(lob: dict, uc: dict, anchors: dict[str, str], by_id: dict[str, tuple[dict, dict]]) -> str:
    out = []
    num = lob["number"]
    out.append(f"# {num:02d} · {uc['uc']} {uc['name']}\n")
    out.append(f"[Flows index](../README.md) · [{lob['short']} page]({anchors.get(uc['id'], '../../' + lob['doc'])}) · "
               f"[Interactive explorer](../index.html#{uc['id']})\n")
    out.append(f"> {uc['summary']}\n")
    out.append(f"![End-to-end swimlane for {uc['name']}](../svg/{uc['id']}.svg)\n")
    out.append("## The template\n")
    out.append("| Question | Answer |\n|---|---|")
    out.append(f"| What starts it | {md_escape(uc['trigger'])} |")
    out.append(f"| Who owns the decision | {md_escape(uc['decision_owner'])} |")
    out.append(f"| Who else acts | {'<br>'.join(md_escape(a) for a in uc['actors'])} |")
    out.append(f"| Systems touched | {', '.join(md_escape(x) for x in uc['systems'])} |")
    out.append(f"| Technique | {md_escape(uc['technique'])} |")
    out.append(f"| Maturity, wave, risk | {uc['maturity']}, Wave {uc['wave']}, {TIER_NAMES[uc['risk_tier']]} |")
    out.append(f"| Clock | {'Minutes from scheduled departure' if uc['anchor'] == 'departure' else ('Minutes from scheduled arrival' if uc['anchor'] == 'arrival' else 'Business clock, not tied to one flight')} |")
    if uc.get("workload"):
        name, link = WORKLOAD_LINKS[uc["workload"]]
        out.append(f"| Runs in this repo | [{name}]({link}) in the [infrastructure](../../infrastructure/README.md) platform |")
    out.append("")
    out.append("## Horizon ladder: one target per horizon\n")
    out.append("Each horizon predicts something different with what is known at that moment. Training a horizon on a "
               "feature from its *not yet known* column is target leakage: great offline scores, useless in production.\n")
    out.append("| # | Horizon | Predicts | Known at this horizon | Not yet known |\n|---|---|---|---|---|")
    for i, st in enumerate(uc["stages"], 1):
        target = md_escape(st["model"]["target"]) if st.get("model") else "*No model: rule, review or person*"
        known = "<br>".join(md_escape(f) for f in st["features_known"])
        nyk = "<br>".join(md_escape(f) for f in st["not_yet_known"]) or "·"
        out.append(f"| {i} | **{md_escape(st['milestone'])}**<br>{md_escape(st['horizon'])} | {target} | {known} | {nyk} |")
    out.append("")
    out.append("## Stage by stage\n")
    for i, st in enumerate(uc["stages"], 1):
        out.append(f"### {i}. {st['milestone']} ({st['horizon']})\n")
        out.append(f"- **Who and what:** {st['actor']}: {lower_first(st['event'])}.")
        out.append(f"- **Systems:** {', '.join(st['systems'])}.")
        out.append(f"- **Data in:** {'; '.join(st['data_in'])}.")
        if st.get("model"):
            m = st["model"]
            out.append(f"- **Model:** predicts *{m['target']}* with {lower_first(m['technique'])}. Output: {m['score']}.")
        else:
            out.append("- **Model:** none at this step.")
        g = st["gate"]
        out.append(f"- **Decision gate:** {g['question']} ✓ {g['pass']} · ✗ {g['fail']}")
        out.append(f"- **Writes back:** {'; '.join(st['writes_back'])}.\n")
    out.append("## Human in the loop and fallback\n")
    out.append(f"- **Human in the loop:** {uc['human_in_loop']}")
    out.append(f"- **Fallback:** {uc['fallback']}\n")
    out.append("## KPIs that move\n")
    for k in uc["kpis"]:
        out.append(f"- **{k['name']}:** {k['example']}")
    out.append("")
    wd = uc["wrong_decision"]
    out.append("## Cost of a wrong decision\n")
    out.append(f"**{COSTLIER_TEXT[wd['costlier']]}.**\n")
    out.append(f"- **False positive:** {wd['false_positive']}")
    out.append(f"- **False negative:** {wd['false_negative']}")
    out.append(f"- **Threshold rule:** {wd['threshold_rule']}\n")
    out.append("## Guard rails\n")
    for g in uc["guardrails"]:
        out.append(f"- {g}")
    out.append("")
    if uc["links_to"]:
        out.append("## Connected flows\n")
        for link in uc["links_to"]:
            l2, u2 = by_id[link]
            out.append(f"- [{l2['lob']['short']} {u2['uc']}: {u2['name']}]({page_name(u2)})")
        out.append("")
    out.append("---")
    out.append("*Generated from [`flows/data`](../data/) by [`build_flows.py`](../tools/build_flows.py). "
               "Sandline Air is fictional; every number is illustrative.*\n")
    return "\n".join(out)


def index_md(lobs: list[dict]) -> str:
    total = sum(len(l["use_cases"]) for l in lobs)
    stages = sum(len(u["stages"]) for l in lobs for u in l["use_cases"])
    models = sum(1 for l in lobs for u in l["use_cases"] for s in u["stages"] if s.get("model"))
    timed = sum(1 for l in lobs for u in l["use_cases"] if u["anchor"] != "business")
    out = [
        "# End-to-end flows for all 65 use cases\n",
        "[Index](../README.md) · [Interactive explorer](index.html) · [Data format](SCHEMA.md)\n",
        "Every use case in the map, drawn from trigger to decision to the KPI it moves, with one template so any two "
        "can be compared. The airline is **Sandline Air**, a fictional network carrier with one Gulf hub, and every "
        "number is **illustrative**.\n",
        f"**{total} flows, {stages} stages, {models} model decision points, {timed} on the flight timeline.**\n",
        "## How to read a flow\n",
        "Each flow is a swimlane: the columns are **time horizons** and the rows answer the same seven questions at "
        "every horizon.\n",
        "| Lane | Question |\n|---|---|",
        "| Who acts | Which role acts, and what happens |",
        "| Systems | Operational systems read or written (PSS, DCS, AODB, BRS, MIS and so on, by type) |",
        "| Data in | Feeds that have arrived by this horizon |",
        "| Features | ✓ known at this horizon, ✗ not known yet (using it in training is target leakage) |",
        "| Model | The target predicted **at this horizon**, the technique and the score |",
        "| Decision gate | The decision the score changes, with the ✓ pass and ✗ fail action |",
        "| Writes back | What goes back into operational systems |\n",
        "Under the lanes: the KPIs that move, the **cost of a wrong decision** (false positive vs false negative, and "
        "the threshold rule that follows), and the human in the loop and fallback.\n",
        "**Why horizons matter:** the same business question needs a different model at each horizon. No-show at "
        "T-30d predicts flight-level show-ups for overbooking; at T-24h it predicts whether a checked-in passenger "
        "fails to board, for upgrades and standby; at T-45m it predicts who will not reach the gate. Different "
        "target, different features, different decision. See [05 UC3](use-cases/"
        + page_name(next(u for l in lobs for u in l["use_cases"] if u["id"] == "05-uc3")) + ").\n",
        "## The interactive explorer\n",
        "[`index.html`](index.html) is a single static page (no server, no build, no internet needed). Open it in a "
        "browser from your clone, or publish the repo with GitHub Pages. It has four views:\n",
        "1. **Turnaround sync:** an aircraft in the middle and all 13 lines of business around it. Press play to move "
        "from a year before departure to after arrival and watch which lines are making AI decisions at each moment.",
        "2. **Flow explorer:** the swimlane for any use case, animated stage by stage, with its horizon ladder.",
        "3. **Horizon map:** every flight-timed decision on one time axis.",
        "4. **Compare:** two flows side by side on the same template.\n",
        "Deep links work: `index.html#05-uc3` opens that flow.\n",
        "## Horizon map\n",
        "![Every flight-timed AI decision on one time axis](svg/horizon-map.svg)\n",
        "## All flows by line of business\n",
    ]
    for lob in lobs:
        meta = lob["lob"]
        out.append(f"### {meta['number']}. {meta['name']}\n")
        out.append("| Flow | Stages | Clock | Wave | Risk | Costlier error |\n|---|---|---|---|---|---|")
        for uc in lob["use_cases"]:
            horizons = " → ".join(s["milestone"] for s in uc["stages"])
            clock = "Flight" if uc["anchor"] != "business" else "Business"
            costlier = {"false_positive": "False positive", "false_negative": "False negative", "balanced": "Balanced"}[uc["wrong_decision"]["costlier"]]
            out.append(f"| [{uc['uc']} {md_escape(uc['name'])}](use-cases/{page_name(uc)}) | {md_escape(horizons)} | {clock} | {uc['wave']} | Tier {uc['risk_tier']} | {costlier} |")
        out.append("")
    out.append("## Practise with the flows\n")
    out.append("Five drills that use the template, each about ten minutes out loud:\n")
    out.append("1. **Leakage hunt:** open any flow, cover the *Not yet known* column and name what would leak if a "
               "junior data scientist trained on the full history table.")
    out.append("2. **Same question, new horizon:** pick a flow with three model stages and explain why one model "
               "cannot serve all three (target, features, decision, latency).")
    out.append("3. **Threshold from money:** take the cost of a wrong decision and turn it into an alert threshold, "
               "then say what you would measure after go-live.")
    out.append("4. **Fallback day:** the model is down at the busiest horizon. Walk through the fallback and who "
               "notices first.")
    out.append("5. **Chain it:** follow *Connected flows* from one use case through three others and say which event "
               "or data product each hand-off needs.\n")
    out.append("## How these files are made\n")
    out.append("The flows are data, not drawings. Each line of business has one JSON file in [`data/`](data/), "
               "checked against the rules in [SCHEMA.md](SCHEMA.md). [`tools/build_flows.py`](tools/build_flows.py) "
               "writes every page, every SVG and the explorer's data file from it, and the `flows-checks` workflow "
               "fails a pull request if the data breaks a rule or a generated file is out of date. To change a flow, "
               "edit its JSON and run `python3 flows/tools/build_flows.py`.\n")
    return "\n".join(out)


# ---------------------------------------------------------------- data file for the page

def data_js(lobs: list[dict], anchors: dict[str, str]) -> str:
    payload = {
        "ticks": [{"t": t, "label": label} for t, label in TICKS],
        "colours": {str(k): v for k, v in LOB_COLOURS.items()},
        "tiers": {str(k): v for k, v in TIER_NAMES.items()},
        "lobs": [],
    }
    for lob in lobs:
        entry = {"lob": dict(lob["lob"]), "use_cases": []}
        for uc in lob["use_cases"]:
            u = dict(uc)
            u["page"] = "use-cases/" + page_name(uc)
            u["doc_link"] = anchors.get(uc["id"], "").replace("../../", "../")
            entry["use_cases"].append(u)
        payload["lobs"].append(entry)
    body = json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False)
    return ("// Generated by flows/tools/build_flows.py from flows/data. Do not edit by hand.\n"
            "// Loaded as a script, not fetched, so the page also works when opened from disk.\n"
            f"window.FLOW_DATA = {body};\n")


# ---------------------------------------------------------------- main

def outputs(lobs: list[dict]) -> dict[Path, str]:
    anchors = doc_anchors()
    by_id = {u["id"]: (l, u) for l in lobs for u in l["use_cases"]}
    files: dict[Path, str] = {}
    for lob in lobs:
        for uc in lob["use_cases"]:
            files[FLOWS / "svg" / f"{uc['id']}.svg"] = swimlane_svg(lob["lob"], uc)
            files[FLOWS / "use-cases" / page_name(uc)] = use_case_md(lob["lob"], uc, anchors, by_id)
    files[FLOWS / "svg" / "horizon-map.svg"] = horizon_map_svg(lobs)
    files[FLOWS / "README.md"] = index_md(lobs)
    files[FLOWS / "app" / "flows-data.js"] = data_js(lobs, anchors)
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    lobs, errors = load_all()
    if len(lobs) != 13:
        errors.append(f"expected 13 data files, found {len(lobs)}")
    if errors:
        for e in errors:
            print("ERROR", e)
        return 1
    files = outputs(lobs)
    flows_root = FLOWS.resolve()
    for path in files:
        # Every generated path must stay inside flows/, whatever the data says.
        if not path.resolve().is_relative_to(flows_root):
            print(f"ERROR refusing to write outside flows/: {path}")
            return 1
    stale = []
    for path, content in files.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            if check:
                stale.append(path.relative_to(ROOT))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    generated_dirs = {FLOWS / "svg", FLOWS / "use-cases"}
    for d in generated_dirs:
        if d.exists():
            for p in d.iterdir():
                if p not in files:
                    if check:
                        stale.append(p.relative_to(ROOT))
                    else:
                        p.unlink()
    if check and stale:
        print("These generated files are out of date. Run: python3 flows/tools/build_flows.py")
        for p in stale:
            print("  ", p)
        return 1
    print(f"{'Checked' if check else 'Wrote'} {len(files)} files from {sum(len(l['use_cases']) for l in lobs)} flows.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
