# UX and accessibility audit, and screen design for the daily model

Audit and design only; no existing code was changed. Line numbers are as of the working tree on
2026-12-12. This report goes with `exam-flow.md` in this directory, which covers persistence and the
test runner's Back / Next. Where that report already specifies something (the runner's sticky bar,
the option layouts per response format, the soft-keyboard handling), this report refers to it and
does not repeat it.

**Method.** I read `ui/prototype/{index,live}.html`, `js/{app,live,soul}.js`, `css/aero.css`,
`modules/visualizer/renderer/{embed,renderer}.js`, `modules/visualizer/astrofait/armillary.html`,
`docs/ui/frutiger-aero.md`, and the response formats in `modules/exams/defs/*.json`. Then I ran
it. The server started on the second attempt (`MC_DEV_LOGIN=1`, the GeoNames fixture, the static
time-zone lookup, and the Jyotish and Babylonian stub drivers; data dir in the scratchpad; the
optional `timezonefinder` and `tzdata` packages are not installed, so the time-zone lookup was
the static one). That made the sign-in, birth, exam-list, runner and soul screens reachable with
real API responses. The armillary page is not under the server's static roots (404), so I served
it with `python3 -m http.server`. Chromium ran through Playwright at 320×568, 360×740, 390×844,
844×390, 768×1024 and 1280×800, with touch on below 1280. For every screen and viewport the script
measured horizontal overflow, visible `<nav>` count, interactive targets under 24 px and 44 px,
headings, unnamed controls, and where focus lands after a render. Contrast is computed from the
token colours, composited over the real backgrounds: the worst glass is
`rgba(255,255,255,.62)` over `--bg-top #bfe9ff`, which gives `#e7f7ff`.

**Evidence** (`shots/`, deviceScaleFactor 1, quantised to 128 colours):

| File | Shows |
|---|---|
| `index-welcome-320x568.png` | static prototype at 320 px: 9 px of sideways scroll |
| `index-runner-soir-360x740.png` | the 9-option SOI-R count bands: labels clipped ("20 or mo…"); keyboard hint on a touch screen; the dock over the hint |
| `index-runner-320x568-text200.png` | 200 % text at 320 px: 51 px overflow; dock labels run together; the dock covers the question |
| `index-soul-390x844.png` | the soul on a phone: HUD chips 32 px; the dock over the emergence panel |
| `index-soul-844x390-landscape.png` | landscape phone: top bar plus dock take over 40 % of the height; about 100 px of the soul shows |
| `index-birth-768x1024.png` | tablet birth form (one column at 768 px) |
| `live-run-qcae-360x740.png` | live runner at 360 px: the page is 385 px wide, the card is cut off on the right, the subject id shows in the top bar, "Sign out" wraps; no Back |
| `live-run-320x568.png` | the same at 320 px: 65 px overflow |
| `live-birth-candidates-360x740.png` | full page: place candidates far from the field; the body ends at 360 px and the page runs to 385 px |
| `live-soul-390x844.png` | live soul on a phone: the stage track is 9.9 px text; eight full-width channel buttons; no navigation anywhere |
| `live-exams-1280x800.png` | desktop exam list, with internal status words ("draft", "mixed") and an "Exam runner" nav item |
| `armillary-360x740-mobile.png` | armillary page on a phone: no viewport meta, so it lays out 980 px wide; 12 px HUD at 0.75 opacity |

---

## 1. Executive findings (top 10, ranked by user impact)

1. **The live app has no navigation on phones or tablets.** Below 980 px the rail is hidden
   (`aero.css:575`) and `live.html` has no dock (`index.html:416` has one). Observed: zero visible
   `<nav>` at 320, 360, 390 and 768 px after sign-in. A phone user can reach other screens only
   through in-page links, or by typing a hash.
2. **The live app scrolls sideways on every phone width.** The top bar (Live chip, subject id,
   Demo, Sign out; `live.html:25-32`) cannot shrink. It forces the single `1fr` grid column to its
   min-content width: the page is 385 px wide at 360 and 320 px (observed `scrollWidth`). The
   answer card is cut off on the right (`live-run-*.png`). The static prototype overflows by 9 px
   at 320 px, and by 44 px on Profile. Fails WCAG 1.4.10 Reflow.
3. **No Back in the live runner, and a tap answers at once.** Choosing an option submits
   immediately (`live.js:263`), even under reduced motion, and the server refuses changes to
   answered items. A mis-tap cannot be undone. The browser's Back leaves the session for `#/exams`
   (observed). The fix is specified in `exam-flow.md` §3.2-3.3; §3.2 of this report adds the
   daily-session behaviour.
4. **Focus is lost after every question.** The runner replaces `#runner.innerHTML` and moves
   focus nowhere. Observed: `document.activeElement` is `BODY` after the first render and after
   each answer. A keyboard user tabs through the top bar and the nine rail links before every
   question. A screen-reader user is not told that a new question arrived. The radio group is
   labelled "Your answer" (`live.js:223`), not by the question, so the question is not read with
   the options. Fails 2.4.3 and 4.1.2 in practice. `frutiger-aero.md` §5 says focus moves to the
   h1; `live.js` does not do it.
5. **Landscape phones and large text: the fixed chrome covers the content.** At 844×390 the
   sticky top bar (about 80 px) and the fixed dock (about 85 px) take over 40 % of the height;
   with the screen heading, about 100 px of the soul viewport is visible (`index-soul-844x390-landscape.png`). At 200 %
   text the dock labels collide and the dock covers the question. There is no `scroll-padding`,
   so a keyboard-focused control can sit under the dock or the bar (2.4.11 Focus Not Obscured).
6. **No safe-area insets, `100vh`, no PWA.** `viewport-fit=cover` is set (`live.html:5`), but
   `env(safe-area-inset-*)` is used nowhere. The dock (`aero.css:577`) and the toast (`:564`) sit
   on the iPhone home indicator, and in landscape content slides under the notch.
   `min-height: 100vh` (`aero.css:111`, `:372`) causes the iOS address-bar jump. There is no web
   app manifest, service worker, icons or `theme-color`. The product cannot be installed, and
   nothing works offline. A daily-return product depends on all of these.
7. **Network failures are silent.** `api()` (`live.js:24-35`) has no `catch`. When the fetch
   rejects (offline, DNS, server down), no message appears, and on the birth form the Save button
   stays `aria-disabled`. Server error text reaches the subject verbatim. Observed on the birth
   screen: "Chart: not run: MC_JYOTISH_DRV and MC_JYOTISH_EPHE are not set". The subject id
   `u-4c509ad3bb731bda` stands in for a name in the top bar (`live.js:58`).
8. **Non-text contrast fails on every text field and on several indicators.** The input border
   is `--line-strong`, which composites to 1.68:1 on white and 1.66:1 on glass. The input focus
   halo is 1.40:1. The unchecked toggle track is 1.50:1. The off pips (magnitude, one of the
   owner's ways to show form instead of numbers) are 1.26:1. The tube fill against its track is
   1.45:1. All fail 1.4.11's 3:1. Text failures: `--ink-3` on bare sky is 4.17:1 (the runner's
   "Keys:" hint, `app.js:458`). `--accent` links are 4.41:1 on the worst glass and 3.76:1 on bare
   sky. The tokens' comments state the contrast on white only.
9. **The soul has a good non-visual base, but it is unfinished on phones.** The channel list
   is a real keyboard and screen-reader route to every part (`live.js:413-472`). But the canvas
   label is generic. The HUD facts (date, dasha lords, stage, sky phase, familiar) are scattered
   chips, two of which are hidden under 600 px (`aero.css:608`). The stage track is
   `aria-hidden` with 9.9 px text (`aero.css:604`). Tapping a part scrolls the page away from the
   image (`live.js:556`). The WebGL loop keeps drawing at full frame rate while the canvas is
   scrolled off-screen. It has no `webglcontextlost` handler, so iOS shows a black tank after the
   app returns from the background. Under reduced motion it still animates, at one fifth speed
   (`soul.js:923`).
10. **Response-format layouts break on phones.** SOI-R's nine count bands at 360 px clip their
    labels ("20 or mo…", `index-runner-soir-360x740.png`). Seven-point scales zigzag into two
    columns (`live.js:223`, `minmax(120px)`). The runner shows "Keys: number keys…" on touch
    devices. The digit and letter shortcuts cannot be turned off (2.1.4 Character Key
    Shortcuts). `.opt:hover` lifts the option and the lift sticks after a tap (`aero.css:342`).

---

## 2. Audit table

Severity: **C** critical (blocks a task or a group of users), **H** high, **M** medium, **L** low.
"Shot" names a file in `shots/`.

### 2.1 Layout, reflow, touch

