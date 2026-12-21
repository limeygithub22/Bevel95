# Zune paint path: proper masters instead of runtime recolour

> **Status (2026-12-21):** implemented for the bar path. The Zune 1x and 4x bar masters are in
> `art/assets/zune/` and `art/assets/zune4/` (made by `tools/dev/zune_assets.py`), listed in
> `art/src/zune.rs` and `art/src/zune4.rs` under the `zune/` and `zune4/` keys, and painted by
> `core/src/zune.rs` (XP's paint code with `xp4::Variant::Zune`). The runtime recolour is gone from
> `platform/win/src/bar.rs`. The Start menu panels still use XP's Luna masters (the recolour never
> touched them); adding `zune/menu-*` masters is the remaining phase.

## Goal

Stop recolouring XP's blue Luna bar at paint time (the block in
`platform/win/src/bar.rs`) and instead draw Zune from its own masters in the art
crate, with a dedicated paint path, the way Vista and Windows 7 already do
(`vista4`, `seven4`).

## Current state

- `BarStyle::Zune` is treated as XP everywhere (`BarStyle::is_later`,
  `tray_rule`, `band_look`, `xp()`).
- `core::paint::paint_bar` routes `BarStyle::Xp | BarStyle::Zune` to
  `crate::xp::paint_bar`.
- `platform/win/src/bar.rs` paints with XP's masters, then recolours the
  framebuffer: green Start button -> orange, blue taskbar/tray/task buttons ->
  dark grey. White text and coloured icons are left alone.
- No Zune masters exist in `art/`. There is no `zune.rs`/`zune4.rs` in
  `art/src` or `core/src`.

## Approach

Follow the Vista pattern (a separate look with its own 1x and 4x masters and a
`vista4` paint module), but keep Zune's layout identical to XP's (30 px bar,
Tahoma, same margins) so only the pixel masters and the colours change.

### 1. Art crate (`art/`)

- Add a new `Look::WinXpZune` variant to `art/src/lib.rs`? Alternative: reuse
  `Look::WinXp` with distinct `zune/...` keys. Reusing keeps the change small
  and avoids touching every `match` on `Look`. Recommended for phase 1: reuse
  `Look::WinXp` with `zune/` and `zune4/` keys. Revisit a dedicated Look only if
  Zune needs its own depth or era semantics.
- Create `art/src/zune.rs` (1x masters) and `art/src/zune4.rs` (4x masters),
  mirroring `art/src/xp.rs` and the `xp4/` assets, with Zune's recoloured
  masters:
  - `zune/taskbar` (50x28, tiled, margins 0,0,15,11)
  - `zune/start-button` (99x99, 3 states of 33)
  - `zune/start-word` (72x90)
  - `zune/task-button` (26x168, 6 states)
  - `zune/task-flash` (26x28)
  - `zune/tray` (110x28)
  - `zune/tray-chevron` (19x120)
  - `zune/quick-button`, `zune/quick-chevron`, `zune/quick-icons`
  - Start menu masters (`zune/menu-*`) identical in shape to XP's but Zune
    coloured
  - Luna window frame masters are shared with XP (Zune keeps Luna blue frames)
- Register the modules in `art/src/lib.rs` (`mod zune;` etc.) and add their
  `ENTRIES` to `GROUPS`.
- Add `zune/` and `zune4/` to `IN_FILE` so the masters ship in
  `bevel95.dat`.
- Create asset files under `art/assets/zune/` and `art/assets/zune4/`. Phase 1
  can generate them by recolouring the XP assets offline (blue -> dark grey,
  green Start -> orange) with a small script, then commit the binaries. This
  makes the masters real files rather than runtime pixel edits.

### 2. Core changes (`core/src/`)

- Add `core/src/zune.rs` (and optionally `zune4.rs`) paint modules. Simplest:
  keep XP's layout and logic but point the master keys at `zune/...` /
  `zune4/...`. Two options:
  - Option A: parameterise `xp::paint_bar` with a `variant: XpVariant` (Xp |
    Zune) that selects the master keys. Lower risk, less duplication.
  - Option B: a separate `zune::paint_bar` that delegates to `xp::paint_bar`
    after swapping a thread-local/parameter for the master prefix. Recommended:
    Option A, because the layout and state machine are identical.
- `core/src/xp4.rs` constants (`TASKBAR_PIC`, `START_PIC`, etc.) need a
  variant-aware lookup or a parallel set `zune4::*`. If parameterising, store
  the master key strings per variant.
- Update `core/src/paint.rs` dispatch: split `BarStyle::Zune` from
  `BarStyle::Xp` only where the paint differs. Layout stays shared.
- `core/src/theme.rs`: `WINXP_ZUNE` already exists; keep it. No change
  needed to metrics.

### 3. Platform changes (`platform/win/src/`)

- Remove the runtime recolour block in `paint_bar` (the `if app.bar_style ==
  theme::BarStyle::Zune` loop).
- Update the `upscaled` condition: Zune uses its own 4x masters when available:
  `matches!(app.bar_style, BarStyle::Xp) && app.xp_upscaled ...` for XP, and
  `app.bar_style == BarStyle::Zune && app.zune_upscaled ...` for Zune (or a
  shared `xp_upscaled` flag renamed). Decide whether to reuse `xp_upscaled` or
  add `zune_upscaled`; reusing is simpler and consistent with "Zune keeps XP's
  settings".
- Keep `BarStyle::Zune` in XP-only branches (tray rules, band look, upscaled
  flag) until a dedicated flag exists.

### 4. Failsafe / platform paths

- `platform/win/src/failsafe.rs` and other XP-gated branches already include
  Zune; leave them. Add Zune to any new upscaled-gated branches.

### 5. Asset creation

- No Zune art masters exist. Generate them offline from the XP masters with a
  recolour script (blue -> dark grey, green Start -> orange), producing the
  same dimensions and alpha. Commit the resulting `.rgba`/`.jpg` files.
- Alternatively, cut from the "Zune Desktop Theme" reference images; the
  recolour route is faster and matches the current stopgap exactly, so it is
  the recommended first step. Replace with true cuts later if desired.

### 6. Verification

- `cargo check -p bevel-art` and `cargo check -p bevel-core` on Linux.
- On Windows: build `bevel95` and run the bar; confirm Zune shows black
  taskbar + orange Start button without the runtime loop; confirm recolour
  block removed means no double-processing.
- Golden tests / showcase pictures: add Zune entries if the project's golden
  image tests cover bar styles.
- Run `core/tests/seven_vista_sizes.rs`-style size tests for Zune if added.

## Risks

- Parameterising `xp` by variant touches many const master references; must keep
  compile-time `const` lookups (no runtime `get`).
- Forgetting to add `zune/`/`zune4/` to `IN_FILE` would leave masters inside
  every program instead of the shared art file.
- Upscaled path must keep the same record/replay contract as XP's
  (`xp4::record`).
- If a dedicated `Look` is added later, every `Look` match site must be
  updated; reusing `Look::WinXp` defers that.

## Order of work

1. Create recoloured asset files (offline).
2. Add art entries (`zune.rs`, `zune4.rs`, register, IN_FILE).
3. Parameterise `xp`/`xp4` master keys by variant (or add parallel modules).
4. Add Zune to dispatch where needed; remove runtime recolour.
5. Build and test on Windows.
