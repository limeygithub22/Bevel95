//! Windows XP's Zune visual style: the 1x masters of the taskbar, Start button, task buttons,
//! notification area and Quick Launch (bevel-art keys `zune/...`).
//!
//! The shapes are XP's Luna masters (`xp.rs`); only the colours differ: the blue taskbar, buttons,
//! tray and Quick Launch are dark grey/black and the green Start button is orange. Bevel95 made
//! these files offline from the XP masters with `tools/dev/zune_assets.py` (2026-12-21); they are
//! Bevel95's own recolour, not files from Microsoft's Zune theme. They answer for `Look::WinXp`, as
//! Zune keeps XP's layout and settings.

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];

/// One Zune picture (True Color).
const fn zune(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: XP, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

pub(crate) const ENTRIES: &[Entry] = &[
    // 50x28: the taskbar band, tiled (margins 0, 0, 15, 11), as `xp/taskbar` recoloured.
    zune("zune/taskbar", include_bytes!("../assets/zune/taskbar.rgba")),
    // 99x99: the Start button, 3 states of 33 (normal, under the pointer, pressed; margins 6, 52,
    // 13, 14), orange.
    zune("zune/start-button", include_bytes!("../assets/zune/start-button.rgba")),
    // 72x90: the flag and the word "start", 3 states of 30 rows.
    zune("zune/start-word", include_bytes!("../assets/zune/start-word.rgba")),
    // 26x168: TaskBand's task button, 6 states of 28 (margins 17, 5, 15, 8).
    zune("zune/task-button", include_bytes!("../assets/zune/task-button.rgba")),
    // 26x28: the flashing task button (margins 4; its XP master is already orange).
    zune("zune/task-flash", include_bytes!("../assets/zune/task-flash.rgba")),
    // 110x28: the notification area's background (margins 34, 10, 12, 12).
    zune("zune/tray", include_bytes!("../assets/zune/tray.rgba")),
    // 19x120: the round arrow, closed then open, each 3 states of 20.
    zune("zune/tray-chevron", include_bytes!("../assets/zune/tray-chevron.rgba")),
    // 13x168: Quick Launch's button, 6 states of 28 (margins 8, 3, 18, 8).
    zune("zune/quick-button", include_bytes!("../assets/zune/quick-button.rgba")),
    // 8x72: Quick Launch's "»" glyph, 6 states of 12.
    zune("zune/quick-chevron", include_bytes!("../assets/zune/quick-chevron.rgba")),
    // 16x32: Internet Explorer and Show Desktop; coloured program icons, not recoloured.
    zune("zune/quick-icons", include_bytes!("../assets/zune/quick-icons.rgba")),
];