| Issue | Where | Sev | Standard | Fix |
|---|---|---|---|---|
| No navigation below 980 px in live mode | `live.html:34-49`, `aero.css:575`; observed 0 navs | C | 2.4.5 Multiple Ways; usability | Bottom tab bar (§4); `live.html` gets the same nav markup as the rail |
| Sideways scroll, live: 385 px page at 360 and 320 | `live.html:25-32`; shot `live-run-*` | C | 1.4.10 Reflow | Compact top bar under 600 px: brand mark + one overflow button; `#who`, Demo and Sign out move to You/Settings. `.app{grid-template-columns:minmax(0,1fr)}` |
| Sideways scroll, static: 329 px at 320; Profile 364 px | `aero.css:591-594`, profile `.module-card .head h3{white-space:nowrap}` `:555` | H | 1.4.10 | Same top-bar fix; let module headings wrap; table in `overflow-x:auto` (already, `index.html:372`) with `min-width:0` on the grid child |
| 200 % text at 320: 51 px overflow, dock labels collide | shot `index-runner-320x568-text200` | H | 1.4.4, 1.4.10 | Tab labels in `rem` with `min-width:0`, wrap to two lines or show the label only for the current tab when `font-size` ≥ 150 % (container query on the bar) |
| Landscape phone: fixed chrome takes over 40 % of the height | `aero.css:373`, `:577`; shot `index-soul-844x390-landscape` | H | 1.4.10 (2D scroll), 2.4.11 | `@media (max-height:500px) and (orientation:landscape)`: no sticky top bar; navigation becomes a 72 px side rail; the soul tank uses `height:calc(100dvh - …)` instead of an aspect ratio |
| Fixed chrome can hide focused controls | no `scroll-padding` in `aero.css` | M | 2.4.11 Focus Not Obscured (Min) | `html{scroll-padding-top:var(--bar-h);scroll-padding-bottom:calc(var(--tab-h) + env(safe-area-inset-bottom))}` |
| No safe-area insets | `aero.css` (none); `viewport-fit=cover` in both HTML files | H | platform | `padding-left/right:max(12px,env(safe-area-inset-left/right))` on `.main` and the top bar; tab bar and toast `bottom:calc(10px + env(safe-area-inset-bottom))` |
| `100vh` | `aero.css:111`, `:372` | M | platform | `min-height:100vh; min-height:100dvh` |
| `background-attachment:fixed` on body | `aero.css:116` | M | performance | Ignored on iOS, and repaints on every scroll frame on Android. Paint the sky on a `position:fixed; inset:0; z-index:-1` layer instead |
| Hover lifts that stick on touch | `.opt:hover` `:342`, `.btn:hover` `:212`, `.navlink:hover` `:390` | M | touch | Wrap in `@media (hover:hover) and (pointer:fine)`; add `:active` states; `-webkit-tap-highlight-color:transparent` |
| Pull-to-refresh or overscroll during a session | no `overscroll-behavior` | L | touch | `overscroll-behavior-y:contain` on the practice screen (answers are saved, but a reload mid-question is jarring) |
| The keyboard opens on every text or number item | `live.js:272` `inp.focus()` | H | touch | Auto-focus only under `(pointer:fine)` (`exam-flow.md` §3.2) |
| Next / Skip not pinned; fall below the fold on long items | `live.js:256-257` | H | thumb reach | Sticky bottom bar (`exam-flow.md` §3.4) |
| Place candidates sit far below the place field, after "I don't know the place" | `live.html:88-92`; shot `live-birth-candidates` | M | proximity, 1.3.2 | Candidate list directly under the field; the checkbox after it |
| Soul tap scrolls the page to the explanation | `live.js:556` | M | context | On phones, open the explanation as a bottom sheet over the lower third of the tank, so the tapped part stays visible |
| Armillary page has no viewport meta (980 px layout on phones), drag-only rotation, wheel-only zoom, no `touch-action` | `armillary.html:1-15`, `:405-409`; shot `armillary-360x740-mobile` | M (dev page) | 2.5.7 Dragging, 1.4.10 | Add the viewport meta and `touch-action:none` on the canvas; pinch to zoom; on-screen rotate and zoom buttons; the toggles as buttons |

### 2.2 Target size

| Issue | Where | Sev | Standard | Fix |
|---|---|---|---|---|
| HUD chips 32 px high (Pause, Armillary, Sound) | `aero.css:477` | M | 2.5.8 passes (≥ 24); below the 44 px advice | 44 px hit area: padding, or a transparent `::after` extending the target |
| `.btn.small` 36 px, used for Sign out, Demo, Still, Loop, theme | `aero.css:220` | L | passes 2.5.8 | 44 px on `(pointer:coarse)` |
| Timeline snapshot bubbles 20×20 | `aero.css:498`; measured | M | 2.5.8 relies on the spacing exception | 24 px visual inside a 44 px hit area |
| Insight action checkboxes 20×20 (70 on the page) | `aero.css:527`; measured | L | passes: the label is part of the target | Keep; make the whole row the label |
| Live "I don't know the time / place" rows 21 px high | `live.html:84`, `:91`; measured | M | 2.5.8 borderline | Toggle row component, 48 px |
| Native checkboxes in the exam list (13 px box) | `live.js:194` | L | passes: the whole row is a label | Custom 24 px check inside the 56 px row |

### 2.3 Contrast (measured)

| Pair | Ratio | Sev | Standard | Fix |
|---|---|---|---|---|
| `--ink-3 #4a6f86` on bare sky `#bfe9ff` (runner "Keys:" hint `app.js:458`, `.dim` and `.hint` outside glass) | 4.17 | H | 1.4.3 | `--ink-3: #3f6479` → 4.93 on sky, 5.78 on glass, 6.34 on white |
| `--accent #0b78b2` links on the worst glass / on sky | 4.41 / 3.76 | H | 1.4.3 | `--accent: #086a9f` → 5.36 on glass, 4.57 on sky, 5.88 on white |
| Input border `--line-strong` on white / glass | 1.68 / 1.66 | H | 1.4.11 | New `--field-border: #5f7e92` → 4.30 on white, 3.92 on glass, 3.34 on sky. Dark theme: `#5d8fae` → 3.66 on `#0b3550` (was 2.16) |
| Input focus halo `rgba(23,151,214,.3)` | 1.40 | M | 1.4.11 (focus indicator) | Use the global two-ring focus (`--focus-ring`) on inputs too |
| Toggle track, unchecked | 1.50 | M | 1.4.11 | 1px `--field-border` ring on the track |
| Off pips | 1.26 | M | 1.4.11 (magnitude shown only by pips) | 1px `--field-border` ring on each pip; the on pip keeps its glow |
| Tube fill vs track | 1.45 | L | 1.4.11 | Passes where a count is printed beside the tube; add a 1px track border where it is not (the clarity pill) |
| HUD `#dfe8ff` on `rgba(6,7,11,.55)` over the pale Eye-moon | 4.91 | L | passes | Chip at `.72` → 8.44 worst case; the doc's "8.7:1 against the void" does not hold over the moon |
| White on band `rgba(46,58,122,.55)` (Sade Sati band) | 3.02 | M | 1.4.3 (11.5 px text) | Solid `#2e3a7a` band, or ink text |
| Night glossy pearl: white on top stop `#4d8fb3` | 3.56 | L | 1.4.3 if the label rides high | Keep the cap above the label (as in day mode) |
| Passing as documented: `--ink`, `--ink-2`, `--warn`, `--danger`, `--ok`, white on the sky, aqua and leaf gloss mid-stops (4.77-5.33), the dark-theme text tokens (6.2-10) | | | | |

### 2.4 Structure, names, roles, keyboard, screen readers

