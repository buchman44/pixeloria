"""Build the website's pixel art as Pixelorama projects, then let Pixelorama export them.

  py -3 art/make_art.py <game sprites dir> [logo keyart sign ground beta social flags]

Writes, in art/:
  logo.pxo     136x46 "PIXELORIA" in a thick block font with a tilted crown on the P, 24 frames at 12 fps
               (word / crown / shine / sparkles)
  favicon.pxo  16x16 "P" monogram in the same style (letter / spark) -> assets/favicon.png
  keyart.pxo   480x270 homepage background, 8 frames, layers: bg / petals (keyart(G, characters=True) adds foes / heroes)
  sign.pxo     72x64 signboard (post / board / text)
  ground.pxo   480x56 strip of the bridge, for floor bands
  beta.pxo     72x28 BETA ribbon (ribbon / text)
  icon-x.pxo, icon-discord.pxo, icon-globe.pxo   16x16 buttons (tile / glyph) -> assets/ui/i-x.png, i-discord.png, i-globe.png
  flag-en.pxo, flag-pt.pxo, flag-es.pxo, flag-fil.pxo, flag-tr.pxo, flag-id.pxo
               15x11 language flags for the list (outline / flag) -> assets/ui/flag-<code>.png
  flag-<code>-mini.pxo  10x7 versions for the language button's corner -> assets/ui/flag-<code>-mini.png
and exports them with Pixelorama's CLI into assets/:
  logo.png     (frame 1) and logo-anim.png (24-frame sheet, 3264x46)
  keyart.png   (8-frame horizontal sprite sheet, 3840x270)

Edit the .pxo files in Pixelorama and re-export with the same CLI lines (see README.md).
Running this script again overwrites those edits.
"""
import math
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PXO_TOOL = os.path.expanduser("~/.claude/skills/pixelorama/scripts/pxo_tool.py")
PIXELORAMA = os.environ.get("PIXELORAMA", os.path.expanduser(r"~\Apps\Pixelorama\Pixelorama.exe"))

GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?:.'-"
WIDTHS = [11] * 8 + [7] + [11] * 18 + [7] + [11] * 8 + [3, 11, 3, 3, 3, 7]  # SUP.w in the game


def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def make_pxo(out, size, fps, layers, tags=()):
    """layers: list of (name, [PIL images, one per frame])"""
    tmp = tempfile.mkdtemp()
    args = [sys.executable, PXO_TOOL, "create", out, "--size", f"{size[0]}x{size[1]}", "--fps", str(fps)]
    for name, frames in layers:
        files = []
        for i, im in enumerate(frames):
            p = os.path.join(tmp, f"{name}_{i}.png")
            im.save(p)
            files.append(p)
        args += ["--layer", f"{name}={','.join(files)}"]
    for t in tags:
        args += ["--tag", t]
    print(run(*args).strip())


def export(pxo, png, sheet=False):
    args = [PIXELORAMA, "--headless", "--quit", "--", pxo]
    args += ["--spritesheet"] if sheet else ["--export", "--frames", "1"]
    args += ["--output", png]
    subprocess.run(args, capture_output=True, text=True, timeout=120)
    if not os.path.exists(png):
        sys.exit(f"Pixelorama did not write {png}")
    print("exported", png, Image.open(png).size)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(c, d, t):
    return tuple(round(c[i] + (d[i] - c[i]) * t) for i in range(3)) + (255,)


LOGO_INK = "#130b26"                                                              # outline: deep navy
LOGO_FACE = ["#fff6e0", "#ffe9b0", "#ffd98a", "#f9c66e", "#eeb05a", "#dc9a4c"]    # soft gold, top to bottom
LOGO_DEPTH = ["#5b3fa8", "#3a2775"]                                               # indigo extrusion under the letters
LOGO_SPARK = "#ffe9b0"
FLAME = ["#e8361c", "#ff8a1f", "#ffd23f", "#fff3a8"]                              # rim to core (the trailer's fire)


def round_corners(M):
    corner = {(x, y) for (x, y) in M for sx in (-1, 1) for sy in (-1, 1)
              if (x + sx, y) not in M and (x, y + sy) not in M and (x + sx, y + sy) not in M}
    return M - corner


