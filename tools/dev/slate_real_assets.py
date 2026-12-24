#!/usr/bin/env python3
"""Builds the Windows Longhorn Slate art masters (art/assets/slate/*.rgba and
art/assets/slate4/*.rgba) from the supplied Longhorn Slate theme (Slate.msstyles,
Shell/NormalColor/shellstyle.dll and the Slate .ico files of Slate.7z).

Run it with the unpacked theme folder:

    python3 tools/dev/slate_real_assets.py /path/to/Slate

It needs `pefile` and `pillow`. Every picture is Slate's own bitmap from the theme
(fitted to Bevel95's XP shapes where the theme's differs by a row, a column or a
state's height), or newly drawn here where the Slate archive has no picture (the
Start button's Longhorn flag and white italic "start" word, quick launch's icons,
the Start menu's group folder and icons, the folder window's toolbar/key/Go icons
and a few dialog bits). No picture is taken from art/assets/xp.

Outputs:
- bar masters (`slate/...` at 1x, `slate4/...` at 4x, plus the Start menu 4x
  masters) used by `core::xp` / `core::xp4` while the Slate style is active;
- the XP-named pictures (`xp/...` for Look::WinXpSlate, same names and sizes as
  XP's) that `core::art` swaps in while Slate is active;
- the 4x window/folder masters (`slate4/window/...`, registered under the XP
  names `xp4/window/...`) and the Slate Start menu icons (`slate/icon/...`,
  registered under `xp4/icon/...`).
"""
import os
import stat
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SLATE = os.path.join(ROOT, "art", "assets", "slate")
SLATE4 = os.path.join(ROOT, "art", "assets", "slate4")
SLATE_ICONS = os.path.join(SLATE, "icon")
SLATE4_WINDOW = os.path.join(SLATE4, "window")
SLATE_SRC = os.path.join(ROOT, "art", "assets")

# The Slate palette (from Slate.msstyles' colour hints and bitmaps).
INK = (55, 55, 56)
SLATE_DARK = (72, 80, 82)
ORANGE = (240, 138, 36)
ORANGE_HOT = (255, 178, 70)
WHITE = (255, 255, 255)


def pe_resources(path):
    """Every resource of a PE file: {(type, name, lang): bytes}."""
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


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def states(im, n):
    h = im.height // n
    return [im.crop((0, i * h, im.width, (i + 1) * h)) for i in range(n)]


def blit(dst, src, dx, dy):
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
    """Straight RGBA `im` resampled to `dw` x `dh` by area in premultiplied colour."""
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


def stacked(parts):
    out = Image.new("RGBA", (parts[0].width, sum(p.height for p in parts)), (0, 0, 0, 0))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    return out


def up4(im):
    return im.resize((im.width * 4, im.height * 4), Image.NEAREST)


def nine_slice(im, dw, dh, m):
    """`im` stretched to `dw` x `dh` keeping a margin `m` on each side (corners untouched)."""
    sw, sh = im.size
    out = Image.new("RGBA", (dw, dh), (0, 0, 0, 0))
    xs = [0, m, sw - m, sw]
    ys = [0, m, sh - m, sh]
    xd = [0, m, dw - m, dw]
    yd = [0, m, dh - m, dh]
    for j in range(3):
        for i in range(3):
            sw_, sh_ = xs[i + 1] - xs[i], ys[j + 1] - ys[j]
            dw_, dh_ = xd[i + 1] - xd[i], yd[j + 1] - yd[j]
            if sw_ <= 0 or sh_ <= 0 or dw_ <= 0 or dh_ <= 0:
                continue
            piece = im.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            out.paste(resize_area(piece, dw_, dh_), (xd[i], yd[j]))
    return out


def save(directory, name, im, size=None):
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    if size is not None:
        assert im.size == size, f"{directory}/{name}: {im.size} != {size}"
    path = os.path.join(directory, name + ".rgba")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(im.tobytes())
    print(f"{os.path.relpath(directory, os.path.join(ROOT, 'art', 'assets')):14s}/{name:30s} {im.width}x{im.height} {os.path.getsize(path)} bytes")


# ---- Newly drawn pieces (not in the Slate archive) -------------------------------------------

def grad(w, h, top, bot, corners=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        c = lerp(top, bot, y / max(1, h - 1))
        for x in range(w):
            px[x, y] = c + (255,)
    if corners:
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=corners, fill=255)
        im.putalpha(mask)
    return im