| Issue | Where | Sev | Standard | Fix |
|---|---|---|---|---|
| Focus lost after each question (observed `BODY`) | `live.js:245-258` | C | 2.4.3 | After a render, focus the question h1 (`tabindex=-1`, `preventScroll`) |
| Route change: no focus move, no scroll reset (observed: the soul screen opened scrolled) | `live.js:40-48` | H | 2.4.3, 4.1.3 | As `app.js:171-172`, but always (`app.js` skips it when focus is on `body`, the first-load case). Also set `document.title` per screen |
| Radio group named "Your answer", not by the question | `live.js:223`, `app.js:402-410` | H | 1.3.1, 4.1.2 | `aria-labelledby="h-run"`; `aria-describedby` the position ("Question 3 of 5") and the instructions |
| Option buttons with `role="radio"` are each a tab stop; no arrow keys inside the group | `live.js:225`, `app.js:400` | M | APG radio pattern | Roving `tabindex`; Up/Down move and select (`exam-flow.md` §3.2) |
| Unlabelled scale points read as "2 2" (key plus value); endpoint labels not attached | `live.js:226`; `anima_animus` polarity7/presentation7, `soir` agree9/agree5 | M | 1.3.1 | Accessible name "2 of 7"; endpoints "1, very masculine" / "7, very feminine"; the key span stays `aria-hidden` |
| Auto-submit on selection, including under reduced motion; no undo | `live.js:263`; `app.js:468` (honours reduced motion) | C | 3.2.2 On Input risk; error recovery | Back plus a 250 ms confirmation; no auto-advance on revisits, part_b items or under reduced motion (`exam-flow.md` §3.2) |
| Digit, a/b and d/a/h/x single-key shortcuts cannot be turned off | `live.js:325-330`, `app.js:488-495`, `armillary.html:400` | M | 2.1.4 Character Key Shortcuts | A setting "Keyboard shortcuts in tests" (on by default on `pointer:fine`, off on touch); or make the keys active only while focus is in the option group |
| ArrowLeft / Right change items anywhere on the page | `app.js:494` | M | conflicts with radio arrows | Keep them only while focus is outside a radio group, or bind them to Back and Next as `exam-flow.md` §3.2 does |
| Place picker: `role="listbox"` holding buttons with `role="option" aria-checked`; field not a combobox; hint not linked | `live.html:88-92`, `live.js:151` | H | 4.1.2, 1.3.1 | APG combobox: `role=combobox aria-expanded aria-controls aria-activedescendant`; options with `aria-selected`; arrows and Enter; `aria-describedby="bPlaceHint"`; announce the result count |
| "I don't know the time" does not disable the time and uncertainty fields | `live.html:82-87` | M | 3.3.2, logic | When checked, disable and collapse the time field and the uncertainty select |
| Errors not tied to fields | `#birthErr` `live.html:96`, `#runErr` | M | 3.3.1 | `aria-invalid` plus `aria-describedby` on the field concerned; keep the `role=alert` summary |
| Toast disappears after 2.8 s | `live.js:16` | L | 2.2.1 for important messages | Keep confirmations in place (an inline "Saved" state); use the toast only for redundant echoes |
| Stage track `aria-hidden` and 9.9 px | `live.html:151`, `aero.css:604` | M | 1.4.4, 1.3.1 | An ordered list with `aria-current="step"`, 12 px minimum, horizontally scrollable on phones |
| Canvas label generic; HUD facts scattered; two hidden under 600 px | `live.html:139-145`, `aero.css:608` | M | 1.1.1 | "Soul in words" region (§3.8) with the HUD facts as a description list; canvas `aria-describedby` points to it |
| Soul animates without a stop under reduced motion | `soul.js:923` | M | 2.2.2 (Pause button exists), 2.3.3 | Under reduced motion mount paused on a still; Play starts it |
| Pause, Sound, Armillary are `aria-pressed` toggles whose text label also flips | `live.js:561`, `index.html:285` | L | 4.1.2 | Keep the name constant ("Pause animation", pressed true or false), or flip the label without `aria-pressed`, not both |
| Brand link 17 px high | measured at 1280 | L | 2.5.8 by spacing | Pad to 44 px |
| Heading structure fine: one h1 per screen; landmarks banner, nav, main; skip link | both HTML files | | 1.3.1, 2.4.1 | Keep; add an `aria-label` to the second nav when two are visible |

### 2.5 Performance, battery, platform

| Issue | Where | Sev | Fix |
|---|---|---|---|
| WebGL loop runs at full frame rate when the canvas is off-screen | `renderer.js:2276-2297` | H (battery) | `IntersectionObserver` pause below 10 % visible; pause on `visibilitychange`; cap to 30 fps under `(pointer:coarse)` or when `navigator.getBattery` is low (Chromium only) |
| No `webglcontextlost` / `restored` handling | `renderer.js:573` | H (iOS) | Listen on the canvas: show the still and a "Redraw" button; rebuild programs on restore |
| A live WebGL soul on a daily Home would cost every visit | design | | Today shows the cached still (`ctl.still()` once per day, kept in IndexedDB); the renderer mounts only on the Soul tab |
| `backdrop-filter: blur(18px) saturate(160%)` on every `.glass` (about 70 cards on Insights, 20 000 px tall) | `aero.css:175-176` | M | Blur only on fixed chrome (bar, tab bar, sheets); scrolling cards use `--glass-fill-solid` with the shine gradient. Same look, a fraction of the GPU cost |
| Infinite ambient animations (12 bubbles, tube fizz) keep the compositor awake | `aero.css:159`, `:275`; `app.js:64-73` | L | Pause when `document.hidden`; under `(pointer:coarse)` run once and stop |
| Payload: renderer modules about 320 KB plus shaders 96 KB plus scene JSON up to about 740 KB (gzip on the server, `app.py:614`); `data.js` 346 KB on the static page | measured | M | Load the renderer only on Soul (already lazy); `modulepreload` it when the Soul tab is pressed. Cache through the service worker; the server sends `Cache-Control: no-cache` (`app.py:642`), which is fine with ETags. Hash the static files for long cache |
| Four Mukta weights, not preloaded; 300 used for h1 and question stems | `aero.css:5-8`, `:62`, `:444` | L | Preload 400 and 600; set stems in 400 (300 is thin on small screens in daylight); drop 700 if 600 suffices |
| No manifest, service worker, icons, `theme-color`, `apple-touch-icon` | `live.html:3-9` | H (for the daily model) | §6 and the change list |

### 2.6 Content

| Issue | Where | Sev | Fix |
|---|---|---|---|
| Engine and environment text shown to the subject ("not run: MC_JYOTISH_DRV…") | `live.js:121-123`, observed | H | Map server reasons to plain states: "Jyotish chart: waiting for a birth time and place" / "could not be computed today; try again later". Keep the raw reason in the console |
| Raw server error text and "request failed (500)" | `live.js:36` | M | One error component with a retry button; the message names what failed ("Your answer was not sent") |
| Subject id as the display name | `live.js:58`, shot `live-run-*` | M | Show the provider's name or email, "Guest", else nothing |
| Internal status words on the exam list ("draft", "mixed") and "Exam runner" in the nav | `live.js:195`, `live.html:41`; shot `live-exams-1280x800` | L | Leave status out of the subject's view, or word it ("new"); remove "Exam runner" from the nav (it is a state, not a place) |
| Full exam titles in the runner caption run to two or three lines at 320 px | `live.js:246` | L | `short_title` (`exam-flow.md` D7) |
| Loading text only ("Loading…", "Resolving your scene…") | `live.js:335`, `:523` | L | Skeleton cards with `aria-busy="true"` on the region |
| Jargon on first use (sidereal, dasha, lagna, nakshatra, antardasha) | birth and soul screens | L | A tap-to-define term component (`<dfn>` plus a popover); no extra paragraphs |

---

## 3. Screens for the daily model (mobile-first, 360 px)

Conventions: each wireframe is 360 px wide (one character ≈ 8 px). `[ ]` is a control, `( )` a
radio, `‹field›` a placeholder that names the data field it shows. No interpretive or horoscope
wording is invented: where the product shows engine text, the wireframe names the field. Counts,
dates, periods and lords are shown as they are (`frutiger-aero.md` §1.1). No score, percentage
or fidelity number appears on any screen.

Common states, specified once and used by every screen:

- **Loading:** skeleton glass cards with the real heading. `aria-busy` on the region. After 8 s,
  the line "Still working…" and a Cancel or Retry button.
- **Offline:** a slim bar under the top bar, "Offline · answers are kept on this device and sent
  when you are back" (state text, not a warning), `role=status`. Practice keeps working from the
  device outbox (`exam-flow.md` §3.3); the sky cards show the last fetched day with its date.
- **Error:** an inline card in place of the content it replaces, naming what failed, with Retry.
  Never a raw server string.
- **Empty:** says what fills the screen and offers the one action that fills it.

### 3.1 Home / Today

```
┌────────────────────────────────────────────┐ ← safe-area top
│ (◉) MatrixConformity               [☰ You] │  compact bar, 56px
├────────────────────────────────────────────┤
│ Saturday 12 December                       │  h1 = the date (exact, local)
│ ● ● ● ○ ● ● ◐   this week                  │  continuity dots: days practised
│                                            │  (◐ = today, in progress)
│ ┌────────────────────────────────────────┐ │
│ │ TODAY'S PRACTICE                       │ │
│ │ ‹session.instrument.short_title›       │ │
│ │ 5 questions · about 2 min              │ │
│ │ ▓▓▓▓░░░░░░  2 of 5                     │ │  tube + count (not a score)
│ │                 [ Continue  ▶ ]        │ │  48px, right thumb
│ └────────────────────────────────────────┘ │
│ ┌──────────────────┐ ┌───────────────────┐ │
│ │ BABYLONIAN SKY   │ │ JYOTISH TODAY     │ │  two sky cards, 2-up
│ │ ‹moon.phase›     │ │ ‹md›–‹ad›–‹pd›    │ │
│ │ ‹omens[0] title› │ │ PD ends ‹pd.end›  │ │
│ │ [Read ▶]         │ │ [Open ▶]          │ │
│ └──────────────────┘ └───────────────────┘ │
│ ┌────────────────────────────────────────┐ │
│ │ [ soul still, 16:9, today's image ]    │ │  still PNG, not live WebGL
│ │ ‹clarity.emergence_name› · ‹sky phase› │ │
│ │                        [ Open soul ▶ ] │ │
│ └────────────────────────────────────────┘ │
│ FROM YOUR PROFILE                          │
│ ‹insights[0].title›               [ ▶ ]    │  one insight; link to all
├────────────────────────────────────────────┤
│  ◉Today   ◌Path   ◌Sky   ◌Soul   ◌You      │  tab bar 64px + safe area
└────────────────────────────────────────────┘
```

