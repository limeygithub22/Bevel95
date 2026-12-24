//! Windows Longhorn Slate: its own pictures (bevel-art keys `slate/...` and `slate4/...` for the
//! bar and the Start menu, and the XP names `xp/...`, `xp4/icon/...`, `xp4/window/...` for
//! `Look::WinXpSlate`: the window frame, the controls, the scroll bars, the folder window and the
//! Start menu).
//!
//! The pictures are the Longhorn Slate theme's own bitmaps (from `Slate.msstyles`,
//! `Shell/NormalColor/shellstyle.dll` and the Slate `.ico` files of the Slate theme), taken out by
//! `tools/dev/slate_real_assets.py`, fitted to XP's shapes where the theme's differs by a state's
//! height; the pieces the theme archive has no picture of (the Start button's Longhorn flag and
//! white italic word, Quick Launch's and the Start menu's icons, several folder window and dialog
//! bits) are new drawings from that script, none of them XP's. Slate keeps XP's layout and
//! settings. The `slate/...` and `slate4/...` bar masters answer for `Look::WinXp`; the `xp/...`
//! and 4x counterparts answer for `Look::WinXpSlate` and are drawn in place of XP's while the Slate
//! style is active (`core::art`, `core::slate`).

use crate::{Art, Depth, Entry, Look};

const XP: &[Look] = &[Look::WinXp];
const SLATE: &[Look] = &[Look::WinXpSlate];

/// Every Slate picture: its key prefix, its file folder, the look it answers for and its names.
macro_rules! entries {
    ($(($what:literal, $dir:literal, $look:expr; $($name:literal),* $(,)?)),* $(,)?) => {
        &[ $( $( Entry {
            what: concat!($what, $name),
            looks: $look,
            depth: Depth::TrueColor,
            art: Art::Bytes(include_bytes!(concat!($dir, $name, ".rgba"))),
        }),* ),* ]
    };
}

