//! Windows XP's Zune visual style: its own pictures (bevel-art keys `zune/...` for the bar and
//! the XP names `xp/...` for `Look::WinXpZune` for the window frame, the controls, the scroll bars,
//! the folder window and the Start menu).
//!
//! The pictures are the Zune theme's own bitmaps (Microsoft's Windows XP Zune visual style, from
//! `Zune.msstyles` and `Shell/NormalColor/ShellStyle.dll` of the Zune theme files), taken out by
//! `tools/dev/zune_real_assets.py` (2026-12-21). The shapes and sizes are the same as XP Luna's
//! (`xp.rs`); Zune keeps XP's layout and settings. The `zune/...` bar masters answer for
//! `Look::WinXp`; the `xp/...` ones answer for `Look::WinXpZune` and are drawn in place of XP's
//! while the Zune style is active (`core::art`, `core::zune`).

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];
const ZUNE: &[Look] = &[Look::WinXpZune];

/// One bar master of Zune (True Color).
const fn zune(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: XP, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

/// One Zune picture under an XP name, drawn instead of XP's while the Zune style is active.
const fn zune_xp(what: &'static str, bytes: &'static [u8]) -> Entry {
    Entry { what, looks: ZUNE, depth: Depth::TrueColor, art: Art::Bytes(bytes) }
}

pub(crate) const ENTRIES: &[Entry] = &[
    // ---- The bar (`zune/...`: `core::xp`, `core::xp_quick`) ----
    // 50x30: the taskbar band, tiled (margins 0, 0, 15, 11).
    zune("zune/taskbar", include_bytes!("../assets/zune/taskbar.rgba")),
    // 99x90: the Start button, 3 states of 30 (normal, under the pointer, pressed; margins 6, 52,
    // 13, 14), orange.
    zune("zune/start-button", include_bytes!("../assets/zune/start-button.rgba")),
    // 72x90: the normal XP flag and the word "start", 3 states of 30 rows, see-through (made from
    // the XP 4x flag and the Zune 4x word and shadow: XP's own 1x cut keeps XP's green face
    // behind them).
    zune("zune/start-word", include_bytes!("../assets/zune/start-word.rgba")),
    // 26x168: TaskBand's task button, 6 states of 28 (margins 17, 5, 15, 8).
    zune("zune/task-button", include_bytes!("../assets/zune/task-button.rgba")),
    // 26x28: the flashing task button (TaskBandFlashButton, margins 4).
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

    // ---- The window frame (`core::luna`) ----
    // 66x58: FrameCaption, active then inactive (29 rows each; margins 28, 35, 9, 17).
    zune_xp("xp/luna-frame-caption", include_bytes!("../assets/zune/luna-frame-caption.rgba")),
    // 66x58: FrameMaximized, active then inactive.
    zune_xp("xp/luna-frame-maximized", include_bytes!("../assets/zune/luna-frame-maximized.rgba")),
    // 5x62: FrameLeft and FrameRight (2 states of 31; margins 2, 2). 49x10: FrameBottom (2 of 5).
    zune_xp("xp/luna-frame-left", include_bytes!("../assets/zune/luna-frame-left.rgba")),
    zune_xp("xp/luna-frame-right", include_bytes!("../assets/zune/luna-frame-right.rgba")),
    zune_xp("xp/luna-frame-bottom", include_bytes!("../assets/zune/luna-frame-bottom.rgba")),
    // 21x168: CaptionButton and CloseButton, 8 states of 21 (active then inactive, 4 each).
    zune_xp("xp/luna-caption-button", include_bytes!("../assets/zune/luna-caption-button.rgba")),
    zune_xp("xp/luna-close-button", include_bytes!("../assets/zune/luna-close-button.rgba")),
    // 13x104: the 13-pixel glyphs, 8 states of 13.
    zune_xp("xp/luna-glyph-minimize", include_bytes!("../assets/zune/luna-glyph-minimize.rgba")),
    zune_xp("xp/luna-glyph-maximize", include_bytes!("../assets/zune/luna-glyph-maximize.rgba")),
    zune_xp("xp/luna-glyph-restore", include_bytes!("../assets/zune/luna-glyph-restore.rgba")),
    zune_xp("xp/luna-glyph-close", include_bytes!("../assets/zune/luna-glyph-close.rgba")),
    zune_xp("xp/luna-glyph-help", include_bytes!("../assets/zune/luna-glyph-help.rgba")),

    // ---- The kit's Luna skin (`core::luna_controls`) ----
    // 20x115 Button (5 states of 23); 13x156 CheckBox13 (12 of 13); 13x104 RadioButton13 (8 of
    // 13); 22x20 GroupBox; 15x64 ComboButton (4 of 16); 10x28 its glyph (4 of 7); 48x48
    // TabPaneEdge; 10x600 TabBackground; 15x64 SpinButtonBackgroundUp and Down; 7x24 their glyphs.
    zune_xp("xp/luna-push-button", include_bytes!("../assets/zune/luna-push-button.rgba")),
    zune_xp("xp/luna-check-box", include_bytes!("../assets/zune/luna-check-box.rgba")),
    zune_xp("xp/luna-radio-button", include_bytes!("../assets/zune/luna-radio-button.rgba")),
    zune_xp("xp/luna-group-box", include_bytes!("../assets/zune/luna-group-box.rgba")),
    zune_xp("xp/luna-combo-button", include_bytes!("../assets/zune/luna-combo-button.rgba")),
    zune_xp("xp/luna-combo-glyph", include_bytes!("../assets/zune/luna-combo-glyph.rgba")),
    zune_xp("xp/luna-tab-pane", include_bytes!("../assets/zune/luna-tab-pane.rgba")),
    zune_xp("xp/luna-tab-body", include_bytes!("../assets/zune/luna-tab-body.rgba")),
    zune_xp("xp/luna-spin-up", include_bytes!("../assets/zune/luna-spin-up.rgba")),
    zune_xp("xp/luna-spin-down", include_bytes!("../assets/zune/luna-spin-down.rgba")),
    zune_xp("xp/luna-spin-up-glyph", include_bytes!("../assets/zune/luna-spin-up-glyph.rgba")),
    zune_xp("xp/luna-spin-down-glyph", include_bytes!("../assets/zune/luna-spin-down-glyph.rgba")),

    // ---- Luna's scroll bar (`core::luna_scroll`) ----
    // The arrow buttons 17x272, their glyphs 9x144, the thumbs 15x88 and 22x60, their grippers
    // 8x32 each, the tracks 17x68 each.
    zune_xp("xp/scroll-arrows", include_bytes!("../assets/zune/scroll-arrows.rgba")),
    zune_xp("xp/scroll-glyphs", include_bytes!("../assets/zune/scroll-glyphs.rgba")),
    zune_xp("xp/scroll-thumb-v", include_bytes!("../assets/zune/scroll-thumb-v.rgba")),
    zune_xp("xp/scroll-thumb-h", include_bytes!("../assets/zune/scroll-thumb-h.rgba")),
    zune_xp("xp/scroll-gripper-v", include_bytes!("../assets/zune/scroll-gripper-v.rgba")),
    zune_xp("xp/scroll-gripper-h", include_bytes!("../assets/zune/scroll-gripper-h.rgba")),
    zune_xp("xp/scroll-track-v", include_bytes!("../assets/zune/scroll-track-v.rgba")),
    zune_xp("xp/scroll-track-h", include_bytes!("../assets/zune/scroll-track-h.rgba")),

    // ---- The folder window (`core::folder`) ----
    // 320x13 Rebar's ToolbarBackground; Toolbar.Button 20x138, ToolbarButtonsSplit 24x138,
    // ToolbarButtonsSplitDropdown 11x138 (6 states of 23), its arrow 5x18 (6 of 3); ComboButton
    // 15x64 and its glyph 10x28; ListViewHeader's item 18x54 (3 states of 18) and the background
    // right of the last column 1x17; Tab.TopTabItem 18x90 (5 states of 18); TreeView's glyph 9x18.
    zune_xp("xp/folder-rebar", include_bytes!("../assets/zune/folder-rebar.rgba")),
    zune_xp("xp/folder-button", include_bytes!("../assets/zune/folder-button.rgba")),
    zune_xp("xp/folder-split", include_bytes!("../assets/zune/folder-split.rgba")),
    zune_xp("xp/folder-split-dropdown", include_bytes!("../assets/zune/folder-split-dropdown.rgba")),
    zune_xp("xp/folder-split-glyph", include_bytes!("../assets/zune/folder-split-glyph.rgba")),
    zune_xp("xp/folder-combo-button", include_bytes!("../assets/zune/folder-combo-button.rgba")),
    zune_xp("xp/folder-combo-glyph", include_bytes!("../assets/zune/folder-combo-glyph.rgba")),
    zune_xp("xp/folder-header-item", include_bytes!("../assets/zune/folder-header-item.rgba")),
    zune_xp("xp/folder-header-back", include_bytes!("../assets/zune/folder-header-back.rgba")),
    zune_xp("xp/tab-item", include_bytes!("../assets/zune/tab-item.rgba")),
    zune_xp("xp/tree-glyph", include_bytes!("../assets/zune/tree-glyph.rgba")),
    // 186x21: shellstyle's bitmap 112, the task pane's box header.
    zune_xp("xp/taskpane-header", include_bytes!("../assets/zune/taskpane-header.rgba")),
    // 21x92: the task pane's round button, 4 states of 23 (collapse, collapse hot, expand, expand
    // hot), Zune's shellstyle bitmaps 100/104/102/106 (cream chevrons).
    zune_xp("xp/taskpane-button", include_bytes!("../assets/zune/taskpane-button.rgba")),
    // The folder window's status bar: StatusBackground 68x15, StatusPane 3x15.
    zune_xp("xp/status-back", include_bytes!("../assets/zune/status-back.rgba")),
    zune_xp("xp/status-pane", include_bytes!("../assets/zune/status-pane.rgba")),

    // ---- The Start menu (`core::xp_start`, `core::xp_cascade`) ----
    // 120x63 StartPanel.UserPane; 156x4 ProgList; 180x6 PlacesList; 97x39 Logoff; 72x48
    // LogoffButtons (normal then under the pointer, 24x24 each); 55x55 UserPicture's frame; 4x2
    // MorePrograms; 16x48 MoreProgramsArrow (normal, under the pointer); the two separators
    // 160x2 and 134x2; StartGroupToolbarButton 184x22, its button 8x6, its separator 185x9; the
    // folder picture 16x16.
    zune_xp("xp/menu-band", include_bytes!("../assets/zune/menu-band.rgba")),
    zune_xp("xp/menu-left", include_bytes!("../assets/zune/menu-left.rgba")),
    zune_xp("xp/menu-right", include_bytes!("../assets/zune/menu-right.rgba")),
    zune_xp("xp/menu-logoff", include_bytes!("../assets/zune/menu-logoff.rgba")),
    zune_xp("xp/menu-logoff-buttons", include_bytes!("../assets/zune/menu-logoff-buttons.rgba")),
    zune_xp("xp/menu-user-frame", include_bytes!("../assets/zune/menu-user-frame.rgba")),
    zune_xp("xp/menu-more", include_bytes!("../assets/zune/menu-more.rgba")),
    zune_xp("xp/menu-more-arrow", include_bytes!("../assets/zune/menu-more-arrow.rgba")),
    zune_xp("xp/menu-separator-left", include_bytes!("../assets/zune/menu-separator-left.rgba")),
    zune_xp("xp/menu-separator-right", include_bytes!("../assets/zune/menu-separator-right.rgba")),
    zune_xp("xp/menu-group", include_bytes!("../assets/zune/menu-group.rgba")),
    zune_xp("xp/menu-group-button", include_bytes!("../assets/zune/menu-group-button.rgba")),
    zune_xp("xp/menu-group-separator", include_bytes!("../assets/zune/menu-group-separator.rgba")),
    zune_xp("xp/menu-group-folder", include_bytes!("../assets/zune/menu-group-folder.rgba")),
];
