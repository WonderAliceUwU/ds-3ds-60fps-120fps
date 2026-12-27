"""Action Replay codes: validate, build the single cheat XML, compute the game ID,
export the public per-game cheat files.

    python tools/codes.py check  games/<game>
    python tools/codes.py gameid roms/<rom>.nds
    python tools/codes.py xml    games/<game>      # updates cheats/master.xml (+ export)
    python tools/codes.py export                   # cheats/<Game>.md/.xml + README table

`games/<game>/game.json`:
    {"name": "Spider-Man - Web of Shadows (USA)", "rom": "roms/....nds",
     "gameid": "CS5E 87DEB62E", "folder": "60 FPS",
     "status": "done" | "wip", "summary": "one line for players",
     "completion": 85,                    # optional: % done, shown in the README table
     "known_issues": ["optional", "list"],
     "status_text": "optional: replaces the generic status line on the public page",
     "public_name": "optional: title of the public page, for a 2nd code set of a game (e.g. 120 fps)",
     "original_60": true,                 # optional: the original already runs at 60 (shown in the 60 fps column)
     "after": "sonicrush120",             # optional: the public .xml also has that game's folder, before this one
     "widescreen_3d": true,               # optional: 3D game checked with WideMelon's own widescreen (needs no code)
     "guard": ["02000DF8", "F0096325"],   # optional, see below
     "blocks": true,                      # optional: deliver runs of writes as block writes (type E)
     "single": true,                      # optional: one cheat of any length (only for WideMelon 120)
     "joins": "black120"}                 # optional: no folder or page of its own; its codes are delivered
                                          # inside that game's cheat, after its own ones

"guard" (address, value): every delivered part is wrapped in "5<addr> <value>" ... "D2000000 00000000",
so nothing is written until that word of the game's own code is in RAM. Needed when the emulator boots
through the DS firmware with cheats already on (melonDS on the Retroid): without it, code patches land
in the firmware menu's memory and the game never starts (white screen). Pick a word that is never patched.

`codes.txt` format: one "ADDRESS VALUE" line (hex), comments with '#'.
A "## Title" line starts a group; it is only for reading, except "## Optional: <Name>. <comment>":
that group becomes its own cheat <Name> (an extra the player can enable or not), outside the parts.
Conditional codes (3-A ... D0/D2) are allowed; parts are cut only where no condition is open.

melonDS on the Retroid only keeps ONE imported XML (importing another wipes the
previous one), so `cheats/master.xml` holds ALL of the player's cheats. This script
replaces only the given game's folder and leaves everything else untouched.
The public files of codes for any melonDS (60 fps) have cheats of at most 18 pairs: melonDS on Android used to
cut longer ones. That limit was removed upstream in October 2025 ("Remove cheat code size limit") and WideMelon 120
does not have it, so its codes (folder "120 FPS", or "single": true) are ONE cheat per game, whatever their length.
`cheats/master.xml` is only imported in WideMelon 120: there the 60 fps codes are one cheat per game too.
Runs of 3+ consecutive 32-bit writes are delivered as AR block writes (type E, see pack).
"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import sys
import zlib
from typing import List, Optional, Tuple
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "cheats", "master.xml")
PAIRS_PER_CHEAT = 18

Code = Tuple[int, int]


def read_groups(path: str) -> List[Tuple[Optional[str], List[Code]]]:
    """[(title of the "## " group or None, codes)] in file order."""
    groups: List[Tuple[Optional[str], List[Code]]] = [(None, [])]
    in_header = False
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        stripped = raw.strip()
        if stripped.startswith("##"):
            if not in_header:  # consecutive "##" lines continue the same heading
                groups.append((stripped.lstrip("#").strip(), []))
            in_header = True
            continue
        in_header = False
        line = stripped.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2 or not all(re.fullmatch(r"[0-9A-Fa-f]{8}", p) for p in parts):
            raise SystemExit(f"{path}:{n}: invalid line: {line!r}")
        groups[-1][1].append((int(parts[0], 16), int(parts[1], 16)))
    return [g for g in groups if g[1]]


def read_codes(path: str, optional: bool = True) -> List[Code]:
    """All codes in file order (optional extras included unless optional=False)."""
    return [c for t, codes in read_groups(path) if optional or not is_optional(t) for c in codes]


def is_optional(title: Optional[str]) -> bool:
    return bool(title) and title.lower().startswith("optional:")


def optional_name(title: str) -> str:
    return re.split(r"\. |: | \(", title.split(":", 1)[1].strip(), 1)[0].rstrip(". ")


def split_groups(groups):
    """(main groups, [(extra cheat name, codes)])."""
    main = [(t, cs) for t, cs in groups if not is_optional(t)]
    extras = [(optional_name(t), cs) for t, cs in groups if is_optional(t)]
    return main, extras


def depth_after(codes: List[Code]) -> List[int]:
    """Open-condition depth after each code."""
    d, out = 0, []
    for a, _ in codes:
        t = a >> 28
        if a >> 24 == 0xD0:
            d = max(0, d - 1)
        elif a >> 24 == 0xD2:
            d = 0
        elif 3 <= t <= 0xA:
            d += 1
        out.append(d)
    return out


def load_game(gdir: str) -> dict:
    with open(os.path.join(gdir, "game.json"), encoding="utf-8") as f:
        return json.load(f)


def is_single(g: dict) -> bool:
    """Delivered as one cheat of any length: only for codes that need WideMelon 120, which has no limit."""
    return g.get("single", g.get("folder", "60 FPS") == "120 FPS")


def joined(gdir: str) -> List[str]:
    """Folders of the sets delivered inside this one (game.json "joins"), in name order."""
    here = os.path.abspath(gdir)
    return [d for d in sorted(glob.glob(os.path.join(os.path.dirname(here), "*")))
            if os.path.exists(os.path.join(d, "game.json")) and load_game(d).get("joins") == os.path.basename(here)]


def game_groups(gdir: str):
    """read_groups of the game, followed by those of the sets that join it."""
    return [g for d in [gdir] + joined(gdir) for g in read_groups(os.path.join(d, "codes.txt"))]


def gameid(rom: str) -> str:
    """Game code + inverted CRC32 of the first 0x200 header bytes (R4/melonDS cheat format)."""
    h = open(rom, "rb").read(0x200)
    return f"{h[12:16].decode('ascii')} {zlib.crc32(h) ^ 0xFFFFFFFF:08X}"


def check(gdir: str) -> List[Code]:
    g = load_game(gdir)
    groups = game_groups(gdir)
    main, extras = split_groups(groups)
    codes = [c for _, cs in main for c in cs]
    errors, seen = [], {}
    for d in joined(gdir):
        if any(load_game(d).get(k) != g.get(k) for k in ("gameid", "guard", "blocks")):
            errors.append(f"{os.path.basename(d)}: game ID, guard or blocks differ from the set it joins")
    for name, cs in [("main", codes)] + extras:
        if cs and depth_after(cs)[-1]:
            errors.append(f"{name}: a condition is not closed with D0000000/D2000000 at the end")
    prev, conds, under = None, {}, {}
    for a, v in [c for _, cs in groups for c in cs]:
        t, addr = a >> 28, a & 0x0FFFFFFF
        # "5<addr> <what an earlier code wrote>" right before: a hook put on purpose over that code's own
        chained = t == 0 and prev == (0x50000000 | addr, seen.get(a))
        prev = (a, v)
        if a >> 24 in (0xD0, 0xD2):
            conds = {}
            continue
        if t == 5:
            conds = {**conds, addr: v}
        # Parts that take turns in the same place: each one waits for another value of the same word
        turns = t == 0 and any(under.get(a, {}).get(x, y) != y for x, y in conds.items())
        if t == 0:
            under[a] = conds
        if t > 0xA:
            errors.append(f"{a:08X}: type {t:X} (special), review by hand")
        if (t == 0 or 3 <= t <= 6) and addr % 4 or (t == 1 or t >= 7) and addr % 2:
            errors.append(f"{a:08X}: address not aligned for its size")
        if not 0x02000000 <= addr < 0x02400000:
            errors.append(f"{a:08X}: outside main RAM (0x02000000-0x023FFFFF)")
        if t <= 2 and a in seen and seen[a] != v and not (chained or turns):
            errors.append(f"{a:08X}: duplicated with different values ({seen[a]:08X} and {v:08X})")
        seen[a] = v
    guard, blocks, single = g.get("guard"), g.get("blocks", False), is_single(g)
    print(f"{len(codes)} codes, " + ("one cheat." if single else
                                     f"{len(chunked(codes, guard, blocks))} parts of up to {PAIRS_PER_CHEAT}.")
          + (" Guarded." if guard else "")
          + "".join(f" Extra \"{n}\": {len(cs)} codes, {len(chunked(cs, guard, blocks, single))} part(s)." for n, cs in extras))
    for e in errors:
        print("ERROR", e)
    if errors:
        raise SystemExit(1)
    return codes


def pack(codes: List[Code]) -> List[dict]:
    """Items to deliver: single codes, and runs of 3+ plain 32-bit writes to consecutive addresses as
    one AR block write "EXXXXXXX <bytes>" + data lines (2 words each), which melonDS (also on Android)
    supports and skips correctly inside false conditions. Each item: {"lines", "depth" (open
    conditions before it), "after" (after it), "block": list of (addr, value) words or None}."""
    depth = [0] + depth_after(codes)
    items, i = [], 0
    while i < len(codes):
        n = 1
        if codes[i][0] >> 28 == 0:
            while (i + n < len(codes) and codes[i + n][0] >> 28 == 0
                   and codes[i + n][0] == codes[i][0] + 4 * n):
                n += 1
        if n >= 3:
            items.append(block_item(codes[i:i + n], depth[i]))
        else:
            n = 1
            items.append({"lines": [codes[i]], "depth": depth[i], "after": depth[i + 1], "block": None})
        i += n
    return items


def block_item(words: List[Code], depth: int) -> dict:
    vals = [v for _, v in words] + ([0] if len(words) % 2 else [])
    lines = [(0xE0000000 | words[0][0], 4 * len(words))] + list(zip(vals[0::2], vals[1::2]))
    return {"lines": lines, "depth": depth, "after": depth, "block": words}


def chunked(codes: List[Code], guard=None, blocks=False, single=False) -> List[List[Code]]:
    """Parts of at most PAIRS_PER_CHEAT lines (packed with block writes, see pack), cut only where
    no condition is open, each wrapped in the game's guard condition if it has one (game.json "guard").
    With blocks (game.json "blocks": true) runs of writes become block writes; one that does not fit
    is split between parts. With single, everything is one part."""
    size = float("inf") if single else PAIRS_PER_CHEAT - (2 if guard else 0)
    queue = pack(codes) if blocks else [{"lines": [c], "depth": d0, "after": d1, "block": None}
                                         for c, d0, d1 in zip(codes, [0] + depth_after(codes), depth_after(codes))]
    out, cur, used = [], [], 0
    while queue:
        it = queue.pop(0)
        n = len(it["lines"]) + (2 if guard and it["depth"] and not it["after"] else 0)   # guard asked again, below
        if used + n <= size:
            cur.append(it); used += n
            continue
        room = size - used
        if it["block"] and it["depth"] == 0 and room >= 3:
            k = 2 * (room - 1)
            head = block_item(it["block"][:k], 0)
            rest = it["block"][k:]
            tail = block_item(rest, 0) if len(rest) >= 3 else None
            cur.append(head)
            queue[:0] = [tail] if tail else [{"lines": [c], "depth": 0, "after": 0, "block": None} for c in rest]
        else:
            j = len(cur)
            while j > 0 and cur[j - 1]["after"]:
                j -= 1
            if j == 0:
                raise SystemExit("a conditional block is longer than one part")
            queue[:0] = cur[j:] + [it]
            cur = cur[:j]
        out.append(cur); cur, used = [], 0
    if cur:
        out.append(cur)
    if guard:
        g = (0x50000000 | int(guard[0], 16), int(guard[1], 16))
        # An "if" inside a false one is skipped, not counted, so the D0 that ends it ends the guard instead and
        # what follows would be written. So the guard is asked again after every condition that closes.
        end = (0xD2000000, 0)
        out = [[g] + [x for it in part for x in (it["lines"] + ([end, g] if it["depth"] and not it["after"] else []))]
               + [end] for part in out]
        out = [part[:-3] + [end] if part[-3:] == [end, g, end] else part for part in out]
    else:
        out = [[c for x in part for c in x["lines"]] for part in out]
    return out


def build_folder(codes: List[Code], folder: str, extras=(), guard=None, blocks=False, single=False) -> str:
    chunks = chunked(codes, guard, blocks, single)
    out = ["    <folder>", f"<name>{escape(folder)}</name>"]
    for name, cs in extras:
        ch = chunked(cs, guard, blocks, single)
        for k, chunk in enumerate(ch, 1):
            body = " ".join(f"{a:08X} {v:08X}" for a, v in chunk)
            label = name if len(ch) == 1 else f"{name} part {k} of {len(ch)}"
            note = "Optional extra." + (f" Enable all {len(ch)} parts." if len(ch) > 1 else "")
            out += ["<cheat>", f"<name>{escape(label)}</name>", f"<note>{escape(note)}</note>",
                    f"<codes>{body}</codes>", "</cheat>"]
    for k, chunk in enumerate(chunks, 1):
        body = " ".join(f"{a:08X} {v:08X}" for a, v in chunk)
        out += [
            "<cheat>",
            f"<name>{escape(folder)}</name>" if single else f"<name>{escape(folder)} part {k} of {len(chunks)}</name>",
            "<note>Only for WideMelon 120. Never together with the 60 FPS codes.</note>" if single and folder == "120 FPS"
            else "<note>One long cheat: for WideMelon 120. Never together with the 120 FPS codes.</note>" if single and folder == "60 FPS"
            else "<note>Only for WideMelon 120.</note>" if single
            else f"<note>Enable ALL {len(chunks)} parts. A single long cheat gets cut off.</note>",
            f"<codes>{body}</codes>",
            "</cheat>",
        ]
    out.append("    </folder>")
    return "\n".join(out)


def update_xml(gdir: str, master: str = MASTER) -> str:
    g = load_game(gdir)
    if g.get("joins"):
        raise SystemExit(f"these codes are delivered inside games/{g['joins']}: run it on that folder")
    codes = check(gdir)
    _, extras = split_groups(game_groups(gdir))      # (the master list is for WideMelon 120: always one cheat)
    folder_name = g.get("folder", "60 FPS")
    xml = open(master, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in xml else "\n"
    folder = build_folder(codes, folder_name, extras, g.get("guard"), g.get("blocks", False),
                          single=True).replace("\n", nl)
    old_folders = [folder_name] + [load_game(d).get("folder", "60 FPS") for d in joined(gdir)]

    gid = re.escape(g["gameid"])
    game_re = re.compile(r"(<game>(?:(?!</game>).)*?<gameid>" + gid + r"</gameid>)(.*?)(</game>)", re.S)
    m = game_re.search(xml)
    if m:
        fold_re = re.compile(r"\s*<folder>\s*<name>(?:" + "|".join(re.escape(escape(f)) for f in old_folders)
                             + r")</name>.*?</folder>", re.S)
        old = fold_re.search(m.group(2))      # a set that was there keeps its place (their order matters)
        at = old.start() if old else len(m.group(2).rstrip())
        head, tail = m.group(2)[:at], fold_re.sub("", m.group(2)[at:]).rstrip()
        new_game = m.group(1) + head + nl + folder + tail + nl + "  " + m.group(3)
        xml = xml[:m.start()] + new_game + xml[m.end():]
        action = "updated"
    else:
        new_game = (f"  <game>\n    <name>{escape(g['name'])}</name>\n    <gameid>{g['gameid']}</gameid>\n"
                    f"{folder}\n  </game>\n").replace("\n", nl)
        xml = xml.replace("</codelist>", new_game + "</codelist>")
        action = "added"

    shutil.copy2(master, master + ".bak")
    with open(master, "w", encoding="utf-8", newline="") as f:
        f.write(xml)
    import xml.dom.minidom as md  # make sure it is still valid XML
    md.parse(master)
    print(f"{g['name']}: {action} in {os.path.relpath(master, ROOT)} (backup in .bak)")
    export()
    return master


# ---------------------------------------------------------------- public export
# One clean file per game in cheats/ for people browsing the repo, plus a table in
# README.md. Always generated from codes.txt + game.json, never edited by hand.

CHEATS = os.path.join(ROOT, "cheats")
README = os.path.join(ROOT, "README.md")
GENERATED = "Generated by tools/codes.py export from games/{short}/codes.txt. Do not edit by hand."
TABLE_START = "<!-- cheats-table:start (generated by tools/codes.py export) -->"
TABLE_END = "<!-- cheats-table:end -->"
REGIONS = {"E": "USA", "P": "Europe", "J": "Japan", "K": "Korea", "D": "Germany", "F": "France",
           "I": "Italy", "S": "Spain", "U": "Australia", "O": "USA, Europe"}
STATUS = {
    "done": "Done: played on a Retroid Pocket Duo (melonDS)",
    "wip": "Work in progress: measured in DeSmuME only, not checked on a device yet",
}
STATUS_SHORT = {"done": "Done", "wip": "Work in progress"}


def public_title(g: dict) -> str:
    """Clean game title with region, e.g. "Spider-Man 3 (USA)". game.json "public_name" overrides it
    (a second code set for the same game, e.g. a 120 fps one, needs its own public page)."""
    name = g.get("public_name", g["name"]).strip()
    region = REGIONS.get(g["gameid"][3:4])
    if "(" in name or not region:
        return name
    return f"{name} ({region})"


def safe_filename(title: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "-", title)


def render_md(short: str, g: dict, groups) -> str:
    groups, extras = split_groups(groups)
    codes = [c for _, cs in groups for c in cs]
    single = is_single(g)
    chunks = chunked(codes, g.get("guard"), g.get("blocks", False), single)
    status = g.get("status", "wip")
    title = public_title(g)
    out = [f"<!-- {GENERATED.format(short=short)} -->", f"# {title}: {g.get('folder', '60 FPS').lower()}", ""]
    if g.get("summary"):
        out += [g["summary"], ""]
    out += [
        f"- **Status:** {g.get('status_text') or STATUS.get(status, status)}",
        *([f"- **Completion:** {g['completion']}%"] if "completion" in g else []),
        f"- **Game ID:** `{g['gameid']}`",
        f"- **Codes:** {len(codes)} lines in " + ("one cheat" if single else f"{len(chunks)} part{'s' if len(chunks) > 1 else ''}"),
        f"- **melonDS import file:** [{safe_filename(title)}.xml]({quote(safe_filename(title))}.xml)",
        "",
    ]
    if g.get("known_issues"):
        out += ["**Known issues:**", ""] + [f"- {i}" for i in g["known_issues"]] + [""]
    # only the short name of each "## " group: the text before the first ": " or " ("
    titles = [re.split(r": | \(", t, 1)[0].rstrip(". ") for t, _ in groups if t]
    if titles:
        out += ["**What the code changes:**", ""] + [f"- {t}" for t in titles] + [""]
    out += [
        "## How to use",
        "",
        (f"Add every part below as an Action Replay cheat and enable **all {len(chunks)}**. "
         f"Parts hold at most {PAIRS_PER_CHEAT} lines because melonDS on Android cuts longer cheats off."
         if len(chunks) > 1 else "Add the code below as an Action Replay cheat and enable it.")
        + (" In WideMelon 120 it is easier to import the `.xml` file (Cheats, Import)." if single
           else " On melonDS you can instead import the `.xml` file (Cheats, Import)."),
        "",
    ]
    for k, chunk in enumerate(chunks, 1):
        if len(chunks) > 1:
            out += [f"### Part {k} of {len(chunks)}", ""]
        out += ["```"] + [f"{a:08X} {v:08X}" for a, v in chunk] + ["```", ""]
    for name, cs in extras:
        ch = chunked(cs, g.get("guard"), g.get("blocks", False), single)
        out += [f"## Optional: {name}", "",
                f"Not needed for {g.get('folder', '60 FPS').lower()}: add it as its own cheat only if you want it"
                + (f" (all {len(ch)} parts)." if len(ch) > 1 else "."), ""]
        for k, chunk in enumerate(ch, 1):
            if len(ch) > 1:
                out += [f"### {name}, part {k} of {len(ch)}", ""]
            out += ["```"] + [f"{a:08X} {v:08X}" for a, v in chunk] + ["```", ""]
    out += [f"Source with comments: [games/{short}/codes.txt](../games/{quote(short)}/codes.txt)", ""]
    return "\n".join(out)


def render_xml(short: str, g: dict, codes: List[Code], extras=()) -> str:
    folder = build_folder(codes, g.get("folder", "60 FPS"), extras, g.get("guard"), g.get("blocks", False), is_single(g))
    if g.get("after"):   # codes that must be applied after another set: one file with both folders, in that order
        d = os.path.join(ROOT, "games", g["after"])
        first, (main, ex) = load_game(d), split_groups(read_groups(os.path.join(d, "codes.txt")))
        folder = build_folder([c for _, cs in main for c in cs], first.get("folder", "60 FPS"), ex,
                              first.get("guard"), first.get("blocks", False), is_single(first)) + "\n" + folder
    return (f"<?xml version='1.0' encoding='UTF-8'?>\n<!-- {GENERATED.format(short=short)} -->\n"
            f"<codelist>\n  <name>{escape(public_title(g))} {g.get('folder', '60 FPS').lower()}</name>\n  <game>\n"
            f"    <name>{escape(g['name'])}</name>\n    <gameid>{g['gameid']}</gameid>\n"
            f"{folder}\n  </game>\n</codelist>\n")


def is_generated(path: str) -> bool:
    with open(path, encoding="utf-8", errors="replace") as f:
        return "Generated by tools/codes.py export" in f.read(400)


def write_if_changed(path: str, text: str) -> bool:
    if os.path.exists(path) and open(path, encoding="utf-8").read() == text:
        return False
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return True


def export() -> None:
    """Regenerate cheats/<Game>.md and .xml for every game, and the README table."""
    import xml.dom.minidom as md
    rows, written = [], set()
    for gdir in sorted(glob.glob(os.path.join(ROOT, "games", "*", "game.json"))):
        gdir = os.path.dirname(gdir)
        short = os.path.basename(gdir)
        g = load_game(gdir)
        if g.get("status") not in STATUS:
            print(f"{short}: skipped (game.json has no status \"done\"/\"wip\")")
            continue
        if g.get("joins"):
            print(f"{short}: delivered inside {g['joins']}")
            continue
        groups = game_groups(gdir)
        main, extras = split_groups(groups)
        codes = [c for _, cs in main for c in cs]
        if not codes:
            print(f"{short}: skipped (no codes yet)")
            continue
        check(gdir)
        base = safe_filename(public_title(g))
        md_path, xml_path = (os.path.join(CHEATS, base + ext) for ext in (".md", ".xml"))
        changed = write_if_changed(md_path, render_md(short, g, groups))
        changed |= write_if_changed(xml_path, render_xml(short, g, codes, extras))
        md.parse(xml_path)
        written |= {md_path, xml_path}
        rows.append((public_title(g), base, g))
        print(f"{short}: cheats/{base}.md/.xml {'updated' if changed else 'unchanged'}")
    for path in glob.glob(os.path.join(CHEATS, "*.md")) + glob.glob(os.path.join(CHEATS, "*.xml")):
        if path not in written and is_generated(path):
            os.remove(path)
            print(f"removed stale {os.path.relpath(path, ROOT)}")

    # 3DS games (games3ds/<g>/game.json: "cheats" = path the README links to, optional
    # "cheats_label" = its link text, default "Azahar cheats"; optional "rows" = list of overrides,
    # one README row each, for a cartridge that holds several games, e.g. Inazuma Eleven 1-2-3)
    for gj in sorted(glob.glob(os.path.join(ROOT, "games3ds", "*", "game.json"))):
        g = json.load(open(gj, encoding="utf-8"))
        for r in ([{**g, **o} for o in g["rows"]] if "rows" in g else [g]):
            if r.get("status") in STATUS:
                rows.append((r["name"], None, r))
                print(f"{os.path.basename(os.path.dirname(gj))}: 3DS row {r['name']}")

    def completion(g):
        c = g.get("completion")
        return "" if c is None else f"**{c}%**<br>"

    # One table per system. A DS game's 60 and 120 fps code sets (same game ID) share a row.
    ds, n3ds = {}, []
    for title, base, g in sorted(rows, key=lambda r: r[0].lower()):
        if base is None:
            link = (f"[{g.get('cheats_label', 'Azahar cheats')}]({quote(g['cheats'])})" if "cheats" in g
                    else "not public yet")   # e.g. a mod made of patched game files
            # optional "status_note" (markdown): shown in the Status cell, e.g. a better community patch
            status = STATUS_SHORT[g["status"]] + (f"<br>{g['status_note']}" if g.get("status_note") else "")
            # optional "fps120" and "widescreen" ({"completion", "note"}): one cell each
            def cell(c):
                return completion(c) + c["note"] if c else "—"
            # "folder": "120 FPS" = a mod for 120 only, whose link goes in that column
            sixty = f"{completion(g)}{link}"
            if g.get("folder") == "120 FPS":
                g = {**g, "fps120": {**g, "note": link}}
                sixty = "the original already runs at 60" if g.get("original_60") else "—"
            n3ds.append(f"| {title} | {status} | {sixty} | {cell(g.get('fps120'))} | {cell(g.get('widescreen'))} | `{g['gameid']}` |")
        else:
            q = quote(base)
            row = ds.setdefault(g["gameid"], {"title": title.removesuffix(" for WideMelon 120")})
            if g.get("original_60"):
                row.setdefault("60 FPS", "the original already runs at 60")
            folder = g.get("folder", "60 FPS")
            row[folder] = f"{completion(g)}[code](cheats/{q}.md) · [.xml](cheats/{q}.xml)"
            if g.get("widescreen_3d"):
                row.setdefault("wide", "3D, by the emulator")
            if folder.startswith("Widescreen"):   # needs WideMelon 120, with or without the 120 fps codes
                row["wide"] = row.pop(folder)
                continue
            if folder != "120 FPS":
                row["title"] = title
    table = [TABLE_START, "### DS", "", "| Game | 60 fps (any melonDS) | 120 fps (WideMelon 120) | Widescreen (WideMelon 120) | Game ID |", "|---|---|---|---|---|"]
    table += [f"| {r['title']} | {r.get('60 FPS', '—')} | {r.get('120 FPS', '—')} | {r.get('wide', '—')} | `{gid}` |" for gid, r in ds.items()]
    table += ["", "### 3DS", "", "| Game | Status | 60 fps (Azahar) | 120 fps (Azahar RF 120) | Widescreen 16:9 (Azahar RF 120) | Game ID |", "|---|---|---|---|---|---|", *n3ds, TABLE_END]
    readme = open(README, encoding="utf-8").read()
    if TABLE_START not in readme:
        raise SystemExit(f"README.md has no {TABLE_START!r} marker")
    head, rest = readme.split(TABLE_START, 1)
    tail = rest.split(TABLE_END, 1)[1]
    if write_if_changed(README, head + "\n".join(table) + tail):
        print("README.md table updated")


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        export()
        raise SystemExit(0)
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    cmd, arg = sys.argv[1], sys.argv[2]
    if cmd == "check":
        check(arg)
    elif cmd == "gameid":
        print(gameid(arg))
    elif cmd == "xml":
        update_xml(arg)
    else:
        raise SystemExit(__doc__)