- **States.** First run (no birth data, nothing answered): the practice card reads "Start with 3
  questions" and a Birth data card replaces the two sky cards ("Add your birth date to see the
  daily sky", with one button). With a birth date only, the Babylonian card shows and the Jyotish
  card says "Needs birth time and place" with [Add]. When practice is done for the day, the card
  turns to "Done for today ✓", with "More questions" as a quiet secondary button (owner decision
  O3) and the time the next set opens. Offline: the cards show "as of ‹fetched_at›".
- **Tablet (600-959).** Two columns: practice and soul on the left, sky cards stacked on the
  right; side rail instead of the tab bar. **Desktop (≥ 960).** Rail plus a three-column grid:
  practice | sky | soul still, with the insight row spanning below. Max width 1200 px.
- **Accessibility.** The h1 is the date. Each card is an `<article>` with an h2. The continuity
  dots are a list ("Practised Monday, Tuesday, Wednesday, Friday, Saturday; today in progress"),
  not colour alone (filled versus ring). The soul still has `alt` built from ‹form.primary›,
  ‹clarity.emergence_name› and ‹sky phase›. The whole card is one link, with the button as its
  visible label, so there is one tab stop per card.

### 3.2 Practice session

The runner's structure, sticky bar, save state, persistence and keyboard model are those of
`exam-flow.md` §3.2-3.4. The daily session differs in three ways: it is short (a few items drawn
from the path, decided by the progression design), it can mix instruments, and it ends on a
"session complete" screen rather than "Finish".

```
┌────────────────────────────────────────────┐
│ [✕ Close]          Today · 3 of 5          │  no tab bar during a session
│ ▓▓▓▓▓▓▓▓░░░░░░                             │  thin tube: position in session
├────────────────────────────────────────────┤
│ QCAE · ‹block_title›                       │  short_title; caption
│                                            │
│ I can easily work out what another         │  h1 stem: 1.25–1.625rem, 400
│ person might want to talk about.           │
│                                            │
│ ┌────────────────────────────────────────┐ │
│ │ (1) Strongly disagree                  │ │  56px rows, 8px gaps
│ ├────────────────────────────────────────┤ │
│ │ (2) Slightly disagree                  │ │
│ ├────────────────────────────────────────┤ │
│ │ (●) Slightly agree                  ✓  │ │  selected: fill + check + aria-checked
│ ├────────────────────────────────────────┤ │
│ │ (4) Strongly agree                     │ │
│ └────────────────────────────────────────┘ │
│            Skip this question              │  text button, 44px
├────────────────────────────────────────────┤
│ [◀ Back]        Saved ✓        [ Next ▶ ]  │  sticky, 48px, safe-area bottom
└────────────────────────────────────────────┘
```

Item types present in `modules/exams/defs/*.json`, and the control for each on a phone:

| Format (defs) | Example | Phone control |
|---|---|---|
| `likert`, labelled, 4-5 points (`qcae4`, `agree5`, `freq5`, `freq5_2y`, `stage5`) | QCAE, Borderline drafts, Type modes, Anima stage | Vertical list of labelled rows (above) |
| `likert`, endpoint labels only, 5-9 points (`agree5`/`agree9` in SOI-R, `polarity7`, `presentation7`) | SOI-R attitude, Anima polarity | One horizontal row of number chips (44×44 minimum; 9 chips need 9×32 + gaps, so under 360 px a vertical list "1 · strongly disagree … 9 · strongly agree"). Endpoint words under the end chips. Names "3 of 9" |
| `likert` 9-point frequency, all labelled (`freq9`) | SOI-R desire | Vertical list |
| `choice`, unordered (`sex`, `gender_identity`, `orientation`, `raadsr4`, `education_class`, `speech_onset`, `test_form`, `pole_*`) | Anima routing, RAADS-R | Vertical list; RAADS-R's four time-of-life options stay full-width (long labels) |
| `forced_choice` a/b with per-item wording (`pasq_ab`) | PASQ | Two stacked cards, "(a) … / (b) …", each a radio; the stem ("I believe I am") as the h1 |
| `count_bands` (`soir_count9`, `soir_count5`) | SOI-R partner counts | Vertical list "0", "1", "2" … "20 or more"; never the 9-across chips that clip today |
| `integer` 0-19 (`weighted_score`) | PAS Wechsler entry, 10 fields | Not a daily drip item: a one-off form ("Enter from a report") reached from Path, with `inputmode="numeric"`, 2-column grid at 360 px, each field labelled with the subtest |
| `date`, `number`, `text` (RAADS-R cover fields) | RAADS-R cover | Native inputs, `enterkeyhint="next"`; no auto-focus on touch |
| `allow_unknown` | Anima routing | "I don't know" as the last row of the same radio group, not a separate ghost button |
| `part_b` (merged items) | "Was this also true before you were 16?" | A second radio group under the first, its own label; no auto-advance |

- **Back / Forward.** In-app Back and Next per `exam-flow.md` §3.2. For the daily session I
  recommend one history entry per question (`#/practice/<sid>/<n>`), so Android's system Back and
  the iOS edge swipe go to the previous question, and Forward returns. A session has five or so
  items, so the history stays short; Close replaces the entries (`history.go(-n)`) to return to
  Today. This differs from `exam-flow.md` §3.2 (one entry per session, chosen for long
  instrument sessions), so it is listed under Decisions (O1).
- **Save state.** In the centre of the bar: "Saving…", then "Saved ✓", or "Saved on this device"
  when offline. `role=status`, announced only on a change of state, never on every keystroke.
- **Progress.** "3 of 5" for today's session. Progress through the whole instrument lives on Path.
- **Tablet / desktop.** A centred 640 px card. The bar is inside the card, under the options.
  Keys as in `exam-flow.md` §3.2.
- **Landscape phone.** Question left, options right, bar 44 px (`exam-flow.md` §3.4).
- **Accessibility.** Focus goes to the h1 on each question. The group is labelled by the h1 and
  described by "Question 3 of 5 today". Selecting moves nothing under reduced motion or a screen
  reader (auto-advance only on a first pass, with motion allowed, after 250 ms). Close needs no
  confirmation, because nothing is lost.

### 3.3 Session complete and day complete

```
┌────────────────────────────────────────────┐
│                                            │
│              ( ✓ leaf orb )                │  reduced motion: no bounce
│                                            │
│ Today's practice is done                   │  h1
│ 5 answered · 1 skipped                     │  counts only
│ ● ● ● ○ ● ● ●   this week                  │
│                                            │
│ ┌────────────────────────────────────────┐ │
│ │ ON YOUR PATH                           │ │
│ │ QCAE  ▓▓▓▓▓▓▓▓░░  26 of 31             │ │
│ │ ‹next instrument opens› when QCAE ends │ │
│ └────────────────────────────────────────┘ │
│ ┌────────────────────────────────────────┐ │  only when follow-ups exist:
│ │ Two answers point different ways       │ │  the existing divergence note
│ │ ‹follow_ups[0].text›   [ Add a note ]  │ │  (live.js:304), optional
│ └────────────────────────────────────────┘ │
│ [ See today's sky ]   [ Back to Today ]    │
└────────────────────────────────────────────┘
```

- When the session completes an instrument, a second card says "‹exam.short_title› complete:
  your profile and soul will update", with [Open soul]. No result values are shown.
- **Day complete vs session complete.** If the owner allows extra sessions (O3), the h1 reads
  "Session done" and a quiet [Another 5] button appears. Otherwise "Today's practice is done" and
  the time the next one opens.
- **Accessibility.** Focus to the h1; the celebratory animation is decorative (`aria-hidden`) and
  absent under reduced motion. Counts are text, not just the tube.

### 3.4 Path: progression map of the instruments

```
┌────────────────────────────────────────────┐
│ Path                                       │ h1
│ [ All ][ In progress ][ Done ]             │ segmented filter
│                                            │
│   ◉ Birth data ─────────── done ✓          │ a vertical path, one node per step,
│   │                                        │ top to bottom, left-aligned
│   ◉ QCAE ───────────────── 26 of 31        │ (no zigzag map: it does not
│   │  ▓▓▓▓▓▓▓▓▓░                            │  reflow and reads poorly aloud)
│   ◎ SOI-R ──────────────── next            │
│   │                                        │
│   ○ RAADS-R ────────────── 0 of 80         │
│   ○ PASQ Primitive ─────── 0 of 70         │
│   ○ PASQ Basic ─────────── after PASQ      │ prerequisite ("requires")
│   ○ Anima / Animus ─────── 0 of 44         │
│   ┊                                        │
│   ◇ PAS scores from a report  [ Enter ]    │ one-off forms sit beside the path
│   ◇ Birth certificate time    [ Add ]      │
│                                            │
├────────────────────────────────────────────┤
│  ◌Today   ◉Path   ◌Sky   ◌Soul   ◌You      │
└────────────────────────────────────────────┘
```

