//! Windows XP's Plex visual style: its own pictures (bevel-art keys `plex/...` for the bar and
//! the XP names `xp/...` for `Look::WinXpPlex` for the window frame, the controls, the scroll bars,
//! the folder window and the Start menu).
//!
//! The pictures are the Plex theme's own bitmaps (Microsoft's Windows XP Plex visual style, from
//! `Plex.msstyles` and `Shell/NormalColor/ShellStyle.dll` of the Plex theme files), taken out by
//! `tools/dev/plex_real_assets.py` (2026-12-21). The shapes and sizes are the same as XP Luna's
//! (`xp.rs`); Plex keeps XP's layout and settings. The `plex/...` bar masters answer for
//! `Look::WinXp`; the `xp/...` ones answer for `Look::WinXpPlex` and are drawn in place of XP's
//! while the Plex style is active (`core::art`, `core::plex`).

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];
const PLEX: &[Look] = &[Look::WinXpPlex];

/// One bar master of Plex (True Color).
const fn plex(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: XP, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

/// One Plex picture under an XP name, drawn instead of XP's while the Plex style is active.
const fn plex_xp(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: PLEX, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

pub(crate) const ENTRIES: &[Entry] = &[
    // ---- The bar (`plex/...`: `core::xp`, `core::xp_quick`) ----
    // 50x30: the taskbar band, tiled (margins 0, 0, 15, 11).
    plex("plex/taskbar", include_bytes!("../assets/plex/taskbar.rgba")),
    // 99x90: the Start button, 3 states of 30 (normal, under the pointer, pressed; margins 6, 52,
    // 13, 14): the rounded blue button, its right corners round.
    plex("plex/start-button", include_bytes!("../assets/plex/start-button.rgba")),
    // 72x90: PLEX_STARTBUTTON_BMP's Longhorn flag and white word "start", 3 states of 30 rows,
    // see-through (placed where XP's flag and word stand, drawn at x 8 on the bar).
    plex("plex/start-word", include_bytes!("../assets/plex/start-word.rgba")),
    // 26x168: TaskBand's task button, 6 states of 28 (margins 17, 5, 15, 8).
    plex("plex/task-button", include_bytes!("../assets/plex/task-button.rgba")),
    // 26x28: the flashing task button (TaskBandFlashButton, margins 4).
    plex("plex/task-flash", include_bytes!("../assets/plex/task-flash.rgba")),
    // 110x28: the notification area's background (margins 34, 10, 12, 12).
    plex("plex/tray", include_bytes!("../assets/plex/tray.rgba")),
    // 19x120: Plex's round arrow (TrayChevronHorizontal and its open picture), closed then open,
    // each 3 states of 20.
    plex("plex/tray-chevron", include_bytes!("../assets/plex/tray-chevron.rgba")),
    // 13x168: Quick Launch's button, 6 states of 28 (margins 8, 3, 18, 8).
    plex("plex/quick-button", include_bytes!("../assets/plex/quick-button.rgba")),
    // 8x72: Quick Launch's "»" glyph, 6 states of 12.
    plex("plex/quick-chevron", include_bytes!("../assets/plex/quick-chevron.rgba")),
    // 16x32: Internet Explorer and Show Desktop; coloured program icons, not recoloured.
    plex("plex/quick-icons", include_bytes!("../assets/plex/quick-icons.rgba")),

    // ---- The window frame (`core::luna`) ----
    // 66x58: FrameCaption, active then inactive (29 rows each; margins 28, 35, 9, 17).
    plex_xp("xp/luna-frame-caption", include_bytes!("../assets/plex/luna-frame-caption.rgba")),
    // 66x58: FrameMaximized, active then inactive.
    plex_xp("xp/luna-frame-maximized", include_bytes!("../assets/plex/luna-frame-maximized.rgba")),
    // 5x62: FrameLeft and FrameRight (2 states of 31; margins 2, 2). 49x10: FrameBottom (2 of 5).
    plex_xp("xp/luna-frame-left", include_bytes!("../assets/plex/luna-frame-left.rgba")),
    plex_xp("xp/luna-frame-right", include_bytes!("../assets/plex/luna-frame-right.rgba")),
    plex_xp("xp/luna-frame-bottom", include_bytes!("../assets/plex/luna-frame-bottom.rgba")),
    // 21x168: CaptionButton and CloseButton, 8 states of 21 (active then inactive, 4 each): the
    // small light rounded faces Plex shows (its own CaptionButton picture is empty, its glyphs
    // are light on dark).
    plex_xp("xp/luna-caption-button", include_bytes!("../assets/plex/luna-caption-button.rgba")),
    plex_xp("xp/luna-close-button", include_bytes!("../assets/plex/luna-close-button.rgba")),
    // 13x104: the 13-pixel glyphs, 8 states of 13: Plex's own glyph shapes in the dark blue
    // their light buttons use.
    plex_xp("xp/luna-glyph-minimize", include_bytes!("../assets/plex/luna-glyph-minimize.rgba")),
    plex_xp("xp/luna-glyph-maximize", include_bytes!("../assets/plex/luna-glyph-maximize.rgba")),
    plex_xp("xp/luna-glyph-restore", include_bytes!("../assets/plex/luna-glyph-restore.rgba")),
    plex_xp("xp/luna-glyph-close", include_bytes!("../assets/plex/luna-glyph-close.rgba")),
    plex_xp("xp/luna-glyph-help", include_bytes!("../assets/plex/luna-glyph-help.rgba")),

    // ---- The kit's Luna skin (`core::luna_controls`) ----
    // 20x115 Button (5 states of 23); 13x156 CheckBox13 (12 of 13); 13x104 RadioButton13 (8 of
    // 13); 22x20 GroupBox; 15x64 ComboButton (4 of 16); 10x28 its glyph (4 of 7); 48x48
    // TabPaneEdge; 10x600 TabBackground; 15x64 SpinButtonBackgroundUp and Down; 7x24 their glyphs.
    plex_xp("xp/luna-push-button", include_bytes!("../assets/plex/luna-push-button.rgba")),
    plex_xp("xp/luna-check-box", include_bytes!("../assets/plex/luna-check-box.rgba")),
    plex_xp("xp/luna-radio-button", include_bytes!("../assets/plex/luna-radio-button.rgba")),
    plex_xp("xp/luna-group-box", include_bytes!("../assets/plex/luna-group-box.rgba")),
    plex_xp("xp/luna-combo-button", include_bytes!("../assets/plex/luna-combo-button.rgba")),
    plex_xp("xp/luna-combo-glyph", include_bytes!("../assets/plex/luna-combo-glyph.rgba")),
    plex_xp("xp/luna-tab-pane", include_bytes!("../assets/plex/luna-tab-pane.rgba")),
    plex_xp("xp/luna-tab-body", include_bytes!("../assets/plex/luna-tab-body.rgba")),
    plex_xp("xp/luna-spin-up", include_bytes!("../assets/plex/luna-spin-up.rgba")),
    plex_xp("xp/luna-spin-down", include_bytes!("../assets/plex/luna-spin-down.rgba")),
    plex_xp("xp/luna-spin-up-glyph", include_bytes!("../assets/plex/luna-spin-up-glyph.rgba")),
    plex_xp("xp/luna-spin-down-glyph", include_bytes!("../assets/plex/luna-spin-down-glyph.rgba")),

    // ---- Luna's scroll bar (`core::luna_scroll`) ----
    // The arrow buttons 17x272, their glyphs 9x144, the thumbs 15x88 and 22x60, their grippers
    // 8x32 each, the tracks 17x68 each.
    plex_xp("xp/scroll-arrows", include_bytes!("../assets/plex/scroll-arrows.rgba")),
    plex_xp("xp/scroll-glyphs", include_bytes!("../assets/plex/scroll-glyphs.rgba")),
    plex_xp("xp/scroll-thumb-v", include_bytes!("../assets/plex/scroll-thumb-v.rgba")),
    plex_xp("xp/scroll-thumb-h", include_bytes!("../assets/plex/scroll-thumb-h.rgba")),
    plex_xp("xp/scroll-gripper-v", include_bytes!("../assets/plex/scroll-gripper-v.rgba")),
    plex_xp("xp/scroll-gripper-h", include_bytes!("../assets/plex/scroll-gripper-h.rgba")),
    plex_xp("xp/scroll-track-v", include_bytes!("../assets/plex/scroll-track-v.rgba")),
    plex_xp("xp/scroll-track-h", include_bytes!("../assets/plex/scroll-track-h.rgba")),

    // ---- The folder window (`core::folder`) ----
    // The rebar 320x13: Plex's blue ToolbarBackground (314x11, brighter in the middle) fitted to
    // XP's shape; its letters are white (`core::folder::xp_bar`). ToolbarButtons 20x138 and
    // ToolbarButtonsSplit 24x138, fitted from Plex's 22x138 and 20x138 (6 states of 23); the split
    // dropdown 11x138 (already XP's shape) and its arrow 5x18 (6 of 3); ComboButton 15x64 and its
    // glyph 10x28 (4 of 7, fitted from Plex's 13x37); ListViewHeader's item 18x54 (3 states of 18)
    // and the background right of the last column 1x17; Tab.TopTabItem 18x90 (5 states of 18);
    // TreeView's glyph 9x18.
    plex_xp("xp/folder-rebar", include_bytes!("../assets/plex/folder-rebar.rgba")),
    plex_xp("xp/folder-button", include_bytes!("../assets/plex/folder-button.rgba")),
    plex_xp("xp/folder-split", include_bytes!("../assets/plex/folder-split.rgba")),
    plex_xp("xp/folder-split-dropdown", include_bytes!("../assets/plex/folder-split-dropdown.rgba")),
    plex_xp("xp/folder-split-glyph", include_bytes!("../assets/plex/folder-split-glyph.rgba")),
    plex_xp("xp/folder-combo-button", include_bytes!("../assets/plex/folder-combo-button.rgba")),
    plex_xp("xp/folder-combo-glyph", include_bytes!("../assets/plex/folder-combo-glyph.rgba")),
    plex_xp("xp/folder-header-item", include_bytes!("../assets/plex/folder-header-item.rgba")),
    plex_xp("xp/folder-header-back", include_bytes!("../assets/plex/folder-header-back.rgba")),
    plex_xp("xp/tab-item", include_bytes!("../assets/plex/tab-item.rgba")),
    plex_xp("xp/tree-glyph", include_bytes!("../assets/plex/tree-glyph.rgba")),
    // 186x21: shellstyle's bitmap 112, the task pane's box header.
    plex_xp("xp/taskpane-header", include_bytes!("../assets/plex/taskpane-header.rgba")),
    // 21x92: the task pane's round button, 4 states of 23 (collapse, collapse hot, expand, expand
    // hot), Plex's shellstyle bitmaps 100/104/102/106.
    plex_xp("xp/taskpane-button", include_bytes!("../assets/plex/taskpane-button.rgba")),
    // The folder window's status bar: StatusBackground 68x15, StatusPane 3x15.
    plex_xp("xp/status-back", include_bytes!("../assets/plex/status-back.rgba")),
    plex_xp("xp/status-pane", include_bytes!("../assets/plex/status-pane.rgba")),

    // ---- The Start menu (`core::xp_start`, `core::xp_cascade`) ----
    // 120x63 StartPanel.UserPane (Plex's blue band); 156x4 ProgList (Plex's blue MFU panel);
    // 180x6 PlacesList (its blue places panel); 97x39 Logoff (its blue logoff band); 72x48
    // LogoffButtons (normal then under the pointer, 24x24 each); 55x55 UserPicture's frame; 4x2
    // MorePrograms (the left column's blue); 16x48 MoreProgramsArrow (normal, under the pointer);
    // the two separators 160x2 and 134x2 from Plex's 134x1 StartProgramsSeparator;
    // StartGroupToolbarButton 184x22, its button 8x6, its separator 185x9; the folder picture
    // 16x16.
    plex_xp("xp/menu-band", include_bytes!("../assets/plex/menu-band.rgba")),
    plex_xp("xp/menu-left", include_bytes!("../assets/plex/menu-left.rgba")),
    plex_xp("xp/menu-right", include_bytes!("../assets/plex/menu-right.rgba")),
    plex_xp("xp/menu-logoff", include_bytes!("../assets/plex/menu-logoff.rgba")),
    plex_xp("xp/menu-logoff-buttons", include_bytes!("../assets/plex/menu-logoff-buttons.rgba")),
    plex_xp("xp/menu-user-frame", include_bytes!("../assets/plex/menu-user-frame.rgba")),
    plex_xp("xp/menu-more", include_bytes!("../assets/plex/menu-more.rgba")),
    plex_xp("xp/menu-more-arrow", include_bytes!("../assets/plex/menu-more-arrow.rgba")),
    plex_xp("xp/menu-separator-left", include_bytes!("../assets/plex/menu-separator-left.rgba")),
    plex_xp("xp/menu-separator-right", include_bytes!("../assets/plex/menu-separator-right.rgba")),
    plex_xp("xp/menu-group", include_bytes!("../assets/plex/menu-group.rgba")),
    plex_xp("xp/menu-group-button", include_bytes!("../assets/plex/menu-group-button.rgba")),
    plex_xp("xp/menu-group-separator", include_bytes!("../assets/plex/menu-group-separator.rgba")),
    plex_xp("xp/menu-group-folder", include_bytes!("../assets/plex/menu-group-folder.rgba")),
];
