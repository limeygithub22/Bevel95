#!/usr/bin/env python3
"""Builds the Plex art masters (art/assets/plex/*.rgba and art/assets/plex4/*.rgba) from the
real Longhorn "Plex" desktop theme (the Plex M4 port: `Plex.msstyles` and
`Shell/NormalColor/Shellstyle.dll` of the Plex theme zip).

Run it with the unpacked theme folder:

    python3 tools/dev/plex_real_assets.py /path/to/Plex

It needs `pefile` and `pillow`. The bitmaps inside the theme are its own; this script unpacks
them, makes their key colours (magenta, pure red) and their own alpha straight RGBA, fits them
into the shapes Bevel95's paint path expects (the same shapes as the XP Luna masters in
art/assets/xp) and writes one `.rgba` file per picture.

The outputs:
- the bar's masters (`taskbar`, `start-button`, ...), used by `core::xp` for the Plex bar
  (`plex/...` keys in art/src/plex.rs), and their 4x masters (`plex4/...`, art/src/plex4.rs);
- the rest (`luna-frame-caption`, `menu-band`, ...), registered in art/src/plex.rs under the
  SAME names as XP's (`xp/...`) but for Look::WinXp: `core` looks them up through `art::pic`
  and picks them while the Plex style is active (only when the picture has the same length as
  XP's, so every master here is cut or fitted to XP's shape).

Plex's folder window pictures are fitted to XP's shapes too: the blue ToolbarBackground as the
rebar (320x13), the light blue toolbar buttons, the split dropdown and its glyph, and the combo
glyph (10x28). Plex's own menu group button (29x63) does not fit XP's shape and is left as it
is; the Plex folder window's text colours are Plex's (`core::folder::xp_bar`).
"""
import os
import stat
import struct
import sys

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
XP = os.path.join(ROOT, "art", "assets", "xp")
PLEX = os.path.join(ROOT, "art", "assets", "plex")
PLEX4 = os.path.join(ROOT, "art", "assets", "plex4")


def pe_resources(path):
    """Every resource of a PE file: {(type, name): bytes} (names as the 8-bit pair strings)."""
    import pefile

    pe = pefile.PE(path)
    out = {}

    def name_of(e):
        return e.name.string.decode("latin1") if e.name else str(e.struct.Id)

    def walk(entries, path):
        for e in entries:
            n = name_of(e)
            if hasattr(e, "directory"):
                walk(e.directory.entries, path + [n])
            else:
                out[tuple(path + [n])] = pe.get_data(e.data.struct.OffsetToData, e.data.struct.Size)

    walk(pe.DIRECTORY_ENTRY_RESOURCE.entries, [])
    return out