pub(crate) const ENTRIES: &[Entry] = entries!(
    // The bar (`slate/...`: `core::xp`, `core::xp_quick`): the taskbar band 50x30, the Start button
    // 99x90 (3 states), the flag and word 72x90, the task button 26x168 (6 states), the flashing
    // button 26x28, the tray 110x28, the tray arrow 19x120 (6 states), Quick Launch's button
    // 13x168 (6 states), its chevron 8x72 and its two icons 16x32.
    ("slate/", "../assets/slate/", XP;
        "taskbar", "start-button", "start-word", "task-button", "task-flash", "tray",
        "tray-chevron", "quick-button", "quick-chevron", "quick-icons",
    ),
    // The window frame, controls and scroll bars (`xp/...`): FrameCaption and FrameMaximized
    // 66x58, FrameLeft/Right 5x62, FrameBottom 49x10, CaptionButton and CloseButton 21x168, the
    // five glyphs 13x104, Button 20x115, CheckBox13 13x156, RadioButton13 13x104, GroupBox 22x20,
    // ComboButton 15x64 and its glyph 10x28, TabPaneEdge 48x48, TabBackground 10x600, the spin
    // buttons 15x64 and their glyphs 7x24, scroll arrows 17x272, glyphs 9x144, thumbs 15x88 and
    // 22x60, grippers 8x32 and tracks 17x68.
    ("xp/", "../assets/slate/", SLATE;
        "luna-frame-caption", "luna-frame-maximized", "luna-frame-left", "luna-frame-right",
        "luna-frame-bottom", "luna-caption-button", "luna-close-button",
        "luna-glyph-minimize", "luna-glyph-maximize", "luna-glyph-restore", "luna-glyph-close",
        "luna-glyph-help", "luna-push-button", "luna-check-box", "luna-radio-button",
        "luna-group-box", "luna-combo-button", "luna-combo-glyph", "luna-tab-pane",
        "luna-tab-body", "luna-spin-up", "luna-spin-down", "luna-spin-up-glyph",
        "luna-spin-down-glyph", "scroll-arrows", "scroll-glyphs", "scroll-thumb-v",
        "scroll-thumb-h", "scroll-gripper-v", "scroll-gripper-h", "scroll-track-v",
        "scroll-track-h",
    ),
    // The folder window (`xp/...`): the rebar 320x13, ToolbarButtons 20x138, the split button
    // 24x138 and its dropdown 11x138 with the arrow 5x18, the address bar's combo button 15x64 and
    // glyph 10x28, ListViewHeader's item 18x54 and background 1x17, Tab.TopTabItem 18x90, the tree
    // glyph 9x18, the task pane's header 186x21 and round button 21x92, the status bar 68x15 and
    // 3x15, the size grip 17x23, the toolbar pictures 24x288, the Go arrow 20x40 and the throbber
    // 22x22.
    ("xp/", "../assets/slate/", SLATE;
        "folder-rebar", "folder-button", "folder-split", "folder-split-dropdown",
        "folder-split-glyph", "folder-combo-button", "folder-combo-glyph", "folder-header-item",
        "folder-header-back", "tab-item", "tree-glyph", "taskpane-header", "taskpane-button",
        "status-back", "status-pane", "status-corner", "folder-tools", "folder-go",
        "folder-throbber",
    ),
    // The Start menu (`xp/...`): the band 120x63, the left and right columns 156x4 and 180x6, the
    // bottom band 97x39 and its buttons 72x48, the user picture 48x48 in its frame 55x55, All
    // Programs 4x2 and its arrow 16x48, the two separators 160x2 and 134x2, the group header
    // 184x22 with its button 8x6 and separator 185x9, the group folder 16x16, the menu shadow
    // 391x5 and the drop shadow 5x21.
    ("xp/", "../assets/slate/", SLATE;
        "menu-band", "menu-left", "menu-right", "menu-logoff", "menu-logoff-buttons",
        "menu-user-frame", "menu-user-picture", "menu-more", "menu-more-arrow",
        "menu-separator-left", "menu-separator-right", "menu-group", "menu-group-button",
        "menu-group-separator", "menu-group-folder", "start-menu-shadow", "menu-cascade-shadow",
    ),
    // The Start menu's icons under XP's 4x names (`xp4/icon/...`): 12 icons in 16, 24, 32 and 48
    // pixels.
    ("xp4/icon/", "../assets/slate/icon/", SLATE;
        "my-documents-16", "my-documents-24", "my-documents-32", "my-documents-48",
        "my-recent-documents-16", "my-recent-documents-24", "my-recent-documents-32", "my-recent-documents-48",
        "my-pictures-16", "my-pictures-24", "my-pictures-32", "my-pictures-48",
        "my-music-16", "my-music-24", "my-music-32", "my-music-48",
        "my-computer-16", "my-computer-24", "my-computer-32", "my-computer-48",
        "control-panel-16", "control-panel-24", "control-panel-32", "control-panel-48",
        "printers-and-faxes-16", "printers-and-faxes-24", "printers-and-faxes-32", "printers-and-faxes-48",
        "help-and-support-16", "help-and-support-24", "help-and-support-32", "help-and-support-48",
        "search-16", "search-24", "search-32", "search-48",
        "run-16", "run-24", "run-32", "run-48",
        "log-off-16", "log-off-24", "log-off-32", "log-off-48",
        "turn-off-16", "turn-off-24", "turn-off-32", "turn-off-48",
        "my-network-places-16", "my-network-places-24", "my-network-places-32", "my-network-places-48",
        "internet-16", "internet-24", "internet-32", "internet-48",
        "recycle-bin-empty-16", "recycle-bin-empty-24", "recycle-bin-empty-32", "recycle-bin-empty-48",
        "recycle-bin-full-16", "recycle-bin-full-24", "recycle-bin-full-32", "recycle-bin-full-48",
        "folder-16", "folder-24", "folder-32", "folder-48",
        "folder-open-16", "folder-open-24", "folder-open-32", "folder-open-48",
        "drive-fixed-16", "drive-fixed-24", "drive-fixed-32", "drive-fixed-48",
        "drive-cd-16", "drive-cd-24", "drive-cd-32", "drive-cd-48",
        "drive-floppy-16", "drive-floppy-24", "drive-floppy-32", "drive-floppy-48",
        "drive-525-16", "drive-525-24", "drive-525-32", "drive-525-48",
        "drive-removable-16", "drive-removable-24", "drive-removable-32", "drive-removable-48",
        "drive-network-16", "drive-network-24", "drive-network-32", "drive-network-48",
        "printers-16", "printers-24", "printers-32", "printers-48",
        "folder-programs-16", "folder-programs-24", "folder-programs-32", "folder-programs-48",
        "desktop-16", "desktop-24", "desktop-32", "desktop-48",
        "windows-explorer-16", "windows-explorer-24", "windows-explorer-32", "windows-explorer-48",
        "show-desktop-16", "show-desktop-24", "show-desktop-32", "show-desktop-48",
        "task-system-information-16", "task-system-information-24", "task-system-information-32", "task-system-information-48",
        "task-add-remove-16", "task-add-remove-24", "task-add-remove-32", "task-add-remove-48",
        "task-new-folder-16", "task-new-folder-24", "task-new-folder-32", "task-new-folder-48",
        "task-publish-16", "task-publish-24", "task-publish-32", "task-publish-48",
        "task-share-16", "task-share-24", "task-share-32", "task-share-48",
        "task-rename-16", "task-rename-24", "task-rename-32", "task-rename-48",
        "task-move-16", "task-move-24", "task-move-32", "task-move-48",
        "task-copy-16", "task-copy-24", "task-copy-32", "task-copy-48",
        "task-e-mail-16", "task-e-mail-24", "task-e-mail-32", "task-e-mail-48",
        "task-print-16", "task-print-24", "task-print-32", "task-print-48",
        "task-delete-16", "task-delete-24", "task-delete-32", "task-delete-48",
        "task-desktop-16", "task-desktop-24", "task-desktop-32", "task-desktop-48",
        "task-restore-16", "task-restore-24", "task-restore-32", "task-restore-48",
    ),
    // The bar's 4x masters (`slate4/...`): the taskbar 200x112, the Start button 396x132, the word
    // and its shadow 164x64 and the flag 100x80, the task buttons and the flashing one 104x112,
    // the tray 440x112, Quick Launch's strip 52x672, the tray arrows 76x80 and the Start menu's
    // 4x masters (band 480x252, frame 220x220, columns 624x16 and 720x24, All Programs 16x8 and
    // arrow 64x96, bottom band 388x156).
    ("slate4/", "../assets/slate4/", XP;
        "taskbar", "start-button-normal", "start-button-hot", "start-button-pressed",
        "start-word", "start-word-shadow", "start-flag", "task-button-normal", "task-button-hot",
        "task-button-in-front", "task-button-in-front-hot", "task-button-flashing", "tray",
        "quick-button", "tray-chevron-closed-normal", "tray-chevron-closed-hot",
        "tray-chevron-closed-pressed", "tray-chevron-open-normal", "tray-chevron-open-hot",
        "tray-chevron-open-pressed", "menu-band", "menu-user-frame", "menu-left", "menu-right",
        "menu-more", "menu-more-arrow-normal", "menu-more-arrow-hot", "menu-logoff",
    ),
    // The window and folder 4x masters (`xp4/window/...`, 4 times the 1x pictures above).
    ("xp4/window/", "../assets/slate4/window/", SLATE;
        "caption-active", "caption-inactive", "caption-maximized-active",
        "caption-maximized-inactive", "frame-left-active", "frame-left-inactive",
        "frame-right-active", "frame-right-inactive", "frame-bottom-active",
        "frame-bottom-inactive", "caption-button-normal", "caption-button-hot",
        "caption-button-pressed", "caption-button-disabled", "caption-button-inactive-normal",
        "caption-button-inactive-hot", "caption-button-inactive-pressed",
        "caption-button-inactive-disabled", "close-button-normal", "close-button-hot",
        "close-button-pressed", "close-button-disabled", "close-button-inactive-normal",
        "close-button-inactive-hot", "close-button-inactive-pressed",
        "close-button-inactive-disabled", "glyph-minimize-normal", "glyph-minimize-hot",
        "glyph-minimize-pressed", "glyph-minimize-disabled", "glyph-minimize-inactive-normal",
        "glyph-minimize-inactive-hot", "glyph-minimize-inactive-pressed",
        "glyph-minimize-inactive-disabled", "glyph-maximize-normal", "glyph-maximize-hot",
        "glyph-maximize-pressed", "glyph-maximize-disabled", "glyph-maximize-inactive-normal",
        "glyph-maximize-inactive-hot", "glyph-maximize-inactive-pressed",
        "glyph-maximize-inactive-disabled", "glyph-restore-normal", "glyph-restore-hot",
        "glyph-restore-pressed", "glyph-restore-disabled", "glyph-restore-inactive-normal",
        "glyph-restore-inactive-hot", "glyph-restore-inactive-pressed",
        "glyph-restore-inactive-disabled", "glyph-close-normal", "glyph-close-hot",
        "glyph-close-pressed", "glyph-close-disabled", "glyph-close-inactive-normal",
        "glyph-close-inactive-hot", "glyph-close-inactive-pressed", "glyph-close-inactive-disabled",
        "glyph-help-normal", "glyph-help-hot", "glyph-help-pressed", "glyph-help-disabled",
        "glyph-help-inactive-normal", "glyph-help-inactive-hot", "glyph-help-inactive-pressed",
        "glyph-help-inactive-disabled", "rebar-background", "rebar-gripper", "toolbar-separator",
        "toolbar-button-hot", "toolbar-button-pressed", "toolbar-button-checked",
        "toolbar-button-hot-checked", "toolbar-split-button-hot", "toolbar-split-button-pressed",
        "toolbar-split-button-checked", "toolbar-split-button-hot-checked",
        "toolbar-split-dropdown-hot", "toolbar-split-dropdown-pressed",
        "toolbar-split-dropdown-checked", "toolbar-split-dropdown-hot-checked",
        "toolbar-split-arrow-normal", "toolbar-split-arrow-hot", "toolbar-split-arrow-pressed",
        "toolbar-split-arrow-disabled", "toolbar-split-arrow-checked",
        "toolbar-split-arrow-hot-checked", "toolbar-picture-back-normal",
        "toolbar-picture-back-hot", "toolbar-picture-folders-normal",
        "toolbar-picture-folders-hot", "go-arrow-normal", "go-arrow-hot", "throbber",
        "combo-button-normal", "combo-button-hot", "combo-button-pressed", "combo-button-disabled",
        "combo-arrow-normal", "combo-arrow-hot", "combo-arrow-pressed", "combo-arrow-disabled",
        "scroll-arrow-up-normal", "scroll-arrow-up-hot", "scroll-arrow-up-pressed",
        "scroll-arrow-up-disabled", "scroll-arrow-down-normal", "scroll-arrow-down-hot",
        "scroll-arrow-down-pressed", "scroll-arrow-down-disabled", "scroll-arrow-left-normal",
        "scroll-arrow-left-hot", "scroll-arrow-left-pressed", "scroll-arrow-left-disabled",
        "scroll-arrow-right-normal", "scroll-arrow-right-hot", "scroll-arrow-right-pressed",
        "scroll-arrow-right-disabled", "scroll-glyph-up-normal", "scroll-glyph-up-hot",
        "scroll-glyph-up-pressed", "scroll-glyph-up-disabled", "scroll-glyph-down-normal",
        "scroll-glyph-down-hot", "scroll-glyph-down-pressed", "scroll-glyph-down-disabled",
        "scroll-glyph-left-normal", "scroll-glyph-left-hot", "scroll-glyph-left-pressed",
        "scroll-glyph-left-disabled", "scroll-glyph-right-normal", "scroll-glyph-right-hot",
        "scroll-glyph-right-pressed", "scroll-glyph-right-disabled", "scroll-thumb-vertical-normal",
        "scroll-thumb-vertical-hot", "scroll-thumb-vertical-pressed",
        "scroll-thumb-vertical-disabled", "scroll-thumb-horizontal-normal",
        "scroll-thumb-horizontal-hot", "scroll-thumb-horizontal-pressed",
        "scroll-thumb-horizontal-disabled", "scroll-gripper-vertical-normal",
        "scroll-gripper-vertical-hot", "scroll-gripper-vertical-pressed",
        "scroll-gripper-vertical-disabled", "scroll-gripper-horizontal-normal",
        "scroll-gripper-horizontal-hot", "scroll-gripper-horizontal-pressed",
        "scroll-gripper-horizontal-disabled", "scroll-track-vertical-normal",
        "scroll-track-vertical-hot", "scroll-track-vertical-pressed",
        "scroll-track-vertical-disabled", "scroll-track-horizontal-normal",
        "scroll-track-horizontal-hot", "scroll-track-horizontal-pressed",
        "scroll-track-horizontal-disabled", "size-grip-left", "size-grip-right",
        "header-item-normal", "header-item-hot", "header-item-pressed", "header-background",
        "tab-pane", "tab-top-normal", "tab-top-hot", "tab-top-selected", "tab-top-disabled",
        "tab-top-focused", "taskpane-header-normal", "taskpane-header-special",
        "taskpane-button-normal-collapse", "taskpane-button-normal-collapse-hot",
        "taskpane-button-normal-expand", "taskpane-button-normal-expand-hot",
        "taskpane-button-special-collapse", "taskpane-button-special-collapse-hot",
        "taskpane-button-special-expand", "taskpane-button-special-expand-hot",
    ),
);