# The title's block font. Each glyph sits on a grid whose columns and rows alternate between a stroke
# (s px) and a counter (c px), so every stroke of every letter has the same thickness. X is drawn as two
# diagonals of the same stroke, stepping 1 px every 2 rows.
BLOCK = {
    "P": ["111", "101", "111", "100", "100"],
    "I": ["1", "1", "1", "1", "1"],
    "E": ["111", "100", "110", "100", "111"],
    "L": ["100", "100", "100", "100", "111"],
    "O": ["111", "101", "101", "101", "111"],
    "R": ["111", "101", "110", "101", "101"],
    "A": ["111", "101", "111", "101", "101"],
}
TITLE_FONT = (5, 3, 2)      # px: stroke thickness, counter size, space between letters
ICON_FONT = (3, 2, 1)


def block_spans(n, font):
    """Start and width of each of n grid columns (or rows): stroke, counter, stroke, ..."""
    s, c, _ = font
    out, p = [], 0
    for i in range(n):
        w = s if i % 2 == 0 else c
        out.append((p, w))
        p += w
    return out, p


def block_glyph(ch, font):
    s = font[0]
    rows, h = block_spans(5, font)
    if ch == "X":
        w = 3 * s
        return {(x, y) for y in range(h) for left in (y // 2, w - s - y // 2) for x in range(left, left + s)}, w
    cols, w = block_spans(len(BLOCK[ch][0]), font)
    M = set()
    for r, row in enumerate(BLOCK[ch]):
        for k, bit in enumerate(row):
            if bit == "1":
                (cx, cw), (ry, rh) = cols[k], rows[r]
                M |= {(cx + i, ry + j) for i in range(cw) for j in range(rh)}
    return M, w


def block_width(word, font):
    return sum(block_glyph(ch, font)[1] for ch in word) + font[2] * (len(word) - 1)


def block_mask(word, ox, oy, font):
    M, x = set(), ox
    for ch in word:
        g, w = block_glyph(ch, font)
        M |= round_corners({(x + a, oy + b) for a, b in g})
        x += w + font[2]
    return M


def word_art(word, ox, oy, size, font=TITLE_FONT, face=LOGO_FACE, depth=LOGO_DEPTH, ink=LOGO_INK):
    """A word in the block font: soft gradient face lit along its top edges, a solid extrusion straight
    down, and a 1 px outline. Returns (image, face mask, face colours)."""
    W, H = size
    M = block_mask(word, ox, oy, font)
    h = block_spans(5, font)[1]
    col = {}
    for d, c in enumerate(depth, 1):
        for (x, y) in M:
            col.setdefault((x, y + d), hexc(c))
    faces = {}
    for (x, y) in M:
        c = hexc(face[min(len(face) - 1, (y - oy) * len(face) // h)])
        if (x, y - 1) not in M:
            c = mix(c, (255, 255, 255), 0.55)
        faces[(x, y)] = c
    col.update(faces)
    im = Image.new("RGBA", size)
    for q, c in col.items():
        im.putpixel(q, c)
    for (x, y) in col:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in col and 0 <= q[0] < W and 0 <= q[1] < H:
                    im.putpixel(q, hexc(ink))
    return im, M, faces


def flame_colours(mask, open_base=True):
    """Colour a flame from its rim inward: red rim, orange, yellow, pale core.
    With open_base the bottom edge is not a rim, so the hot core sits at the base."""
    nbrs = ((0, -1), (-1, 0), (1, 0)) if open_base else ((0, -1), (-1, 0), (1, 0), (0, 1))
    cols, rest, d = {}, set(mask), 0
    while rest:
        edge = {(x, y) for (x, y) in rest if any((x + dx, y + dy) not in rest for dx, dy in nbrs)} or set(rest)
        for p in edge:
            cols[p] = hexc(FLAME[min(d, 3)])
        rest -= edge
        d += 1
    return cols


def sparkle(im, cx, cy, r, tip=LOGO_SPARK):
    """A 4-point twinkle: white centre, arms r px long with soft gold tips."""
    W, H = im.size
    im.putpixel((cx, cy), (255, 255, 255, 255))
    for k in range(1, r + 1):
        for (dx, dy) in ((k, 0), (-k, 0), (0, k), (0, -k)):
            if 0 <= cx + dx < W and 0 <= cy + dy < H:
                im.putpixel((cx + dx, cy + dy), hexc(tip) if k == r else (255, 255, 255, 255))


CROWN_ART = [          # upright, 16 x 10: o/O pearl, G gold, g deep gold, B band, b band shade, J gem, j gem light
    "oO.....oO.....oO",
    "OO.....OO.....OO",
    "GG....GGGG....GG",
    "GGG..GGGGGG..GGG",
    "GGGG.GGGGGG.GGGG",
    "GGGGGGGGGGGGGGGG",
    "gggggggggggggggg",
    "BBBBBBBjJBBBBBBB",
    "BBJBBBJJJJBBBJBB",
    "bbbbbbbJJbbbbbbb",
]
CROWN_COLOURS = {"o": "#fffcf4", "O": "#ffe7b5", "G": "#ffcf5a", "g": "#f2ab40", "B": "#e8a03a", "b": "#c27a26",
                 "J": "#a77dff", "j": "#efe2ff"}


def crown(size, base, tilt):
    """CROWN_ART turned `tilt` degrees (positive leans it to the left) with three shears, which move whole
    pixels and keep every one of them, so the little crown stays crisp. `base` is where the middle of its
    bottom row lands. Returns (image with a 1 px ink outline, crown pixels)."""
    W, H = size
    rows, cols = len(CROWN_ART), len(CROWN_ART[0])
    a, b = math.tan(math.radians(tilt) / 2), -math.sin(math.radians(tilt))
    cx, cy = cols // 2, rows - 1                      # turn about the middle of the bottom row
    px = {}
    for y, row in enumerate(CROWN_ART):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            u, v = x - cx, y - cy
            u = u + round(a * v)
            v = v + round(b * u)
            u = u + round(a * v)
            c = hexc(CROWN_COLOURS[ch])
            if ch == "G" and (y == 0 or CROWN_ART[y - 1][x] in ".oO"):
                c = mix(c, (255, 255, 255), 0.5)       # light along the top edges
            px[(base[0] + u, base[1] + v)] = c
    im = Image.new("RGBA", size)
    for q, c in px.items():
        im.putpixel(q, c)
    for (x, y) in px:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in px and 0 <= q[0] < W and 0 <= q[1] < H:
                    im.putpixel(q, hexc(LOGO_INK))
    return im, set(px)


LOGO_SIZE = (136, 46)
LOGO_TILT = 16          # degrees the crown on the P leans to the left


def logo_layers():
    """The logo's layers, one image per frame each: word, crown, shine, sparkles."""
    (W, H), F = LOGO_SIZE, 24
    ww = block_width("PIXELORIA", TITLE_FONT)
    h = block_spans(5, TITLE_FONT)[1]
    ox, oy = (W - ww) // 2, 15
    word, M, faces = word_art("PIXELORIA", ox, oy, (W, H))
    pw = block_glyph("P", TITLE_FONT)[1]
    crown_im, crown_px = crown((W, H), (ox + pw // 2, oy + 2), LOGO_TILT)

    shiny = {q: c for q, c in faces.items() if crown_im.getpixel(q)[3] == 0}   # not where the crown covers the P
    for q in crown_px:                               # the glint crosses the crown's gold too
        c = crown_im.getpixel(q)
        if c[2] < 200 or c[0] > c[2] + 60:           # skip the lilac gems
            shiny[q] = c
    SWEEP = 10                                       # frames 0-9: the glint crosses the word, left to right
    shine_frames = []
    for f in range(F):
        im = Image.new("RGBA", (W, H))
        if f < SWEEP:
            c = ox - 10 + f * (ww + 20) / (SWEEP - 1)
            for (x, y), col in shiny.items():
                d = abs(x - (c + (h - 1 - (y - oy)) * 0.5))   # the band leans like "/"
                if d < 1.4:
                    im.putpixel((x, y), mix(col, (255, 255, 255), 0.75))
                elif d < 3.0:
                    im.putpixel((x, y), mix(col, (255, 255, 255), 0.4))
        shine_frames.append(im)

    top = min(y for x, y in crown_px)
    right = max(x for x, y in crown_px if y <= top + 1)
    spots = [(ox + ww + 3, oy - 3, 9), (right + 4, top + 1, 13), (ox + 62, oy + h + 6, 18)]   # x, y, first frame
    sizes = [1, 2, 2, 1, 0]
    spark_frames = []
    for f in range(F):
        im = Image.new("RGBA", (W, H))
        for (cx, cy, start) in spots:
            k = f - start
            if 0 <= k < len(sizes):
                sparkle(im, cx, cy, sizes[k])
        spark_frames.append(im)
    return [("word", [word] * F), ("crown", [crown_im] * F), ("shine", shine_frames), ("sparkles", spark_frames)]


def logo(G):
    """PIXELORIA in one thick block font (every stroke 5 px), soft gold on an indigo extrusion, with a tilted
    crown on the P. 24 frames at 12 fps: a glint sweeps across the word, then a few sparkles twinkle."""
    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    out = os.path.join(HERE, "logo.pxo")
    make_pxo(out, LOGO_SIZE, 12, logo_layers(), tags=["shine:1-24"])
    export(out, os.path.join(SITE, "assets", "logo.png"))
    export(out, os.path.join(SITE, "assets", "logo-anim.png"), sheet=True)
    favicon()


def favicon():
    """16 x 16 "P" monogram in the logo's style (3 px strokes) with a small sparkle: assets/favicon.png."""
    S = 16
    letter, _, _ = word_art("P", 3, 1, (S, S), font=ICON_FONT, depth=LOGO_DEPTH[:1])
    spark = Image.new("RGBA", (S, S))
    sparkle(spark, 13, 3, 1)
    out = os.path.join(HERE, "favicon.pxo")
    make_pxo(out, (S, S), 1, [("letter", [letter]), ("spark", [spark])])
    export(out, os.path.join(SITE, "assets", "favicon.png"))


def sheet_frame(G, cid, f, flip=False, scale=1):
    sh = Image.open(os.path.join(G, f"{cid}.png")).convert("RGBA")
    fr = sh.crop((f * 60, 0, f * 60 + 60, 48))
    if flip:
        fr = ImageOps.mirror(fr)
    if scale != 1:
        fr = fr.resize((60 * scale, 48 * scale), Image.NEAREST)
    return fr


def keyart(G, characters=False):
    """The homepage background: the Sakura District with drifting petals.
    characters=True adds the old battle (heroes and foes layers) back in."""
    W, H, N = 480, 270, 8
    bg = Image.open(os.path.join(G, "bg-1.png")).convert("RGBA")
    idle = [0, 1, 2, 1, 0, 1, 2, 1]
    strike = [0, 1, 2, 1, 8, 9, 10, 0]   # Ren winds up, strikes, recovers
    heroes = [  # id, feet x, feet y, frame cycle
        ("mika", 214, 214, idle), ("taro", 240, 204, idle[2:] + idle[:2]),
        ("kuro", 262, 220, idle[1:] + idle[:1]), ("ren", 290, 208, strike)]
    foes = [  # id, feet x, feet y, scale  (the left third stays clear for the page's title)
        ("ghost", 340, 206, 1), ("ninja", 362, 214, 1), ("boss", 432, 222, 2)]
    rnd = random.Random(7)
    petals = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.6, 1.6), rnd.choice([0, 1]))
              for _ in range(46)]
    L = {"bg": [], "foes": [], "heroes": [], "petals": []} if characters else {"bg": [], "petals": []}
    for f in range(N):
        L["bg"].append(bg.copy())
        if characters:
            hl = Image.new("RGBA", (W, H))
            for cid, fx, fy, cyc in heroes:
                hl.alpha_composite(sheet_frame(G, cid, cyc[f]), (fx - 25, fy - 43))
            L["heroes"].append(hl)
            fl = Image.new("RGBA", (W, H))
            for cid, fx, fy, s in foes:
                fr = sheet_frame(G, cid, idle[(f + 2) % N], flip=True, scale=s)
                fl.alpha_composite(fr, (fx - 34 * s, fy - 43 * s))
            L["foes"].append(fl)
        pl = Image.new("RGBA", (W, H))
        for x, y, sp, k in petals:
            px = int((x + f * 5 * sp) % W)
            py = int((y + f * 3 * sp) % H)
            c = (255, 183, 213, 255) if k else (255, 126, 182, 255)
            pl.putpixel((px, py), c)
            if px + 1 < W:
                pl.putpixel((px + 1, py), c)
            if py + 1 < H:
                pl.putpixel((px, py + 1), (255, 230, 240, 255))
        L["petals"].append(pl)
    out = os.path.join(HERE, "keyart.pxo")
    make_pxo(out, (W, H), 6, [(k, v) for k, v in L.items()], ["battle:1-8" if characters else "petals:1-8"])
    export(out, os.path.join(SITE, "assets", "keyart.png"), sheet=True)


OUT = (20, 10, 18, 255)
WOOD = [(94, 58, 26, 255), (138, 90, 43, 255), (168, 111, 56, 255), (201, 141, 79, 255)]


def sign(G):
    """A wooden signboard reading SOON, in the game's super-move font."""
    font = Image.open(os.path.join(G, "ui/super-font.png")).convert("RGBA")
    W, H = 72, 64
    post = Image.new("RGBA", (W, H))
    for x0 in (14, 54):
        for y in range(26, H):
            for x in range(x0 - 3, x0 + 3):
                c = OUT if x in (x0 - 3, x0 + 2) else WOOD[1] if x < x0 else WOOD[0]
                post.putpixel((x, y), c)
    board = Image.new("RGBA", (W, H))
    for y in range(4, 36):
        for x in range(2, W - 2):
            edge = y in (4, 35) or x in (2, W - 3)
            plank = (y - 5) // 8
            c = OUT if edge else WOOD[3] if y == 5 + plank * 8 else WOOD[2] if plank % 2 == 0 else WOOD[1]
            if not edge and (y - 5) % 8 == 7:
                c = WOOD[0]
            board.putpixel((x, y), c)
    for nx in (6, W - 8):  # nails
        for ny in (8, 31):
            board.putpixel((nx, ny), OUT)
    text = Image.new("RGBA", (W, H))
    x = 13
    for ch in "SOON":
        i = GLYPHS.index(ch)
        text.alpha_composite(font.crop((i * 20, 0, i * 20 + 20, 20)), (x, 10))
        x += WIDTHS[i] + 1
    out = os.path.join(HERE, "sign.pxo")
    make_pxo(out, (W, H), 1, [("post", [post]), ("board", [board]), ("text", [text])])
    export(out, os.path.join(SITE, "assets", "sign.png"))


def ground(G):
    """A strip of the Sakura District bridge (fence and planks), for the page's floor bands."""
    bg = Image.open(os.path.join(G, "bg-1.png")).convert("RGBA")
    strip = bg.crop((0, 136, 480, 192))
    out = os.path.join(HERE, "ground.pxo")
    make_pxo(out, strip.size, 1, [("bridge", [strip])])
    export(out, os.path.join(SITE, "assets", "ground.png"))


def beta(G):
    """A swallowtail ribbon reading BETA, in the game's super-move font."""
    font = Image.open(os.path.join(G, "ui/super-font.png")).convert("RGBA")
    W, H = 72, 28
    RED = [(122, 18, 46, 255), (196, 34, 74, 255), (255, 61, 110, 255), (255, 140, 170, 255)]
    rib = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            notch = 6 - abs(y - H // 2) * 6 // (H // 2)  # swallowtail cut at both ends
            if x < notch or x >= W - notch:
                continue
            edge = y in (0, H - 1) or x == notch or x == W - notch - 1
            c = OUT if edge else RED[3] if y == 1 else RED[0] if y >= H - 3 else RED[2] if y < H // 2 else RED[1]
            rib.putpixel((x, y), c)
    text = Image.new("RGBA", (W, H))
    word = "BETA"
    tw = sum(WIDTHS[GLYPHS.index(c)] + 1 for c in word) - 1
    x = (W - tw) // 2 - 1
    for ch in word:
        i = GLYPHS.index(ch)
        text.alpha_composite(font.crop((i * 20, 0, i * 20 + 20, 20)), (x, 4))
        x += WIDTHS[i] + 1
    out = os.path.join(HERE, "beta.pxo")
    make_pxo(out, (W, H), 1, [("ribbon", [rib]), ("text", [text])])
    export(out, os.path.join(SITE, "assets", "beta.png"))


# Social glyphs, 10 px wide, drawn on a 16x16 tile
X_GLYPH = [
    "WWWW.....W",
    ".W..W...W.",
    ".W..W..W..",
    "..W..WW...",
    "...W..W...",
    "...W..W...",
    "...WW..W..",
    "..W..W..W.",
    ".W...W..W.",
    "W.....WWWW",
]
DISCORD_GLYPH = [
    ".WWW..WWW.",
    "WWWWWWWWWW",
    "WWWWWWWWWW",
    "WW..WW..WW",
    "WW..WW..WW",
    "WWWWWWWWWW",
    "WWWW..WWWW",
    ".WW....WW.",
]
GLOBE_GLYPH = [  # small and up in the top-left corner: the current language's flag sits bottom-right
    "..WWW..",
    ".WW.WW.",
    "W.W.W.W",
    "WWWWWWW",
    "W.W.W.W",
    ".WW.WW.",
    "..WWW..",
]


def social_icon(glyph, top, base, hi, lo, shade, left=3):
    """One 16x16 button: ink outline, gold rim, bevelled colour face, white glyph with a drop shade."""
    N = 16
    shape = {(x, y) for y in range(N) for x in range(N) if min(x, N - 1 - x) + min(y, N - 1 - y) >= 2}

    def erode(m):
        return {(x, y) for (x, y) in m if {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} <= m}

    rim = erode(shape)
    face = erode(rim)
    tile = Image.new("RGBA", (N, N))
    for x, y in shape - rim:
        tile.putpixel((x, y), OUT)
    for x, y in rim - face:
        tile.putpixel((x, y), hexc("#ffe27a") if x + y < N - 1 else hexc("#c9861a"))
    for x, y in face:
        c = hi if y == 2 or x == 2 else lo if y == N - 3 or x == N - 3 else base
        tile.putpixel((x, y), c)
    art = Image.new("RGBA", (N, N))
    ink = {(left + gx, top + gy) for gy, row in enumerate(glyph) for gx, ch in enumerate(row) if ch == "W"}
    for x, y in ink:  # shade only under the glyph's lowest pixel in each column, never inside holes
        if not any((x, yy) in ink for yy in range(y + 1, N)) and (x, y + 1) in face:
            art.putpixel((x, y + 1), shade)
    for x, y in ink:
        art.putpixel((x, y), (255, 255, 255, 255))
    return tile, art


def social(G):
    """X, Discord and language (globe) buttons."""
    icons = {
        "x": (X_GLYPH, 3, hexc("#16131c"), hexc("#34303e"), hexc("#0a090c"), hexc("#55505f")),
        "discord": (DISCORD_GLYPH, 4, hexc("#5865f2"), hexc("#7d88f6"), hexc("#4550cc"), hexc("#323b9e")),
        "globe": (GLOBE_GLYPH, 3, hexc("#1d8f84"), hexc("#3fb7a9"), hexc("#12655d"), hexc("#0d4a44"), 3),
    }
    for name, spec in icons.items():
        tile, art = social_icon(*spec)
        out = os.path.join(HERE, f"icon-{name}.pxo")
        make_pxo(out, (16, 16), 1, [("tile", [tile]), ("glyph", [art])])
        export(out, os.path.join(SITE, "assets", "ui", f"i-{name}.png"))


FW, FH = 13, 9  # a flag's face; the ink outline makes it 15 x 11
FWHITE = (248, 246, 242, 255)
TR_MOON = [  # Turkey's crescent and star, W = white
    ".............",
    "...WWWW......",
    "..WWW........",
    "..WW.....W...",
    "..WW....WWW..",
    "..WW.....W...",
    "..WWW........",
    "...WWWW......",
    ".............",
]


def flag_face(code):
    """The face of one language's flag, drawn pixel by pixel at 13 x 9."""
    im = Image.new("RGBA", (FW, FH))
    px = im.load()
    for y in range(FH):
        for x in range(FW):
            if code == "en":  # United States: 9 stripes, a blue canton with white dots
                c = hexc("#b22234") if y % 2 == 0 else FWHITE
                if x <= 5 and y <= 4:
                    c = FWHITE if (y in (1, 3) and x in (1, 3)) or (y == 2 and x in (2, 4)) else hexc("#3c3b6e")
            elif code == "pt":  # Brazil: green, yellow diamond, blue globe
                c = hexc("#009c3b")
                if abs(x - 6) / 5.6 + abs(y - 4) / 3.9 <= 1:
                    c = hexc("#fedf00")
                if abs(x - 6) + abs(y - 4) <= 2 and abs(y - 4) <= 1:
                    c = hexc("#002776")
            elif code == "es":  # Spain: red, wide yellow, red (too small for the arms)
                c = hexc("#aa151b") if y < 2 or y > 6 else hexc("#f1bf00")
            elif code == "fil":  # Philippines: blue over red, white triangle, golden sun
                c = hexc("#0038a8") if y <= 4 else hexc("#ce1126")
                if x <= 4 - abs(y - 4):
                    c = FWHITE
                if (x, y) in {(1, 3), (0, 4), (1, 4), (2, 4), (1, 5)}:
                    c = hexc("#fcd116")
            elif code == "tr":  # Turkey: red, white crescent and star
                c = FWHITE if TR_MOON[y][x] == "W" else hexc("#e30a17")
            elif code == "id":  # Indonesia: red over white
                c = hexc("#ce1126") if y <= 4 else FWHITE
            px[x, y] = c
    return im


MINI_FLAGS = {  # 8 x 5 faces for the corner of the language button; W = white
    "en": (["BBBRRRRR", "BWBWWWWW", "BBBRRRRR", "WWWWWWWW", "RRRRRRRR"], {"R": "#b22234", "B": "#3c3b6e"}),
    "pt": (["GGGYYGGG", "GYYYYYYG", "YYYBBYYY", "GYYYYYYG", "GGGYYGGG"], {"G": "#009c3b", "Y": "#fedf00", "B": "#002776"}),
    "es": (["RRRRRRRR", "YYYYYYYY", "YYYYYYYY", "YYYYYYYY", "RRRRRRRR"], {"R": "#aa151b", "Y": "#f1bf00"}),
    "fil": (["WBBBBBBB", "WWBBBBBB", "WYWBBBBB", "WWRRRRRR", "WRRRRRRR"], {"B": "#0038a8", "R": "#ce1126", "Y": "#fcd116"}),
    "tr": (["RRWWRRRR", "RWRRRWRR", "RWRRWWWR", "RWRRRWRR", "RRWWRRRR"], {"R": "#e30a17"}),
    "id": (["RRRRRRRR", "RRRRRRRR", "RRRRRRRR", "WWWWWWWW", "WWWWWWWW"], {"R": "#ce1126"}),
}


def flags(G):
    """For each language: a 15 x 11 flag for the list, and a 10 x 7 one for the button's corner."""
    for code in ("en", "pt", "es", "fil", "tr", "id"):
        ink = Image.new("RGBA", (FW + 2, FH + 2), OUT)
        face = Image.new("RGBA", (FW + 2, FH + 2))
        face.paste(flag_face(code), (1, 1))
        out = os.path.join(HERE, f"flag-{code}.pxo")
        make_pxo(out, (FW + 2, FH + 2), 1, [("outline", [ink]), ("flag", [face])])
        export(out, os.path.join(SITE, "assets", "ui", f"flag-{code}.png"))

        rows, pal = MINI_FLAGS[code]
        ink = Image.new("RGBA", (10, 7), OUT)
        face = Image.new("RGBA", (10, 7))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                face.putpixel((x + 1, y + 1), FWHITE if ch == "W" else hexc(pal[ch]))
        out = os.path.join(HERE, f"flag-{code}-mini.pxo")
        make_pxo(out, (10, 7), 1, [("outline", [ink]), ("flag", [face])])
        export(out, os.path.join(SITE, "assets", "ui", f"flag-{code}-mini.png"))


if __name__ == "__main__":
    G = sys.argv[1]
    only = sys.argv[2:]
    for name, fn in [("logo", logo), ("keyart", keyart), ("sign", sign), ("ground", ground), ("beta", beta),
                     ("social", social), ("flags", flags)]:
        if not only or name in only:
            fn(G)
