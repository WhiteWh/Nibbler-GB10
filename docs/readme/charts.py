#!/usr/bin/env python3
"""Draws the pictures of the README: banner.svg and every chart for GitHub's light and dark pages. Stdlib only.

    python docs/readme/charts.py

The numbers are here and in the README's tables, where their sources are.
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MODES = {
    "light": dict(ink="#191919", ink2="#666666", grid="#e7e7e7", surface="#ffffff",
                  qwen4="#257de0", qwen38="#f47230", nano="#00b894", flash="#f2a600", other="#b4b4b4"),
    "dark": dict(ink="#efefef", ink2="#9c9c9c", grid="#30363d", surface="#0d1117",
                 qwen4="#338ced", qwen38="#e76624", nano="#00a888", flash="#d28e05", other="#5f6670"),
}
NAMES = dict(qwen4="Qwen4-35B-A3B", qwen38="Qwen3.8-Flash-Next", nano="Mistral 5 Nano 95B", flash="Mistral 5 Flash 422B")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, fill, size=13, anchor="start", weight=400):
    return f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'


def bar(x0, x1, y, h, fill, square_start=True):
    """A horizontal bar: rounded at its data end; at the baseline square, unless it is a range."""
    r = min(4, (x1 - x0) / 2)
    if not square_start:
        return f'<rect x="{x0:.1f}" y="{y:g}" width="{x1 - x0:.1f}" height="{h}" rx="{r:g}" fill="{fill}"/>'
    return (f'<path d="M{x0:.1f} {y:g}H{x1 - r:.1f}a{r:g} {r:g} 0 0 1 {r:g} {r:g}V{y + h - r:g}a{r:g} {r:g} 0 0 1 -{r:g} {r:g}'
            f'H{x0:.1f}Z" fill="{fill}"/>')


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{esc(label)}" font-family="{FONT}">\n' + "\n".join(body) + "\n</svg>\n")


def write(name, make):
    for mode, c in MODES.items():
        (HERE / f"{name}-{mode}.svg").write_text(make(c), encoding="utf-8", newline="\n")


def bars(title, sub, rows, top, ticks):
    """rows: (model key, note, value or (low, high), label)"""
    def make(c):
        w, left, right, y0, step = 860, 330, 70, 84, 52
        h = y0 + step * len(rows) + 30
        sx = lambda v: left + (w - left - right) * v / top
        b = [text(0, 20, title, c["ink"], 17, weight=600), text(0, 42, sub, c["ink2"])]
        for t in ticks:
            b.append(f'<path d="M{sx(t):.1f} {y0 - 14}V{h - 26}" stroke="{c["grid"]}"/>')
            b.append(text(sx(t), h - 8, f"{t:,}", c["ink2"], 12, "middle"))
        for i, (k, note, v, label) in enumerate(rows):
            y = y0 + step * i
            b += [text(0, y + 8, NAMES[k], c["ink"], 14, weight=600), text(0, y + 26, note, c["ink2"], 12)]
            lo, hi = v if isinstance(v, tuple) else (0, v)
            b.append(bar(sx(lo), sx(hi), y, 18, c[k], not lo))
            b.append(text(sx(hi) + 8, y + 14, label, c["ink"], 14, weight=600))
        return svg(w, h, title, b)
    return make


def groups(title, sub, series, rows, top, ticks):
    """Two bars per row. series: (color key, name) x 2; rows: (name, (low, high) or value, the same for the second)"""
    def make(c):
        w, left, right, y0, step, t = 860, 210, 70, 104, 54, 16
        h = y0 + step * len(rows) + 26
        sx = lambda v: left + (w - left - right) * v / top
        b = [text(0, 20, title, c["ink"], 17, weight=600), text(0, 42, sub, c["ink2"])]
        x = 0
        for k, n in series:
            b += [f'<rect x="{x}" y="59" width="12" height="12" rx="3" fill="{c[k]}"/>', text(x + 18, 70, n, c["ink2"])]
            x += 40 + 7 * len(n)
        for v in ticks:
            b.append(f'<path d="M{sx(v):.1f} {y0 - 12}V{h - 24}" stroke="{c["grid"]}"/>')
            b.append(text(sx(v), h - 6, f"{v:,}", c["ink2"], 12, "middle"))
        for i, (n, *vals) in enumerate(rows):
            y = y0 + step * i
            b.append(text(0, y + 21, n, c["ink"], 14))
            for j, v in enumerate(vals):
                hi = v[1] if isinstance(v, tuple) else v
                yy = y + j * (t + 2)
                b.append(bar(left, sx(hi), yy, t, c[series[j][0]]))
                b.append(text(sx(hi) + 8, yy + 13, f"{v[0]}-{v[1]}" if isinstance(v, tuple) else str(v), c["ink"], 13, weight=600 if j == 0 else 400))
        return svg(w, h, title, b)
    return make


def lines(title, sub, series, top, ticks, xmax):
    """series: (model key, [(requests, tokens/s)], end label's shift)"""
    def make(c):
        w, h, left, right, y0, y1 = 860, 400, 44, 200, 70, 350
        sx = lambda v: left + (w - left - right) * (v - 1) / (xmax - 1)
        sy = lambda v: y1 - (y1 - y0) * v / top
        b = [text(0, 20, title, c["ink"], 17, weight=600), text(0, 42, sub, c["ink2"])]
        for t in ticks:
            b.append(f'<path d="M{left} {sy(t):.1f}H{w - right}" stroke="{c["grid"]}"/>')
            b.append(text(left - 10, sy(t) + 4, f"{t:,}", c["ink2"], 12, "end"))
        for x in range(1, xmax + 1):
            b.append(text(sx(x), y1 + 22, str(x), c["ink2"], 12, "middle"))
        b.append(text(left + (w - left - right) / 2, y1 + 42, "requests at once", c["ink2"], 12, "middle"))
        for k, pts, dy in series:
            d = "M" + "L".join(f"{sx(x):.1f} {sy(v):.1f}" for x, v in pts)
            b.append(f'<path d="{d}" fill="none" stroke="{c[k]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
            for x, v in pts:
                b.append(f'<circle cx="{sx(x):.1f}" cy="{sy(v):.1f}" r="5" fill="{c[k]}" stroke="{c["surface"]}" stroke-width="2"/>')
            x, v = pts[-1]
            b += [text(sx(x) + 12, sy(v) + 5 + dy, str(v), c["ink"], 14, weight=600),
                  text(sx(x) + 12 + 9 * len(str(v)) + 4, sy(v) + 5 + dy, NAMES[k], c["ink2"], 13)]
        return svg(w, h, title, b)
    return make


def banner():
    c = dict(bg="#0d1117", ink="#f0f3f6", ink2="#9aa4af", line="#30363d")
    d = MODES["dark"]
    w, h = 1200, 330
    b = [f'<rect width="{w}" height="{h}" rx="14" fill="{c["bg"]}"/>',
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{c["line"]}"/>']
    # a nibble is four bits: four columns of them, one per branch
    for i, k in enumerate(("qwen4", "qwen38", "nano", "flash")):
        for j in range(4):
            on = (0b1011, 0b0110, 0b1101, 0b1010)[i] >> j & 1
            b.append(f'<rect x="{1000 + i * 38}" y="{48 + j * 30}" width="30" height="22" rx="5" fill="{d[k]}" opacity="{1 if on else .22}"/>')
    b += [text(48, 98, "Nibbler-GB10", c["ink"], 58, weight=700),
          text(50, 138, "Large language models, each on one NVIDIA DGX Spark", c["ink"], 23),
          text(50, 168, "C++ and CUDA, written for the chip · OpenAI and Anthropic APIs · MIT", c["ink2"], 17)]
    cards = [("qwen4", "35B · 3B active", "198-228 tok/s"), ("qwen38", "125B · 6B active, + Agent-Venus", "57-130 tok/s"),
             ("nano", "95B · 7B active", "84-95 tok/s"), ("flash", "422B · 24B active", "45 tok/s")]
    for i, (k, size, speed) in enumerate(cards):
        x = 48 + i * 280
        b += [f'<rect x="{x}" y="204" width="264" height="96" rx="10" fill="#161b22" stroke="{c["line"]}"/>',
              f'<rect x="{x + 16}" y="222" width="10" height="10" rx="3" fill="{d[k]}"/>',
              text(x + 34, 232, NAMES[k], c["ink"], 16, weight=600), text(x + 16, 254, size, c["ink2"], 14),
              text(x + 16, 283, speed, c["ink"], 22, weight=700)]
    label = "Nibbler-GB10: large language models, each on one NVIDIA DGX Spark. " + "; ".join(f"{NAMES[k]} {s}" for k, _, s in cards)
    (HERE / "banner.svg").write_text(svg(w, h, label, b), encoding="utf-8", newline="\n")


banner()
write("writing", bars("Writing, one request", "tokens per second; every model has its own test, named under it", [
    ("qwen4", "new code in C++, C# and JavaScript", (198, 228), "198-228"),
    ("qwen38", "from a short story to a Python function", (57, 130), "57-130"),
    ("nano", "median of three prompts, 384 and 1,024 tokens", (84, 95), "84-95"),
    ("flash", "31 answers inside coding sessions", 45, "45"),
], 250, (0, 50, 100, 150, 200, 250)))
write("reading", bars("Reading the prompt", "tokens per second; the length of the prompt is under each model", [
    ("qwen4", "128K tokens", 6332, "6,332"),
    ("qwen38", "about 500K tokens", 2000, "about 2,000"),
    ("nano", "32K tokens", 5500, "5,500"),
    ("flash", "48K tokens", 1665, "1,665"),
], 7000, (0, 2000, 4000, 6000)))
write("parallel", lines("Several requests at once", "tokens per second, all requests together", [
    ("qwen4", [(1, 229), (2, 389), (4, 445), (8, 525)], 0),
    ("nano", [(1, 85), (3, 170), (4, 230), (6, 251)], 0),
    ("qwen38", [(1, 80), (2, 90), (3, 126)], 0),
    ("flash", [(1, 45), (3, 91)], 6),
], 600, (0, 200, 400, 600), 8))
write("qwen38", groups("Qwen3.8-Flash-Next against a llama.cpp-based server",
                       "tokens per second, one request, greedy, thinking off, 300 tokens, the same machine",
                       [("qwen38", "Nibbler, NVFP4 with DFlash 2"), ("other", "llama.cpp-based, Q5 GGUF")], [
    ("a Python function", 130, (43, 56)),
    ("17 x 23", 103, 45),
    ("why the sky is blue", 82, 45),
    ("the causes of World War I", 72, (41, 43)),
    ("a short story", 57, (34, 39)),
], 150, (0, 50, 100, 150)))
print("drawn:", *sorted(p.name for p in HERE.glob("*.svg")))
