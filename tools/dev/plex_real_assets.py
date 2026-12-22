#!/usr/bin/env python3
"""Builds the Zune art masters (art/assets/zune/*.rgba) from the real Zune desktop theme.

Source: the Zune theme files `Zune.msstyles` and `Shell/NormalColor/ShellStyle.dll` of
https://github.com/listumps/wine_themes (folder `Zune`), Microsoft's Windows XP Zune visual
style. Run it with a checkout of that folder:

    python tools/dev/zune_real_assets.py /path/to/wine_themes/Zune

It needs `pefile` and `pillow`. The bitmaps inside those files are the theme's own (96 DPI,
1x); this script unpacks them, makes their key colours (magenta, pure red) and their own
alpha straight RGBA, fits them into the shapes Bevel95's paint path expects (the same shapes
as the XP Luna masters in art/assets/xp) and writes one `.rgba` file per picture.

The outputs:
- the bar's masters (`taskbar.rgba`, `start-button.rgba`, ...), used by `core::xp` for the
  Zune bar (`zune/...` keys in art/src/zune.rs);
- the rest (`luna-frame-caption.rgba`, `menu-band.rgba`, ...), registered in art/src/zune.rs
  under the SAME names as XP's (`xp/...`) but for `Look::WinXpZune`: `core` looks them up
  through `art::pic` and picks them while the Zune style is active.
"""
import os
import stat
import struct
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
XP = os.path.join(ROOT, "art", "assets", "xp")
XP4 = os.path.join(ROOT, "art", "assets", "xp4")
ZUNE = os.path.join(ROOT, "art", "assets", "plex")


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
                b, g, r = pal[row[x] * 4 : row[x] * 4 + 3]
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


def stack(*parts):
    w = parts[0].width
    h = sum(p.height for p in parts)
    out = Image.new("RGBA", (w, h))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.height
    return out


