//! Windows XP's Zune bar style (black taskbar, orange Start button; 2026-12-21): its own paint
//! path. Zune keeps XP's layout and logic, so this paints XP's bar with the Zune masters
//! (`zune/...` at 1x, `zune4/...` above size 1; bevel-art `zune.rs` and `zune4.rs`).

use crate::fb::Framebuffer;
use crate::layout::BarLayout;
use crate::paint::Bar;
use crate::text::Fonts;
use crate::theme::Theme;

/// Whether this program runs the Zune style (set by `bevel_winkit::look`, at every reading of the
/// settings); `xp4::with_variant` also answers true on the thread it paints Zune on.
static ACTIVE: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

/// Whether the Zune style is active: `art::pic`'s pictures and the Zune colours ask this.
pub fn active() -> bool {
    ACTIVE.load(std::sync::atomic::Ordering::Relaxed) || crate::xp4::variant() == crate::xp4::Variant::Zune
}

/// Sets whether this program runs the Zune style.
pub fn set_active(on: bool) {
    ACTIVE.store(on, std::sync::atomic::Ordering::Relaxed);
}

/// Paints the Zune bar (the framebuffer 30 tall) and returns where everything went.
pub fn paint_bar(fb: &mut Framebuffer, theme: &Theme, fonts: &Fonts, bar: &Bar) -> BarLayout {
    crate::xp4::with_variant(crate::xp4::Variant::Zune, || crate::xp::paint_bar(fb, theme, fonts, bar))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::paint::{Task, TaskState};
    use crate::scale::Scale;
    use crate::text::{Font, Fonts};
    use crate::theme::{WINXP, WINXP_ZUNE};

    fn fonts_and<R>(f: impl FnOnce(&Fonts) -> R) -> R {
        let regular = Font::parse(include_str!("../tests/fixtures/tahoma-11px.font")).unwrap();
        let bold = Font::parse(include_str!("../tests/fixtures/tahoma-11px-bold.font")).unwrap();
        f(&Fonts { regular: &regular, bold: &bold })
    }

    fn bar() -> Bar {
        let task = Task { title: "Window".into(), icon: None, state: TaskState::Normal };
        Bar { tasks: vec![task; 2], tray: vec![None; 1], clock: "10:58 AM".into(), clock_widest: "12:00 AM".into(), ..Bar::default() }
    }

    fn channels(p: u32) -> (u32, u32, u32) {
        ((p >> 16) & 255, (p >> 8) & 255, p & 255)
    }

    /// How many pixels are Luna's blue (the taskbar, task buttons, tray and their edges). The
    /// Start button's flag is left out: it keeps the normal XP flag in every look, Zune included.
    fn blue(fb: &Framebuffer) -> usize {
        let k = (fb.width / 800).max(1);
        let (fx0, fx1, fy0, fy1) = (10 * k, 35 * k, 5 * k, 25 * k);
        fb.pixels.iter().enumerate().filter(|&(i, &p)| {
            let (x, y) = ((i as i32) % fb.width, (i as i32) / fb.width);
            let flag = (fx0..fx1).contains(&x) && (fy0..fy1).contains(&y);
            let (r, g, b) = channels(p);
            !flag && b > r + 10 && b >= g && !(r > 200 && g > 200)
        }).count()
    }

    /// How many pixels are Zune's orange (the Start button).
    fn orange(fb: &Framebuffer) -> usize {
        fb.pixels.iter().filter(|&&p| {
            let (r, g, b) = channels(p);
            r > 200 && (100..190).contains(&g) && b < 90
        }).count()
    }

    /// Zune draws its own masters: no blue taskbar, an orange Start button; XP is the opposite.
    #[test]
    fn zune_paints_with_its_own_masters() {
        fonts_and(|fonts| {
            let mut xp = Framebuffer::new(800, 30, 0);
            crate::paint::paint_bar(&mut xp, &WINXP, fonts, &bar());
            let mut zune = Framebuffer::new(800, 30, 0);
            crate::paint::paint_bar(&mut zune, &WINXP_ZUNE, fonts, &bar());
            assert!(blue(&xp) > 1000, "XP's blue band");
            assert!(blue(&zune) < 200, "Zune's band is not blue (only a few stray bluish pixels of its bitmaps: {})", blue(&zune));
            assert!(orange(&zune) > orange(&xp) + 500, "Zune's orange Start button");
        });
    }

    /// Above size 1 the recorded parts keep their style and replay the Zune 4x masters.
    #[test]
    fn zune_upscaled_replays_its_own_four_times_masters() {
        fonts_and(|fonts| {
            let scale = Scale::from_quarters(8);
            let mut zune = Framebuffer::new(800, 30, 0);
            let (_, ops) = crate::xp4::record(|| crate::paint::paint_bar(&mut zune, &WINXP_ZUNE, fonts, &bar()));
            assert!(!ops.is_empty());
            assert!(ops.iter().all(|op| op.variant == crate::xp4::Variant::Zune), "recorded as Zune");
            let big = crate::xp4::upscale(&zune, &ops, scale);
            assert_eq!(blue(&big), 0, "the enlarged Zune bar is not blue");
            assert!(orange(&big) > orange(&zune), "the enlarged Start button is orange");
            // The XP way still draws XP's blue masters.
            let mut xp = Framebuffer::new(800, 30, 0);
            let (_, ops) = crate::xp4::record(|| crate::paint::paint_bar(&mut xp, &WINXP, fonts, &bar()));
            assert!(ops.iter().all(|op| op.variant == crate::xp4::Variant::Xp), "recorded as XP");
            let big = crate::xp4::upscale(&xp, &ops, scale);
            assert!(blue(&big) > 1000, "XP's enlarged bar");
        });
    }
}