def load_xp_flag4():
    """XP's Start button flag (xp4/start-flag.rgba), 100x80."""
    data = open(os.path.join(ROOT, "art", "assets", "xp4", "start-flag.rgba"), "rb").read()
    return Image.frombytes("RGBA", (100, 80), data)

    W, H = 100, 80
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()

    def wave(x):  # top edge's wave in 4x pixels
        t = (x - 12) / 76.0
        return 20 - 8 * (t * t) + 6 * (1 if t < 0.5 else 0) * (0.5 - abs(t - 0.25))

    def in_flag(x, y):
        if x < 10 or x > 90:
            return False
        top = 18 - 10 * (1 - ((x - 12) / 78.0)) ** 2 + 3 * (0.5 - abs((x - 12) / 78.0 - 0.5))
        bot = top + 50
        return top <= y <= bot

    def color(x, y, pane_top, pane_bot, c0, c1):
        t = (y - pane_top) / max(1, pane_bot - pane_top)
        c = lerp(c0, c1, max(0.0, min(1.0, t)))
        return c

    red = ((230, 66, 42), (246, 142, 58))
    green = ((104, 190, 66), (40, 136, 66))
    blue = ((72, 150, 228), (32, 74, 160))
    yellow = ((255, 214, 78), (242, 158, 28))
    for y in range(H):
        for x in range(W):
            if not in_flag(x, y):
                continue
            top = 18 - 10 * (1 - ((x - 12) / 78.0)) ** 2 + 3 * (0.5 - abs((x - 12) / 78.0 - 0.5))
            bot = top + 50
            # the wavy middle of the flag (between the panes)
            mid = top + 25 + 5 * ((x - 12) / 78.0 - 0.5)
            left_right = 50 + 5 * ((y - (top + 25)) / 50.0 - 0.5)
            if x < left_right:
                c = color(x, y, top, mid, red[0], red[1]) if y < mid else color(x, y, mid, bot, blue[0], blue[1])
            else:
                c = color(x, y, top, mid, green[0], green[1]) if y < mid else color(x, y, mid, bot, yellow[0], yellow[1])
            # dark edge where a pane meets the transparent or another pane
            edge = x in (10, 11, 50, 51) or abs(y - top) <= 1 or abs(y - bot) <= 1 or abs(y - mid) <= 1
            if edge:
                c = lerp(c, (30, 34, 38), 0.55)
            # glossy streak near the top
            if 4 <= y - top <= 10:
                c = lerp(c, (255, 255, 255), 0.32)
            px[x, y] = c + (255,)
    return im