def crop_center(im, w, h):
    out = Image.new("RGBA", (w, h))
    out.paste(im, (-((im.width - w) // 2), -((im.height - h) // 2)))
    return out


def rgba_file(path, w, h):
    """A Bevel95 .rgba master (straight RGBA bytes)."""
    data = open(path, "rb").read()
    return Image.frombytes("RGBA", (w, h), data)


def down_area(data, sw, sh, dw, dh):
    """Straight RGBA `sw`x`sh` reduced to `dw`x`dh` by area in premultiplied colour (the shrink
    rule of `core::xp4::resample`), so a see-through edge never picks up dark or green fringe."""
    out = bytearray()

    def premul(x, y):
        i = (y * sw + x) * 4
        r, g, b, a = data[i : i + 4]
        return a, r * a, g * a, b * a

    def overlap(a0, a1, b0, b1):
        return max(0, min(a1, b1) - max(a0, b0))

    for oy in range(dh):
        y0, y1 = oy * sh, (oy + 1) * sh
        iy0, iy1 = y0 // dh, (y1 + dh - 1) // dh
        for ox in range(dw):
            x0, x1 = ox * sw, (ox + 1) * sw
            ix0, ix1 = x0 // dw, (x1 + dw - 1) // dw
            s = [0.0, 0.0, 0.0, 0.0]
            total = 0.0
            for iy in range(iy0, min(iy1, sh)):
                wy = overlap(iy * dh, (iy + 1) * dh, y0, y1)
                for ix in range(ix0, min(ix1, sw)):
                    wt = wy * overlap(ix * dw, (ix + 1) * dw, x0, x1)
                    p = premul(ix, iy)
                    for k in range(4):
                        s[k] += p[k] * wt
                    total += wt
            if total:
                s = [v / total for v in s]
            a = s[0]
            if a <= 0:
                out += bytes([0, 0, 0, 0])
            else:
                c = lambda v: int(max(0, min(255, round(v / a))))
                out += bytes([c(s[1]), c(s[2]), c(s[3]), max(0, min(255, round(a)))])
    return bytes(out)


def over(dst, src):
    """Straight RGBA `src` over `dst` (premultiplied blend, straight out); same lengths."""
    out = bytearray()
    for i in range(0, len(dst), 4):
        dr, dg, db, da = dst[i : i + 4]
        sr, sg, sb, sa = src[i : i + 4]
        oa = sa + da * (255 - sa) / 255
        if oa <= 0:
            out += bytes([0, 0, 0, 0])
            continue
        f = lambda sc, dc: int(round((sc * sa + dc * da * (255 - sa) / 255) / oa))
        out += bytes([f(sr, dr), f(sg, dg), f(sb, db), int(round(oa))])
    return bytes(out)


def start_word():
    """The normal XP flag and Zune's "start" word at 1x (72x90, the three 30-row button states):
    no 1x cut of them exists in Zune.msstyles (XP draws its own in explorer), and XP's 1x cut
    keeps XP's green face behind the flag and letters, which shows as a green patch on Zune's
    orange button. Built from the XP 4x flag and the Zune 4x word and word shadow, reduced by
    area to their 1x places on the button (flag at 2,5 25x20; shadow and word at 26,8 41x16,
    relative to the 72-wide cut drawn at x 8)."""
    z4 = os.path.join(ROOT, "art", "assets", "zune4")
    flag = down_area(open(os.path.join(XP4, "start-flag.rgba"), "rb").read(), 100, 80, 25, 20)
    shadow = down_area(open(os.path.join(z4, "start-word-shadow.rgba"), "rb").read(), 164, 64, 41, 16)
    word = down_area(open(os.path.join(z4, "start-word.rgba"), "rb").read(), 164, 64, 41, 16)
    # The shadow under the white word, as XP lays them at the size.
    letters = over(shadow, word)
    state = bytearray(72 * 30 * 4)
    for y in range(20):
        for x in range(25):
            i = ((5 + y) * 72 + 2 + x) * 4
            j = (y * 25 + x) * 4
            state[i : i + 4] = flag[j : j + 4]
    for y in range(16):
        for x in range(41):
            i = ((8 + y) * 72 + 26 + x) * 4
            j = (y * 41 + x) * 4
            state[i : i + 4] = letters[j : j + 4]
    return Image.frombytes("RGBA", (72, 30), bytes(state))


def save(name, im):
    path = os.path.join(ZUNE, name + ".rgba")
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    with open(path, "wb") as f:
        f.write(im.tobytes())
    print(f"{name:28s} {im.width}x{im.height} {os.path.getsize(path)} bytes")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = sys.argv[1]
    ms = pe_resources(os.path.join(src, "Plex.msstyles"))
    sh = pe_resources(os.path.join(src, "Shell", "NormalColor", "Shellstyle.dll"))
    os.makedirs(ZUNE, exist_ok=True)

    # ---- The bar's own masters (plex/... keys) ----
    top = load(ms, "PLEX_TASKBARBACKGROUNDTOP_BMP")  # 5x150
    top30 = top.crop((0, 0, top.width, 30))
    taskbar = Image.new("RGBA", (50, 30))
    for i in range(10):
        taskbar.paste(top30, (i * 5, 0))
    save("taskbar", taskbar)
    sb = load(ms, "PLEX_STARTBUTTON_BMP")  # 60x90
    start_button = Image.new("RGBA", (99, 90))
    start_button.paste(sb, (19, 0))
    save("start-button", start_button)
    save("start-word", stack(
        rgba_file(os.path.join(ROOT, "art", "assets", "xp", "start-word.rgba"), 72, 30),
        rgba_file(os.path.join(ROOT, "art", "assets", "xp", "start-word.rgba"), 72, 30),
        rgba_file(os.path.join(ROOT, "art", "assets", "xp", "start-word.rgba"), 72, 30)))
    save("task-button", load(ms, "PLEX_TASKBANDBUTTON_BMP"))  # 26x168
    save("task-flash", load(ms, "PLEX_TASKBANDFLASHBUTTON_BMP"))  # 26x28
    tr = load(ms, "PLEX_TASKBARTRAY_BMP")  # 15x150
    tr28 = tr.crop((0, 0, 15, 28))
    tray = Image.new("RGBA", (110, 28))
    for i in range(8):
        tray.paste(tr28, (i * 15, 0))
    tray.paste(tr28.crop((0, 0, 10, 28)), (105, 0))
    save("tray", tray)
    save("tray-chevron", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "tray-chevron.rgba"), 19, 120))
    save("quick-button", load(ms, "PLEX_TASKBANDBUTTONNOEDGE_BMP"))  # 13x168
    save("quick-chevron", load(ms, "PLEX_TASKBARCHEVRON_BMP"))  # 8x72
    save("quick-icons", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "quick-icons.rgba"), 16, 32))

    # ---- The window frame, the controls, the scroll bars (xp/... names, Look::WinXpZune) ----
    save("luna-frame-caption", load(ms, "PLEX_FRAMECAPTION_BMP"))
    save("luna-frame-maximized", load(ms, "PLEX_FRAMEMAXIMIZED_BMP"))
    left = load(ms, "PLEX_FRAMELEFT_BMP")  # 4x62: fit XP's 5-wide shape (columns 0, 1, 1, 2, 3)
    px = left.load()
    five = Image.new("RGBA", (5, left.height))
    for y in range(left.height):
        for x, sx in enumerate([0, 1, 1, 2, 3]):
            five.putpixel((x, y), px[sx, y])
    save("luna-frame-left", five)
    save("luna-frame-right", load(ms, "PLEX_FRAMERIGHT_BMP"))
    save("luna-frame-bottom", load(ms, "PLEX_FRAMEBOTTOM_BMP"))
    save("luna-caption-button", load(ms, "PLEX_CAPTIONBUTTON_BMP"))
    save("luna-close-button", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "luna-close-button.rgba"), 21, 168))
    save("luna-glyph-minimize", load(ms, "PLEX_MINIMIZEGLYPH_BMP"))
    save("luna-glyph-maximize", load(ms, "PLEX_MAXIMIZEGLYPH_BMP"))
    save("luna-glyph-restore", load(ms, "PLEX_RESTOREGLYPH_BMP"))
    save("luna-glyph-close", load(ms, "PLEX_CLOSEGLYPH_BMP"))
    save("luna-glyph-help", load(ms, "PLEX_HELPGLYPH_BMP"))
    save("luna-push-button", load(ms, "PLEX_BUTTON_BMP"))
    save("luna-check-box", load(ms, "PLEX_CHECKBOX13_BMP"))
    save("luna-radio-button", load(ms, "PLEX_RADIOBUTTON13_BMP"))
    save("luna-group-box", load(ms, "PLEX_GROUPBOX_BMP"))
    save("luna-combo-button", load(ms, "PLEX_COMBOBUTTON_BMP"))
    save("luna-combo-glyph", load(ms, "PLEX_COMBOBUTTONGLYPH_BMP"))
    save("luna-tab-pane", load(ms, "PLEX_TABPANEEDGE_BMP"))
    save("luna-tab-body", load(ms, "PLEX_TABBACKGROUND_BMP"))
    save("luna-spin-up", load(ms, "PLEX_SPINBUTTONBACKGROUNDUP_BMP"))
    save("luna-spin-down", load(ms, "PLEX_SPINBUTTONBACKGROUNDDOWN_BMP"))
    save("luna-spin-up-glyph", load(ms, "PLEX_SPINUPGLYPH_BMP"))
    save("luna-spin-down-glyph", load(ms, "PLEX_SPINDOWNGLYPH_BMP"))
    save("scroll-arrows", load(ms, "PLEX_SCROLLARROWS_BMP"))
    save("scroll-glyphs", load(ms, "PLEX_SCROLLARROWGLYPHS_BMP"))
    save("scroll-thumb-v", load(ms, "PLEX_SCROLLTHUMBVERTICAL_BMP"))
    save("scroll-thumb-h", load(ms, "PLEX_SCROLLTHUMBHORIZONTAL_BMP"))
    save("scroll-gripper-v", load(ms, "PLEX_SCROLLTHUMBGRIPPERVERTICAL_BMP"))
    save("scroll-gripper-h", load(ms, "PLEX_SCROLLTHUMBGRIPPERHORIZONTAL_BMP"))
    save("scroll-track-v", load(ms, "PLEX_SCROLLSHAFTVERTICAL_BMP"))
    save("scroll-track-h", load(ms, "PLEX_SCROLLSHAFTHORIZONTAL_BMP"))

    # ---- The folder window ----
    save("folder-rebar", load(ms, "PLEX_TOOLBARBACKGROUND_BMP"))
    save("folder-button", load(ms, "PLEX_TOOLBARBUTTONS_BMP"))
    save("folder-split", load(ms, "PLEX_TOOLBARBUTTONSSPLIT_BMP"))
    save("folder-split-dropdown", load(ms, "PLEX_TOOLBARBUTTONSSPLITDROPDOWN_BMP"))
    save("folder-split-glyph", load(ms, "PLEX_TOOLBARBUTTONSSPLITDROPDOWNGLYPH_BMP"))
    save("folder-combo-button", load(ms, "PLEX_COMBOBUTTON_BMP"))
    save("folder-combo-glyph", load(ms, "PLEX_COMBOBUTTONGLYPH_BMP"))
    header = load(ms, "PLEX_LISTVIEWHEADER_BMP")  # 18x90, 5 states: XP's 3 cut from the first 3
    save("folder-header-item", header.crop((0, 0, 18, 54)))
    save("folder-header-back", load(ms, "PLEX_LISTVIEWHEADERBACKGROUND_BMP"))
    save("tab-item", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "tab-item.rgba"), 18, 90))
    save("tree-glyph", load(ms, "PLEX_TREEEXPANDCOLLAPSE_BMP"))
    save("taskpane-header", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "taskpane-header.rgba"), 186, 21))
    # 21x92: the task pane's round button, 4 states of 23 (collapse, collapse hot, expand, expand
    # hot). Zune's shellstyle bitmaps 100/104/102/106 are 21x21 chevrons; pad each to 23 high.
    def pad_chevron(im):
        out = Image.new("RGBA", (im.width, 23))
        out.paste(im, (0, 1))
        return out
    save("taskpane-button", stack(
        pad_chevron(load(sh, "100")), pad_chevron(load(sh, "104")),
        pad_chevron(load(sh, "102")), pad_chevron(load(sh, "106"))))
    save("status-back", load(ms, "PLEX_STATUSBACKGROUND_BMP"))
    save("status-pane", load(ms, "PLEX_STATUSPANE_BMP"))

    # ---- The Start menu ----
    save("menu-band", load(ms, "PLEX_STARTUSERPANEL_BMP"))
    save("menu-left", load(ms, "PLEX_STARTPANELMFUBACKGROUND_BMP"))
    save("menu-right", load(ms, "PLEX_STARTPANELPLACESBACKGROUND_BMP"))
    save("menu-logoff", load(ms, "PLEX_STARTPANELLOGOFFBACKGROUND_BMP"))
    save("menu-logoff-buttons", stack(load(ms, "PLEX_STARTPANELLOGOFFBUTTONS_BMP"), load(ms, "PLEX_STARTPANELLOGOFFBUTTONSHOT_BMP")))
    save("menu-user-frame", load(ms, "PLEX_USERTILEBACKGROUND_BMP"))
    save("menu-more", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "menu-more.rgba"), 4, 2))
    save("menu-more-arrow", stack(load(ms, "PLEX_STARTPANELMOREPROGARROW_BMP"), load(ms, "PLEX_STARTPANELMOREPROGARROWHOT_BMP")))
    save("menu-separator-left", crop_center(load(ms, "PLEX_STARTPROGRAMSSEPARATOR_BMP"), 160, 2))
    save("menu-separator-right", rgba_file(os.path.join(ROOT, "art", "assets", "xp", "menu-separator-right.rgba"), 134, 2))
    save("menu-group", load(ms, "PLEX_STARTGROUPBACKGROUND_BMP"))
    save("menu-group-button", load(ms, "PLEX_STARTGROUPTOOLBARBUTTON_BMP"))
    save("menu-group-separator", load(ms, "PLEX_STARTGROUPSEPERATOR_BMP"))
    # XP's folder picture is a cut on white; Zune's gets XP's own folder icon with its alpha.
    save("menu-group-folder", rgba_file(os.path.join(XP4, "icons", "folder-16.rgba"), 16, 16))


if __name__ == "__main__":
    main()