def dib_image(data):
    """A DIB (BITMAPINFOHEADER...) as straight RGBA; key colours magenta and pure red are see-through."""
    hsize, w, h, planes, bpp, comp, imgsize, _, _, used, _ = struct.unpack("<IiiHHIIiiII", data[:40])
    pal_off = hsize
    if bpp <= 8:
        nclr = used or (1 << bpp)
        pal = data[pal_off : pal_off + nclr * 4]
        off = pal_off + nclr * 4
    else:
        pal = b""
        off = 40 if comp == 3 else pal_off
    bottom_up = h > 0
    h = abs(h)
    stride = ((w * bpp + 31) // 32) * 4
    raw = data[off : off + stride * h]
    im = Image.new("RGBA", (w, h))
    px = im.load()
    has_alpha = bpp == 32 and any(raw[i] != 0 for i in range(3, len(raw), 4))
    for y in range(h):
        sy = h - 1 - y if bottom_up else y
        row = raw[sy * stride : (sy + 1) * stride]
        for x in range(w):
            if bpp == 32:
                b, g, r, a = row[x * 4 : x * 4 + 4]
                if not has_alpha:
                    a = 255
            elif bpp == 24:
                b, g, r = row[x * 3 : x * 3 + 3]
                a = 255
            elif bpp == 8:
                i = min(row[x], len(pal) // 4 - 1) if pal else 0
                b, g, r = pal[i * 4 : i * 4 + 3]
                a = 255
            elif bpp == 4:
                i = (row[x // 2] >> (4 if x % 2 else 0)) & 15
                b, g, r = pal[i * 4 : i * 4 + 3]
                a = 255
            else:
                i = (row[x // 8] >> (7 - x % 8)) & 1
                b, g, r = pal[i * 4 : i * 4 + 3]
                a = 255
            if (r, g, b) in ((255, 0, 255), (255, 0, 0)):
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (r, g, b, a)
    return im


def load(images, name):
    for key, data in images.items():
        if key[-2] == name and key[0] == "2":
            return dib_image(data)
    raise KeyError(name)


def rgba_file(path, w, h):
    """A Bevel95 .rgba master (straight RGBA bytes)."""
    data = open(path, "rb").read()
    return Image.frombytes("RGBA", (w, h), data)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def states(im, n):
    """`im` cut into `n` states stacked top to bottom."""
    h = im.height // n
    return [im.crop((0, i * h, im.width, (i + 1) * h)) for i in range(n)]


def blit(dst, src, dx, dy):
    """`src` laid over `dst` at (dx, dy) (straight alpha over, dst empty where nothing is there)."""
    d, s = dst.load(), src.load()
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = s[x, y]
            if a == 0:
                continue
            X, Y = dx + x, dy + y
            if not (0 <= X < dst.width and 0 <= Y < dst.height):
                continue
            if a == 255:
                d[X, Y] = (r, g, b, 255)
                continue
            dr, dg, db, da = d[X, Y]
            oa = a + da * (255 - a) / 255
            f = lambda sc, dc: int(round((sc * a + dc * da * (255 - a) / 255) / oa))
            d[X, Y] = (f(r, dr), f(g, dg), f(b, db), int(round(oa)))


def resize_area(im, dw, dh):
    """Straight RGBA `im` resampled to `dw` x `dh` by area in premultiplied colour (so a
    see-through edge never picks up dark or green fringe)."""
    sw, sh = im.size
    if (sw, sh) == (dw, dh):
        return im.copy()
    src = im.load()
    out = Image.new("RGBA", (dw, dh))
    px = out.load()

    def premul(x, y):
        r, g, b, a = src[x, y]
        return a, r * a, g * a, b * a

    for oy in range(dh):
        y0, y1 = oy * sh, (oy + 1) * sh
        iy0, iy1 = y0 // dh, (y1 + dh - 1) // dh
        for ox in range(dw):
            x0, x1 = ox * sw, (ox + 1) * sw
            ix0, ix1 = x0 // dw, (x1 + dw - 1) // dw
            s = [0.0, 0.0, 0.0, 0.0]
            total = 0.0
            for iy in range(iy0, min(iy1, sh)):
                wy = max(0, min((iy + 1) * dh, y1) - max(iy * dh, y0))
                if not wy:
                    continue
                for ix in range(ix0, min(ix1, sw)):
                    wt = wy * max(0, min((ix + 1) * dw, x1) - max(ix * dw, x0))
                    if not wt:
                        continue
                    p = premul(ix, iy)
                    for k in range(4):
                        s[k] += p[k] * wt
                    total += wt
            if not total or s[0] <= 0:
                px[ox, oy] = (0, 0, 0, 0)
                continue
            s = [v / total for v in s]
            a = s[0]
            c = lambda v: int(max(0, min(255, round(v / a))))
            px[ox, oy] = (c(s[1]), c(s[2]), c(s[3]), int(max(0, min(255, round(a)))))
    return out


def fit_states(im, n, dw, dh):
    """`im` (its `n` states stacked) each resampled to `dw` x `dh`, stacked again."""
    out = Image.new("RGBA", (dw, dh * n))
    for i, st in enumerate(states(im, n)):
        out.paste(resize_area(st, dw, dh), (0, i * dh))
    return out


def fit_states_at(im, offsets, h, dw, dh):
    """`im`'s states cut at row `y` in `offsets`, each `h` rows tall, resampled to `dw` x `dh`,
    stacked again, one under the other."""
    out = Image.new("RGBA", (dw, dh * len(offsets)))
    for i, y in enumerate(offsets):
        out.paste(resize_area(im.crop((0, y, im.width, y + h)), dw, dh), (0, i * dh))
    return out


def folder_rebar(ms):
    """XP's rebar shape 320x13 from Plex's ToolbarBackground 314x11: Plex's blue gradient
    (brighter in the middle), every row the same; XP's theme engine stretches it over the whole
    rebar, the menu band, the buttons band and the address band."""
    return resize_area(load(ms, "PLEX_TOOLBARBACKGROUND_BMP"), 320, 13)


def up4(im):
    """The 4x master of a 1x picture (each pixel 4 by 4, crisp)."""
    return im.resize((im.width * 4, im.height * 4), Image.NEAREST)


def rounded_mask(w, h, x0, y0, x1, y1, r):
    """A mask of a rounded rectangle whose right corners are round and left corners square."""
    S = 4
    big = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=255)
    d.rectangle([x0 * S, y0 * S, (x0 + r) * S, y1 * S], fill=255)
    return big.resize((w, h), Image.BOX)


def save(directory, name, im, size=None):
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    if size is not None:
        assert im.size == size, f"{name}: {im.size} != {size}"
    path = os.path.join(directory, name + ".rgba")
    with open(path, "wb") as f:
        f.write(im.tobytes())
    print(f"{os.path.basename(directory)}/{name:26s} {im.width}x{im.height} {os.path.getsize(path)} bytes")


# ---- The bar's own pictures (Plex M4 look: light blue gradient bar, rounded blue Start
# button with the Longhorn flag and white "start"; task buttons flat until hot or in front) ----

def taskbar_image(h):
    """The bar's band `h` rows tall: the dark top line, its light line, then the light blue
    gradient (colours of the Plex bar on the Longhorn reference screenshots)."""
    im = Image.new("RGBA", (50, h))
    px = im.load()
    for y in range(h):
        if y == 0:
            c = (52, 97, 162)
        elif y == 1:
            c = (113, 158, 213)
        else:
            c = lerp((93, 132, 190), (118, 151, 212), (y - 2) / max(1, h - 3))
        for x in range(50):
            px[x, y] = c + (255,)
    return im


START_COLORS = {
    # top, bottom, border: normal, under the pointer, pressed (Start menu open).
    0: ((55, 94, 156), (96, 139, 194), (72, 108, 174)),
    1: ((150, 210, 250), (88, 160, 230), (60, 132, 205)),
    2: ((48, 84, 146), (88, 128, 185), (64, 98, 164)),
}


def start_face(h, y0, y1, state):
    """The Start button's face, 99 wide: a rounded blue button from x 0 to 92 (its right
    corners round, its left at the screen's edge), rows `y0` to `y1`."""
    top, bot, border = START_COLORS[state]
    im = Image.new("RGBA", (99, h), (0, 0, 0, 0))
    px = im.load()
    mask = rounded_mask(99, h, 0, y0, 92, y1, 5)
    mk = mask.load()
    on = lambda x, y: 0 <= x < 99 and 0 <= y < h and mk[x, y] >= 128
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        fill = lerp(top, bot, t)
        for x in range(0, 93):
            if not on(x, y):
                continue
            edge = x == 0 or y == y0 or y == y1 or not (on(x - 1, y) and on(x + 1, y) and on(x, y - 1) and on(x, y + 1))
            if edge:
                c = border
            elif y == y0 + 1:
                c = lerp(fill, (255, 255, 255), 0.30)
            else:
                c = fill
            px[x, y] = c + (255,)
    return im


def start_word_images(ms):
    """The Longhorn flag and the white "start" word from PLEX_STARTBUTTON_BMP (60x90, three
    30-row states): the 1x word master (72x90, the picture drawn at x 8 on the bar) and the
    4x word (164x64), word shadow (transparent: the word carries its own shadow) and flag
    (100x80)."""
    sb = load(ms, "PLEX_STARTBUTTON_BMP")
    word1 = Image.new("RGBA", (72, 90), (0, 0, 0, 0))
    word4 = shadow4 = flag4 = None
    for s in range(3):
        st = sb.crop((0, s * 30, 60, s * 30 + 30))
        flag = st.crop((3, 4, 21, 22))  # 18x18
        word = st.crop((26, 5, 58, 21))  # 32x16
        blit(word1, flag, 2, 5 + s * 30)
        blit(word1, word, 26, 8 + s * 30)
        if s == 0:
            canvas = Image.new("RGBA", (41, 16), (0, 0, 0, 0))
            blit(canvas, word, 0, 0)
            word4 = up4(canvas)
            fc = Image.new("RGBA", (25, 20), (0, 0, 0, 0))
            blit(fc, flag, 0, 0)
            flag4 = up4(fc)
    shadow4 = Image.new("RGBA", (41 * 4, 16 * 4), (0, 0, 0, 0))
    return word1, word4, shadow4, flag4


# ---- The window frame ----

GLYPH_COLORS = {
    # normal, hot, pressed, disabled; active then inactive (the Plex glyphs are light on dark;
    # on Plex's light caption buttons they are dark blue, white when pressed).
    0: (32, 70, 140),
    1: (18, 52, 122),
    2: (250, 252, 255),
    3: (150, 165, 195),
    4: (58, 94, 162),
    5: (42, 78, 148),
    6: (250, 252, 255),
    7: (165, 178, 205),
}

CAPTION_BUTTON = {
    # top, bottom, border
    0: ((196, 215, 246), (138, 176, 230), (92, 132, 196)),
    1: ((225, 238, 255), (150, 194, 246), (70, 150, 225)),
    2: ((112, 148, 208), (88, 122, 184), (56, 96, 165)),
    3: ((214, 222, 234), (188, 198, 214), (140, 158, 185)),
    4: ((172, 194, 232), (140, 168, 220), (112, 140, 190)),
    5: ((196, 212, 242), (156, 184, 228), (92, 150, 210)),
    6: ((120, 148, 198), (100, 128, 180), (72, 104, 164)),
    7: ((200, 210, 224), (178, 190, 208), (150, 164, 188)),
}


def recolour_glyph(im):
    """A Plex glyph picture (13x104, 8 states) in the dark-blue colours Plex's light caption
    buttons use, keeping its alpha shapes."""
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for s, st in enumerate(states(im, 8)):
        col = GLYPH_COLORS[s % 8]
        src, dst = st.load(), out.load()
        for y in range(st.height):
            for x in range(st.width):
                a = src[x, y][3]
                if a:
                    dst[x, y + s * 13] = col + (a,)
    return out


def caption_face(state):
    """A caption button's face, 21x21: a small rounded light button (2 in 1), its top a
    little lighter."""
    top, bot, border = CAPTION_BUTTON[state]
    im = Image.new("RGBA", (21, 21), (0, 0, 0, 0))
    px = im.load()
    mask = rounded_mask(21, 21, 1, 1, 19, 19, 3)
    mk = mask.load()
    on = lambda x, y: 0 <= x < 21 and 0 <= y < 21 and mk[x, y] >= 128
    for y in range(1, 20):
        fill = lerp(top, bot, (y - 1) / 18)
        for x in range(1, 20):
            if not on(x, y):
                continue
            edge = not (on(x - 1, y) and on(x + 1, y) and on(x, y - 1) and on(x, y + 1))
            if edge:
                c = border
            elif y == 2:
                c = lerp(fill, (255, 255, 255), 0.45)
            else:
                c = fill
            px[x, y] = c + (255,)
    return im


def caption_buttons():
    out = Image.new("RGBA", (21, 21 * 8), (0, 0, 0, 0))
    for s in range(8):
        out.paste(caption_face(s), (0, s * 21))
    return out


# ---- The Start menu's panels ----

def panel_cols(w, border, light, body, right_light=True):
    """The column colours of a Plex Start menu panel `w` wide: the border, the light inner
    line and the body (the Plex StartPanel pictures' own pattern)."""
    cols = [border] * w
    cols[1] = light
    for x in range(2, w - 1):
        cols[x] = body
    if right_light:
        cols[w - 2] = light
    cols[w - 1] = border
    return cols


def row_panel(w, rows):
    """A panel `w` wide from a list of rows, each a list of `w` (r, g, b) columns."""
    im = Image.new("RGBA", (w, len(rows)))
    px = im.load()
    for y, row in enumerate(rows):
        for x in range(w):
            c = row[x]
            px[x, y] = tuple(c) + (255,)
    return im


def menu_band(ms):
    """StartPanel.UserPane 120x63: the Plex band's border, its light inner line and its vertical
    blue gradient (its own colours, row by row)."""
    src = load(ms, "PLEX_STARTUSERPANEL_BMP")
    border, light = src.getpixel((0, 3))[:3], src.getpixel((1, 3))[:3]
    rowb = [src.getpixel((0, y))[:3] for y in range(63)]
    rowl = [src.getpixel((1, y))[:3] for y in range(63)]
    rowi = [src.getpixel((5, y))[:3] for y in range(63)]
    rows = []
    for y in range(63):
        cols = [border] * 120
        if y == 0:
            cols = [rowb[0]] * 120
        else:
            cols[1] = rowl[y]
            for x in range(2, 118):
                cols[x] = rowi[y]
            cols[118] = rowl[y]
            cols[119] = rowb[y]
        rows.append(cols)
    return row_panel(120, rows)


def menu_left(ms):
    """ProgList 156x4: the Plex MFU background's border, light inner line and body blue."""
    src = load(ms, "PLEX_STARTPANELMFUBACKGROUND_BMP")
    border, light, body = src.getpixel((0, 2))[:3], src.getpixel((1, 2))[:3], src.getpixel((5, 2))[:3]
    cols = panel_cols(156, border, light, body, right_light=False)
    return row_panel(156, [cols] * 4)


def menu_right(ms):
    """PlacesList 180x6: the border rows (top and bottom), the light inner line and the body."""
    src = load(ms, "PLEX_STARTPANELPLACESBACKGROUND_BMP")
    border, light, body = src.getpixel((0, 2))[:3], src.getpixel((1, 2))[:3], src.getpixel((5, 2))[:3]
    cols = panel_cols(180, border, light, body)
    return row_panel(180, [[border] * 180, cols, cols, cols, cols, [border] * 180])


def menu_logoff(ms):
    """Logoff 97x39: the Plex logoff band's border, light inner line and body blue."""
    src = load(ms, "PLEX_STARTPANELLOGOFFBACKGROUND_BMP")
    border, light, body = src.getpixel((0, 2))[:3], src.getpixel((1, 2))[:3], src.getpixel((5, 2))[:3]
    cols = panel_cols(97, border, light, body)
    return row_panel(97, [[border] * 97] + [cols] * 38)


def menu_more(ms):
    """MorePrograms 4x2: the left column's own edge (border, light) and body blue."""
    src = load(ms, "PLEX_STARTPANELMFUBACKGROUND_BMP")
    border, light, body = src.getpixel((0, 2))[:3], src.getpixel((1, 2))[:3], src.getpixel((5, 2))[:3]
    cols = [border, light, body, body]
    return row_panel(4, [cols, cols])


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = sys.argv[1]
    ms = pe_resources(os.path.join(src, "Plex.msstyles"))
    sh = pe_resources(os.path.join(src, "Shell", "NormalColor", "Shellstyle.dll"))
    os.makedirs(PLEX, exist_ok=True)
    os.makedirs(PLEX4, exist_ok=True)

    # ---- The bar's own masters (plex/... keys) ----
    save(PLEX, "taskbar", taskbar_image(30), (50, 30))
    faces = [start_face(30, 2, 29, s) for s in range(3)]
    save(PLEX, "start-button", stacked(faces), (99, 90))
    word1, word4, shadow4, flag4 = start_word_images(ms)
    save(PLEX, "start-word", word1, (72, 90))
    task_button = load(ms, "PLEX_TASKBANDBUTTON_BMP")  # 26x168, 6 states of 26x28
    save(PLEX, "task-button", task_button, (26, 168))
    task_flash = load(ms, "PLEX_TASKBANDFLASHBUTTON_BMP")  # 26x28
    save(PLEX, "task-flash", task_flash, (26, 28))
    tr = load(ms, "PLEX_TASKBARTRAY_BMP")  # 15x150, all pure red (see-through)
    tr28 = tr.crop((0, 0, 15, 28))
    tray = Image.new("RGBA", (110, 28))
    for i in range(8):
        tray.paste(tr28, (i * 15, 0))
    tray.paste(tr28.crop((0, 0, 10, 28)), (105, 0))
    save(PLEX, "tray", tray, (110, 28))
    closed = load(ms, "PLEX_TRAYCHEVRONHORIZONTAL_BMP")  # 20x57, 3 states of 20x19
    opened = load(ms, "PLEX_TRAYCHEVRONHORIZONTALOPEN_BMP")
    chevron = Image.new("RGBA", (19, 120), (0, 0, 0, 0))
    for i, st in enumerate(states(closed, 3) + states(opened, 3)):
        chevron.paste(resize_area(st, 19, 20), (0, i * 20))
    save(PLEX, "tray-chevron", chevron, (19, 120))
    save(PLEX, "quick-button", load(ms, "PLEX_TASKBANDBUTTONNOEDGE_BMP"), (13, 168))  # 13x168
    save(PLEX, "quick-chevron", load(ms, "PLEX_TASKBARCHEVRON_BMP"), (8, 72))  # 8x72
    save(PLEX, "quick-icons", rgba_file(os.path.join(XP, "quick-icons.rgba"), 16, 32), (16, 32))

    # ---- The bar's 4x masters (plex4/... keys; the same sizes as xp4/...) ----
    save(PLEX4, "taskbar", up4(taskbar_image(28)), (200, 112))
    for name, state in [("normal", 0), ("hot", 1), ("pressed", 2)]:
        save(PLEX4, f"start-button-{name}", up4(start_face(33, 2, 32, state)), (396, 132))
    save(PLEX4, "start-word", word4, (164, 64))
    save(PLEX4, "start-word-shadow", shadow4, (164, 64))
    save(PLEX4, "start-flag", flag4, (100, 80))
    one = states(task_button, 6)
    for name, state in [("normal", 0), ("hot", 1), ("in-front", 4), ("in-front-hot", 5)]:
        save(PLEX4, f"task-button-{name}", up4(one[state]), (104, 112))
    save(PLEX4, "task-button-flashing", up4(task_flash), (104, 112))
    save(PLEX4, "tray", up4(tray), (440, 112))
    q = states(rgba_file(os.path.join(PLEX, "quick-button.rgba"), 13, 168), 6)
    quick4 = Image.new("RGBA", (52, 112 * 6), (0, 0, 0, 0))
    for i, st in enumerate(q):
        quick4.paste(up4(st), (0, i * 112))
    save(PLEX4, "quick-button", quick4, (52, 672))
    chev = states(chevron, 6)
    for i, name in enumerate(["closed-normal", "closed-hot", "closed-pressed", "open-normal", "open-hot", "open-pressed"]):
        save(PLEX4, f"tray-chevron-{name}", up4(chev[i]), (76, 80))

    # ---- The window frame (xp/... names) ----
    save(PLEX, "luna-frame-caption", fit_states(load(ms, "PLEX_FRAMECAPTION_BMP"), 2, 66, 29), (66, 58))
    save(PLEX, "luna-frame-maximized", fit_states(load(ms, "PLEX_FRAMEMAXIMIZED_BMP"), 2, 66, 29), (66, 58))
    save(PLEX, "luna-frame-left", load(ms, "PLEX_FRAMELEFT_BMP"), (5, 62))
    save(PLEX, "luna-frame-right", load(ms, "PLEX_FRAMERIGHT_BMP"), (5, 62))
    save(PLEX, "luna-frame-bottom", load(ms, "PLEX_FRAMEBOTTOM_BMP"), (49, 10))
    # Plex's CaptionButton picture is empty: the buttons are small light faces (Plex's caption
    # glyphs are light on dark, so they take Plex's own shapes in dark blue here).
    faces8 = caption_buttons()
    save(PLEX, "luna-caption-button", faces8, (21, 168))
    save(PLEX, "luna-close-button", caption_buttons(), (21, 168))
    for name, res in [
        ("minimize", "PLEX_MINIMIZEGLYPH_BMP"),
        ("maximize", "PLEX_MAXIMIZEGLYPH_BMP"),
        ("restore", "PLEX_RESTOREGLYPH_BMP"),
        ("close", "PLEX_CLOSEGLYPH_BMP"),
        ("help", "PLEX_HELPGLYPH_BMP"),
    ]:
        save(PLEX, f"luna-glyph-{name}", recolour_glyph(load(ms, res)), (13, 104))

    # ---- The controls and the scroll bars ----
    save(PLEX, "luna-push-button", fit_states(load(ms, "PLEX_BUTTON_BMP"), 5, 20, 23), (20, 115))
    save(PLEX, "luna-check-box", load(ms, "PLEX_CHECKBOX13_BMP"))
    save(PLEX, "luna-radio-button", load(ms, "PLEX_RADIOBUTTON13_BMP"))
    save(PLEX, "luna-group-box", load(ms, "PLEX_GROUPBOX_BMP"))
    save(PLEX, "luna-combo-button", load(ms, "PLEX_COMBOBUTTON_BMP"))
    save(PLEX, "luna-combo-glyph", load(ms, "PLEX_COMBOBUTTONGLYPH_BMP"))
    save(PLEX, "luna-tab-pane", load(ms, "PLEX_TABPANEEDGE_BMP"), (48, 48))
    save(PLEX, "luna-tab-body", load(ms, "PLEX_TABBACKGROUND_BMP").crop((0, 0, 10, 600)), (10, 600))
    save(PLEX, "luna-spin-up", load(ms, "PLEX_SPINBUTTONBACKGROUNDUP_BMP"))
    save(PLEX, "luna-spin-down", load(ms, "PLEX_SPINBUTTONBACKGROUNDDOWN_BMP"))
    save(PLEX, "luna-spin-up-glyph", load(ms, "PLEX_SPINUPGLYPH_BMP"))
    save(PLEX, "luna-spin-down-glyph", load(ms, "PLEX_SPINDOWNGLYPH_BMP"))
    # The scroll bars are 16 states of 17, 16 of 9, 4 of 15x22 and 22x15 (XP's shapes); Plex's
    # off by a row or a column are fitted state by state.
    save(PLEX, "scroll-arrows", fit_states(load(ms, "PLEX_SCROLLARROWS_BMP"), 16, 17, 17), (17, 272))
    save(PLEX, "scroll-glyphs", fit_states(load(ms, "PLEX_SCROLLARROWGLYPHS_BMP"), 16, 9, 9), (9, 144))
    save(PLEX, "scroll-thumb-v", fit_states(load(ms, "PLEX_SCROLLTHUMBVERTICAL_BMP"), 4, 15, 22), (15, 88))
    save(PLEX, "scroll-thumb-h", fit_states(load(ms, "PLEX_SCROLLTHUMBHORIZONTAL_BMP"), 4, 22, 15), (22, 60))
    save(PLEX, "scroll-gripper-v", load(ms, "PLEX_SCROLLTHUMBGRIPPERVERTICAL_BMP"), (8, 32))
    save(PLEX, "scroll-gripper-h", load(ms, "PLEX_SCROLLTHUMBGRIPPERHORIZONTAL_BMP"), (8, 32))
    shaft = resize_area(load(ms, "PLEX_SCROLLSHAFTVERTICAL_BMP"), 17, 17)
    save(PLEX, "scroll-track-v", stacked([shaft] * 4), (17, 68))
    shaft = resize_area(load(ms, "PLEX_SCROLLSHAFTHORIZONTAL_BMP"), 17, 17)
    save(PLEX, "scroll-track-h", stacked([shaft] * 4), (17, 68))

    # ---- The folder window (all fitted to XP's shapes: the blue rebar, its light blue buttons) ----
    save(PLEX, "folder-rebar", folder_rebar(ms), (320, 13))
    save(PLEX, "folder-button", fit_states(load(ms, "PLEX_TOOLBARBUTTONS_BMP"), 6, 20, 23), (20, 138))
    save(PLEX, "folder-split", fit_states(load(ms, "PLEX_TOOLBARBUTTONSSPLIT_BMP"), 6, 24, 23), (24, 138))
    save(PLEX, "folder-split-dropdown", load(ms, "PLEX_TOOLBARBUTTONSSPLITDROPDOWN_BMP"), (11, 138))
    save(PLEX, "folder-split-glyph", load(ms, "PLEX_TOOLBARBUTTONSSPLITDROPDOWNGLYPH_BMP"), (5, 18))
    save(PLEX, "folder-combo-button", load(ms, "PLEX_COMBOBUTTON_BMP"), (15, 64))
    # Plex's combo glyph is 13x37: 4 states starting at rows 0, 9, 18 and 27, each 9 rows tall;
    # XP's shape is 10x28 (4 states of 7).
    save(PLEX, "folder-combo-glyph", fit_states_at(load(ms, "PLEX_COMBOBUTTONGLYPH_BMP"), [0, 9, 18, 27], 9, 10, 7), (10, 28))
    header = load(ms, "PLEX_LISTVIEWHEADER_BMP")  # 18x90, 5 states: XP's 3 cut from the first 3
    save(PLEX, "folder-header-item", header.crop((0, 0, 18, 54)), (18, 54))
    save(PLEX, "folder-header-back", load(ms, "PLEX_LISTVIEWHEADERBACKGROUND_BMP"), (1, 17))
    save(PLEX, "tab-item", load(ms, "PLEX_TABITEMMIDDLE_BMP"), (18, 90))
    save(PLEX, "tree-glyph", load(ms, "PLEX_TREEEXPANDCOLLAPSE_BMP"), (9, 18))
    save(PLEX, "taskpane-header", rgba_file(os.path.join(XP, "taskpane-header.rgba"), 186, 21), (186, 21))
    # 21x92: the task pane's round button, 4 states of 23 (collapse, collapse hot, expand, expand
    # hot). Plex's shellstyle bitmaps 100/104/102/106 are 19x19 chevrons; pad each to 21x23.
    def pad_chevron(im):
        out = Image.new("RGBA", (21, 23), (0, 0, 0, 0))
        blit(out, im, 1, 1)
        return out
    save(PLEX, "taskpane-button", stacked(
        [pad_chevron(load(sh, n)) for n in ("100", "104", "102", "106")]), (21, 92))
    save(PLEX, "status-back", load(ms, "PLEX_STATUSBACKGROUND_BMP"), (68, 15))
    save(PLEX, "status-pane", load(ms, "PLEX_STATUSPANE_BMP"), (3, 15))

    # ---- The Start menu ----
    save(PLEX, "menu-band", menu_band(ms), (120, 63))
    save(PLEX, "menu-left", menu_left(ms), (156, 4))
    save(PLEX, "menu-right", menu_right(ms), (180, 6))
    save(PLEX, "menu-logoff", menu_logoff(ms), (97, 39))
    save(PLEX, "menu-logoff-buttons", stacked([
        load(ms, "PLEX_STARTPANELLOGOFFBUTTONS_BMP"),
        load(ms, "PLEX_STARTPANELLOGOFFBUTTONSHOT_BMP")]), (72, 48))
    save(PLEX, "menu-user-frame", load(ms, "PLEX_USERTILEBACKGROUND_BMP"), (55, 55))
    save(PLEX, "menu-more", menu_more(ms), (4, 2))
    save(PLEX, "menu-more-arrow", stacked([
        load(ms, "PLEX_STARTPANELMOREPROGARROW_BMP"),
        load(ms, "PLEX_STARTPANELMOREPROGARROWHOT_BMP")]), (16, 48))
    sep = load(ms, "PLEX_STARTPROGRAMSSEPARATOR_BMP")  # 134x1
    save(PLEX, "menu-separator-left", stacked([sep.resize((160, 1), Image.NEAREST)] * 2), (160, 2))
    save(PLEX, "menu-separator-right", stacked([sep] * 2), (134, 2))
    save(PLEX, "menu-group", load(ms, "PLEX_STARTGROUPBACKGROUND_BMP"))
    save(PLEX, "menu-group-button", load(ms, "PLEX_STARTGROUPTOOLBARBUTTON_BMP"))
    save(PLEX, "menu-group-separator", load(ms, "PLEX_STARTGROUPSEPERATOR_BMP"))
    save(PLEX, "menu-group-folder", rgba_file(os.path.join(ROOT, "art", "assets", "xp4", "icons", "folder-16.rgba"), 16, 16), (16, 16))


def stacked(parts):
    out = Image.new("RGBA", (parts[0].width, sum(p.height for p in parts)), (0, 0, 0, 0))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    return out


if __name__ == "__main__":
    main()
