//! Windows Longhorn Jade bar style (dark charcoal taskbar with a light top line, glossy dark Start
//! pill with the Longhorn flag and white italic "start", jade gray frames): its own paint path.
//! Jade keeps XP's layout and logic, so this paints XP's bar with the Jade masters (`jade/...`
//! at 1x, `jade4/...` above size 1; bevel-art `jade.rs`).

use crate::fb::Framebuffer;
use crate::layout::BarLayout;
use crate::paint::Bar;
use crate::text::Fonts;
use crate::theme::Theme;

/// Whether this program runs the Jade style (set by `bevel_winkit::look`, at every reading of the
/// settings); `xp4::with_variant` also answers true on the thread it paints Jade on.
static ACTIVE: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

/// Whether the Jade style is active: `art::pic`'s pictures and the Jade colours ask this.
pub fn active() -> bool {
    ACTIVE.load(std::sync::atomic::Ordering::Relaxed) || crate::xp4::variant() == crate::xp4::Variant::Jade
}

/// Sets whether this program runs the Jade style.
pub fn set_active(on: bool) {
    ACTIVE.store(on, std::sync::atomic::Ordering::Relaxed);
}

/// Paints the Jade bar (the framebuffer 30 tall) and returns where everything went.
pub fn paint_bar(fb: &mut Framebuffer, theme: &Theme, fonts: &Fonts, bar: &Bar) -> BarLayout {
    crate::xp4::with_variant(crate::xp4::Variant::Jade, || crate::xp::paint_bar(fb, theme, fonts, bar))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::paint::{Task, TaskState};
    use crate::scale::Scale;
    use crate::text::{Font, Fonts};
    use crate::theme::{WINXP, WINXP_JADE};

    fn fonts_and<R>(f: impl FnOnce(&Fonts) -> R) -> R {
        let regular = Font::parse(include_str!("../tests/fixtures/tahoma-11px.font")).unwrap();
        let bold = Font::parse(include_str!("../tests/fixtures/tahoma-11px-bold.font")).unwrap();
        f(&Fonts { regular: &regular, bold: &bold })
    }

    fn bar() -> Bar {
        let task = Task { title: "Window".into(), icon: None, state: TaskState::Normal };
        Bar { tasks: vec![task; 2], tray: vec![None; 1], clock: "10:58 AM".into(), clock_widest: "12:00 AM".into(), ..Bar::default() }
    }

    /// Jade draws its own masters (its own variant is recorded).
    #[test]
    fn jade_paints_with_its_own_masters() {
        fonts_and(|fonts| {
            let mut jade = Framebuffer::new(800, 30, 0);
            crate::paint::paint_bar(&mut jade, &WINXP_JADE, fonts, &bar());
            assert!(crate::xp::pictures_read() > 0);
            let xp = {
                let mut xp = Framebuffer::new(800, 30, 0);
                crate::paint::paint_bar(&mut xp, &WINXP, fonts, &bar());
                xp
            };
            assert_ne!(jade.pixels, xp.pixels, "the Jade bar is not XP's");
        });
    }

    /// Above size 1 the recorded parts keep their style and replay the Jade 4x masters.
    #[test]
    fn jade_upscaled_replays_its_own_four_times_masters() {
        fonts_and(|fonts| {
            let scale = Scale::from_quarters(8);
            let mut jade = Framebuffer::new(800, 30, 0);
            let (_, ops) = crate::xp4::record(|| crate::paint::paint_bar(&mut jade, &WINXP_JADE, fonts, &bar()));
            assert!(!ops.is_empty());
            assert!(ops.iter().all(|op| op.variant == crate::xp4::Variant::Jade), "recorded as Jade");
            let big = crate::xp4::upscale(&jade, &ops, scale);
            assert!(!big.pixels.is_empty());
            let mut xp = Framebuffer::new(800, 30, 0);
            let (_, ops) = crate::xp4::record(|| crate::paint::paint_bar(&mut xp, &WINXP, fonts, &bar()));
            assert!(ops.iter().all(|op| op.variant == crate::xp4::Variant::Xp), "recorded as XP");
        });
    }
}
