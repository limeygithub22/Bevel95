//! Windows XP's Plex visual style above size 1: the 4x masters of the bar's pictures (bevel-art
//! keys `plex4/...`), built from the 1x Plex masters (`tools/dev/plex_real_assets.py`).
//! Each is exactly 4 times its 1x Plex part (`plex.rs`), the same sizes as `xp4/...`.

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];

/// One Plex 4x master (True Color).
const fn plex(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: XP, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

pub(crate) const ENTRIES: &[Entry] = &[
    // 396x132 each: the Start button's normal, under the pointer and pressed masters.
    plex("plex4/start-button-normal", include_bytes!("../assets/plex4/start-button-normal.rgba")),
    plex("plex4/start-button-hot", include_bytes!("../assets/plex4/start-button-hot.rgba")),
    plex("plex4/start-button-pressed", include_bytes!("../assets/plex4/start-button-pressed.rgba")),
    // 164x64 each: the word and its shadow; 100x80: Plex's Longhorn flag.
    plex("plex4/start-word", include_bytes!("../assets/plex4/start-word.rgba")),
    plex("plex4/start-word-shadow", include_bytes!("../assets/plex4/start-word-shadow.rgba")),
    plex("plex4/start-flag", include_bytes!("../assets/plex4/start-flag.rgba")),
    // 200x112: the taskbar band.
    plex("plex4/taskbar", include_bytes!("../assets/plex4/taskbar.rgba")),
    // 104x112 each: the task button in its states (normal, under the pointer, in front, in front
    // under the pointer, flashing).
    plex("plex4/task-button-normal", include_bytes!("../assets/plex4/task-button-normal.rgba")),
    plex("plex4/task-button-hot", include_bytes!("../assets/plex4/task-button-hot.rgba")),
    plex("plex4/task-button-in-front", include_bytes!("../assets/plex4/task-button-in-front.rgba")),
    plex("plex4/task-button-in-front-hot", include_bytes!("../assets/plex4/task-button-in-front-hot.rgba")),
    plex("plex4/task-button-flashing", include_bytes!("../assets/plex4/task-button-flashing.rgba")),
    // 440x112: the notification area's background.
    plex("plex4/tray", include_bytes!("../assets/plex4/tray.rgba")),
    // 52x672: Quick Launch's button strip, six 52x112 frames.
    plex("plex4/quick-button", include_bytes!("../assets/plex4/quick-button.rgba")),
    // 76x80 each: the round arrow, closed then open, normal, under the pointer and pressed.
    plex("plex4/tray-chevron-closed-normal", include_bytes!("../assets/plex4/tray-chevron-closed-normal.rgba")),
    plex("plex4/tray-chevron-closed-hot", include_bytes!("../assets/plex4/tray-chevron-closed-hot.rgba")),
    plex("plex4/tray-chevron-closed-pressed", include_bytes!("../assets/plex4/tray-chevron-closed-pressed.rgba")),
    plex("plex4/tray-chevron-open-normal", include_bytes!("../assets/plex4/tray-chevron-open-normal.rgba")),
    plex("plex4/tray-chevron-open-hot", include_bytes!("../assets/plex4/tray-chevron-open-hot.rgba")),
    plex("plex4/tray-chevron-open-pressed", include_bytes!("../assets/plex4/tray-chevron-open-pressed.rgba")),
];
