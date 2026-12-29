#!/usr/bin/env python3
"""Makes a truecolor recording smaller: rounds colors to steps of STEP and
drops color codes that change nothing. Timing and text stay as recorded, up to
where the program gives the screen back: the preview ends on the game. The
two seconds it waits at the start for the terminal's answer are cut short.

  python3 -I asciiverse/castthin.py IN.cast OUT.cast [STEP]
"""
import json
import re
import sys

src, out = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 12
SGR = re.compile(r"\x1b\[([0-9;]*)m")
LEAVE = "\x1b[?1l\x1b>\x1b[H\x1b[2J"  # tmux clears the screen before it leaves
state = {"38": None, "48": None}


def near(value):
    return str(min(255, round(int(value) / step) * step))


def thin(match):
    codes, keep, i = (match[1] or "0").split(";"), [], 0
    while i < len(codes):
        c = codes[i]
        if c in state and codes[i + 1] == "2":
            color = ["2", *map(near, codes[i + 2:i + 5])]
            i += 5
        elif c in state:
            color = codes[i + 1:i + 3]
            i += 3
        else:
            i += 1
            if c in ("0", ""):
                state["38"] = state["48"] = None
            elif 30 <= int(c) <= 39 or 90 <= int(c) <= 97:
                state["38"] = None
            elif 40 <= int(c) <= 49 or 100 <= int(c) <= 107:
                state["48"] = None
            keep.append(c)
            continue
        if state[c] != color:
            state[c] = color
            keep += [c, *color]
    return f"\x1b[{';'.join(keep)}m" if keep else ""


with open(src) as f, open(out, "w") as g:
    g.write(next(f))
    for i, line in enumerate(f):
        event = json.loads(line)
        if i < 2:
            event[0] = min(event[0], 0.2)
        over = event[1] == "o" and LEAVE in event[2]
        if event[1] == "o":
            event[2] = SGR.sub(thin, event[2].split(LEAVE)[0])
        g.write(json.dumps(event, ensure_ascii=False) + "\n")
        if over:
            break
