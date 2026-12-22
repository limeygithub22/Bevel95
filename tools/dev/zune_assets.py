#!/usr/bin/env python3
"""Make the Zune masters from the XP masters (offline, committed as binary files).

Zune keeps XP's layout and shapes; only the colours differ: the blue taskbar, buttons,
tray and Quick Launch become dark grey/black, and the green Start button becomes orange.
This mirrors the old runtime recolour (platform/win/src/bar.rs) one pixel at a time, so
the Zune masters hold what that recolour produced and no runtime pass is needed.

Run from the repository root: python3 tools/dev/zune_assets.py
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
XP = ROOT / "art" / "assets" / "xp"
XP4 = ROOT / "art" / "assets" / "xp4"
ZUNE = ROOT / "art" / "assets" / "zune"
ZUNE4 = ROOT / "art" / "assets" / "zune4"


def recolour(data: bytes, start: bool) -> bytes:
    out = bytearray(data)
    for i in range(0, len(data), 4):
        r, g, b, a = data[i], data[i + 1], data[i + 2], data[i + 3]
        if a == 0:
            continue
        if r == 255 and g == 255 and b == 255:
            continue
        if start and g > min(255, r + 20) and g > min(255, b + 20):
            # green Start button -> orange
            out[i], out[i + 1], out[i + 2] = 0xF7, 0x9B, 0x2D
        elif b > min(255, r + 10) and b >= g and not (r > 200 and g > 200):
            # blue taskbar, task buttons, tray and Quick Launch -> dark grey
            dark = min(((r + g + b) // 3) * 30 // 100, 60)
            out[i], out[i + 1], out[i + 2] = dark, dark, dark
    return bytes(out)


# (source dir, source name, dest dir, dest name, recolour mode)
# mode: "bar" = blue -> dark grey; "start" = also green -> orange; None = unchanged copy.
FILES = [
    # 1x masters of the bar (art/assets/zune).
    (XP, "taskbar.rgba", ZUNE, "taskbar.rgba", "bar"),
    (XP, "start-button.rgba", ZUNE, "start-button.rgba", "start"),
    # zune/start-word.rgba is made by tools/dev/zune_real_assets.py from the Zune 4x masters
    # (XP's own 1x cut has XP's green face baked in behind the flag and word).
    (XP, "task-button.rgba", ZUNE, "task-button.rgba", "bar"),
    (XP, "task-flash.rgba", ZUNE, "task-flash.rgba", "bar"),
    (XP, "tray.rgba", ZUNE, "tray.rgba", "bar"),
    (XP, "tray-chevron.rgba", ZUNE, "tray-chevron.rgba", "bar"),
    (XP, "quick-button.rgba", ZUNE, "quick-button.rgba", "bar"),
    (XP, "quick-chevron.rgba", ZUNE, "quick-chevron.rgba", "bar"),
    # Coloured program icons (Internet Explorer, Show Desktop) stay as they are.
    (XP, "quick-icons.rgba", ZUNE, "quick-icons.rgba", None),
    # 4x masters of the bar (art/assets/zune4).
    (XP4, "start-button-normal.rgba", ZUNE4, "start-button-normal.rgba", "start"),
    (XP4, "start-button-hot.rgba", ZUNE4, "start-button-hot.rgba", "start"),
    (XP4, "start-button-pressed.rgba", ZUNE4, "start-button-pressed.rgba", "start"),
    (XP4, "start-word.rgba", ZUNE4, "start-word.rgba", "start"),
    (XP4, "start-word-shadow.rgba", ZUNE4, "start-word-shadow.rgba", "start"),
    (XP4, "start-flag.rgba", ZUNE4, "start-flag.rgba", "start"),
    (XP4, "taskbar.rgba", ZUNE4, "taskbar.rgba", "bar"),
    (XP4, "task-button-normal.rgba", ZUNE4, "task-button-normal.rgba", "bar"),
    (XP4, "task-button-hot.rgba", ZUNE4, "task-button-hot.rgba", "bar"),
    (XP4, "task-button-in-front.rgba", ZUNE4, "task-button-in-front.rgba", "bar"),
    (XP4, "task-button-in-front-hot.rgba", ZUNE4, "task-button-in-front-hot.rgba", "bar"),
    (XP4, "task-button-flashing.rgba", ZUNE4, "task-button-flashing.rgba", "bar"),
    (XP4, "tray.rgba", ZUNE4, "tray.rgba", "bar"),
    (XP4, "quick-button.rgba", ZUNE4, "quick-button.rgba", "bar"),
    (XP4, "tray-chevron-closed-normal.rgba", ZUNE4, "tray-chevron-closed-normal.rgba", "bar"),
    (XP4, "tray-chevron-closed-hot.rgba", ZUNE4, "tray-chevron-closed-hot.rgba", "bar"),
    (XP4, "tray-chevron-closed-pressed.rgba", ZUNE4, "tray-chevron-closed-pressed.rgba", "bar"),
    (XP4, "tray-chevron-open-normal.rgba", ZUNE4, "tray-chevron-open-normal.rgba", "bar"),
    (XP4, "tray-chevron-open-hot.rgba", ZUNE4, "tray-chevron-open-hot.rgba", "bar"),
    (XP4, "tray-chevron-open-pressed.rgba", ZUNE4, "tray-chevron-open-pressed.rgba", "bar"),
]


def main() -> None:
    ZUNE.mkdir(parents=True, exist_ok=True)
    ZUNE4.mkdir(parents=True, exist_ok=True)
    for src_dir, src_name, dst_dir, dst_name, mode in FILES:
        data = (src_dir / src_name).read_bytes()
        assert len(data) % 4 == 0, src_name
        if mode == "bar":
            out = recolour(data, start=False)
        elif mode == "start":
            out = recolour(data, start=True)
        else:
            out = data
        assert len(out) == len(data), dst_name
        (dst_dir / dst_name).write_bytes(out)
        changed = sum(1 for a, b in zip(data, out) if a != b)
        print(f"{dst_dir.name}/{dst_name}: {len(out)} bytes, {changed} byte(s) changed")


if __name__ == "__main__":
    main()