- The order and the unlock rules belong to the progression design (another agent). This screen
  reads them: node state ∈ {done, in progress, next, later, locked-by-requirement}, and item
  counts. `pasqb.requires` is the one requirement in the defs today.
- Tapping a node opens a sheet: the full title, the number of questions, time per day, and
  [Practise this next] (if the owner allows choosing, O4).
- **Tablet / desktop.** The path in a left column, the selected node's detail on the right.
- **Accessibility.** An ordered list; each item reads "QCAE, in progress, 26 of 31 questions".
  State is shown by icon shape (filled, ring, dashed) as well as colour. No drag.

### 3.5 Daily Babylonian horoscope

The engine computes a nativity reading (`docs/modules/babylonian.md`, Output). A daily reading
means the same engine run for today's sky at the subject's place. Which fields the daily
reading carries is for the data-architecture design; the screen shows engine fields only.

```
┌────────────────────────────────────────────┐
│ Sky                                        │ h1
│ [ Babylonian ][ Jyotish ]                  │ tabs (role=tablist)
├────────────────────────────────────────────┤
│ Today, ‹reading_utc → local date›          │ h2
│ ‹calendar.dates[0]› (Babylonian calendar)  │ month, day
│                                            │
│ THE MOON                                   │
│ ‹moon.phase› · in ‹positions.Moon.signs›   │
│ ‹lunar_three› (if this is one of its days) │
│                                            │
│ BODIES                                     │ table → stacked rows on phones
│ Moon     ‹sign›   ‹visibility.Moon›        │
│ Sun      ‹sign›                            │
│ Jupiter  ‹sign›   ‹visibility.Jupiter›     │
│ Venus    ‹sign›   ‹visibility.Venus›       │
│ Mercury  ‹sign›   ‹visibility.Mercury›     │
│ Saturn   ‹sign›   ‹visibility.Saturn›      │
│ Mars     ‹sign›   ‹visibility.Mars›        │
│                                            │
│ OMENS FOR TODAY'S SKY                      │
│ ┌────────────────────────────────────────┐ │
│ │ “‹omens[i].apodosis›”                  │ │ verbatim, with … (?) […]
│ │ ‹omens[i].tablet› ‹line›, tr. ‹translator›, p. ‹page›│
│ │ ‹omens[i].status = proposed → “proposed reading”›   │
│ └────────────────────────────────────────┘ │
│ ECLIPSES NEAR TODAY                        │
│ ‹eclipses[j].kind› ‹date› ‹visible_babylon›│
│                                            │
│ [ See it in the armillary ▶ ]              │
└────────────────────────────────────────────┘
```

- **Your birth beside today.** A disclosure "At your birth" shows the nativity values in the
  same rows, so the two read side by side. Exact positions and dates are allowed.
- **States.** No birth date: "Add your birth date" with one button (the daily sky still needs a
  place; without one, the engine's Babylon fallback, `visibility_computed_at`, names where
  visibility was computed). Loading: skeleton rows. Offline: the last day fetched, with its date
  in the h2.
- **Tablet / desktop.** Bodies as a real `<table>`; omens in a right-hand column.
- **Accessibility.** The bodies table has a caption and `scope` headers. On phones the stacked
  rows are a `<dl>` per body. Omen quotes are `<blockquote>` with a `<cite>`. Sign glyphs, if
  used, have text names.

### 3.6 Jyotish breakdown

```
┌────────────────────────────────────────────┐
│ Sky                                        │
│ [ Babylonian ][ Jyotish ]                  │
├────────────────────────────────────────────┤
│ Today, ‹date›                              │ h2
│                                            │
│ RUNNING PERIODS                            │
│ Mahadasha        ‹md.lord›                 │
│   ‹md.start› – ‹md.end›                    │
│   ▓▓▓▓▓▓▓▓▓▓▓░░░░░░░  ‹years, months left› │ a time bar: dates, not a score
│ Antardasha       ‹ad.lord›                 │
│   ‹ad.start› – ‹ad.end›   ‹days left›      │
│ Pratyantardasha  ‹pd.lord›                 │
│   ‹pd.start› – ‹pd.end›   ‹days left›      │
│ Next: ‹pd_next.lord› from ‹pd.end›         │
│                                            │
│ SATURN                                     │
│ ‹sade_sati.status_on_date› (Rising / Peak  │
│  / Setting / none) ‹phase.start›–‹end›     │
│ ‹dhaiya status, if any›                    │
│                                            │
│ TODAY'S TRANSITS        [ Planets ▾ ]      │ a disclosure
│ Moon   ‹sign› ‹deg› ‹nakshatra› pada ‹n›   │
│ …                                          │
│                                            │
│ YOUR CHART              [ Open ▾ ]         │
│ Lagna ‹sign› ‹deg›                         │
│ Moon  ‹sign› ‹nakshatra› pada ‹n›          │
│ planet table: sign, degree, nakshatra, pada│
│                                            │
│ [ Timeline ▶ ]  (the dasha scrubber)       │
└────────────────────────────────────────────┘
```

- **States.** No time or place: the card explains which input is missing, with a button to Birth
  data. The Babylonian tab stays available. Chart not computed (driver missing or failed): "The
  Jyotish chart could not be computed", with Retry and no engine text.
- **Timeline.** The existing scrubber (`index.html:298-310`) becomes a full screen on phones:
  the bands as a vertical list per zoom level (life, mahadasha, antardasha), each row a button
  with its dates. Horizontal dragging stays available on wide screens. That gives the snapshot
  bubbles a single-pointer alternative (2.5.7).
- **Accessibility.** Each running period is a `<dl>`. The time bars have `role=img` with
  "‹n› years ‹m› months of 19 years remaining" style text (period lengths are allowed). Lord
  colours always appear with the lord's name.

### 3.7 Birth data, with a birth-certificate-verified time and what recalculation changed

```
┌────────────────────────────────────────────┐
│ ← You      Birth data                      │
├────────────────────────────────────────────┤
│ Birth date                                 │
│ [ 1990-01-01                         📅 ]  │ native date
│ Birth place                                │
│ [ Seattle, Washington, United States  ✕ ]  │ combobox; list opens below
│   America/Los_Angeles · chosen             │ hint, aria-describedby
│ Birth time                                 │
│ [ 12:00                              🕑 ]  │
│ ( ) I don't know the time                  │ disables the time row
│ How do you know the time?                  │ radio group, 48px rows
│ (●) Birth certificate                      │ = time_uncertainty_min 0
│ ( ) Family record or memory                │ shows the ± select
│ ( ) Estimate                               │
│ Precision  [ ± 15 min ▾ ]                  │ hidden for a certificate
│                                            │
│ [ Save and recalculate ]                   │ sticky above the keyboard
└────────────────────────────────────────────┘
```

After saving a time that differs from the stored one, or a change of source:

```
┌────────────────────────────────────────────┐
│ ← Birth data   What changed                │ h1
│ Recalculated ‹saved_at›                    │
│ Time 12:00 ± 15 min → 12:07, certificate   │
│                                            │
│                 Before        Now          │ table; stacked on phones
│ Lagna           Meena 24°29′  Meena 26°13′ │
│ Moon nakshatra  ‹n›, pada 2   ‹n›, pada 2  │
│ Mahadasha now   Saturn        Saturn       │ unchanged rows dimmed,
│ Antardasha now  Mars          Mars         │ marked "same"
│ Pratyantardasha ‹lord› ends   ‹lord› ends  │
│                 ‹date›        ‹date›       │ changed rows marked
│ Sade Sati       ‹dates›       ‹dates›      │ "changed" (text + icon)
│ Babylonian      ‹input_level› ‹input_level›│
│                                            │
│ [ See the new chart ]  [ Back to Today ]   │
└────────────────────────────────────────────┘
```

- The "Sources for the time" select in the static prototype (`index.html:166-168`) becomes the
  "How do you know the time?" group. Selecting the birth certificate sets
  `time_uncertainty_min = 0` (the existing "Documented" option, `live.html:86`). Whether the
  product stores a separate source field, or a photo of the certificate, is for the data design
  and the owner (O6). The UI asks only for the source.
- The diff needs the previous chart. Observations are immutable and retakes append
  (`frutiger-aero.md` §4.1), so the before values are the previous Jyotish observation. The
  ambiguous-time question (`live.js:175-179`, "the clocks went back that night") stays, as a
  two-option radio group in place of the inline buttons.
- **Tablet / desktop.** Form left, the stored chart and the last diff right (as today's
  two-column layout).
