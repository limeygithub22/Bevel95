//! Windows XP's system sounds while an XP look is in force (its own style, Zune or Plex): the
//! bar's events, played from the shared art file the way Minesweeper's sounds are played.

use std::ptr::null_mut;
use std::sync::Once;

pub use bevel_core::xp_sound::Cue;
use bevel_winkit::log::log;
use windows_sys::Win32::Media::Audio::{PlaySoundW, SND_ASYNC, SND_MEMORY, SND_NODEFAULT};

/// Plays `cue`, when an XP look is in force now (`bar::xp_sounds_on`); silent under other looks.
pub fn play(cue: Cue) {
    if !crate::bar::xp_sounds_on() {
        return;
    }
    static REPORT: Once = Once::new();
    // SAFETY: SND_MEMORY takes RIFF bytes from the art file, which live as long as the program,
    // including after this asynchronous call returns.
    if unsafe { PlaySoundW(cue.wave().as_ptr().cast(), null_mut(), SND_ASYNC | SND_MEMORY | SND_NODEFAULT) } == 0 {
        REPORT.call_once(|| log("Bevel95: Windows could not play the XP system sounds"));
    }
}
