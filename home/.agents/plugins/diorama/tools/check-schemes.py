#!/usr/bin/env python3
"""Check the engine's colour schemes: every scheme is complete and its text is readable.

A scheme is a set of values for the engine's colour variables, for the light and the dark theme.
"paper", the default, is the values in the engine's own stylesheets; the others are blocks in
assets/collection/engine/schemes.css, whose header lists the variables a scheme must set.

For every scheme this checks that
  - its name is in the SCHEMES list of diorama.js, and the other way round;
  - it has a light and a dark block, and both set every required variable;
  - a variable it sets in one block is set in the other, and is a variable the engine uses;
  - every text colour the engine draws on a surface (PAIRS below) has a contrast of at least 4.5:1.

It runs as part of `python3 tools/build-single.py --check`, and by itself: exit 1 on any problem.
Maintainer tool: Python 3 standard library only, not shipped inside the skill.
"""

import re
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent / "skills" / "diorama-maker" / "assets" / "collection" / "engine"
SCHEMES_CSS = ENGINE / "schemes.css"
PAPER_FILES = ["diorama.css", "stage-iso.css", "stage-flat.css", "template-story.css", "template-tables.css"]
LIMIT = 4.5
COLORS = ["blue", "orange", "yellow", "green", "violet", "gray"]
TONES = ["paper", "red", "green", "amber", "violet", "gray", "blue"]
# Variables a scheme may set although the default scheme has no light value for them.
EXTRA = {"--dim"}


def pairs():
    """(text, surface, where it is used). A surface may be (top, under, opacity): top painted over
    under. A text may be (colour, opacity): drawn at that strength over its surface."""
    out = []
    add = lambda fg, bg, what: out.append((fg, bg, what))
    # Shell and the pages of both templates
    for bg in ("--page", "--card", "--card-2"):
        add("--ink", bg, "text")
        add("--ink-2", bg, "body text")
        add("--muted", bg, "secondary text")
    add("--muted", "--stage", "legend and hints beside the stage")
    add("--accent-ink", "--accent", "primary button, current item and step")
    add("--accent-ink-2", "--accent", "the second line of a chosen search result")
    add("--accent-mut", "--accent", "the number of the current item in the outline")
    for t in TONES:
        add(f"--{t}-f", f"--{t}-b", f"{t} pill, badge, tag, bubble")
    for t in ("red", "green", "amber", "violet"):
        add("--ink", f"--{t}-b", f"callout text on {t}")
    add("--ink", "--amber-b", "a marked term, the total chip")
    add("--green-f", "--card", "the line that says the checks are clear")
    add("--red-f", "--card", "a count over budget on the sheet")
    # Isometric stage
    for c in COLORS:
        for face in ("t1", "t2", "s1", "s2"):
            add("--face-ink", f"--{c}-{face}", f"name on a {c} object")
        for face in ("s1", "s2"):
            add("--face-ink-2", f"--{c}-{face}", f"second line on a {c} object")
    add(("--ink", "--zone-t-o"), ("--zone", "--stage", 0.55), "zone title on the isometric floor")
    add("--ink-2", "--card", "summary card lines")
    # Flat board
    for bg in ("--fl-paper", "--fl-paper-2"):
        add("--fl-ink", bg, "table and app text")
        add("--fl-ink-2", bg, "count badge, address bar, note lines")
        add("--fl-mut", bg, "column names, sub-lines, NULL, a row that is not involved")
    for c in COLORS:
        add("--fl-ink", f"--fl-{c}-2", f"picked row of a {c} table, a cell from it")
        add("--fl-mut", f"--fl-{c}-2", f"NULL in a picked row of a {c} table")
        add("--fl-ink", f"--fl-{c}-1", f"glyph tile and avatar of a {c} table")
    for k in range(8):
        add("--fl-ink", f"--fl-k{k}", f"key chip {k}")
    add("--fl-paper", "--fl-ink", "the active filter chip")
    add("--fl-zone-t", ("--fl-zone", "--stage", "--fl-zone-o"), "zone title")
    add("--fl-zone-t", "--stage", "zone title where the zone is clear")
    # Tables page
    for bg in ("--card", "--card-2"):
        add("--tt-dim", bg, "secondary text of the tables page")
    for t in ("--blue-b", "--tt-orange-b", "--amber-b", "--green-b", "--violet-b", "--gray-b"):
        add("--ink", t, "result cell")
    for v in ("ink", "dim", "k", "s", "n", "c", *COLORS):
        add(f"--tt-code-{v}", "--tt-code-bg", "code")
    for v in ("on", "k", "s", "n", "c-on", *[c for c in COLORS if c != "gray"]):
        add(f"--tt-code-{v}", "--tt-code-hl", "code on the highlighted lines")
    return out


