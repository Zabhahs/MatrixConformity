# UI design system: Frutiger Aero

The owner: "I want the UI design to be laid out in a very Frutiger Aero style."

This document is the design system and screen specification for MatrixConformity's user
interface. A clickable static prototype implements it: [`ui/prototype/index.html`](../../ui/prototype/index.html)
(no build step, no network). Served over HTTP from the repository root
(`python3 -m http.server` there, then `/ui/prototype/index.html`), the Soul view and the welcome
porthole run the WebGL soul renderer on `modules/visualizer/renderer/scenes/sample_full.scene.json`;
opened from disk, where the browser loads neither the renderer module nor the scene, they draw the
2D view of the example chart. [`ui/prototype/live.html`](../../ui/prototype/live.html) is the same
interface on the server API (`docs/modules/server.md`, "Live mode"), with the renderer on the
subject's own scene. Screenshots at 1440 × 900 and 390 × 844 are in
[`ui/prototype/screens/`](../../ui/prototype/screens/).

| File | Content |
|---|---|
| `ui/prototype/index.html` | Every screen, reachable by hash route |
| `ui/prototype/css/aero.css` | Tokens, glass recipe, components, layout, modes (this document's CSS, in full) |
| `ui/prototype/js/app.js` | Routing, exam runner, timeline scrubber, explain view, write-up, profile |
| `ui/prototype/js/soul.js` | The soul viewport: `Soul.mount` runs the WebGL soul renderer (`modules/visualizer/renderer`) and, where WebGL2 is missing, its Canvas 2D view, behind one controller |
| `ui/prototype/live.html`, `js/live.js` | The interface on the server API (sign-in, birth data, exams, insights, write-up, soul, profile) |
| `ui/prototype/js/live/controls.js` | The item controls of the live edition: lists, scales and fields, one per response format |
| `ui/prototype/js/live/cards.js` | The card faces of the live edition, the swipe, and the table of which face each format shows (section 4.5.1) |
| `ui/prototype/js/data.js` | Content generated from the repository by `ui/prototype/build_data.py` |
| `ui/prototype/fonts/` | Mukta (Ek Type), latin subset, four weights |

Content in the prototype comes from the repository: exam items and response scales from
`modules/consistency/extract.py`, the overlap registry, the sample profiles in
`modules/visualizer/samples/`, and the insight engine's own output for `sample_full.json`
(`python3 -m modules.insights run`). Rerun `python3 -B ui/prototype/build_data.py` to refresh it.

---

## 1. The idea

Frutiger Aero is daylight seen through glass and water: glossy, translucent panels with a bright
specular band across the top; sky blue, aqua, fresh green and white; soft gradients and lens
flare; bubbles, water, leaves and clouds; pill-shaped glossy buttons and orbs; reflections under
objects; a humanist sans; an optimistic, clean, airy mood.

The chrome is built that way. The soul is not. The visualizer's own brief (`docs/visualizer/style.md`)
asks for "a strange, angelic hologram or afterimage, something like a ps1 game's strange fever
dream", lit by a Jyotish sky. The UI uses that contrast on purpose:

- **The chrome is the surface.** Sky, light, glass, bubbles. Everything you operate (forms,
  buttons, exams, settings) lives here and is calm, legible and friendly.
- **The viewport is the deep.** The soul sits in a dark tank set into the glass like a porthole
  or an aquarium window: a glass bezel with a specular highlight across the top, and behind it
  the void tokens from the skybox (`#0b1020` zenith, `#1a2238` horizon). Nothing from the chrome
  palette is drawn inside the tank except thin HUD chips; the sky, the metal and the soul own all
  colour there.
- **Optimism is the frame, not the content.** The chrome never decorates or softens what the
  measurements say. It frames them in daylight so the strange thing in the window reads as
  deliberate.

The same move recurs at small scale: the "void" orb (a dark sphere with a glossy cap) marks the
Soul everywhere in navigation, so the one dark object in an airy interface always means "the
image".

Nothing here copies an operating system's or product's logos, icons, wallpapers or chrome. The
icons are drawn for this project (section 2.9), the brand mark is a glossy bubble holding the
dark soul, and the background is this project's own sky, flare and leaves.

### 1.1 No numeric scores on screen (the owner's decision)

The owner decided: "The actual numeric score does not need to be revealed to the end user at
all." The owner then refined it: "you can give exact dates, time periods, and dasas given that
these are kind of important, but don't tell them what their RAADS score is for instance unless it
is relevant (you exceed the X point threshold, aligning with Y result from Z module...)".

How the UI applies it:

- **Not shown** on any end-user screen (exam results, insights, write-up, profile and data, the
  explain panel, the emergence meter, the top bar): raw scores, subscale sums, percentages,
  clarity or fidelity numbers, emergence positions, weights, confidence values, divergence
  severities, the PAS Normal Level, or counts of criteria met.
- **Shown in form instead**: the soul itself; the emergence stage names (membrane, struggle,
  melt, shake off, figure, manifest) and the six-stage track; water tubes and rings filled to the
  magnitude; rows of five glowing pearls (`.pips`); and words. Magnitudes from 0 to 1 read as
  faint, light, moderate, strong, very strong. Clarity reads as faint, forming, clearing, clear,
  sharp. Changes read as up, down or unchanged. A score's position against a published cut point
  reads as "below" or "at or above", with no numbers. These bands are display wording chosen for
  the prototype; the owner's documents do not define them.
- **Shown as they are**: exact dates, time periods (a 19-year mahadasha, 58 days left), the
  dasha, antardasha and pratyantardasha lords with their dates, Sade Sati phases and windows,
  exam progress ("item 44 of 80", "112 of 206"), chart positions in degrees, and counts of
  things that are not scores (messages, entries, takes, insights).
- **Thresholds.** An insight that is about crossing a threshold, and that links it to another
  module's result, may name the threshold with its number. The insights engine marks these with
  a `threshold_disclosure` field. The person's own score still does not appear.
- **Inputs the person types or chooses** (PAS subtest scores copied from an existing report,
  the 1-7 presentation slider, response-scale anchors) are their own entries and are not
  results. The PAS form shows the resulting shape (letters, with words such as "Externalizer,
  compensated"), not the Normal Level or deviations.
- The machine fields keep their numbers for the UI's logic: tube fill, pip count, ranking,
  stage and the soul's parameters.

---

## 2. Design system

### 2.1 Colour tokens

Light ("day") is the default; dark ("night aqua") is a full alternative. Text tokens are checked
against WCAG 2.2 on the surfaces they sit on: white, the glass cards, and the sky itself, where
headings, captions and hints sit without a card. The brightest glass the text meets is
`#e9f8ff`; the darkest sky is its top stop, `#bfe9ff`. Ratios in brackets are given as white /
glass / sky.

| Token | Day | Night | Use |
|---|---|---|---|
| `--sky-50 … --sky-900` | `#f3fbff #e0f4ff #bae5fb #82cff5 #43b5ec #1797d6 #0b78b2 #075b88 #0a405f #0b2a40` | same | Sky ramp |
| `--aqua-200 … --aqua-700` | `#b4f3ee #7fe6df #36d0c8 #12b2ad #0b8c89 #08696a` | same | Water, progress, selection |
| `--leaf-200 … --leaf-700` | `#d4f5b4 #a9e57b #7ccf46 #50b02a #3b8a1e #2d6a17` | same | Growth, completion, primary "go" |
| `--sun-200/300/400` | `#fff3c4 #ffe27a #ffc94a` | same | Lens flare, divergence notes |
| `--coral-500/700` | `#e0573f #a8321f` | same | Danger only |
| `--bg-top / mid / bottom` | `#bfe9ff #e9f8ff #d9f4d0` | `#031726 #062a3d #06301f` | Page sky-to-grass gradient |
| `--ink` | `#0c2a3d` (14.9 / 13.7 / 11.5) | `#e9f7ff` (11.7 on `#0b3550`, 16.6 on `#031726`) | Body text |
| `--ink-2` | `#2b5570` (8.0 / 7.3 / 6.2) | `#b9dcef` (8.9 on `#0b3550`) | Secondary text |
| `--ink-3` | `#3f6479` (6.3 / 5.8 / 4.9) | `#8fbcd4` (6.3 on `#0b3550`, 8.9 on `#031726`) | Captions, hints. The earlier `#4a6f86` gave 4.2 on the sky |
| `--accent` | `#086a9f` (5.9 / 5.4 / 4.6) | `#7fe6df` (8.7 on `#0b3550`) | Links. The earlier `#0b78b2` gave 3.8 on the sky |
| `--field-border` | `#5f7e92` (4.3 on white, 3.9 on glass, 3.3 on sky) | `#5d8fae` (3.7 on `#0b3550`) | The edge of inputs, selects and toggle tracks, and the ring round pips and tube tracks: 3:1 for a control's boundary |
| `--ok` | `#2d6a17` (6.6) | `#a9e57b` | Complete, positive deltas |
| `--warn` | `#8f5b00` (5.7) | `#ffe27a` | In progress, attention |
| `--danger` | `#a8321f` (6.7) | `#ff9a86` | Errors, negative deltas |
| `--line`, `--line-strong` | `rgba(11,64,95,.14/.28)` | `rgba(170,225,255,.16/.30)` | Hairlines |
| `--void-zenith / horizon / night` | `#0b1020 #1a2238 #06070b` | same | Viewport only |
| `--void-ink`, `--void-ink-dim` | `#dfe8ff` (15.4 on zenith), `#9fb0d6` (8.7) | same | HUD text over the viewport |
| `--hud-chip` | `rgba(6,7,11,.72)` | same | The chip behind HUD text: `--void-ink` on it keeps 8.4:1 even over the palest part of the Eye-moon |

Gloss gradients (buttons, orbs, selected options). Every stop that lies under a white label is
at least 4.7:1 against white; the bright cap is a separate layer above the letters:

| Token | Stops |
|---|---|
| `--gloss-sky` | `#6cc8f4 0%, #0f78b8 46%, #0a64a0 52%, #0c70ac 100%` |
| `--gloss-aqua` | `#6fe0d8 0%, #0a7f7c 46%, #086c6a 52%, #0b7875 100%` |
| `--gloss-leaf` | `#a6e27a 0%, #337a1a 46%, #2b6a14 52%, #2f7417 100%` |
| `--gloss-pearl` | day `#ffffff 0%, #eef8ff 48%, #dcf0fb 52%, #f3fbff 100%` with `#06324d` text (11.4); night `#4d8fb3 → #1f5f84 → #154e70 → #1f6a92` with white text |

Progress fills (no text on them) keep the brighter, more Aero water gradients
(`#9cf5ee → #2fcfc5 | #0aa9a3 → #2fd0c8`).

Viewport colours are never chosen by the UI. They come from the visualizer maps: graha lustres
and sign colours (`docs/visualizer/skybox.md` sections 4-5), metals (`metals.md`), the soul's
saturation from clarity. The timeline uses the graha disc colours for dasha bands so that the band
for Saturn on the scrubber is the same blue-black that lights the soul.

### 2.2 The glass panel

```css
.glass {
  position: relative; isolation: isolate;
  background: linear-gradient(180deg, rgba(255,255,255,.82) 0%, rgba(255,255,255,.62) 100%);
  border: 1px solid rgba(255,255,255,.9);               /* bright rim */
  border-radius: 22px;
  box-shadow:
    0 2px 4px rgba(8,60,100,.10), 0 12px 32px rgba(8,60,100,.18),   /* soft lift */
    inset 0 1px 0 rgba(255,255,255,.95),                             /* top edge catch-light */
    inset 0 -1px 0 rgba(11,91,136,.08),                              /* bottom edge */
    0 0 0 1px rgba(11,91,136,.18);                                   /* outer definition on pale sky */
}
.glass::before {                                       /* specular band across the upper third */
  content: ""; position: absolute; inset: 1px 1px auto 1px; height: min(64px, 45%);
  border-radius: 21px 21px 40% 40% / 21px 21px 14px 14px;           /* curved lower edge, like a lens */
  background: linear-gradient(180deg, rgba(255,255,255,.75), rgba(255,255,255,0));
  pointer-events: none; z-index: -1;
}
```

The frosted blur (`blur(18px) saturate(160%)`) belongs to fixed chrome only: the top bar, tab bar,
rail, practice bar, sheets and the toast. Cards in scrolling content (`.glass`, `.glass--card`) keep
the same fill, rim, shadow and highlight without it; over the smooth sky the difference is slight and
a long page does not carry dozens of blurred layers. The sky itself is painted on a fixed layer
behind the page, not with `background-attachment: fixed`.

Night: fill `rgba(40,110,150,.52) → rgba(8,44,66,.62)`, rim `rgba(170,230,255,.28)`, band
`rgba(190,240,255,.18) → 0`, shadows in black. Variants: `.glass.thin` (radius 14px,
smaller shadow) for toolbars, side panels and inline cards.

Text on glass is checked against the panel's worst case: the fill is at least 62% white over a
background whose darkest stop is `#bfe9ff`, so the effective surface is no darker than `#e7f7ff`
and `--ink-3` keeps 4.9:1. With reduced transparency the fill becomes the solid
`--glass-fill-solid` (`#f4fbff` / `#0b3550`).

**Reflection.** Hero objects (the welcome porthole, the "exam complete" orb) carry
`-webkit-box-reflect: below 6px linear-gradient(transparent 62%, rgba(255,255,255,.28))`, a short
mirror on the floor. Off on phones and in reduced transparency.

### 2.3 Type

Face: **Mukta** (Ek Type, OFL), a humanist sans with open apertures in the Frutiger tradition,
bundled as woff2 so the UI works offline. Stack:
`"Mukta", "Frutiger", "Frutiger LT", "Segoe UI", "Myriad Pro", "Fira Sans", "Noto Sans", "DejaVu Sans", "Liberation Sans", Arial, sans-serif`.
Numbers use tabular figures in tables and meters (`font-variant-numeric: tabular-nums`).

| Token | Weight / size / line | Use |
|---|---|---|
| `--t-display` | 300 / clamp(2.2rem … 3rem) / 1.08 | Welcome headline |
| `--t-h1` | 300 / clamp(1.75rem … 2.125rem) / 1.15 | Screen titles |
| `--t-h2` | 600 / 1.375rem / 1.25 | Panel titles |
| `--t-h3` | 600 / 1.125rem / 1.3 | Card titles |
| `--t-body` | 400 / 1rem / 1.55 | Body |
| `--t-small` | 400 / .875rem / 1.45 | Secondary |
| `--t-caption` | 600 / .75rem / 1.3, uppercase, +.06em | Eyebrows, labels |
| `--t-num` | 300 / 2.25rem / 1 | Large stage names and big words (no scores, section 1.1) |

Large type is light (300), small type is semibold: the airy look comes from big light headings,
the legibility from heavier small text. On a phone (under 600px) h1 is set in 400, since 300 is thin
in daylight on a small screen. Exam stems are set at h1 size in regular weight (400) so a single
question fills the card. Only the 400 and 600 faces are preloaded.

### 2.4 Shape, space, elevation

Radii: pill 999px (buttons, chips, tabs, options), 28 (hero, rail, viewport bezel), 22 (panels),
14 (inputs, thin glass), 9 (small). Spacing scale 4, 8, 12, 16, 24, 32, 48, 64. Elevation is three
shadows (`--shadow-1/2/3`), all tinted sky-navy, never neutral grey.

### 2.5 Components

**Button** (`.btn`): a 44px-high pill, glossy gradient body, a separate glossy cap (`::before`,
top 36% of the height, white .75 → .04), a 1px darker rim, an inner bottom shade and a soft drop
shadow. Variants: sky (default), `aqua` (continue/primary inside exams), `leaf` (begin, save,
confirm: the "go" colour), `pearl` (secondary, dark text), `ghost` (tertiary, outline only),
`small` (36px). Hover brightens 6%; press scales to .96 with the bubble ease; disabled is
desaturated at 55% opacity with `aria-disabled`.

**Orb** (`.orb`): a glossy sphere 36/52/72/120px with a highlight cap on the upper 44%, a faint
under-glow and a white stroke icon. Variants sky, aqua, leaf, pearl and **void** (the dark soul
sphere). Orbs mark sections and modules; the void orb only ever means the soul.

**Slider** (`.slider`): a sunken pill track (inner shadow), filled aqua-to-sky up to the value, a
30px glass bead thumb. End labels below. Used for presentation (1-7), text size, and anywhere a
scale is continuous.

**Tabs** (`.tabs`): a sunken pill tray; the selected tab is a raised pearl pill. Used for zoom on
the scrubber, insight groups, profile views, birth-time precision (as a radio group).

**Card**: a `.glass` panel with 24px padding; title row with an orb, content, actions at the
foot. Module cards carry a big light number (fidelity) at the right.

**Chip** (`.chip`): 28px pill, frosted white, hairline border; `ok`, `warn`, `info` variants with a
dot. Status, formats, modules, counts.

**Text box** (`.input`, `textarea.input`): 44px min height, 14px radius, frosted white fill with a
2px inner shadow so it reads as sunk into the glass; focus adds a 4px aqua halo. The divergence
note is a textarea of 280 characters inside a sun-tinted panel.

**Progress**: the **tube** (`.tube`), a sunken glass pipe filled with aqua water, a highlight line
along the top of the water and, on overall progress, rising bubbles (`.bubbles`); `thin` (8px)
inside cards, `leaf` for complete, `sky` for the exam in hand. The **ring** (`.ring`) is a conic
version for compact places. The **stage track** (`.stages`) is six segments, membrane to
manifest, filled up to the current stage with a pointer at the emergence position inside it.

**Response option** (`.opt`): a 56px pearl pill with a numbered key bubble; selected turns aqua
gloss with white text. Layouts: four in a row (QCAE), a vertical list (RAADS-R, PASQ a/b), a 9-up
row of numbered chips for a 1-9 agreement scale where the card is wide enough (up to five points always,
six or seven from a 344px card, eight or nine from 460px) and a single column in order 1 to 9 where
it is not, a vertical list (SOI-R partner counts and frequency labels). A scale is never set in
two columns, and a count band is never a grid of small cells. The key bubble is not shown on touch
screens, where there is no keyboard to use it.

**Toggle** (`.toggle`): a pill switch with a pearl bead that slides on the bubble ease; on is leaf
gloss.

**Drop zone** (`.drop`): a dashed aqua rounded rectangle with a frosted interior and a large pearl
orb; brightens to aqua on drag-over. Keyboard: Enter or Space opens the file chooser.

**HUD chip** (`.void-chip`): dark translucent pill used only over the viewport; `--void-ink` text.
As a button it is a toggle: `aria-pressed="true"` fills it with the Saturn blue
(`rgba(46,58,122,.75)`) and a pale blue edge; disabled, it drops to half opacity.

**Toast**: a glass pill that rises from the bottom on the bubble ease and leaves after 2.6 s;
`role="status"`.

### 2.6 Motion

| Token | Value | Use |
|---|---|---|
| `--ease-bubble` | `cubic-bezier(.34, 1.56, .64, 1)` | Press, toggles, toasts: a small overshoot, like a bubble settling |
| `--ease-glide` | `cubic-bezier(.22, .61, .36, 1)` | Screen entry, progress fill, ripples |
| `--ease-float` | `cubic-bezier(.45, 0, .55, 1)` | Ambient drift |
| `--d-tap / quick / move / drift` | 120 / 220 / 420 / 900 ms | |

- **Bubble ripple.** On pointer-down a glossy bubble (radial white with a rim) grows from the touch
  point to 1.6 × the control's size and fades in 620 ms. Buttons, options, nav items.
- **Surfacing.** Screens enter by rising 10px and fading in over 420 ms, as if coming up through
  water.
- **Ambient.** Twelve bubbles rise slowly behind the chrome (16-34 s each); one lens flare in the
  upper right; leaves at the lower left. They never pass over content (they sit under the glass).
- **Water in progress.** The overall progress tube has bubbles rising through the water.
- **Answer and advance.** In the runner, choosing an answer advances after 380 ms unless a
  divergence note appears (then the person stays to read it).

### 2.7 Iconography

Icons are a small set drawn for this project on a 24px grid: 2px round strokes, white on a glossy
orb or in the current colour on pearl. Bubble (welcome), birth wheel (a sun with twelve rays),
water drop with an up arrow (uploads), leaf with a check (exams), the soul's blob with two eyes
(soul), lens (insights), page (write-up), concentric rings (profile), two knobs (settings), plus
sun/moon, play/pause, camera, loop, sound, armillary (a sphere with two rings and an axis), check,
arrows, tree, cards, chat, journal and leaf.
The rule: a natural motif (water, leaf, light, bubble) where one fits, a plain geometric form
otherwise, never a pictogram borrowed from an operating system.

### 2.8 Layout

Exactly one navigation is visible at any width. Both the static prototype and the live app use
the same markup: the rail (`.rail`) and a tab bar (`.tabbar`, five `.tab` links with an icon and a
label: Begin, Exams, Soul, Insights, Profile in the prototype; Birth, Cards, Insights, Soul,
Profile in the live app, with Exams in place of Cards on a server without hands of cards).

| Width | Navigation | Layout |
|---|---|---|
| 960px and up | The glass rail on the left (248px) with grouped links | Floating glass top bar; content in a 24px gutter |
| 600 to 959px | The tab bar as a 72px rail on the left, icon over label | One column of content beside it |
| Under 600px | The tab bar fixed along the bottom edge, five equal tabs, 64px plus the safe area | One column; the top bar holds the brand mark, the clarity pill and the buttons, and the brand name is dropped |
| Landscape phone (height 500px or less) | The 72px side rail, whatever the width | No sticky top bar; in the live app the question and its answers sit side by side in the runner |

- Content never scrolls sideways at 320px. Grids use `minmax(0, 1fr)` columns, headings wrap,
  and tables sit in their own scrolling box.
- The safe-area insets pad the top bar, the tab bar, the toast and the content, so nothing sits
  under a notch or a home bar. Full-height screens use `100dvh`.
- The tab bar is hidden while a test runs in the live app (the test has its own bar and Exit)
  and while signed out. Scroll padding keeps a focused control clear of the fixed bars.
- On a phone the settings button stays in the top bar; the write-up is opened from Settings and
  export, as the five tabs have no room for it.

---

## 3. Information architecture and navigation

The product has a natural order (give inputs, measure, see, keep) and the navigation is grouped
that way. Every screen is a hash route so it can be linked and reloaded.

| Group | Screen | Route |
|---|---|---|
| Begin | Welcome, data use | `#/welcome` (`#/welcome/data` scrolls to the data-use panel) |
| Begin | Birth data | `#/birth` |
| Begin | Chats and writing | `#/uploads` |
| Measure | Exams hub | `#/exams` |
| Measure | Exam runner | `#/exam/<exam>[/<item>]`: `qcae`, `raadsr`, `soir`, `pasq`, `anima`, `pas` |
| See | Soul | `#/soul` |
| See | Insights | `#/insights` |
| See | Write-up | `#/writeup` |
| Keep | Profile and data | `#/profile` |
| Keep | Settings and export | `#/settings` |

The **clarity pill** in the top bar is always visible: the void orb, a thin water tube filled to
the clarity, and the stage name ("figure"). It shows no number (section 1.1). It links to the profile, where the reasons
and the next steps are.

**Tree of Life view.** `docs/audit/tree-of-life.md` arranges the modules on the sefirot (section
3.1, as found; section 4 places journal intake with chat intake at Hod). The profile offers it
as a second view: ten glossy spheres on the three pillars with the 22 paths, each sphere ringed
by its module's clarity (ring only, no number) and linking to where that module is fed (Keter → inputs, the middle
spheres → exams, Malkhut → the soul). It is offered as a view, not as the primary navigation:
the primary navigation has to stay usable before the person has taken anything, and the tree
reads best once it has values.

---

## 4. Screens

Each screen: purpose, contents, states. The prototype shows the populated state for the
synthetic subject in `sample_full.json` (as of 2026-12-10); other states are described here.

### 4.1 Welcome and data use (`#/welcome`)

**Purpose.** Say what the product does and how each input is used, then start.

**Contents.** Hero: eyebrow, display headline, a short lede (the README's "multiple effective
measurements of personal dimensionality" in plain words), four numbered steps, Begin (leaf) and
"See a sample soul" (pearl). Beside it a porthole: a live, small soul in its tank with a
reflection, drawn by the soul renderer (section 4.6) and disposed when the screen is left. The
porthole always shows the armillary as the dome overhead; the Soul view's Armillary toggle is
disabled while it shows. Below, **How your data is used**: one row per input naming the module it feeds and
the channel or output it drives, taken from `docs/OBJECTIVE.md` sections 2-5 and the module
documents, and the profile rule (immutable, timestamped observations; retakes append). Continue
to birth data.

**States.** First visit (the porthole shows the membrane stage); returning (the porthole shows the
person's own soul at its current stage and Begin becomes "Continue where you left off").

### 4.2 Birth data (`#/birth`)

**Purpose.** Collect the five Jyotish inputs and show what they yield.

**Contents.** Date, local clock time, place (looked up to latitude, longitude and IANA time
zone, all editable), birth-time precision (Documented, ± 5, ± 15, ± 30 min, Unknown) and the
number of independent sources for the time; ayanamsa under "Calculation settings" (Lahiri
default, configurable per OBJECTIVE 2.2). Beside the form: **Your chart** (lagna, Moon, Sun,
Ketu with sign, degree, nakshatra and pada; janma nakshatra; the running dasha and its end; Sade
Sati phase and cycle end; ayanamsa; dasha balance at birth) and **Precision in the sky**: the
ascendant and Moon smear in degrees (0.2507 × u and 0.00915 × u, `clarity-and-scene.md` 3.1) and
how sharply the chart is drawn in the image (a word from the fidelity formula: faint to sharp),
updating as the precision and sources change.

**States.** Empty; partial (date only: the familiar falls back as `familiar.md` section 5
describes, and the chart panel says what is still needed); computing; computed; engine
unavailable (the driver is not built, `docs/ARCHITECTURE.md`): the
form saves and the chart panel says the chart will be computed when the engine is present.

### 4.3 Chats and writing (`#/uploads`)

**Purpose.** Bring in chat exports and the person's own journal or blog.

**Contents.** Two panels side by side.

- **Chat exports**, prefaced with the module's own line from the owner: "Auditing fictitious
  narratives against benchmark." Drop zone; accepted formats as chips: WhatsApp .txt, iMessage,
  Facebook / Instagram JSON, Telegram JSON, Discord JSON, SMS XML, CSV / TSV / JSONL / plain text
  (`docs/index/intake-ingest.md`).
- **Journal and blog.** Drop zone; formats: Markdown / plain text, saved HTML pages, Day One
  JSON, JSON / JSONL of `{date, title, text}`, WordPress export (WXR), RSS, Atom
  (`docs/index/intake-journal.md` section 2).

Each file is a row: status orb, name, detected adapter, size, count when done, a thin water tube
while reading. **What was found**: messages, speakers, conversations, date span, duplicates
collapsed across exports; journal entries and blog posts, own words, quoted words, active days,
dates inferred from the file (the `journal.*` profile keys); how clearly the journal reads, as a
word. **Speakers**: one
row per speaker with letter, identity and sources. **Same person across sources?**: the pairs
`resolve` proposes, each with its evidence and a toggle; "Confirm and synthesize" applies the map
and builds the one sequence.

**States.** Empty (drop zones only); reading (per-file tubes); detected format differs from the
extension (the chip names the adapter used, with a menu to force another, `--adapter`); file not
recognised (the row says so and offers the generic reader with column choices); re-ingest of a
known source (the row says it replaces the earlier import); done.

### 4.4 Exams hub (`#/exams`)

**Purpose.** Show every exam, where the person is in each, and start or continue.

**Contents.** Overall progress (water tube with bubbles, items answered in this round). One card
per exam: QCAE (31 items, 4-point agreement), RAADS-R (80 items and the cover page, 4 options by
time of life), SOI-R (9 items: partner counts, 1-9 agreement, 1-9 frequency), PASQ (70
forced-choice items, primitive level), Anima / Animus routing (6 fields), PAS scores (10
weighted Wechsler subtests). Each card: status chip, item count, scale, time, how many takes and
when, how clear the module is in the image (a word), when a retake next counts in full (the minimum meaningful interval `T_m`,
`clarity-and-scene.md` 2.3), progress as "n of N" with a tube, and Retake / Continue / Review. Progress is never given as a
percentage; the nav shows how many exams are open.

**Not yet available.** Instruments named in the documents whose items are not in the repository:
AACS (the article describes the items but does not print them; project wordings proposed, awaiting the owner), SL-TDI (item set not in hand), the stage item bank,
PASQ basic and contact levels. They are listed, not hidden, so the profile's empty axes have a
visible reason.

### 4.5 Exam runner (`#/exam/<exam>`)

**Purpose.** One item at a time, quickly and calmly.

**Contents.** A back link, overall progress, and a row of exam pills with a mini tube each so the
person can move between exams. The card: "<exam> · item n of N", answered count, a sky tube for
this exam, the exam's own heading where it has one (RAADS-R: "Some life experiences and
personality characteristics that may apply to you"), the item stem in light h1, the response
scale, Back / Answer later / Next. Keys: digits choose, a/b on PASQ, Left and Right move between
items while focus is outside the answer group (inside it they are left alone). The line that
names the keys is not shown on touch screens. When the question changes, focus moves to the
question, so a screen reader reads it first.

**Response scales per exam** (from `modules/consistency/scales.py`):

| Exam | Scale | Control |
|---|---|---|
| QCAE | 1 Strongly disagree · 2 Slightly disagree · 3 Slightly agree · 4 Strongly agree | four options in a row; one column under 600px |
| RAADS-R | True now and when I was young · True only now · True only when I was younger than 16 · Never true | vertical list |
| SOI-R 1-3 | 0, 1, 2, 3, 4, 5–6, 7–9, 10–19, 20 or more | vertical list |
| SOI-R 4-6 | 1 strongly disagree … 9 strongly agree | numbered chips in one row with end labels where the card is 460px wide or more; otherwise one column, 1 to 9, the ends labelled |
| SOI-R 7-9 | never · very seldom · about once every two or three months · about once a month · about once every two weeks · about once a week · several times per week · nearly every day · at least once a day | vertical list |
| PASQ | (a) or (b), each a full sentence | two options |
| Anima / Animus | sex at birth, sex now, gender identity, orientation (choices); presentation 1 very masculine … 7 very feminine (slider); preferred partner presentation, shown only for homosexual or bisexual orientation | a form, with the routing steps shown live beside it |
| PAS | ten weighted subtest scores and the test form | a form that reads each subtest on the chart as you type and shows the PAS shape in letters and words (prefilled with PASF worked Case 1, shape EccFucAcc); the Normal Level and deviations are computed but not shown |
| AACS | 11 points, ends extremely masculine and extremely feminine, centre equally masculine and feminine | slider, if the owner adopts the proposed AACS-form block (`docs/research/aacs/proposed-form.md`) |

**Asked once.** For an overlap whose decision is `ask_once` (`docs/modules/consistency.md`
sections 3.4 and 6), the suppressed item still appears in sequence as an **already answered**
card (leaf tint): the other exam and item, its wording, the answer given, and the answer carried
over ("True only now" for RAADS-R from a non-RAADS source); "Keep and continue" or "Answer it here
instead". Prototype: `#/exam/raadsr/68` (carried from QCAE 7).

**Divergence.** When an answer and its overlapping item point different ways (magnitude at or
above the relation's threshold), a sun-tinted panel appears under the options with the
follow-up prompt's own wording (`consistency.md` section 4): "Two questions ask about {the same
thing | nearly the same thing | closely related things | the same thing, worded in opposite
directions}, and your answers to them point different ways", both items with their wording and
the answers given, the note "The two statements are worded in opposite directions" when one is
flipped, and a short text box, "In a few words, how do these two answers fit together for you?"
Both answers stay as given. The runner does not auto-advance while the panel is open. Prototype:
`#/exam/raadsr/44/diverge` (RAADS-R 44 against QCAE 8).

**States.** Not started (first item), in progress (resume at the next unanswered item), answered
items preselected on a retake, answer later (skipped items listed at the end), complete (a large
leaf orb with a reflection, "saved as a new observation", links to the soul and back).

#### 4.5.1 The cards

A question can be shown as a tarot card or as a plain list. Both save the same value for the same
answer. A person meets the cards in the hand (4.5.2), on a server that has hands of cards.

**The look.** A tall card with cut corners and a gold hairline inside, close to the shape of a tarot
card. In the light theme it is pearl with dark words. In the dark theme it is deep blue with light
words, and the picture is dimmed. On the top edge is a gold plaque with a roman numeral, I to VII:
the card's place in the hand. A card outside a hand has no numeral. On the bottom edge is a small
eight-sided emblem.

**The suits.** Each block of questions is a suit. It has its own colours and its own figure: a shell,
a leaf, a moth, a beetle, a bell, a drop, a lantern, a key, a bridge, a boat, a kite, a crystal, an
acorn, a tree, a fish, a feather, a tulip or a mushroom. The figures were drawn for this project from
flat facets in large pixels. The figure stands in front of the light in the picture at the top, and
again in the emblem. The card's edge takes the suit's colours. The shape of the land belongs to the
question. The picture says nothing about the answer.

The 18 blocks shown as cards have 18 suits, and a test checks that no two are alike. The suits
are the table "SUITS in ui/prototype/js/live/cards.js", one row for each block. A new block borrows a
suit until it gets its own row.

Where a card is short of room, the picture shrinks to a strip without the figure. This happens on the
ladder and on short phones. A card with a crown drops the picture on a short phone. The emblem always
stays.

**The faces.**

| Face | What it looks like | How it is answered |
|---|---|---|
| Two halves | The statement, and below it two torn halves, one option on each | Swipe toward a half. The sides are mixed by session and question, and stay the same for that question |
| Pole | A line with two marks each way, and the four labels under it, weaker and stronger on each side | Swipe left for less or disagree, right for more or agree. Drag further for the stronger label |
| Pole with a crown | The same, with the midpoint's label in a crown at the top | The same, and swipe up for the midpoint |
| Turning | The statement and "Is this true of you now?" The card turns over: the picture is now at dawn, and "And when you were younger than 16?" | Two swipes. Together they give one of the four RAADS-R answers. "Turn back" returns to the first side |
| Dial | An arc of numbered points with a needle and the end labels. The middle point's label stands above the arc | Tap a point, or slide along the arc |
| Ladder | One rung for each option between two posts | Tap a rung |
| Seal | A wax seal with the letter already held | Swipe right to keep it, left to choose again |
| Instruction | The block's figure in a large cut star, its title, instructions and time frame | Tap "Begin" |

A question with a second part ("Was this true of you before you were 16?") turns over and asks it on
the back.

**The swipe.** A gold label at the top of the screen names the answer the card is at. The label shown
when the finger lifts is the answer saved. Speed does not count. If the finger lifts before the first
mark, the card springs back and nothing is saved. A swipe that starts within 24 px of a screen edge
is left to the phone. The swipe is always an answer and never moves between questions.

**A card taller than the screen.** This happens on a phone held sideways, or with very large text. A
finger moving up or down then scrolls the page and saves nothing. The crown is tapped. Swiping up for
the midpoint works only while every choice on the card is in view. The dial is the exception: a finger
on its arc always moves the needle, so the page is scrolled from another part of the card.

**Without a swipe.** Every label on a card can be tapped. On a keyboard the arrow keys choose and
Enter saves. A screen reader meets the question first and then the choices. With reduced motion the cards do not spin or fly away.

**The face table.** `FACES` at the top of `ui/prototype/js/live/cards.js` has one row for each response
format. To change what a format shows, change the word after `face` in its row. The words are `halves`,
`pole`, `turning`, `dial`, `ladder`, `seal` and `plain`. `ladder` works for any scale with options,
and `plain` works for everything.

| Response format | Where it is used | Face |
|---|---|---|
| `pasq_ab` | PASQ, PASQ Basic | two halves |
| `qcae4`, `paibor4` | QCAE, perspective taking under arousal, PAI-BOR | pole |
| `agree5`, `freq5`, `freq5_2y`, `stage5` | borderline and PAS blocks, type modes, anima and animus stages | pole with a crown |
| `raadsr4` | RAADS-R | turning |
| `polarity7`, `aacs11` | TMF, AACS | dial |
| `agree9`, `freq9`, `soir_count9`, `soir_count5` | SOI-R | ladder |
| the primitive letters, when PASQ has already given them | PASQ Basic | seal |
| everything typed, and the "About you" choices | cover pages, Wechsler scores, routing | plain |

**The number keys in the live runner.** On a numbered scale a digit key picks the point that shows that
number, 0 included. There is no single key for 10: use the arrow keys or a click. On a list of words
the key is the small number beside the option.

**What is recorded.** With each answer the card reports the time spent on it and how many times the
person turned round before letting go. The hand sends both with the answer.

#### 4.5.2 The hand (`#/hand`)

A hand is seven questions, one at a time, on a round glass table. "Cards" in the navigation opens it.
The first visit begins the course. The server deals the hand and decides which cards are in it.

**On the table.**

| Thing | Where | What it does |
|---|---|---|
| The card | in the middle | Its swipe or tap is the answer. The next card is dealt when it has gone |
| The discard pile, "Back" | on the left | Opens the card before, with its answer lit |
| The deck, "Forward" | on the right | Goes on to the next card. It glows when it can be used. It never passes a card that is still open |
| "Set aside" | under the card | Nothing is sent. The card comes back in a later hand |
| "Skip" | under the card | The question is left without an answer |
| The cross | top right | Leaves the table. The hand waits where it was |

The table says "Card 3 of 7", the pile grows and the deck shrinks. On a phone the top bar and the tab
bar are hidden while a hand is played, so the card has the room.

**Back on the phone.** The phone's own back gesture goes one card back, as the pile does. This also
holds when a hand is opened again in the middle.

**Changing an answer.** A card reopened from the pile can be answered again. The new answer is sent,
and the card stays until "Forward" is tapped.

**Without a connection.** Every answer is kept on the device first and sent when it can be. The hand
goes on without waiting. The hand closes once all its answers have reached the server.

**The end of a hand.** The seven cards are laid in an arc. A card that was set aside or skipped lies
face down. Under them, in words: how many cards were answered, the soul's stage before and after,
the stations the cards fed, each group that closed with its reading, and any instrument now complete.
Only what the server sends is drawn. "See the soul" opens the soul with what changed. "Another hand"
is there while the day has one left. No score is shown.

**Settings**, on the Profile screen under "Your cards". Questions can be shown as they are dealt, as
cards, or as a plain list of answers. The keyboard shortcuts can be turned off: B back, F forward,
S set aside, and 1 to 9 in a plain list.

**A server without hands.** The page asks the server once, as it loads, whether it has hands of cards:
`handsAsk` in `ui/prototype/js/live.js`. When `GET /api/me/hand` answers 404 there are none. Then
everyone reaches the exams and the runner, "Exams" is in the navigation, and the hand is not shown.
Without a connection, the last answer this device had holds.

**The whole-instrument runner** is not on a person's path where there are hands. `#/exams` and `#/run`
then lead to the hand. The runner stays for testing: with owner access or the development login, "Exams (testing)" is
in the side navigation and on the Profile screen. With any other sign-in, add `?runner=1` to the
address, as in `live.html?runner=1#/exams`.

**Where it attaches.** `Hand.open` in `ui/prototype/js/live/hand.js` goes to today's hand from any
screen. `Hand.loopEnd` in the same file is called once when a hand has closed. The journal moment and
the Homunculus will start there.

### 4.6 Soul (`#/soul`)

**Purpose.** The living soul-image, its history, and why it looks the way it does.

**Contents.**

- **Viewport.** The tank: canvas, HUD chips for the as-of date and running dasha (top left),
  Sound and Pause (top right), stage name and time of day ("Day sky", "Golden hour", "Night sky")
  (bottom left), the familiar's species and the **Armillary** toggle (bottom right). The toggle
  switches the renderer between `setView("dome")`, the default, and `setView("full")`, which eases
  the camera out to the whole sphere and back; it is pressed (`aria-pressed`) in the full view, and
  its name and tooltip say which view a press gives ("See the whole sphere", "Back to the dome
  overhead"). The choice holds while the page is open. Tapping anything places a glowing probe
  ring and opens its explanation: the renderer's `regionAt` names the part under the finger (form,
  metal, familiar, sky, armillary, moon, eye_moon, base), and the armillary, the Moon and the Eye-moon
  open the Sky channel. Still (PNG,
  read from the frame the renderer has just drawn) and Loop (a short recording of the canvas) in
  the screen header. The canvas runs the WebGL soul renderer (`modules/visualizer/renderer`,
  `docs/visualizer/resolver.md`) on the scene: the struggle of the form at its emergence point,
  the familiar, the metals, and the sky in real time over the observer's place, cobalt by day,
  a big red sun in an amber sky at golden hour and slate teal at night (`implementation_plan.md`,
  "Phase 2 amendment"), with the armillary: the person's own
  birth sky from Astrolog, drawn as the dome of the firmament overhead, its rings red by day and
  gold by night and its zodiac and planet glyphs in Astrolog's colours, and the real Moon at its
  place and phase with the Eye-moon hanging low beside it, a vast pale moon engraved with sweeping
  bands and an eye, washed into the day sky (`implementation_plan.md`, "Phase 2"). The renderer is mounted while the screen shows and
  disposed when it is left; it resizes with the tank. The timeline sets its emergence point:
  the latest snapshot shows the scene's own point, an earlier one the point of that snapshot's
  fidelity (stage by stage, the same thresholds as the stage track).
- **The 2D view.** Where WebGL2 is missing, or the renderer or the scene cannot be loaded, the
  same controller draws the scene in Canvas 2D (`Soul.create`): the real-time sky in the
  renderer's palette and weights (cobalt by day, an amber sky at golden hour, slate teal at
  night), with the Sun's disc at its real place, small and white by day and a huge red disc at
  golden hour, and low cloud banks, white by day, dark and rimmed in gold at golden hour with a
  green-yellow glow on the horizon (the Sun's place and altitude from the device clock at the observer's
  place; with no place known, the device's UTC offset gives the longitude at latitude 45°, as
  in the renderer); the armillary as a dome across the sky, from the scene's own chart sphere
  (`scene.armillary`) or, without one, from the observer's latitude: a stereographic view toward
  the east, so every ring is an arc and the house circles converge on the horizon, half faded and
  fading out over the last 25° above the horizon, red by day (washed toward the sky behind it) and
  gold with a glow at night, the sign glyphs on the ecliptic and the planet glyphs and orbs in
  Astrolog's colours, drawn as strokes from `scene.armillary.glyphs` when the scene carries them,
  the celestial part turning at the sidereal rate; its `setView("full")` draws the whole sphere
  from outside instead. The real Moon, small at its place and phase (a low-precision lunar
  ephemeris), and the Eye-moon at `style.sky_bodies.eye_moon_offset_deg` from it, 16° across: a
  pale disc with a few engraved bands, fine arcs and an almond eye at low contrast, softly lit from
  the Sun's side, washed into the day sky and dissolving into the haze at its lower edge, a faint
  silver-blue glow at night; the dasha
  halos, lagna rim light and Ketu from the scene; a
  translucent body that is pushed from inside, takes the shape of a figure, melts and shakes the
  melt off at rates set by fidelity, PS1-style vertex snapping and afterimage trails, and the
  familiar lying in front of the soul, facing it. Without a scene it draws the example chart
  (`skybox.md` section 10, `familiar.md` section 10).
- **Emergence meter.** The stage name in large type ("figure"), the change since the previous
  snapshot in words ("Up from shake off since 2026-07-20"), the six-stage track with the stages
  reached filled and a marker inside the current one, and a one-line description of the stage
  from `clarity-and-scene.md` 3.2. No total, no emergence position.
- **Timeline scrubber.** Zoom: Life, Mahadasha, Antardasha. Tracks: mahadasha bands,
  antardasha bands, pratyantardasha bands at the finest zoom, Sade Sati windows, and snapshot
  bubbles (one per profile snapshot, each with its date and what was added). Drag, click or use
  the arrow keys (Shift for ten steps; Home and End). The readout shows the date, the three
  running lords, the pratyantardasha window and the Sade Sati phase; the soul re-renders at the
  fidelity of the snapshot in force on that date. Dates after the latest snapshot are marked
  "ahead of the latest snapshot: timing only". Dasha dates are computed in the page from the
  sample's dasha balance and reproduce the engine's window (Saturn pratyantardasha
  2026-12-04 → 2027-02-06).
- **Explain this.** A list of channels (texture and form, base colour, colour shift, rhythm,
  sound, metal sheen, sky, clarity, familiar). The sky channel names the time of day, the
  armillary (the person's own birth sky from Astrolog as the dome of the firmament overhead; rings
  red by day and gold by night, the zodiac and planet glyphs in Astrolog's colours), the Moon at
  its real place and phase, the Eye-moon (a vast pale moon engraved with sweeping bands and an eye,
  washed into the day sky), and the natal sky. Each shows
  the trace from dimension to parameter:
  for example base colour → key light Saturn mahadasha `#2e3a7a`, rim light lagna Meena
  `#8fb9b5`, accent Moon in Shatabhisha (lord Rahu); rhythm → SOI-R facets and the borderline
  coordinate as tubes with words, and how steady the pulse is at this stage; sound → anima stage
  spread and borderline states as tubes with words; clarity → each module as a tube with a word.
  Scores, cut points and render parameters (Hz, cents, jitter) are not shown.
- **Familiar.** Species, figure, stage spreads of both figures as tubes and pearls, polarity in
  words ("you see yourself as more feminine than your observer does"), type dominant / auxiliary
  / inferior.

**States.** No data (a membrane blob and a sky of 300 stars: "add birth data or take an exam");
Jyotish only (membrane with a sharp sky, the case in `clarity-and-scene.md` 3.4); paused;
reduced motion (the renderer's clock runs at a fifth of real time; the 2D view also drops pushes
and twinkle); sound on (off by default, user-started); loop recording (toast while recording);
WebGL2 unavailable (the 2D view of the same scene, with the explanation list).

**Live mode** (`live.html`). The same screen on the subject's own scene (`GET /api/me/scene`):
the tank with its HUD (as-of date, running dasha lords, Pause, stage, time of day, familiar, the
Armillary toggle),
Still and Loop, the emergence track with the stage's description, and Explain this with the
channels the scene carries, in words: texture and form, base colour, colour shift, metal sheen,
sky (time of day, the armillary, the Moon at its real place and phase, the Eye-moon, the lagna, the
Moon's phase at birth), armillary (the subject's own birth sky from Astrolog as the dome of the
firmament overhead: its colour by day and night, the glyphs in Astrolog's colours, what it is built
from, its sidereal turn, and the Eye-moon hanging low beside it), clarity (each module's word, or "not
measured yet"), familiar. Tapping the image opens the channel under the finger; the Moon and the
Eye-moon open the sky channel. A `regionAt` that throws is logged once and read as nothing there,
so tapping keeps working. The sky is real time over the birth place
(`scene.sky.observer`); when the site already holds the browser's location permission, over where
the device is instead. The app never asks for that permission. There is no timeline scrubber or
sound in live mode: the API does not serve a dasha timeline or snapshot history.

**The Tree of Life** (live mode, `ui/prototype/js/live/tree-sheet.js`). Tap the soul and it rises, with
its arms out, the circle at its feet and the spheres in front of it (`docs/visualizer/motion.md` 11.2,
`docs/visualizer/style.md` 8a and 8b).

- **What a tap opens.** A sphere opens its own sheet. A path opens a small sheet that names its two
  spheres, each a button. The familiar opens the anima or animus reading, at rest as well as risen. So
  does the soul itself, once risen, when its form is that figure. That reading is Yesod's.
- **The sheet.** It says the sphere's state in a word and which modules it was read from. Then come the
  insights, the write-up and what would reveal more. Da'at also shows the questions the tests raised by
  disagreeing. A part with nothing in it is not drawn. The words are the server's, from
  `GET /api/me/tree/{station}`; there are no scores.
- **The day and the week.** The sheet has one place for it, above the insights. It shows
  `day_week` (`title` and `text`) when the reading carries it. The server does not send it yet.
- **Going back.** Tap beside the soul, press "Let it rest", or press Escape. A soul whose form is not
  the anima or animus also goes back when you tap it.
- **In words.** Below the facts, "The Tree of Life" has a button that raises the soul, one for every
  sphere and one for the figure. They open the same sheets from a keyboard or a screen reader.
- **On a phone.** A tap finds the nearest sphere within 22 px. The sheet rises from the bottom.
- **The 2D view** does not rise. The buttons under "In words" work there too.
- The texture channel no longer opens from the image, because that tap raises the soul. It is in the
  "Explain this" list.

### 4.7 Insights (`#/insights`)

**Purpose.** Actionable insights, grouped **Now / Pattern / Relationship / Timing / Next step**
(`modules/insights/engine.py` groups and titles).

**Contents.** Group tabs with counts, then the five groups in order, cards in the engine's rank
order (`docs/modules/insights.md` section 10). The top-ranked card of a group spans the full width.
Each card: title; text; a "When:" line and a bar from the window's start to its end with a bead
at the as-of date, when the rule has a timing window; actions as a checklist (glossy round
checkboxes, done items struck through); symbol chips (the lexicon entry's `means` on hover); the
modules it reads as chips, so cross-module cards show which exams agree; status (sourced /
proposed) and strength as a thin tube with no number; the basis and rule id behind a "Basis" expander. Under the
groups, "What more exams would add" lists the engine's `unlock` entries, each linking to the exam
or upload that would add them. The `blocked` list is a developer view and is not shown to the
subject, and neither is the engine's rule count. The card text is the engine's own: the engine
is being revised so its user-facing text carries no numbers (its machine fields keep them), and
a threshold appears with its number only on a card marked `threshold_disclosure` (section 1.1).
The prototype renders the engine's real output for `sample_full.json` (at the time of
writing 33 of 174 rules fired: now 3, pattern 11, relationship 9, timing 5, next step 5).

**States.** A group with nothing for this snapshot says so; an exam that would unlock more is
listed with its count.

### 4.8 Write-up (`#/writeup`)

**Purpose.** The narrative report, for the whole profile and per module (OBJECTIVE section 5).

**Contents.** A sticky contents list and a reading column on glass: the whole profile; timing
(dasha and Sade Sati, with exact dates); PAS (the shape in letters and words, and the change
between entries); empathy (subscale tubes with words, cognitive against affective in words);
RAADS-R (each subscale "below" or "at or above" its published cut point, with its direction
since the last take; no scores or cut-point numbers); SOI-R (tubes and words); Anima / Animus
(the operative figure's spread first, in words); the Borderline composite as a word and its
contributing states as tubes with words (no criteria count); changes since the last snapshot,
as rose / fell / held. Changes are green or red words, never signed numbers. Print (to PDF) and Markdown
export. The prototype's sentences are filled from the sample's values; the write-up engine's own
templates are not yet defined.

### 4.9 Profile and data (`#/profile`)

**Purpose.** What the profile holds, how clear each part is, and what would raise it.

**Contents.** Module cards (PAS, Jyotish, Borderline, Anima / Animus, QCAE, RAADS-R, SOI-R,
Journal): clarity as five glowing pearls and a word (faint … sharp), last observation and takes,
a one-line reading in words, and the four ingredients (coverage, retakes, consistency,
confidence) as thin tubes with words; Borderline shows "inherited". **Tree** view as in section 3.
**Raise the clarity**: the next takes ranked by the gain in total fidelity each would give,
computed with the fidelity formula and respecting each module's retake interval; each shows
its lift as pearls (large, medium, small), never as a number. **Consistency across exams**:
checked modules, recorded divergences described as slightly apart, apart or far apart, with
their notes or an "Add a note" action, and the number of registered overlaps.
**Observations**: every observation, newest first, with date, instrument and rater.

### 4.10 Settings and export (`#/settings`)

**Appearance.** Night theme, reduce motion, reduce transparency, sound on open, text size
(87.5-125%). **Export.** Still image, audiovisual loop, write-up (Markdown or print), the Universal
Profile as JSON. The JSON file is the profile itself and holds every score; whether a person's
export should carry them under section 1.1 is the owner's call (section 6). **Calculation.** Ayanamsa, SOI-R form (9- or 5-point), PAS chart for the test
form. **Your data.** Sources and observations, with links to manage them.

---

## 5. Accessibility

- **Contrast.** Text tokens meet 4.5:1 on white, on the glass and on the sky (section 2.1); the
  weakest pair is `--ink-3` on the sky top, 4.9:1. White labels on glossy buttons and selected
  options sit on gradient stops of at least 4.7:1, and the glossy cap is limited to the top 36% so
  it stays above the letters. HUD text over the viewport is `#dfe8ff` on a dark translucent chip
  (8.4:1 even over the palest part of the Eye-moon, 15 against the bare void). The edges of
  inputs, selects and toggle tracks, and the rings round pips and tube tracks, are
  `--field-border`, at least 3:1 on white and glass. The Sade Sati band on the timeline is a solid
  `#2e3a7a` and `#3a4890` stripe under white text. Nothing is set smaller than 12px.
- **Focus.** A two-ring focus indicator, 3px of the surface colour inside 3px of `--accent`,
  on every interactive element (`:focus-visible`), following the element's radius (pill on
  pills, circle on snapshot bubbles) and on inputs as well as buttons. Headings that receive focus
  on route change show none.
- **Structure.** Landmarks (banner, one navigation, main), a skip link, one h1 per screen, focus moved
  to the screen's h1 on every navigation (the prototype and the live app alike, on first load too),
  the page title set to the heading, the scroll reset to the top, `aria-current="page"` on the active nav item, radio groups for
  answer options, `role="slider"` with `aria-valuetext` on the timeline, `aria-live` on the
  explanation and the toast. The canvas has a label and every part of it is reachable through the
  channel list, so nothing depends on pointing at the image.
- **Keyboard.** Exam runner: digits, a/b, Left and Right between items (only while focus is outside
  the answer group). Timeline: arrows, Shift+arrows, Home, End. Drop zones: Enter / Space.
- **Reduced motion** (`prefers-reduced-motion` or the setting): no ambient bubbles, no ripples,
  no screen-entry animation, no auto-advance in the runner; the soul runs at a fifth of its speed
  (the 2D view also without pushes or twinkle) and can be paused. Under reduced motion the soul
  mounts paused on a still frame and Play starts it. It also stops drawing while it is off the
  screen or the page is hidden, and a lost WebGL context shows the still with a way to redraw.
- **Ambient motion** also stops when the page is hidden, and on a touch screen the bubbles run one
  cycle and rest; the WebGL soul is capped at 30 frames a second on a touch screen.
- **Reduced transparency** (`prefers-reduced-transparency` or the setting): glass becomes solid
  `#f4fbff` / `#0b3550`, no backdrop blur, no ambient layer, no reflections.
- **Forced colours.** Glass, buttons, options and orbs fall back to system colours with a
  border; decorative caps are removed.
- **Target size.** Controls are at least 44 × 44px; small buttons are 36px on a mouse and 44px on a
  touch screen; answer options in a list are 48px or more. Nothing a person must press is under
  24 × 24px (timeline snapshots are 24px, the insight check circles 24px).
- **Text size.** The layout holds from 87.5% to 125% text and at 200% browser zoom (the phone
  layout takes over). No screen scrolls sideways at 320px, in either orientation.

---

## 6. What the documents do not define yet

- **Display bands for magnitudes** (section 1.1): the words and pearl counts are the prototype's
  own mapping; no document defines bands for scores or clarity.
- **The profile JSON export** carries every score. Section 1.1 covers screens; the owner has not
  said whether exports follow it.

The UI shows these as the documents leave them; nothing is invented to fill them in a way that
would read as settled.

- **The analysis tool** that reads chat intake output is named but not specified; chat intake
  has no `intake.*` profile namespace, so chats show "what was found" but no axis on the profile.
- **Journal keys**: the clarity map reads placeholder names (`journal.word_count`,
  `journal.entry_count`), the intake CLI emits `journal.words`, `journal.entries_count`. The
  prototype's quoted-word, active-day and inferred-date counts are illustrative.
- **Overlap decisions**: every overlap in the registry is `undecided`; the prototype treats
  QCAE 7 / RAADS-R 68 as `ask_once` and the rest as `ask_both` to show both behaviours.
- **Missing instruments**: AACS verbatim wordings and point numbers (project wordings proposed), SL-TDI, the anima/animus stage item
  bank, PASQ basic and contact levels, and the PASQ scoring key.
- **Snapshot history**: only the latest total (0.755) and the Jyotish-only total (0.089) are
  worked in the documents; the totals at earlier snapshots on the scrubber (and so the stage
  shown for each, and the "up from shake off" change) are placeholders.
- **Write-up templates**: topics are listed in OBJECTIVE section 5; no wording or template exists.
  The prototype's sentences are built from the sample's values.
- **Insights**: 7 rules are blocked until a module defines a value (the engine's `blocked` list; docs/modules/insights.md 11.4),
  so some readings cannot appear yet.
- **Loop export with sound** is not defined (Loop records video only).
- **Borderline**: coordinate formula, range and weights are undefined; values shown are the
  sample's synthetic ones.
- **Birth place lookup** (geocoding to latitude, longitude and zone) has no specified service.
- **Accounts, sign-in, multiple subjects and the observer flow** (how an observer is invited to
  rate AACS polarity) are not specified.
