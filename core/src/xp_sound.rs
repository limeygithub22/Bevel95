//! Windows XP's system sounds, from the owner's Windows XP Professional SP3 CD (`art/src/xp.rs`,
//! `xp/sound/xp...`): whole RIFF `.wav` files, played as they are while an XP look is in force.
//! Data only: each system event names its file; `art::pic` finds the bytes in the shared art file
//! (`bevel95.dat`) when the sound is played, as the XP pictures are looked up when drawn.

use crate::art::Look;
use crate::art_file::Pic;

/// A Windows XP system sound, named for the system event it plays on.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Cue {
    Logon,
    Logoff,
    Startup,
    Shutdown,
    Error,
    Exclamation,
}

impl Cue {
    /// The sound's whole RIFF file's bytes, kept in the shared art file.
    pub fn wave(self) -> &'static [u8] {
        let pic: Pic = match self {
            Self::Logon => const { crate::art::pic("xp/sound/xplogon", Look::WinXp) },
            Self::Logoff => const { crate::art::pic("xp/sound/xplogoff", Look::WinXp) },
            Self::Startup => const { crate::art::pic("xp/sound/xpstartu", Look::WinXp) },
            Self::Shutdown => const { crate::art::pic("xp/sound/xpshutdn", Look::WinXp) },
            Self::Error => const { crate::art::pic("xp/sound/xperror", Look::WinXp) },
            Self::Exclamation => const { crate::art::pic("xp/sound/xpexcl", Look::WinXp) },
        };
        pic.bytes()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Each cue names a whole RIFF WAVE file (the sounds as they came from the XP CD).
    #[test]
    fn every_cue_is_a_riff_wave() {
        for cue in [Cue::Logon, Cue::Logoff, Cue::Startup, Cue::Shutdown, Cue::Error, Cue::Exclamation] {
            let wave = cue.wave();
            assert!(wave.starts_with(b"RIFF") && &wave[8..12] == b"WAVE", "{cue:?}");
        }
    }
}