# Pairs of the default scheme that are below the limit today. They are kept as they are, because
# changing "paper" changes every existing page; each is pinned to its measured ratio so that it
# cannot get worse unnoticed. A new scheme gets no such entry.
PAPER_KNOWN = {
    # (theme, text, surface): ratio
    ("light", "--muted", "--page"): 3.53,
    ("light", "--muted", "--card"): 4.05,
    ("light", "--muted", "--card-2"): 3.69,
    ("light", "--muted", "--stage"): 3.88,
    ("light", "--ink", "--zone over --stage"): 4.24,
    ("light", "--accent-mut", "--accent"): 3.47,
    ("dark", "--accent-mut", "--accent"): 2.30,
    ("dark", "--face-ink-2", "--blue-s2"): 4.16,
    ("dark", "--face-ink-2", "--orange-s2"): 4.12,
    ("dark", "--face-ink-2", "--violet-s2"): 4.02,
}

BLOCK = re.compile(r"(:root(?:\[[^\]]+\])*)\s*\{([^{}]*)\}")
DECL = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
HEX = re.compile(r"\A#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\Z")


def blocks(text):
    """selector -> {variable: value}, for every :root rule of a stylesheet (comments removed)."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = {}
    for sel, body in BLOCK.findall(text):
        out.setdefault(sel, {}).update({k: v.strip() for k, v in DECL.findall(body)})
    return out


def required_variables(text):
    """The variables named in the header comment of schemes.css between its two marker lines."""
    m = re.search(r"REQUIRED VARIABLES(.*?)OPTIONAL VARIABLES", text, re.S)
    return sorted(set(re.findall(r"--[a-z0-9-]+", m.group(1)))) if m else []


def rgb(value):
    m = HEX.match(value)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminance(c):
    def lin(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def check():
    problems, notes = [], []
    paper = {"light": {}, "dark": {}}
    for name in PAPER_FILES:
        b = blocks((ENGINE / name).read_text(encoding="utf-8"))
        paper["light"].update(b.get(":root", {}))
        paper["dark"].update(b.get(':root[data-theme="dark"]', {}))
    if not SCHEMES_CSS.exists():
        return [f"{SCHEMES_CSS.name} is missing"], notes
    text = SCHEMES_CSS.read_text(encoding="utf-8")
    required = required_variables(text)
    if not required:
        problems.append("schemes.css: the header has no list between REQUIRED VARIABLES and OPTIONAL VARIABLES")
    for v in required:
        if v not in paper["light"]:
            problems.append(f"schemes.css lists {v} as required, but no engine stylesheet defines it")

    schemes = {}
    for sel, decls in blocks(text).items():
        m = re.fullmatch(r':root\[data-scheme="([a-z0-9-]+)"\](\[data-theme="dark"\])?', sel)
        if not m:
            problems.append(f"schemes.css: unexpected selector {sel}; use :root[data-scheme=\"<name>\"] and :root[data-scheme=\"<name>\"][data-theme=\"dark\"]")
            continue
        schemes.setdefault(m.group(1), {})["dark" if m.group(2) else "light"] = decls

    listed = re.search(r"const SCHEMES = \[([^\]]*)\];", (ENGINE / "diorama.js").read_text(encoding="utf-8"))
    names = re.findall(r"'([a-z0-9-]+)'", listed.group(1)) if listed else []
    if names != ["paper", *schemes]:
        problems.append(f"diorama.js lists the schemes {names}, but schemes.css defines {['paper', *schemes]} (paper first, then in file order)")

    known = set(paper["light"]) | EXTRA
    for name, s in schemes.items():
        for theme in ("light", "dark"):
            if theme not in s:
                problems.append(f"scheme {name}: no {theme} block")
                continue
            for v in required:
                if v not in s[theme]:
                    problems.append(f"scheme {name}, {theme}: {v} is not set")
            for v in s[theme]:
                if v not in known:
                    problems.append(f"scheme {name}, {theme}: {v} is not a variable the engine uses")
                elif v not in s.get("dark" if theme == "light" else "light", {v: 1}):
                    problems.append(f"scheme {name}: {v} is set for {theme} only; set it in both blocks")

    def value_of(vars_, name, seen=()):
        """A variable's colour as (r, g, b), a number, or None; follows var(--other)."""
        v = vars_.get(name)
        if v is None or name in seen:
            return None
        m = re.fullmatch(r"var\((--[a-z0-9-]+)\)", v)
        if m:
            return value_of(vars_, m.group(1), (*seen, name))
        try:
            return float(v)
        except ValueError:
            return rgb(v)

    for name in ["paper", *schemes]:
        for theme in ("light", "dark"):
            vars_ = dict(paper["light"])
            if theme == "dark":
                vars_.update(paper["dark"])
            if name != "paper":
                vars_.update(schemes[name].get("light", {}))
                if theme == "dark":
                    vars_.update(schemes[name].get("dark", {}))
            worst = None
            for fg, bg, what in pairs():
                fg, strength = fg if isinstance(fg, tuple) else (fg, 1)
                f = value_of(vars_, fg)
                if isinstance(bg, tuple):
                    top, under, o = value_of(vars_, bg[0]), value_of(vars_, bg[1]), bg[2]
                    o = value_of(vars_, o) if isinstance(o, str) else o
                    b = None if None in (top, under, o) else tuple(t * o + u * (1 - o) for t, u in zip(top, under))
                    label = f"{bg[0]} over {bg[1]}"
                else:
                    b, label = value_of(vars_, bg), bg
                if not isinstance(f, tuple) or not isinstance(b, tuple):
                    problems.append(f"scheme {name}, {theme}: cannot read {fg} or {label} as a colour (use #rrggbb or var(--name))")
                    continue
                strength = value_of(vars_, strength) if isinstance(strength, str) else strength
                if strength < 1:
                    f = tuple(x * strength + y * (1 - strength) for x, y in zip(f, b))
                r = ratio(f, b)
                if worst is None or r < worst[0]:
                    worst = (r, fg, label)
                if r >= LIMIT:
                    continue
                pinned = PAPER_KNOWN.get((theme, fg, label)) if name == "paper" else None
                if pinned is not None and r >= pinned - 0.005:
                    notes.append(f"scheme paper, {theme}: {fg} on {label} is {r:.2f}:1 ({what}); known, kept so that existing pages do not change")
                else:
                    problems.append(f"scheme {name}, {theme}: {fg} on {label} is {r:.2f}:1, under {LIMIT}:1 ({what})")
            if worst:
                notes.append(f"scheme {name}, {theme}: lowest contrast {worst[0]:.2f}:1 ({worst[1]} on {worst[2]})")
    return problems, notes


def main():
    problems, notes = check()
    if "-v" in sys.argv[1:] or problems:
        for n in notes:
            print(f"note: {n}")
    for p in problems:
        print(f"problem: {p}", file=sys.stderr)
    if not problems:
        print(f"ok: the colour schemes are complete and readable ({len(pairs())} text pairs each, light and dark)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