def make_word4():
    """The white italic 'start' word at 4x (164x64 = 41x16 at 1x), drawn new with its shadow strip."""
    word = Image.new("RGBA", (164, 64), (0, 0, 0, 0))
    try:
        font = ImageFont.load_default(size=58)
    except TypeError:
        font = ImageFont.load_default()
    tmp = Image.new("RGBA", (240, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.text((8, 8), "start", font=font, fill=WHITE + (255,), stroke_width=2, stroke_fill=WHITE + (255,))
    bb = tmp.getbbox()
    crop = tmp.crop(bb) if bb else tmp
    # shear for italic
    shear = 0.22
    w, h = crop.size
    ital = crop.transform((w + int(h * shear) + 4, h), Image.AFFINE, (1, shear, -shear * h, 0, 1, 0), resample=Image.BICUBIC)
    ib = ital.getbbox()
    ital = ital.crop(ib) if ib else ital
    # fit into 128 x 56 inside 164 x 64, aligned left with 2 px above for the shadow
    tw = min(132, ital.width)
    th = max(1, int(ital.height * tw / ital.width))
    if th > 54:
        th = 54
        tw = max(1, int(ital.width * th / ital.height))
    ital = resize_area(ital, tw, th)
    word.alpha_composite(ital, (2, max(2, (64 - th) // 2 - 2)))
    shadow = Image.new("RGBA", (164, 64), (0, 0, 0, 0))
    dark = Image.new("RGBA", word.size, (75, 75, 75, 0))
    dark.putalpha(word.getchannel("A"))
    shadow.alpha_composite(dark, (8, 8))
    return word, shadow


def draw_mini_icon(kind, n=48):
    """New 48x48 Slate-style shell icons (drawn at 4x then reduced)."""
    S = 4
    c = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    k = n * S / 48.0

    def P(*v):
        return [int(round(x * k)) for x in v]

    def folder(body_top=(228, 234, 242), body_bot=(140, 154, 172)):
        d.rectangle(P(8, 12, 26, 20), fill=(150, 162, 178, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.rounded_rectangle(P(6, 16, 42, 42), radius=4 * S, fill=(172, 182, 196, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.rounded_rectangle(P(8, 20, 40, 40), radius=3 * S, fill=body_top + (255,), outline=(96, 108, 124, 255), width=2 * S)
        d.rectangle(P(10, 20, 38, 24), fill=(255, 255, 255, 110))

    T = (20, 110, 190)
    if kind == "my-documents":
        folder()
        d.polygon(P(18, 8, 34, 8, 38, 14, 38, 34, 18, 34), fill=WHITE + (255,), outline=(110, 120, 134, 255))
        for yy in (16, 21, 26):
            d.line(P(22, yy, 34, yy), fill=(120, 140, 165, 255), width=2 * S)
    elif kind == "my-recent-documents":
        folder()
        d.ellipse(P(22, 10, 44, 32), fill=(250, 250, 250, 255), outline=(90, 100, 112, 255), width=2 * S)
        d.ellipse(P(29, 17, 37, 25), fill=ORANGE + (255,))
        d.line(P(33, 12, 33, 21), fill=(60, 66, 72, 255), width=2 * S)
        d.line(P(33, 21, 40, 24), fill=(60, 66, 72, 255), width=2 * S)
    elif kind == "my-pictures":
        folder()
        d.rectangle(P(18, 12, 40, 32), fill=(190, 222, 246, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.polygon(P(20, 30, 27, 21, 32, 27, 36, 23, 40, 30), fill=(92, 168, 82, 255))
        d.ellipse(P(32, 14, 37, 19), fill=(250, 208, 80, 255))
    elif kind == "my-music":
        folder()
        d.ellipse(P(18, 28, 28, 37), fill=(60, 76, 98, 255))
        d.line(P(27, 31, 27, 13), fill=(60, 76, 98, 255), width=3 * S)
        d.polygon(P(27, 13, 38, 10, 38, 17, 27, 20), fill=(60, 76, 98, 255))
    elif kind == "control-panel":
        d.rounded_rectangle(P(6, 8, 42, 40), radius=4 * S, fill=(224, 230, 238, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.rectangle(P(7, 9, 41, 17), fill=SLATE_DARK + (255,))
        d.line(P(12, 25, 36, 25), fill=(108, 120, 136, 255), width=2 * S)
        d.line(P(12, 32, 36, 32), fill=(108, 120, 136, 255), width=2 * S)
        d.ellipse(P(16, 21, 23, 28), fill=ORANGE + (255,))
        d.ellipse(P(27, 28, 34, 35), fill=(80, 140, 220, 255))
    elif kind == "printers-and-faxes":
        d.rounded_rectangle(P(12, 18, 36, 34), radius=3 * S, fill=(196, 204, 216, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.rectangle(P(16, 8, 32, 20), fill=WHITE + (255,), outline=(110, 120, 134, 255), width=2 * S)
        d.rectangle(P(16, 30, 32, 40), fill=WHITE + (255,), outline=(110, 120, 134, 255), width=2 * S)
        d.ellipse(P(31, 22, 35, 26), fill=(92, 180, 92, 255))
    elif kind == "help-and-support":
        d.ellipse(P(5, 5, 43, 43), fill=(66, 138, 216, 255), outline=(36, 86, 150, 255), width=2 * S)
        d.ellipse(P(9, 8, 39, 34), fill=(96, 168, 238, 255))
        try:
            f = ImageFont.load_default(size=28 * S)
            d.text((16 * k, 10 * k), "?", font=f, fill=WHITE + (255,), stroke_width=1 * S, stroke_fill=WHITE + (255,))
        except TypeError:
            d.line(P(18, 20, 30, 20), fill=WHITE + (255,), width=3 * S)
    elif kind == "search":
        d.ellipse(P(8, 8, 32, 32), fill=(196, 226, 250, 255), outline=(70, 86, 104, 255), width=3 * S)
        d.ellipse(P(14, 14, 24, 24), fill=(120, 180, 238, 200))
        d.line(P(29, 29, 41, 41), fill=(84, 96, 112, 255), width=4 * S)
    elif kind == "run":
        d.rounded_rectangle(P(6, 10, 42, 38), radius=3 * S, fill=(232, 236, 242, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.rectangle(P(7, 11, 41, 18), fill=SLATE_DARK + (255,))
        d.polygon(P(16, 23, 28, 23, 28, 19, 36, 26, 28, 33, 28, 29, 16, 29), fill=ORANGE + (255,))
    elif kind == "log-off":
        d.rounded_rectangle(P(8, 7, 30, 41), radius=2 * S, fill=(214, 220, 230, 255), outline=(84, 96, 112, 255), width=2 * S)
        d.polygon(P(24, 24, 40, 24, 40, 18, 46, 27, 40, 36, 40, 30, 24, 30), fill=(80, 150, 226, 255), outline=(36, 86, 150, 255))
        d.ellipse(P(12, 22, 16, 26), fill=ORANGE + (255,))
    elif kind == "turn-off":
        d.ellipse(P(6, 6, 42, 42), fill=(224, 116, 84, 255), outline=(136, 50, 36, 255), width=2 * S)
        d.arc(P(13, 13, 35, 35), 120, 420, fill=WHITE + (255,), width=4 * S)
        d.line(P(24, 11, 24, 25), fill=WHITE + (255,), width=4 * S)
    else:
        folder()
    return c


def down_icon(c, n):
    return resize_area(c, n, n)


def new_quick_icons():
    """16x32: a new Internet Explorer 'e' and Show Desktop (two 16x16 tiles)."""
    S = 4
    n = 16 * S
    # IE: blue e with yellow orbit
    c = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.ellipse([6 * S, 6 * S, 58 * S, 58 * S], fill=(52, 136, 216, 255), outline=(26, 78, 148, 255), width=2 * S)
    d.ellipse([14 * S, 12 * S, 50 * S, 54 * S], fill=(112, 186, 244, 255))
    d.pieslice([16 * S, 18 * S, 54 * S, 56 * S], 200, 350, fill=(24, 96, 184, 255))
    d.rectangle([24 * S, 26 * S, 48 * S, 34 * S], fill=(24, 96, 184, 255))
    d.arc([4 * S, 14 * S, 60 * S, 52 * S], 300, 80, fill=(252, 208, 72, 255), width=3 * S)
    ie = down_icon(c, 16)
    # Show Desktop: a small monitor with a desktop
    c = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([6 * S, 10 * S, 58 * S, 44 * S], radius=3 * S, fill=(214, 222, 232, 255), outline=(72, 84, 100, 255), width=2 * S)
    d.rectangle([10 * S, 14 * S, 54 * S, 38 * S], fill=(64, 136, 214, 255))
    d.polygon([10 * S, 38 * S, 30 * S, 22 * S, 42 * S, 32 * S, 48 * S, 26 * S, 54 * S, 38 * S], fill=(120, 190, 120, 255))
    d.rectangle([22 * S, 44 * S, 42 * S, 49 * S], fill=(120, 130, 144, 255))
    d.rounded_rectangle([16 * S, 49 * S, 48 * S, 54 * S], radius=2 * S, fill=(168, 176, 188, 255), outline=(72, 84, 100, 255), width=2 * S)
    show = down_icon(c, 16)
    out = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    out.paste(ie, (0, 0))
    out.paste(show, (0, 16))
    return out


def new_folder_tools():
    """24x288: the folder toolbar strips (Back, Forward, Up | Search, Folders, Views; then hot)."""
    out = Image.new("RGBA", (24, 288), (0, 0, 0, 0))
    S = 4
    n = 24 * S

    def base(hot=False):
        c = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        if hot:
            d = ImageDraw.Draw(c)
            d.ellipse([4 * S, 4 * S, 92 * S, 92 * S], fill=(196, 216, 240, 200), outline=(120, 148, 184, 220), width=2 * S)
        return c

    def arrow(c, left=True, color=(52, 128, 210)):
        d = ImageDraw.Draw(c)
        if left:
            d.polygon([(16 * S, 48 * S), (52 * S, 18 * S), (52 * S, 34 * S), (80 * S, 34 * S), (80 * S, 62 * S), (52 * S, 62 * S), (52 * S, 78 * S)], fill=color + (255,), outline=(26, 72, 132, 255))
        else:
            d.polygon([(80 * S, 48 * S), (44 * S, 18 * S), (44 * S, 34 * S), (16 * S, 34 * S), (16 * S, 62 * S), (44 * S, 62 * S), (44 * S, 78 * S)], fill=color + (255,), outline=(26, 72, 132, 255))

    frames = []
    for hot in (False, True):
        for kind in range(6):
            c = base(hot)
            d = ImageDraw.Draw(c)
            if kind == 0:
                arrow(c, True)
            elif kind == 1:
                arrow(c, False)
            elif kind == 2:
                d.rounded_rectangle([14 * S, 22 * S, 82 * S, 76 * S], radius=4 * S, fill=(208, 216, 228, 255), outline=(84, 96, 112, 255), width=2 * S)
                d.polygon([(48 * S, 12 * S), (68 * S, 34 * S), (56 * S, 34 * S), (56 * S, 50 * S), (40 * S, 50 * S), (40 * S, 34 * S), (28 * S, 34 * S)], fill=(60, 140, 220, 255), outline=(26, 72, 132, 255))
            elif kind == 3:
                d.ellipse([18 * S, 14 * S, 64 * S, 60 * S], fill=(196, 226, 250, 255), outline=(70, 86, 104, 255), width=3 * S)
                d.line([60 * S, 56 * S, 82 * S, 80 * S], fill=(84, 96, 112, 255), width=5 * S)
            elif kind == 4:
                d.rectangle([14 * S, 20 * S, 40 * S, 32 * S], fill=(206, 176, 104, 255), outline=(112, 88, 44, 255), width=2 * S)
                d.rounded_rectangle([12 * S, 28 * S, 84 * S, 78 * S], radius=5 * S, fill=(246, 214, 130, 255), outline=(112, 88, 44, 255), width=2 * S)
                d.rectangle([16 * S, 32 * S, 80 * S, 40 * S], fill=(255, 244, 200, 255))
            else:
                d.rounded_rectangle([14 * S, 14 * S, 82 * S, 80 * S], radius=4 * S, fill=(232, 236, 242, 255), outline=(84, 96, 112, 255), width=2 * S)
                d.rectangle([18 * S, 20 * S, 40 * S, 26 * S], fill=(92, 140, 210, 255))
                for yy in (36, 46, 56, 66):
                    d.rectangle([18 * S, yy * S, 24 * S, (yy + 4) * S], fill=ORANGE + (255,))
                    d.rectangle([28 * S, (yy + 1) * S, 78 * S, (yy + 3) * S], fill=(130, 140, 152, 255))
            frames.append(down_icon(c, 24))
    for i, f in enumerate(frames):
        out.paste(f, (0, i * 24))
    return out


def new_folder_go():
    out = Image.new("RGBA", (20, 40), (0, 0, 0, 0))
    for s, (top, bot, edge) in enumerate([((232, 238, 246), (176, 188, 204), (92, 104, 120)), ((252, 236, 208), (240, 174, 84), (150, 96, 36))]):
        im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 8, 72, 72], radius=14, fill=top + (255,), outline=edge + (255,), width=5)
        d.polygon([(24, 40), (44, 22), (44, 32), (60, 32), (60, 48), (44, 48), (44, 58)], fill=(255, 255, 255, 255) if s == 0 else (255, 248, 232, 255), outline=edge + (255,))
        out.paste(resize_area(im, 20, 20), (0, s * 20))
    return out


def new_throbber():
    im = Image.new("RGBA", (88, 88), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([2, 2, 86, 86], fill=(72, 144, 214, 255), outline=(30, 72, 130, 255), width=4)
    d.ellipse([8, 6, 80, 70], fill=(116, 188, 244, 255))
    flag = resize_area(load_xp_flag4(), 56, 46)
    im.alpha_composite(flag, (16, 20))
    return resize_area(im, 22, 22)


def new_status_corner():
    im = Image.new("RGBA", (17, 23), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4 - i):
            x = 12 - (i + j) * 3
            y = 19 - j * 3
            d.rectangle([x, y, x + 1, y + 1], fill=(255, 255, 255, 230))
            d.point((x + 2, y + 2), fill=(110, 118, 128, 200))
    return im


def new_shadow(w, h, vertical=True):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    alphas = [100, 76, 52, 28, 10] if h == 5 else None
    for y in range(h):
        for x in range(w):
            if vertical:
                a = alphas[min(y, len(alphas) - 1)] if h == 5 else int(110 * (1 - y / max(1, h - 1)))
            else:
                a = int(96 * (1 - x / max(1, w - 1)) ** 1.4)
            px[x, y] = (0, 0, 0, a)
    return im


def new_user_picture():
    im = grad(48, 48, (206, 214, 224), (138, 152, 172), corners=0)
    px = im.load()
    for y in range(48):
        for x in range(48):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 48, 48], outline=(96, 108, 124, 255), width=1)
    # a slate silhouette
    d.ellipse([16, 8, 32, 24], fill=(246, 248, 250, 255), outline=(84, 96, 112, 255))
    d.pieslice([8, 24, 40, 56], 180, 360, fill=(246, 248, 250, 255), outline=(84, 96, 112, 255), width=1)
    return im


def new_group_folder():
    return down_icon(draw_mini_icon("my-documents"), 16)


def new_taskpane_header(ms):
    """Task pane box header: Slate's NormalGroupHead 111x21 stretched to 186x21."""
    im = load(ms, "DEFAULT_NORMALGROUPHEAD_BMP")
    return resize_area(im, 186, 21)


def new_taskpane_buttons(ms):
    """21x92: the task pane's round buttons, normal then hot, collapse then expand (Slate's own
    NormalGroupCollapse / NormalGroupExpand, 3 states of 19x19, padded to 21x23)."""
    collapse = states(load(ms, "DEFAULT_NORMALGROUPCOLLAPSE_BMP"), 3)
    expand = states(load(ms, "DEFAULT_NORMALGROUPEXPAND_BMP"), 3)
    out = Image.new("RGBA", (21, 92), (0, 0, 0, 0))
    for i, st in enumerate([collapse[0], collapse[1], expand[0], expand[1]]):
        cell = Image.new("RGBA", (21, 23), (0, 0, 0, 0))
        blit(cell, resize_area(st, 19, 19), 1, 2)
        out.paste(cell, (0, i * 23))
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = sys.argv[1]
    ms = pe_resources(os.path.join(src, "Slate.msstyles"))
    img = lambda name: load(ms, name)
    os.makedirs(SLATE, exist_ok=True)
    os.makedirs(SLATE4, exist_ok=True)
    os.makedirs(SLATE_ICONS, exist_ok=True)
    os.makedirs(SLATE4_WINDOW, exist_ok=True)

    pic = {}  # 1x pictures by name, kept for the 4x masters

    def put(name, im, size=None):
        save(SLATE, name, im, size)
        pic[name] = im.convert("RGBA")
        return pic[name]

    # ---- The bar (slate/... keys) ----
    taskbar = resize_area(img("DEFAULT_TASKBARBACKGROUND_BMP"), 50, 30)
    put("taskbar", taskbar, (50, 30))
    start_raw = img("DEFAULT_STARTBUTTON_BMP")  # 99x99, 3 states of 33
    put("start-button", fit_states(start_raw, 3, 99, 30), (99, 90))
    task_raw = img("DEFAULT_TASKBANDBUTTON_BMP")  # 26x174, 6 states of 29
    put("task-button", fit_states(task_raw, 6, 26, 28), (26, 168))
    flash_raw = img("DEFAULT_TASKBANDFLASHBUTTON_BMP")  # 26x27
    put("task-flash", resize_area(flash_raw, 26, 28), (26, 28))
    tray = img("DEFAULT_TASKBARTRAY_BMP")
    put("tray", tray, (110, 28))
    closed = img("DEFAULT_TRAYCHEVRONHORIZONTAL_BMP")
    opened = img("DEFAULT_TRAYCHEVRONHORIZONTALOPEN_BMP")
    chev = Image.new("RGBA", (19, 120), (0, 0, 0, 0))
    for i, st in enumerate(states(closed, 3) + states(opened, 3)):
        chev.paste(resize_area(st, 19, 20), (0, i * 20))
    put("tray-chevron", chev, (19, 120))
    quick_raw = img("DEFAULT_TASKBANDBUTTONNOEDGE_BMP")  # 13x162, 6 states of 27
    put("quick-button", fit_states(quick_raw, 6, 13, 28), (13, 168))
    quick_chev = img("DEFAULT_TASKBARCHEVRON_BMP")
    put("quick-chevron", quick_chev, (8, 72))
    quick_icons = new_quick_icons()
    put("quick-icons", quick_icons, (16, 32))

    # The Start button's flag and white italic word (new drawings; Slate's StartButton.bmp is the pill only).
    flag4 = load_xp_flag4()
    word4, shadow4 = make_word4()
    flag1 = resize_area(flag4, 18, 18)
    word1 = resize_area(word4, 41, 16)
    shadow1 = resize_area(shadow4, 41, 16)
    startword = Image.new("RGBA", (72, 90), (0, 0, 0, 0))
    for s in range(3):
        blit(startword, flag1, 2, 5 + s * 30)
        blit(startword, shadow1, 26 + 2, 8 + 2 + s * 30)
        blit(startword, word1, 26, 8 + s * 30)
    put("start-word", startword, (72, 90))

    # ---- The window frame (xp/... counterparts) ----
    put("luna-frame-caption", fit_states(img("DEFAULT_FRAMECAPTION_BMP"), 2, 66, 29), (66, 58))
    put("luna-frame-maximized", fit_states(img("DEFAULT_FRAMEMAXIMIZED_BMP"), 2, 66, 29), (66, 58))
    put("luna-frame-left", img("DEFAULT_FRAMELEFT_BMP"), (5, 62))
    put("luna-frame-right", img("DEFAULT_FRAMERIGHT_BMP"), (5, 62))
    put("luna-frame-bottom", img("DEFAULT_FRAMEBOTTOM_BMP"), (49, 10))
    put("luna-caption-button", img("DEFAULT_CAPTIONBUTTON_BMP"), (21, 168))
    put("luna-close-button", img("DEFAULT_CLOSEBUTTON_BMP"), (21, 168))
    for name, res in [
        ("minimize", "DEFAULT_MINIMIZEGLYPH_BMP"),
        ("maximize", "DEFAULT_MAXIMIZEGLYPH_BMP"),
        ("restore", "DEFAULT_RESTOREGLYPH_BMP"),
        ("close", "DEFAULT_CLOSEGLYPH_BMP"),
        ("help", "DEFAULT_HELPGLYPH_BMP"),
    ]:
        put(f"luna-glyph-{name}", img(res), (13, 104))

    # ---- Controls and scroll bars ----
    put("luna-push-button", img("DEFAULT_BUTTON_BMP"), (20, 115))
    put("luna-check-box", img("DEFAULT_CHECKBOX13_BMP"), (13, 156))
    put("luna-radio-button", img("DEFAULT_RADIOBUTTON13_BMP"), (13, 104))
    put("luna-group-box", nine_slice(img("DEFAULT_GROUPBOX_BMP"), 22, 20, 2), (22, 20))
    put("luna-combo-button", img("DEFAULT_COMBOBUTTON_BMP"), (15, 64))
    put("luna-combo-glyph", img("DEFAULT_COMBOBUTTONGLYPH_BMP"), (10, 28))
    put("luna-tab-pane", img("DEFAULT_TABPANEEDGE_BMP"), (48, 48))
    put("luna-tab-body", img("DEFAULT_TABBACKGROUND_BMP"), (10, 600))
    put("luna-spin-up", img("DEFAULT_SPINBUTTONBACKGROUNDUP_BMP"), (15, 64))
    put("luna-spin-down", img("DEFAULT_SPINBUTTONBACKGROUNDDOWN_BMP"), (15, 64))
    put("luna-spin-up-glyph", img("DEFAULT_SPINUPGLYPH_BMP"), (7, 24))
    put("luna-spin-down-glyph", img("DEFAULT_SPINDOWNGLYPH_BMP"), (7, 24))
    put("scroll-arrows", img("DEFAULT_SCROLLARROWS_BMP"), (17, 272))
    put("scroll-glyphs", img("DEFAULT_SCROLLARROWGLYPHS_BMP"), (9, 144))
    put("scroll-thumb-v", img("DEFAULT_SCROLLTHUMBVERTICAL_BMP"), (15, 88))
    put("scroll-thumb-h", img("DEFAULT_SCROLLTHUMBHORIZONTAL_BMP"), (22, 60))
    put("scroll-gripper-v", img("DEFAULT_SCROLLTHUMBGRIPPERVERTICAL_BMP"), (8, 32))
    put("scroll-gripper-h", img("DEFAULT_SCROLLTHUMBGRIPPERHORIZONTAL_BMP"), (8, 32))
    put("scroll-track-v", img("DEFAULT_SCROLLSHAFTVERTICAL_BMP"), (17, 68))
    put("scroll-track-h", img("DEFAULT_SCROLLSHAFTHORIZONTAL_BMP"), (17, 68))

    # ---- The folder window ----
    put("folder-rebar", resize_area(img("DEFAULT_TOOLBARBACKGROUND_BMP"), 320, 13), (320, 13))
    put("folder-button", img("DEFAULT_TOOLBARBUTTONS_BMP"), (20, 138))
    put("folder-split", img("DEFAULT_TOOLBARBUTTONSSPLIT_BMP"), (24, 138))
    put("folder-split-dropdown", img("DEFAULT_TOOLBARBUTTONSSPLITDROPDOWN_BMP"), (11, 138))
    put("folder-split-glyph", fit_states(img("DEFAULT_TOOLBARBUTTONSSPLITDROPDOWNGLYPH_BMP"), 6, 5, 3), (5, 18))
    put("folder-combo-button", img("DEFAULT_COMBOBUTTON_BMP"), (15, 64))
    put("folder-combo-glyph", img("DEFAULT_COMBOBUTTONGLYPH_BMP"), (10, 28))
    put("folder-header-item", img("DEFAULT_LISTVIEWHEADER_BMP").crop((0, 0, 18, 54)), (18, 54))
    put("folder-header-back", img("DEFAULT_LISTVIEWHEADERBACKGROUND_BMP").crop((0, 0, 1, 17)), (1, 17))
    put("tab-item", img("DEFAULT_TABITEMRIGHT_BMP"), (18, 90))
    put("tree-glyph", img("DEFAULT_TREEEXPANDCOLLAPSE_BMP"), (9, 18))
    put("taskpane-header", new_taskpane_header(ms), (186, 21))
    put("taskpane-button", new_taskpane_buttons(ms), (21, 92))
    put("status-back", img("DEFAULT_STATUSBACKGROUND_BMP"), (68, 15))
    put("status-pane", img("DEFAULT_STATUSPANE_BMP"), (3, 15))
    put("folder-tools", new_folder_tools(), (24, 288))
    put("folder-go", new_folder_go(), (20, 40))
    put("folder-throbber", new_throbber(), (22, 22))
    put("status-corner", new_status_corner(), (17, 23))

    # ---- The Start menu ----
    put("menu-band", img("DEFAULT_STARTUSERPANEL_BMP"), (120, 63))
    put("menu-left", img("DEFAULT_STARTPANELMFUBACKGROUND_BMP"), (156, 4))
    put("menu-right", img("DEFAULT_STARTPANELPLACESBACKGROUND_BMP"), (180, 6))
    put("menu-logoff", img("DEFAULT_STARTPANELLOGOFFBACKGROUND_BMP"), (97, 39))
    put("menu-logoff-buttons", stacked([
        img("DEFAULT_STARTPANELLOGOFFBUTTONS_BMP"),
        img("DEFAULT_STARTPANELLOGOFFBUTTONSHOT_BMP"),
    ]), (72, 48))
    put("menu-user-frame", img("DEFAULT_USERTILEBACKGROUND_BMP"), (55, 55))
    put("menu-more", img("DEFAULT_STARTPANELMOREPROGBACKGROUND_BMP"), (4, 2))
    put("menu-more-arrow", stacked([
        img("DEFAULT_STARTPANELMOREPROGARROW_BMP"),
        img("DEFAULT_STARTPANELMOREPROGARROWHOT_BMP"),
    ]), (16, 48))
    sep = img("DEFAULT_STARTPROGRAMSSEPARATOR_BMP")
    put("menu-separator-left", stacked([sep.resize((160, 1), Image.NEAREST)] * 2), (160, 2))
    put("menu-separator-right", stacked([sep] * 2), (134, 2))
    put("menu-group", img("DEFAULT_STARTGROUPBACKGROUND_BMP"), (184, 22))
    put("menu-group-button", img("DEFAULT_STARTGROUPTOOLBARBUTTON_BMP"), (8, 6))
    put("menu-group-separator", img("DEFAULT_STARTGROUPSEPERATOR_BMP"), (185, 9))
    put("menu-group-folder", new_group_folder(), (16, 16))
    put("menu-user-picture", new_user_picture(), (48, 48))
    put("menu-cascade-shadow", new_shadow(5, 21, vertical=False), (5, 21))
    put("start-menu-shadow", new_shadow(391, 5, vertical=True), (391, 5))

    # ---- The Start menu icons (xp4/icon/... names, 48/32/24/16) ----
    icon_kinds = ["my-documents", "my-recent-documents", "my-pictures", "my-music", "my-computer",
                  "control-panel", "printers-and-faxes", "help-and-support", "search", "run", "log-off", "turn-off"]
    ico = {}
    for kind in icon_kinds:
        if kind == "my-computer":
            big = Image.open(os.path.join(src, "Slate My Computer.ico")).convert("RGBA").resize((192, 192), Image.LANCZOS)
        else:
            big = draw_mini_icon(kind)
        ico[kind] = big
    for kind in icon_kinds:
        for n in (16, 24, 32, 48):
            save(SLATE_ICONS, f"{kind}-{n}", down_icon(ico[kind], n), (n, n))

    # ---- The bar's 4x masters (slate4/...) ----
    def put4(name, im, size=None):
        save(SLATE4, name, im, size)

    put4("taskbar", up4(resize_area(img("DEFAULT_TASKBARBACKGROUND_BMP"), 50, 28)), (200, 112))
    for i, name in enumerate(["normal", "hot", "pressed"]):
        put4(f"start-button-{name}", up4(states(start_raw, 3)[i]), (396, 132))
    put4("start-word", word4, (164, 64))
    put4("start-word-shadow", shadow4, (164, 64))
    put4("start-flag", flag4, (100, 80))
    tb = states(pic["task-button"], 6)
    for name, state in [("normal", 0), ("hot", 1), ("in-front", 4), ("in-front-hot", 5)]:
        put4(f"task-button-{name}", up4(tb[state]), (104, 112))
    put4("task-button-flashing", up4(pic["task-flash"]), (104, 112))
    put4("tray", up4(pic["tray"]), (440, 112))
    q = states(pic["quick-button"], 6)
    q4 = Image.new("RGBA", (52, 112 * 6), (0, 0, 0, 0))
    for i, st in enumerate(q):
        q4.paste(up4(st), (0, i * 112))
    put4("quick-button", q4, (52, 672))
    cv = states(pic["tray-chevron"], 6)
    for i, name in enumerate(["closed-normal", "closed-hot", "closed-pressed", "open-normal", "open-hot", "open-pressed"]):
        put4(f"tray-chevron-{name}", up4(cv[i]), (76, 80))

    # The Start menu's 4x masters (bars inside the menu above size 1).
    put4("menu-band", up4(pic["menu-band"]), (480, 252))
    put4("menu-user-frame", up4(pic["menu-user-frame"]), (220, 220))
    put4("menu-left", up4(pic["menu-left"]), (624, 16))
    put4("menu-right", up4(pic["menu-right"]), (720, 24))
    put4("menu-more", up4(pic["menu-more"]), (16, 8))
    arrows = states(pic["menu-more-arrow"], 2)
    put4("menu-more-arrow-normal", up4(arrows[0]), (64, 96))
    put4("menu-more-arrow-hot", up4(arrows[1]), (64, 96))
    put4("menu-logoff", up4(pic["menu-logoff"]), (388, 156))

    # ---- The window/folder 4x masters (xp4/window/... names, all 4x of the Slate 1x pictures) ----
    def putw(name, im, size):
        save(SLATE4_WINDOW, name, up4(im), size)

    def st(name, i, n):
        return states(pic[name], n)[i]

    putw("caption-active", st("luna-frame-caption", 0, 2), (264, 116))
    putw("caption-inactive", st("luna-frame-caption", 1, 2), (264, 116))
    putw("caption-maximized-active", st("luna-frame-maximized", 0, 2), (264, 116))
    putw("caption-maximized-inactive", st("luna-frame-maximized", 1, 2), (264, 116))
    putw("frame-left-active", st("luna-frame-left", 0, 2), (20, 124))
    putw("frame-left-inactive", st("luna-frame-left", 1, 2), (20, 124))
    putw("frame-right-active", st("luna-frame-right", 0, 2), (20, 124))
    putw("frame-right-inactive", st("luna-frame-right", 1, 2), (20, 124))
    putw("frame-bottom-active", st("luna-frame-bottom", 0, 2), (196, 20))
    putw("frame-bottom-inactive", st("luna-frame-bottom", 1, 2), (196, 20))
    for base, src in [("caption-button", "luna-caption-button"), ("close-button", "luna-close-button")]:
        for grp, off in [("", 0), ("inactive-", 4)]:
            for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
                putw(f"{base}-{grp}{st_name}", st(src, off + i, 8), (84, 84))
    for base in ["minimize", "maximize", "restore", "close", "help"]:
        for grp, off in [("", 0), ("inactive-", 4)]:
            for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
                putw(f"glyph-{base}-{grp}{st_name}", st(f"luna-glyph-{base}", off + i, 8), (52, 52))
    putw("rebar-background", pic["folder-rebar"], (1280, 52))
    for st_name, i in [("hot", 1), ("pressed", 2), ("checked", 4), ("hot-checked", 5)]:
        putw(f"toolbar-button-{st_name}", st("folder-button", i, 6), (80, 92))
        putw(f"toolbar-split-button-{st_name}", st("folder-split", i, 6), (96, 92))
        putw(f"toolbar-split-dropdown-{st_name}", st("folder-split-dropdown", i, 6), (44, 92))
    for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3), ("checked", 4), ("hot-checked", 5)]:
        putw(f"toolbar-split-arrow-{st_name}", st("folder-split-glyph", i, 6), (20, 12))
    tools = states(pic["folder-tools"], 12)
    putw("toolbar-picture-back-normal", tools[0], (96, 96))
    putw("toolbar-picture-back-hot", tools[6], (96, 96))
    putw("toolbar-picture-folders-normal", tools[4], (96, 96))
    putw("toolbar-picture-folders-hot", tools[10], (96, 96))
    putw("go-arrow-normal", st("folder-go", 0, 2), (80, 80))
    putw("go-arrow-hot", st("folder-go", 1, 2), (80, 80))
    putw("throbber", pic["folder-throbber"], (88, 88))
    for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2)]:
        putw(f"header-item-{st_name}", st("folder-header-item", i, 3), (72, 72))
    putw("header-background", pic["folder-header-back"], (4, 68))
    putw("tab-pane", pic["luna-tab-pane"], (192, 192))
    for st_name, i in [("normal", 0), ("hot", 1), ("selected", 2), ("disabled", 3), ("focused", 4)]:
        putw(f"tab-top-{st_name}", st("tab-item", i, 5), (72, 72))
    putw("taskpane-header-normal", pic["taskpane-header"], (744, 84))
    putw("taskpane-header-special", pic["taskpane-header"], (744, 84))
    for grp in ["normal", "special"]:
        for st_name, i in [("collapse", 0), ("collapse-hot", 1), ("expand", 2), ("expand-hot", 3)]:
            putw(f"taskpane-button-{grp}-{st_name}", st("taskpane-button", i, 4), (84, 92))
    for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
        putw(f"combo-button-{st_name}", st("luna-combo-button", i, 4), (60, 64))
        putw(f"combo-arrow-{st_name}", st("luna-combo-glyph", i, 4), (40, 28))
        putw(f"scroll-thumb-vertical-{st_name}", st("scroll-thumb-v", i, 4), (60, 88))
        putw(f"scroll-thumb-horizontal-{st_name}", st("scroll-thumb-h", i, 4), (88, 60))
    for way, off in [("up", 0), ("down", 4), ("left", 8), ("right", 12)]:
        for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
            putw(f"scroll-arrow-{way}-{st_name}", st("scroll-arrows", off + i, 16), (68, 68))
        for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
            putw(f"scroll-glyph-{way}-{st_name}", st("scroll-glyphs", off + i, 16), (36, 36))
    for st_name, i in [("normal", 0), ("hot", 1), ("pressed", 2), ("disabled", 3)]:
        putw(f"scroll-gripper-vertical-{st_name}", st("scroll-gripper-v", i, 4), (32, 32))
        putw(f"scroll-gripper-horizontal-{st_name}", st("scroll-gripper-h", i, 4), (32, 32))
        putw(f"scroll-track-vertical-{st_name}", st("scroll-track-v", i, 4), (68, 68))
        putw(f"scroll-track-horizontal-{st_name}", st("scroll-track-h", i, 4), (68, 68))
    # The separator, rebar gripper and size grips: drawn new here at the 1x shape xp/ uses
    # (8x5, 6x10, 32x8), then up 4 times.
    sep_line = Image.new("RGBA", (8, 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(sep_line)
    d.line([2, 1, 2, 3], fill=(255, 255, 255, 210))
    d.line([3, 1, 3, 3], fill=(120, 128, 140, 210))
    putw("toolbar-separator", sep_line, (32, 20))
    grip = Image.new("RGBA", (6, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(grip)
    for y in range(1, 9, 2):
        d.rectangle([2, y, 2, y], fill=(255, 255, 255, 220))
        d.rectangle([3, y + 1, 3, y + 1], fill=(96, 104, 116, 220))
    putw("rebar-gripper", grip, (24, 40))
    size_grip = Image.new("RGBA", (32, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(size_grip)
    for i in range(4):
        for j in range(4 - i):
            x, y = 27 - (i + j) * 2, 1 + j * 2
            d.rectangle([x, y, x + 1, y + 1], fill=(255, 255, 255, 210))
            d.point((x, y + 1), fill=(90, 98, 112, 210))
    putw("size-grip-left", size_grip, (128, 32))
    putw("size-grip-right", size_grip, (128, 32))

    print("done")


if __name__ == "__main__":
    main()