- **Accessibility.** The diff is a `<table>` with a caption, plus "3 values changed" announced
  after save. Changed rows carry a text marker, not colour only. Form errors are linked to their
  fields.

### 3.8 Soul view on a phone, and its non-visual equivalent

```
┌────────────────────────────────────────────┐
│ Soul                    [⏸] [◎ Armillary]  │ 44px controls in the bar,
├────────────────────────────────────────────┤ not on the image
│┌──────────────────────────────────────────┐│
││ ‹as_of›                    ‹md–ad–pd›    ││ HUD: two chips max
││                                          ││
││            [ soul canvas ]               ││ height: 100dvh − bar − tabs
││                                          ││ − sheet peek
││ ‹stage›                       ‹sky phase›││
│└──────────────────────────────────────────┘│
│ ┌──── sheet (peek 96px, drag or tap) ────┐ │
│ │ ═══                                    │ │ grabber, and a button
│ │ Tap a part, or choose:                 │ │
│ │ [Form][Base][Shift][Metal][Sky][Arm…]→ │ │ horizontal chips, scroll
│ │ ── expanded: ‹explainHtml(channel)› ── │ │
│ └────────────────────────────────────────┘ │
│ [ In words ] [ Still ] [ Loop ]            │
├────────────────────────────────────────────┤
│  ◌Today   ◌Path   ◌Sky   ◉Soul   ◌You      │
└────────────────────────────────────────────┘
```

