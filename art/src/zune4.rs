//! Windows XP's Zune visual style above size 1: the 4x masters of the bar's pictures (bevel-art
//! keys `zune4/...`), Bevel95's recolour of its own XP 4x masters (`tools/dev/zune_assets.py`).
//! Each is exactly 4 times its 1x Zune part (`zune.rs`), the same sizes as `xp4/...`.

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];

/// One Zune 4x master (True Color).
const fn zune(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: XP, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

pub(crate) const ENTRIES: &[Entry] = &[
    // 396x132 each: the Start button's normal, under the pointer and pressed masters.
    zune("zune4/start-button-normal", include_bytes!("../assets/zune4/start-button-normal.rgba")),
    zune("zune4/start-button-hot", include_bytes!("../assets/zune4/start-button-hot.rgba")),
    zune("zune4/start-button-pressed", include_bytes!("../assets/zune4/start-button-pressed.rgba")),
    // 164x64 each: the word and its shadow.
    zune("zune4/start-word", include_bytes!("../assets/zune4/start-word.rgba")),
    zune("zune4/start-word-shadow", include_bytes!("../assets/zune4/start-word-shadow.rgba")),
    // 100x80: the flag.
    zune("zune4/start-flag", include_bytes!("../assets/zune4/start-flag.rgba")),
    // 200x112: the taskbar band.
    zune("zune4/taskbar", include_bytes!("../assets/zune4/taskbar.rgba")),
    // 104x112 each: the task button in its states (normal, under the pointer, in front, in front
    // under the pointer, flashing).
    zune("zune4/task-button-normal", include_bytes!("../assets/zune4/task-button-normal.rgba")),
    zune("zune4/task-button-hot", include_bytes!("../assets/zune4/task-button-hot.rgba")),
    zune("zune4/task-button-in-front", include_bytes!("../assets/zune4/task-button-in-front.rgba")),
    zune("zune4/task-button-in-front-hot", include_bytes!("../assets/zune4/task-button-in-front-hot.rgba")),
    zune("zune4/task-button-flashing", include_bytes!("../assets/zune4/task-button-flashing.rgba")),
    // 440x112: the notification area's background.
    zune("zune4/tray", include_bytes!("../assets/zune4/tray.rgba")),
    // 52x672: Quick Launch's button strip, six 52x112 frames.
    zune("zune4/quick-button", include_bytes!("../assets/zune4/quick-button.rgba")),
    // 76x80 each: the round arrow, closed then open, normal, under the pointer and pressed.
    zune("zune4/tray-chevron-closed-normal", include_bytes!("../assets/zune4/tray-chevron-closed-normal.rgba")),
    zune("zune4/tray-chevron-closed-hot", include_bytes!("../assets/zune4/tray-chevron-closed-hot.rgba")),
    zune("zune4/tray-chevron-closed-pressed", include_bytes!("../assets/zune4/tray-chevron-closed-pressed.rgba")),
    zune("zune4/tray-chevron-open-normal", include_bytes!("../assets/zune4/tray-chevron-open-normal.rgba")),
    zune("zune4/tray-chevron-open-hot", include_bytes!("../assets/zune4/tray-chevron-open-hot.rgba")),
    zune("zune4/tray-chevron-open-pressed", include_bytes!("../assets/zune4/tray-chevron-open-pressed.rgba")),
];