- **Tap a part.** Tapping shows the probe ring and raises the sheet to half height with that
  channel. The image stays in view (replaces `live.js:556`'s scroll). The sheet is a
  non-modal region; Escape or the grabber lowers it.
- **Armillary toggle.** A 44 px toggle in the screen bar, `aria-pressed`, constant name
  "Armillary: whole sphere". On the Sky screen, the "See it in the armillary" link opens Soul
  with the full view.
- **Non-visual equivalent ("In words").** A region (`<section aria-labelledby>`), also reachable
  from the canvas's `aria-describedby`, built from the scene fields the explain panel already
  reads:
  - Stage: ‹clarity.emergence_name›, in the six-stage list with `aria-current="step"`.
  - Figure: ‹form.primary›; surface ‹form.surface.id›; movement ‹motion.style›.
  - Light: key ‹sky.dasha.md_halo.lord› mahadasha; rim lagna ‹sign›; accent the Moon.
  - Sky now: ‹time-of-day phase› over ‹birth place | where you are›; Moon ‹phase›; ‹Sade Sati
    ghost ring, if visible›.
  - Familiar: ‹familiar.species›, ‹behaviour›, coat ‹coat›.
  - Periods: ‹md›–‹ad›–‹pd› with dates.

  The channel buttons stay as the interactive route. Keyboard users get a "Show on image" button
  per channel, which places the probe on that region's centre, so sighted keyboard users see
  where a part is.
- **Motion.** Under reduced motion, or on a low battery where detectable, the soul opens on its
  still with [▶ Play]. The loop pauses off-screen and when hidden (§2.5).
- **Landscape phone.** The canvas fills the height; the sheet becomes a right-hand panel 320 px
  wide; the side rail replaces the tab bar.
- **Tablet / desktop.** Today's `soul-layout` (canvas plus a 340 px explain column), with the
  emergence track and the timeline under the canvas.

### 3.9 Sign-in, settings and account, offline and error surfaces

**Sign-in** (one column at every size, max 420 px):

```
┌────────────────────────────────────────────┐
│ (◉) MatrixConformity                       │
│                                            │
│ Sign in                                    │ h1
│ Your answers, birth data and profile are   │ existing copy (live.html:54)
│ kept under your account.                   │
│ [   Continue with Google              ]    │ 48px, full width
│ [   Continue with Apple               ]    │ Apple's own button style
│ [   Continue as guest                 ]    │ when the server offers it
│ ─────────────── or ───────────────         │
│ ▸ Owner access                             │ disclosure, collapsed
│ ▸ Development login                        │ (only when offered)
└────────────────────────────────────────────┘
```

- Providers come from `/api/auth/providers`, as now. Sign-in with Apple is required beside
  Google on iOS App Store builds, if the product ever ships there. On the web the order is the
  owner's choice. The owner passphrase field keeps `autocomplete="current-password"` and allows
  paste (3.3.8 Accessible Authentication).
- Error: inline under the buttons, `role=alert`, plain words; the 429 text stays as it is
  (`live.js:92`).

**You (settings and account)**, a list of 56 px rows grouped under h2s:

```
│ You                                        │
│ ‹display name or email› · Guest            │
│ PROFILE    Birth data ›  Insights ›        │
│            Write-up ›  Profile & export ›  │
│ PRACTICE   Daily reminder   [ toggle ]     │ only if O5 = yes
│            Reminder time    [ 08:30 ▾ ]    │
│            Keyboard shortcuts [ toggle ]   │ 2.1.4
│ LOOK       Theme   (Day)(Night)(System)    │
│            Reduce motion        [ toggle ] │
│            Reduce transparency  [ toggle ] │
│            Text size  [−]  100 %  [+]      │ steps, not a slider
│ ACCOUNT    Install app ›  (when offered)   │
│            Sign out                        │
```

- The theme gains "System" (follows `prefers-color-scheme`); today it is day or night only
  (`index.html:384`). The text-size range widens from 87.5-125 % to 87.5-200 %, using steppers
  with live values, because a 7-step slider is hard to hit on a phone.

**Offline and error surfaces:**

- Offline bar (as in the common states); a practice session works offline from cached items.
  The sky cards show the last fetched day. Soul shows the cached still.
- Sign-in expired: a sheet "Sign in again to keep going", with the providers. Unsent answers stay
  in the outbox; nothing is discarded (`exam-flow.md` D5).
- Server error on a screen: the inline error card. Whole-app failure: a full-screen glass card
  "MatrixConformity can't be reached", with Retry and the time of the last successful sync.

### 3.10 Global navigation

```
Phone (< 600 px, portrait)            Phone landscape (height ≤ 500) / tablet (600–959)
┌──────────────────────────┐          ┌────┬───────────────────────────────┐
│ content                  │          │ ◉  │ content                       │
│                          │          │Tod.│                               │
│                          │          │ ◌  │                               │
│                          │          │Path│                               │
├──────────────────────────┤          │ ◌  │                               │
│ ◉    ◌    ◌    ◌    ◌    │          │Sky │                               │
│Today Path Sky  Soul You  │          │ ◌  │                               │
└──────────────────────────┘          │Soul│                               │
  64px + safe-area bottom             │ ◌  │                               │
                                      │You │                               │
                                      └────┴───────────────────────────────┘
                                        72px rail, safe-area left

Desktop (≥ 960): the existing glass rail, 248 px, grouped
  Today · Path · Sky (Babylonian, Jyotish) · Soul · You (Insights, Write-up, Profile & export,
  Birth data, Settings)
```

- The five tabs are 20 % of the width each (72 px at 360), with a 32 px orb icon and a 12 px
  label. The current tab has `aria-current="page"`, a filled orb and a bold label (not colour
  only). The bar hides during a practice session and while the soft keyboard is open.
- A bottom bar rather than a hamburger, because the daily loop (Today → practice → sky → soul)
  needs one-tap reach, and the bottom of the screen is the thumb zone.

---

## 4. Navigation and information architecture

Today the IA is the build order (Begin, Measure, See, Keep: `frutiger-aero.md` §3). The daily
model makes it a loop. Proposed map:

| Tab | Route | Holds | Replaces |
|---|---|---|---|
| Today | `#/today` (home) | today's practice card, continuity, two sky cards, the soul still, one insight | `#/welcome` after first run; live `home → exams` redirect (`live.js:42`) |
| (session) | `#/practice/<sid>/<n>` | the practice session; no tab bar | `#/run`, `#/exam/<id>` |
| Path | `#/path`, `#/path/<exam>` | progression map, one-off forms (PAS scores, birth-certificate time) | `#/exams` (the multi-select list stays as "Practise a whole instrument" under Path) |
| Sky | `#/sky/babylonian`, `#/sky/jyotish`, `#/sky/timeline` | daily horoscope, Jyotish breakdown, dasha timeline | the timeline panel on Soul |
| Soul | `#/soul` | renderer, explain sheet, in words, still and loop | `#/soul` |
| You | `#/you`, `#/you/birth`, `#/you/insights`, `#/you/writeup`, `#/you/profile`, `#/you/settings` | account, inputs, outputs, settings | `#/birth`, `#/insights`, `#/writeup`, `#/profile`, `#/settings`, `#/uploads` |

- **First run.** Sign-in → a three-step onboarding (Welcome, Birth date (skippable), first 3
  questions) → Today. The data-use panel on Welcome (`index.html:114-135`) moves to You → "How
  your data is used".
- **Back behaviour.** Every screen is a hash route with real history entries, so system Back
  works everywhere. Sub-screens (You → Birth data) show a top-left back link with the parent's
  name, never just an arrow.
- **Deep links.** A reminder notification (if O5) opens `#/today`; a link into the practice
  session resumes at the cursor.
- **Insights placement.** Under You, with one card on Today. This is O2.

---

## 5. Tokens and components

The Frutiger Aero language stays: sky gradient, glass, gloss, orbs, bubbles, Mukta. The changes
fix what the audit measured.

### 5.1 Colour (light; measured ratios)

| Token | Now | Proposed | On white | On worst glass | On sky top |
|---|---|---|---|---|---|
| `--ink` | `#0c2a3d` | same | 14.85 | 13.54 | 11.54 |
| `--ink-2` | `#2b5570` | same | 7.97 | 7.26 | 6.19 |
| `--ink-3` | `#4a6f86` | `#3f6479` | 6.34 | 5.78 | 4.93 |
| `--accent` (links, focus) | `#0b78b2` | `#086a9f` | 5.88 | 5.36 | 4.57 |
| `--field-border` (new: inputs, toggles, pip and tube rings) | `--line-strong` (1.68) | `#5f7e92` | 4.30 | 3.92 | 3.34 |
| `--hud-chip` | `rgba(6,7,11,.55)` | `rgba(6,7,11,.72)` | `#dfe8ff` text over the pale moon: 8.44 (was 4.91) | | |
| `--line`, `--line-strong` | | keep for decorative dividers only | | | |

Dark: keep the text tokens (6.2-10:1 on `#0b3550`); `--field-border-dark: #5d8fae` (3.66 on
`#0b3550`, 5.20 on `#031726`). State the ratio of every new pair on white, worst glass and sky
top in `aero.css` comments, not on white alone.

### 5.2 Type scale

| Token | Size | Weight / line height | Use |
|---|---|---|---|
| `--t-display` | clamp(2rem, 1.6rem + 2vw, 3rem) | 300 / 1.1 | first-run hero only |
| `--t-h1` | clamp(1.625rem, 1.4rem + 1vw, 2.125rem) | 300 / 1.15 | screen titles |
| `--t-stem` (new) | clamp(1.25rem, 1.05rem + 1vw, 1.625rem) | 400 / 1.35 | question text |
| `--t-h2` | 1.25rem | 600 / 1.25 | |
| `--t-h3` | 1.0625rem | 600 / 1.3 | |
| `--t-body` | 1rem | 400 / 1.55 | inputs stay at 16 px (prevents iOS zoom on focus) |
| `--t-small` | .875rem | 400 / 1.45 | |
| `--t-caption` | .8125rem (was .75) | 600 / 1.3, +.06em, uppercase | |
| `--t-micro` (new floor) | .75rem | 600 / 1.2 | tab labels, stage track; nothing smaller (replaces `.62rem` at `aero.css:604` and `.7rem` at `:578`) |

### 5.3 Space, size, shape

- Spacing stays on the 4 px scale (`--s-1` … `--s-8`).
- New: `--tap: 44px`, `--tap-lg: 48px` (primary actions, tab items, toggle rows), `--tap-gap: 8px`.
- New: `--bar-h: 56px` (compact top bar), `--tab-h: 64px`, `--rail-w: 72px`, `--rail-w-lg: 248px`.
- Safe areas: `--sa-t/r/b/l: env(safe-area-inset-*, 0px)`, used by the bar, tab bar, rail, toast,
  sheet and sticky practice bar.
- Radii unchanged.

### 5.4 Breakpoints

| Name | Query | Navigation | Grid |
|---|---|---|---|
| compact | `width < 600px` | bottom tab bar | 1 column, 16 px gutter |
| compact-landscape | `(max-height: 500px) and (orientation: landscape)` | 72 px side rail; no sticky top bar | 2 panes where the screen has two (practice, soul) |
| medium | `600px ≤ width < 960px` | 72 px side rail | 2 columns |
| expanded | `960px ≤ width < 1280px` | 248 px rail | 2-3 columns |
| large | `width ≥ 1280px` | 248 px rail | 3 columns, max content 1200 px |

Components use container queries (`container-type: inline-size`) for their own layout (option
rows, sky cards, the soul sheet), so they behave the same in a rail layout and a phone layout.
Replace the 980 / 1180 / 600 px queries in `aero.css:569-611`.

### 5.5 Motion

- Keep the durations and easings. Add `--d-advance: 250ms` (the confirmation before
  auto-advance).
- Reduced motion (media query or setting): no ripple, no surfacing, no ambient layer, no
  auto-advance, the soul paused on its still. Today `aero.css:615` shortens animations to 1 ms
  but the soul keeps moving.
- `(pointer: coarse)`: ambient bubbles run one cycle and stop; the tube fizz only while
  something is being saved.
- Pause every infinite animation on `visibilitychange`.

### 5.6 Glass on phones

`.glass` keeps the blur on fixed chrome only (top bar, tab bar, rail, sheets, the practice
bar). Cards in scrolling content use `.glass--card`: the solid fill `--glass-fill-solid` plus the
shine gradient and the shadow. It looks nearly identical over the light sky and removes most of
the blur cost.

### 5.7 Components (states)

| Component | New / existing | States |
|---|---|---|
| `TopBar` (compact) | modify `.topbar` | default; scrolled (solid); hidden in session and landscape |
| `TabBar` | new (replaces `.dock`) | item: default, current, pressed, focus; badge "in progress" dot on Today; hidden (session, keyboard open) |
| `Rail` | modify `.rail` | compact (72 px, icons and labels) and wide (248 px, grouped) |
| `PracticeBar` | new (`exam-flow.md` §3.4) | Back disabled on the first item; Next inactive, active, "Review and finish"; save state idle, saving, saved, saved on device, failed (with Retry) |
| `OptionRow` | modify `.opt` | default, hover (fine pointer only), pressed, selected (fill, check, `aria-checked`), focus, disabled |
| `ScaleChips` | new | as OptionRow; endpoint labels; vertical fallback under its container width |
| `ForcedChoiceCard` | new | (a) and (b) cards as radios |
| `TextAnswer` / `NumberAnswer` / `DateAnswer` | modify `inputFor` | empty, filled, invalid (linked message), keyboard-open variant |
| `Combobox` (places) | new | closed, open with results, no results, loading, error, chosen |
| `ToggleRow` | modify `.toggle` | off (ringed track), on, focus, disabled |
| `Stepper` | new (text size) | min, max, focus |
| `ContinuityDots` | new | per day: practised, partly, none, today in progress, future |
| `PathNode` | new | done, in progress (count + tube), next, later, needs-requirement |
| `SkyCard` | new | loading, ready, needs input (with action), stale (offline, dated), error |
| `PeriodRow` (dasha) | new | running, next, past; time bar `role=img` with text |
| `DiffTable` | new | changed, same; stacked on phones |
| `BottomSheet` | new (soul explain) | peek, half, full; keyboard: Escape lowers, focus stays in the opener |
| `HudChip` | modify `.void-chip` | text chip; button chip with a 44 px hit area, pressed |
| `InWords` | new | the soul's text equivalent, with the stage list |
| `StatusBar` (offline) | new | offline, syncing, synced (auto-hides after 3 s) |
| `ErrorCard` | new | message naming what failed, Retry, details for developers behind a disclosure |
| `Skeleton` | new | with `aria-busy` on the region |
| `Toast` | modify | redundant echoes only; safe-area aware |

---

## 6. Cross-platform notes

- **iOS Safari.** It ignores `interactive-widget`, so keyboard handling uses `visualViewport`
  (`exam-flow.md` §3.4). It ignores `background-attachment: fixed` (§2.5). It loses WebGL contexts
  in the background: handle `webglcontextlost`. Web Push only works for an installed home-screen
  app (iOS 16.4+), so a daily reminder on iPhone requires installation; offer "Add to Home
  Screen" with a short instruction sheet, because iOS has no `beforeinstallprompt`. Storage for an
  uninstalled site can be evicted after seven days without a visit, so the outbox and the cached
  day should not rely on it: sync on every open. In standalone mode, check that
  `apple-mobile-web-app-status-bar-style` with `viewport-fit=cover` leaves the top bar clear of
  the status bar (the `--sa-t` padding). The edge swipe is history Back (O1).
- **Android Chrome.** `interactive-widget=resizes-content` makes the sticky bar ride the
  keyboard. `beforeinstallprompt` allows an in-app Install row. The system Back gesture is
  history Back (O1). Pull-to-refresh: `overscroll-behavior-y: contain` on the session. Mid-range
  GPUs are the ones that suffer from full-page `backdrop-filter`.
- **Desktop Chrome / Edge.** Baseline; the WebGL2 path runs.
- **Desktop Safari.** WebGL2 since 15. `backdrop-filter` needs the `-webkit-` prefix (present).
  Check `:focus-visible` on buttons (Safari does not focus buttons on click by default, which is
  fine).
- **Firefox.** `prefers-reduced-transparency` is not supported (the setting covers it). Range
  styling uses the `-moz-` rules (present). WebGL2 is fine; `EXT_color_buffer_float` may be
  missing on some Linux drivers, and the renderer already reads `this.hdr` from it.
- **Installed PWA.** A manifest (`display: standalone`, `start_url: /ui/prototype/live.html#/today`,
  `scope`, maskable icons, `theme_color` = `--sky-600` day and `#031726` night through
  `<meta name="theme-color" media>`). A service worker: precache the shell (HTML, CSS, JS,
  fonts); network-first for `/api/*` with the outbox for writes; cache today's sky and scene
  responses by date; stale-while-revalidate for the renderer modules and shaders. `display:
  standalone` removes browser Back on iOS, so every non-root screen needs the visible back link
  (§4).
- **Screen readers.** VoiceOver (iOS, macOS), TalkBack and NVDA should be tested on: a practice
  question (the question is read with the group, and selection is announced), the place combobox,
  the diff table, In words, and the tab bar (`aria-current`).

---

## 7. Prioritised change list

### 7.1 Now (mobile conformance)

| # | File | Tag | Change |
|---|---|---|---|
| 1 | `ui/prototype/live.html` | [MODIFY] | Add a bottom `<nav class="tabbar">` for < 600 px and the compact rail for 600-959 px and landscape phones. Wrap `#who`, Demo and Sign out in a `.hide-compact` group, with an overflow button for them. Viewport meta gains `interactive-widget=resizes-content`. Give `#runner` the `runner` class (`exam-flow.md`) |
| 2 | `ui/prototype/css/aero.css` | [MODIFY] | `.app{grid-template-columns:minmax(0,1fr)}` under 980 px; safe-area padding on the bar, tab bar, toast, `.main`; `100dvh`; `scroll-padding`; the landscape query; hover in `@media (hover:hover)`; `:active` states; tap-highlight; tokens of §5.1-5.3 (`--ink-3`, `--accent`, `--field-border`, `--hud-chip`, `--t-micro`, tap sizes); two-ring focus on `.input`; rings on toggles and pips; 44 px HUD hit areas; blur only on fixed chrome; sky on a fixed layer instead of `background-attachment` |
| 3 | `ui/prototype/js/live.js` | [MODIFY] | `route()`: focus the h1, reset scroll, set `document.title`. `showQuestion()`: focus the h1; `aria-labelledby` on the group; names "n of N" for unlabelled points; no auto-focus of inputs on coarse pointers; `allow_unknown` inside the group; replace `minmax(120px)`. Back / Next and auto-advance rules per `exam-flow.md`. `api()`: catch network errors → an offline / error state; map engine reasons to plain words. Display name instead of the subject id. Place combobox semantics. "I don't know the time" disables the time fields. Digit shortcuts behind a setting, or scoped to the group |
| 4 | `ui/prototype/js/app.js` | [MODIFY] | Same focus fix (always focus the h1); hide the "Keys:" hint on `(pointer:coarse)`; ArrowLeft / Right only outside radio groups; SOI-R count bands as a vertical list |
| 5 | `ui/prototype/index.html` | [MODIFY] | Dock → the same tab bar markup; same top-bar compaction |
| 6 | `ui/prototype/js/soul.js` | [MODIFY] | Under reduced motion, mount paused on a still; pass through a `visible` flag; listen for `webglcontextlost` and fall back to the still with a Redraw button |
| 7 | `modules/visualizer/renderer/renderer.js` | [MODIFY] | `run()`: `IntersectionObserver` and `visibilitychange` pause; optional `maxFps`; context-loss events surfaced to the caller |
| 8 | `modules/visualizer/astrofait/armillary.html` | [MODIFY] | Viewport meta; `touch-action:none` on the canvas; pinch zoom; on-screen buttons for the letter toggles |
| 9 | `docs/ui/frutiger-aero.md` | [MODIFY] | §2.1 ratios on glass and sky, not white only; §2.8 breakpoints and the tab bar; §5 corrected claims (focus to the h1 in live mode, reduced motion for the soul) |

### 7.2 With the daily model

| # | File | Tag | Change |
|---|---|---|---|
| 10 | `ui/prototype/live.html` | [MODIFY] | Sections for `today`, `practice`, `path`, `sky`, `you` and sub-routes; Insights, Write-up, Birth and Profile move under You |
| 11 | `ui/prototype/js/live/today.js` | [NEW] | Today screen: practice card, continuity dots, sky cards, cached soul still, one insight |
| 12 | `ui/prototype/js/live/practice.js` | [NEW] | The daily session runner (shares the item controls with the test runner): per-question history entries (O1), session complete |
| 13 | `ui/prototype/js/live/controls.js` | [NEW] | Item controls per response format (§3.2 table): OptionRow, ScaleChips, ForcedChoiceCard, count bands, text, number, date, part_b, allow_unknown |
| 14 | `ui/prototype/js/live/path.js` | [NEW] | Path map from the progression API |
| 15 | `ui/prototype/js/live/sky.js` | [NEW] | Babylonian and Jyotish tabs and the timeline list view; field placeholders bound to engine JSON only |
| 16 | `ui/prototype/js/live/birth.js` | [NEW] (split from `live.js`) | Birth form with the time source, the combobox, and the What changed diff |
| 17 | `ui/prototype/js/live/soul-sheet.js` | [NEW] | Bottom sheet, In words, Show on image |
| 18 | `ui/prototype/js/live/shell.js` | [NEW] | Router, tab bar and rail state, offline bar, error card, skeletons, settings (text-size steppers, theme System, shortcuts, reminder) |
| 19 | `ui/prototype/manifest.webmanifest` | [NEW] | Name, icons (maskable 192 and 512), `start_url`, `scope`, `display: standalone`, theme colours |
| 20 | `ui/prototype/sw.js` | [NEW] | Shell precache, API network-first, outbox replay (with `exam-flow.md` §3.3), per-day caches for sky and scene |
| 21 | `ui/prototype/icons/` | [NEW] | App icons drawn in the project's orb style; `apple-touch-icon` |
| 22 | `ui/prototype/css/aero.css` | [MODIFY] | Components of §5.7 (TabBar, Rail compact, PracticeBar, ScaleChips, Combobox, ToggleRow, Stepper, ContinuityDots, PathNode, SkyCard, PeriodRow, DiffTable, BottomSheet, StatusBar, ErrorCard, Skeleton), container queries, `.glass--card` |
| 23 | `server/examrunner/app.py` | [MODIFY] | Serve the manifest with `application/manifest+json`, and `sw.js` at a path whose scope covers the UI (or add `Service-Worker-Allowed`). The API work is for the other two designs |
| 24 | `server/tests/browser/` | [NEW] | Headless checks at 320, 360 and 844×390: no horizontal overflow, one visible nav, focus on the h1 after each question, no target under 24 px, the practice bar not covering the last option |

---

## 8. Decisions for the owner

Recommendation first in each.

- **O1. System Back inside a practice session.** *Recommend: one history entry per question in
  the short daily session*, so Android Back and the iOS edge swipe go to the previous question
  and Forward returns; Close leaves in one step. Alternative (as `exam-flow.md` §3.2 recommends
  for full test sessions): one entry per session, so system Back leaves the runner and only the
  in-app Back steps through questions. The two can coexist: per-question entries for daily
  sessions, one per session for whole-instrument runs.
- **O2. Where Insights and Write-up live.** *Recommend: under You, with one insight card on
  Today.* Alternative: a sixth destination "Read" (a crowded tab bar at 320 px), or under Soul.
- **O3. More than the daily set.** *Recommend: allow "Another 5" after the day's set, as a quiet
  secondary action.* Someone who wants to finish an instrument can, and the daily set stays the
  default. Alternative: one set per day only.
- **O4. Who picks the next instrument.** *Recommend: the path decides, and the person may pick
  any unlocked instrument from Path.* Alternative: a fixed order only.
- **O5. Daily reminder notifications.** *Recommend: offer an opt-in reminder in You (off until
  turned on, the time chosen by the person)*, which on iPhone needs the installed app.
  Alternative: no notifications; Today and the home-screen icon only.
- **O6. The birth certificate.** *Recommend: ask only how the time is known (certificate, family
  record, estimate) and store that with the time.* Alternative: also accept a photo or scan of
  the certificate, which adds storage of an identity document.
- **O7. Continuity marker.** *Recommend: the week's dots (days practised), with no counter that
  resets.* A run-length "streak" number is allowed under §1.1 (it is a count, not a score). The
  dots carry the same return cue without a number that drops to zero after a missed day.
- **O8. The live soul on Today.** *Recommend: a still image regenerated once a day, with the live
  renderer on the Soul tab only* (battery and data on phones). Alternative: the live renderer in
  a small Today card, paused when off-screen.
- **O9. Keyboard shortcuts in tests on touch devices.** *Recommend: off by default on
  `pointer:coarse`, on by default with a fine pointer, switchable in You.* This satisfies 2.1.4
  either way.
