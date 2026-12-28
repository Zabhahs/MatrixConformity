# Visualizer: Motion (the dynamics and demeanour of the soul-image)

This document defines how the soul-image moves and behaves: how it emerges from an undefined state
into a defined one, how it passes among the forms it attempts, what emotional state colours that
passage (any human emotion or blend, placed in a continuous emotion space and expressed through
the person's own range), how each input axis sets its own behavioural quality, and how combinations of those qualities across axes
become a named demeanour (sultry, predatory, devotional, brittle and so on). Every scene parameter
here is named `motion.*`. The machine-readable version is
[`modules/visualizer/maps/motion.json`](../../modules/visualizer/maps/motion.json).

The owner's brief, in the owner's words: the shapes "the soul attempts to manifest in 3d, the pain
as it fluctuates between them, the contentness if secure, the tension or anger or hidden traits
emerging"; "it doesnt have to be pain between forms - could be ecstasy or terror. the point is that
it should draw from certain flags in their score based on what the system has evaluated of them, on
all these different axes. each input axis should evaluate something else. maybe high sociosexuality
and a certain PAS score makes the avatar behave sultry, or overtly sexually aggressive."; "i want it
to literally pick any human emotional state or combination and be able to represent it based on
that person." The look:
"a strange, angelic hologram or afterimage, something like a ps1 game's strange fever dream...
ethereal, expressive, and evocative avatars that emerge from a less defined state to a more defined
one."

Every value and formula here is a proposal for the owner to tune. A mapping is marked `sourced`
when the link between the profile value and the behaviour is stated in a module document or in the
symbol lexicon, and `proposed` when it is this design's own. The numbers (weights, seconds,
thresholds) are always this design's own.

## 1. Architecture

The motion layer runs in five tiers, each reading the one above:

| Tier | What it is | Output |
|---|---|---|
| 1. Axis flags | Each input axis sets **one behavioural quality** that no other axis sets (section 3) | one `motion.*` value per axis |
| 2. Drivers | Five composites read across flags: instability I, pain P, tension T, anger A, security S (section 4) | `motion.instability` … `motion.security` |
| 3. Emotion | Any emotional state or blend as a point or cloud in valence-arousal-dominance space with six features; the signature is generated from the coordinates; the profile's own affects are presets that make the resting state; each person's reactivity, range limits, leaks and display style shape how an emotion comes out (section 5) | `motion.emotion` (input), `motion.emo.*`, `motion.affect`, `motion.tempo_mult`, `motion.amp_mult`, `motion.approach`, `motion.posture`, `motion.heading` |
| 4. Demeanours | Named behaviours that fire on combinations of flags across axes (section 6) | `motion.demeanour` (weighted list) |
| 5. State machine | Runs every frame: emergence into definition, dwell, transit, split, snap-back, collapse, settle, flare, breakthrough (sections 7-11) | the per-frame `motion.*` values |

An axis sets its quality directly. Drivers, affects and demeanours combine axes; they scale and
shape the qualities (through `tempo_mult`, `amp_mult`, `approach`, posture and transition style)
without taking over any axis's quality.

### 1.1 What motion reads from other layers

| Key read | Assumed shape | Used for |
|---|---|---|
| `form.attempts` | list of `{id, weight}`, weights summing to 1 | the forms the soul moves among, and how often |
| `form.primary` | one form id | where the soul settles when secure |
| `form.track`, `form.track.position` | the ordered track (for example nigredo → albedo → citrinitas → rubedo) and the soul's position on it | next and previous forms on a path; `motion.track_direction` moves the position forward or back |
| `form.hidden.<source>` | optional form id per hidden source (section 10) | the form a hidden trait presses up as |
| the clarity layer's 0-1 fidelity value (`clarity.*`) | one number | the ceiling `def_cap` on how defined the avatar can become (section 7) |

If `form.hidden.<source>` is absent, the ghost form resolves to the form the form layer maps to the
source's lexicon symbol (`shadow`, `anima_figure`, `animus_figure`, `prima_materia`), otherwise to
the least-weighted entry of `form.attempts`. If no clarity value is present, `def_cap = 1`.

### 1.2 What other layers read from motion

| Reader | Reads | For |
|---|---|---|
| `style.*` afterimage and trails | `motion.velocity`, `motion.definition`, `motion.seam`, `motion.affect_intensity`, `motion.ghosts`, `motion.detach` | trail length and persistence (longer when definition is low, velocity high, seam open); ghost trails for the shadow; the detached outer layer as a lagging hologram copy |
| `style.*` vertex jitter and snapping (the PS1 look) | `motion.tremor_amp`, `motion.tremor_hz`, `motion.flicker_hz`, `motion.jitter`, `motion.fracture`, `1 − motion.emo.smooth`, `1 − motion.definition` | wobble amplitude, snap grid coarseness, flicker |
| `style.*` hologram scan and flicker | `motion.pulse_phase`, `motion.definition`, `motion.seam_glow` | scanline phase, transparency, glow at seams |
| `metal.*` | `motion.heat`, `motion.sheen_stability` | glow, reflection drift |
| `sky.*` | `motion.gravity`, `motion.pulse_phase` | heaviness of the surround, pulse |
| `clarity.*` | `motion.ghosts` | legibility of each ghost |

Motion defines none of `style.*`, `form.*`, `metal.*`, `sky.*`, `clarity.*`.

### 1.3 Summary values published for other layers

Compact scalars for layers that read motion without running its full model (`clarity.*` shapes
its emergence struggle with the four demeanour summaries; `style.*` reads the emotion summaries).

| Parameter | Formula | Range |
|---|---|---|
| `motion.emotion.valence`, `.arousal`, `.dominance` | `motion.emo.v`, `.a`, `.d` (expressed, after the person's gates) | −1..1, 0..1, −1..1 |
| `motion.emotion.blend` | the resolved input as `[{name, weight}]`; for raw coordinates, `motion.emo.nearest` weighted by inverse distance | list |
| `motion.pain_inst` | `clamp(w_pain·P·(0.35 + 0.65·seam) + spike)` | 0-1 |
| `motion.demeanour.force` | `clamp(0.4·A + 0.3·max(0, motion.approach) + 0.3·(amp_mult − 0.5)/1.5)` | 0-1 |
| `motion.demeanour.urgency` | `clamp(0.6·(tempo_mult − 0.5)/1.5 + 0.4·drive)` | 0-1 |
| `motion.demeanour.regularity` | `clamp(0.5·(1 − syncopation) + 0.3·repetition + 0.2·(1 − teeter))` | 0-1 |
| `motion.demeanour.recovery` | `clamp(0.6·(damping − 0.3)/0.6 + 0.4·(1 − (emo.tau_down − 1)/7.2))` | 0-1 |

## 2. Inputs and normalisation

Every input is brought to 0-1. A missing input drops out of each composite formula and the
remaining weights of that formula are rescaled to sum to 1; an axis flag whose input is missing
takes its default; a demeanour condition on a missing input is not met.

### 2.1 Defined today, with a range

| Profile key | Range in the module document | Normalised as |
|---|---|---|
| `qcae.perspective_taking` | 10-40 | `pt = (x − 10) / 30` |
| `qcae.emotion_contagion` | 4-16 | `ec = (x − 4) / 12` |
| `qcae.proximal_responsivity` | 4-16 | `prox = (x − 4) / 12` |
| `qcae.cognitive` | 19-76 | `cog = (x − 19) / 57` |
| `qcae.affective` | 12-48 | `aff = (x − 12) / 36` |
| `raadsr.social_relatedness` | 0-117 | `sr = x / 117` |
| `raadsr.circumscribed_interests` | 0-42 | `ci = x / 42` |
| `raadsr.language` | 0-21 | `lang = x / 21` |
| `raadsr.sensory_motor` | 0-60 | `sm = x / 60` |
| `soir.behavior`, `soir.attitude`, `soir.desire`, `soir.global` | items 1-9 (or 1-5); aggregate range depends on sum vs average, not chosen (dimensions.md §6 q27) | average: `(x − 1) / 8` (9-point) or `(x − 1) / 4` (5-point); sum: facets `(x − 3) / 24`, global `(x − 9) / 72`. Short names `beh`, `att`, `des`, `glob` |
| `pas.<d>.primitive` (d = ei, rf, au) | E+/E/I/I+, R+/R/F/F+, A+/A/U/U+ | pole value: ei E+ −1, E −0.55, I +0.55, I+ +1; rf R+ −1, R −0.55, F +0.55, F+ +1; au U+ −1, U −0.55, A +0.55, A+ +1 |
| `pas.<d>.compensation`, `.modification` | u+/u/c/c+ | `comp_d`, `mod_d`: c+ 1.0, c 0.7, u 0.2, u+ 0.0 |
| `pas.digit_symbol` | l+/l/m/h/h+ (charts), u+/u/c/c+ (prose) (q11) | see `vigour`, `episodic` in 2.3 |
| `borderline.dsm.count` | 0-9 | `x / 9` |
| `anima_animus.figure.operative` | anima, animus, both | categorical |
| `anima_animus.figure.divergent` | true / false | `div = 1 / 0` |
| `anima_animus.anima.face`, `.animus.face` | positive, negative | `face_neg` 1 / 0, unknown 0.5 |
| `anima_animus.type.dominant`, `.inferior` | one of IS, ES, IN, EN, IT, ET, IF, EF | categorical |
| `jyotish.mahadasha`, `.antardasha`, `.pratyantardasha` | planet names | categorical |
| `jyotish.sade_sati_phase` | `rising (12th)`, `peak (1st)`, `setting (2nd)`, `none` | categorical |
| `jyotish.dhaiya` | `dhaiya (4th)`, `dhaiya (8th)`, `none` | categorical |
| engine lists `mahadashas`, `antardashas_in_current_md`, `pratyantardashas_in_current_ad`, `saturn_transits` | dated `{lord or phase, start, end}` | period progress `(t − start) / (end − start)` |

### 2.2 Named in the module documents, range not yet defined (assumed 0-1)

The documents name these keys and give no formula or range (dimensions.md §6, q16, q22, q29,
q30). Motion assumes each arrives as 0-1, 1 = more of the named thing.

| Profile key | Short name |
|---|---|
| `borderline.coordinate` | `b` |
| `borderline.dsm.1` … `.dsm.9` | `dsm1` … `dsm9` |
| `borderline.ampd.negative_affectivity`, `.antagonism` | `negaff`, `antag` |
| `borderline.cptsd.affect_dysregulation`, `.negative_self_concept` | `cp_ad`, `nsc` |
| `borderline.bollas.turbulence_as_primary_object`, `.widening_gyre`, `.merger_through_affliction`, `.fullness_and_emptiness`, `.screen_objects_and_the_contractual_false_self`, `.vertiginous_self`, `.catastrophe_affinity`, `.retreat_and_return` | `turb`, `gyre`, `merger`, `fullempty`, `screen`, `vert`, `catas`, `retreat` |
| `borderline.features.<n>`, n = 1-24 in the paper's numbering, reverse-scored items already turned to the symptom direction | `f1` … `f24` |
| `borderline.states.anxiety`, `.ptsd`, `.depressive`, `.dissociative`, `.narcissistic` | `st_anx`, `st_ptsd`, `st_dep`, `st_dis`, `st_narc` |
| `borderline.feeds.pas.regression.value` | `reg` (else computed, 2.3) |
| `anima_animus.anima.stage.1-4`, `.animus.stage.1-4` | a spread `p1` … `p4` summing to 1 |
| `anima_animus.polarity.self`, `.observer` | 0 masculine … 1 feminine |
| `anima_animus.polarity.gap` | `gap = |self − observer|` |
| `anima_animus.type.<mode>` | 0-1; `inf_dev` = score of the inferior mode |

### 2.3 Derived inputs

| Name | Formula | Status | Basis |
|---|---|---|---|
| `prim_s_d` | `|pole value|`: + → 1.0, plain → 0.55 | proposed | pas.md:323 strength only via the + mark (q9) |
| `comp_tension` | mean over d of `comp_d` | sourced | pas.md:238 compensated orientations always carry tension |
| `rep_d` | `prim_s_d · comp_d`; ≥ 0.62 repressed, 0.30-0.62 suppressed, < 0.30 none | sourced relation / proposed numbers | pas.md:240-241; OBJECTIVE:63-64 (mapping unset, q8) |
| `rep_max` | max over d of `rep_d` | proposed | — |
| `reg` | if the feed is absent: mean over d of `prim_s_d · max(comp_d, mod_d)` | proposed | borderline.md:167 (computation undefined, q18) |
| `vigour` | Digit Symbol l+ 0.10, l 0.30, m 0.50, h 0.75, h+ 0.95 (prose u+ 0.10, u 0.35, c 0.65, c+ 0.95) | sourced reading | pas.md:221-222 high = alertness, activity, intensity; low = low activity |
| `episodic` | l+ or h+ (prose u+ or c+) 1.0; l or h 0.35; m (prose u or c) 0.0 | sourced reading | pas.md:225 |
| `mood` | mean(`f1`, `f4`, `f7`) | proposed | borderline.md:139-144 |
| `c_net` | mean(`f4`, `f5`, `f1`, `f12`) | sourced | borderline.md:125-133 central features |
| `op_spread` | the operative figure's stage spread; `both` → mean of the two spreads | sourced | anima-animus.md:54-56 |
| `stage_mean` | `(Σ k·p_k − 1) / 3` on `op_spread` | proposed | anima-animus.md:110-111 |
| `stage_entropy` | `−Σ p_k ln p_k / ln 4` on `op_spread` | proposed | anima-animus.md:111-113 |
| `high_stage` | `p3 + p4` on `op_spread` | proposed | — |
| `face_neg` | face of the operative figure; `both` → max | sourced | anima-animus.md:115-117 |
| `cold` | `max(0, cog − aff)` | sourced reading | OBJECTIVE:231 |
| `soir_gap` | `max(0, beh − des)` | sourced | borderline.md:169 |
| `soir_want` | `max(0, des − beh)` | proposed | desire running ahead of behaviour |

## 3. Axis flags: one behavioural quality per axis

Each row is one input axis and the one quality it sets. No two rows set the same quality.

| # | Axis | Quality | Parameter and formula | Look | Status | Basis |
|---|---|---|---|---|---|---|
| 1 | `pas.ei.primitive` | Where attention points | `motion.gaze = −ei_pole` (−1 inward … +1 outward) | E: front and head turned out toward the viewer, scanning the space; I: turned in, eyes lowered, attention on its own interior | sourced | pas.md:21 "out there" vs "in here" |
| 2 | `pas.ei.compensation` | Drive | `motion.drive = comp_ei` | Restless urgency: pauses shortened by `1 − 0.6·drive`, constant forward lean | sourced | pas.md:238-239 compensated I = "driven, Type-A" |
| 3 | `pas.ei.modification` | Display | `motion.display = mod_ei` | Gesture amplitude when facing the viewer: the adult surface performing outward | proposed | pas.md:29 Contact is the adult surface |
| 4 | `pas.rf.primitive` | Path shape | `motion.path_curvature = (rf_pole + 1) / 2` | R: straight, narrow, insulated paths; F: wide arcs, heading changes on any stimulus | sourced | pas.md:22 |
| 5 | `pas.rf.compensation` | Stiffness | `motion.stiffness = comp_rf` | Held joints, limited bend, motion in blocks | proposed | pas.md:238 tension of compensation |
| 6 | `pas.rf.modification` | Recovery | `motion.damping = 0.3 + 0.6·mod_rf` | How quickly a flinch, flare or lunge settles (critical damping at 0.9) | proposed | — |
| 7 | `pas.au.primitive` | Role range | `motion.role_range = 0.2 + 0.8·(au_pole + 1) / 2` | Share of `form.attempts` the soul will move into: A moves fluently through many forms, U keeps to a few | sourced | pas.md:23 socially versatile vs limited to a few roles |
| 8 | `pas.au.compensation` | Mask | `motion.mask = comp_au` | A thin persona shell in the primary form's shape worn over whatever form is underneath; it lags transitions by `0.4·mask` s | proposed | pas.md:23 role-playing adaptability |
| 9 | `pas.au.modification` | Poise | `motion.poise = mod_au` | Smoothness of entrances and first approach toward the viewer | proposed | OBJECTIVE:51-52 A-U governs social first impressions |
| 10 | `pas.digit_symbol` | Vigour | `motion.vigour` (2.3); extremes add `episodic` bursts | Activity level: transition speed, accent on the beat | sourced | pas.md:221-225 |
| 11 | `soir.behavior` | Advance | `motion.advance = beh` | Rate of crossings toward the viewer plane: `0.02 + 0.25·advance` per second | proposed | — |
| 12 | `soir.attitude` | Openness | `motion.openness = att` | Posture open and exposed vs folded and closed | proposed | — |
| 13 | `soir.desire` | Undulation | `motion.undulation = des` | Sinuous sway through the body axis, amplitude `0.04·undulation` of height, period 2-4 beats | proposed | — |
| 14 | `soir.global` | Tempo | `motion.pulse_bpm = (44 + 52·glob) · tempo_mult` | The pulse everything moves on | sourced | OBJECTIVE:259 rhythm ← SOI-R facets |
| 15 | `qcae.cognitive` | Tracking | `motion.tracking = cog` | How precisely its orientation follows the viewer (camera, cursor); lag `0.8·(1 − tracking)` s | proposed | perspective taking: following the other's position |
| 16 | `qcae.affective` | Contagion | `motion.contagion = aff` | How much of the viewer's motion energy it takes up: cursor speed × contagion adds to its own agitation | proposed | emotion contagion |
| 17 | `raadsr.social_relatedness` | Distance | `motion.distance = 0.2 + 0.8·sr` | Preferred distance from the viewer plane, and frontal facing averted by `60°·sr` | proposed | — |
| 18 | `raadsr.circumscribed_interests` | Repetition | `motion.repetition = ci` | Returns to the same form and repeats the same transition: `focus_gamma += 2·ci`, same style kept with probability `0.6·ci` | proposed | — |
| 19 | `raadsr.language` | Idiom | `motion.idiom = lang` | Gestures land off the phrase points of the pulse, and the viewer's last gesture is echoed literally with probability `0.4·idiom` | proposed | — |
| 20 | `raadsr.sensory_motor` | Startle | `motion.startle = sm`; `motion.flicker_hz = 12 + 18·sm` at amplitude `0.004·sm` | Sharp whole-body reaction to sudden events (flares, cursor jumps), fine high flicker | proposed | borderline.md:171 sensory reactivity as differential |
| 21 | `anima_animus.figure.operative` | Gait | `motion.figure_gait`: anima flowing, lilting; animus marked, directed; both alternating call and response | The carriage of the in-between forms | sourced | lexicon `anima_figure` rhythm "flowing, lilting"; `animus_figure` "marked, directed"; `syzygy` "call and response" |
| 22 | `anima_animus.figure.divergent` | Doubling | `motion.doubling = div` | The second partial form in a split is the other figure | sourced | lexicon `separatio`, `syzygy` ← divergent |
| 23 | `anima_animus.<fig>.face` | Valence of gesture | `motion.face_valence = 1 − 2·face_neg` | Positive: offering, giving, palms outward; negative: shoves, reckless swings, obstinate stillness | sourced | anima-animus.md:115-117 (von Franz's negative animus: brutality, recklessness, obstinacy) |
| 24 | `anima_animus.<fig>.stage.1-4` | Elevation | `motion.elevation = stage_mean` | Stage 1 grounded, low, bodily; stage 4 lifted, floating, still at the centre | sourced | anima-animus.md:110-111 physical → wisdom and meaning |
| 25 | `anima_animus.polarity.self` | Line | `motion.line = polarity.self` | 0 angular, direct joints and straight strokes; 1 curvilinear, rounded strokes | proposed | — |
| 26 | `anima_animus.polarity.gap` | Back divergence | `motion.back_divergence = gap` | The back of the form shows the observer-rated polarity, the front the self-rated | sourced | anima-animus.md:129-131 gap = projection signal |
| 27 | `anima_animus.type.inferior` | Inferior lurch | `motion.inferior_channel` = mode; `motion.inferior_lurch = 1 − inf_dev` | Clumsy breakthrough, rate `0.1·lurch` per s: S bodily stumble; N jump-cut forward along a track; T snap into a rigid geometric pose; F sudden swell and heat. I modes toward the core, E modes toward the viewer | proposed | anima-animus.md:153-156 (Beebe: inferior carries the figure) |
| 28 | `borderline.coordinate` | Grid instability | `motion.syncopation = b`; `motion.jitter = 0.03 + 0.30·b` | Beats displaced off the grid; inter-beat intervals vary | sourced | OBJECTIVE:259 rhythm ← coordinate |
| 29 | `borderline.dsm.1` | Snap-back | `motion.p_fail` base `0.7·dsm1` | Runs back to the form it was leaving | proposed | borderline.md:45 frantic avoidance of abandonment |
| 30 | `borderline.dsm.2` | Splitting | `motion.p_split` base `0.6·dsm2`; `motion.swing = dsm2` | The image divides; its stance flips between approach and recoil at `0.2 + 0.4·swing` Hz | sourced | borderline.md:46-47; lexicon `separatio` ← dsm.2 |
| 31 | `borderline.dsm.3` | Shortfall | `motion.reach` loses `0.75·dsm3` | Attempts fall short of the target form | sourced | borderline.md:48 unstable self-image |
| 32 | `borderline.dsm.4` | Lunge | `motion.lunge_rate = 0.05 + 0.5·dsm4` per s | Sudden unprompted lunges of 0.2-0.4 radius | sourced | borderline.md:49-50 impulsivity |
| 33 | `borderline.dsm.5` | Self-turn | `motion.self_turn = dsm5` | Share of spikes and flares turned inward, scoring its own surface | sourced | borderline.md:51; lexicon `mortificatio` ← dsm.5 |
| 34 | `borderline.dsm.6` | Dwell | `motion.dwell_s` shortened by `1 − 0.8·dsm6` | Quick turnover of forms | sourced | borderline.md:52-53 affective instability |
| 35 | `borderline.dsm.7` | Hollow | `motion.hollow = dsm7` | Interior of the form turns transparent and empty, the core visible as absence | sourced | borderline.md:54 chronic emptiness; lexicon `caput_mortuum` ← dsm.7 |
| 36 | `borderline.dsm.8` | Spikes | `motion.spike_amp` base `dsm8` | Spikes from the surface on flares | sourced | borderline.md:55; lexicon `calcinatio` ← dsm.8 |
| 37 | `borderline.dsm.9` | Detachment | `motion.detach = dsm9` | Outer layer floats off by `0.08·detach` radius, out of phase with the core | sourced | borderline.md:56; lexicon `sublimatio` ← dsm.9 |
| 38 | `borderline.bollas.turbulence_as_primary_object` | Storm-seeking | `motion.storm_seek = turb` | Next-form draw favours the most distant form: weight × `(1 + 2·storm_seek·track_distance)` | sourced | borderline.md:29 storms sought |
| 39 | `borderline.bollas.vertiginous_self` | Teeter | `motion.teeter = vert` | Holds at blend 0.4-0.6 before committing, overshoot `1 + 0.3·teeter` | sourced | borderline.md:35 living on the edge |
| 40 | `borderline.bollas.widening_gyre` | Orbit | `motion.orbit = gyre` | Circles an empty centre, radius `0.3·orbit`, never arriving at it | sourced | borderline.md:31 |
| 41 | `borderline.bollas.retreat_and_return` | Retreat | `motion.retreat = retreat` | Every `20 − 12·retreat` s withdraws to the back of the stage, then returns | sourced | borderline.md:37 |
| 42 | `borderline.bollas.screen_objects_and_the_contractual_false_self` | Screen | `motion.screen = screen` | Amplitude capped at `1 − 0.6·screen`; a flat still plane held between it and the viewer | sourced | borderline.md:34 affectless, contractual |
| 43 | `borderline.bollas.catastrophe_affinity` | Fall pull | `motion.fall_pull = catas` | Drawn toward collapse: failed attempts collapse when `P ≥ 0.6 − 0.3·fall_pull` | sourced | borderline.md:36 |
| 44 | `borderline.bollas.fullness_and_emptiness` | Fill cycle | `motion.fill_cycle = fullempty` | Swells full then empties, period 12 s, depth `0.15·fill_cycle` of volume | sourced | borderline.md:33 |
| 45 | `jyotish.mahadasha` | Era gait | `motion.era_gait` from the lord table (section 11) | The character of a whole period: tempo and amplitude multipliers, `lord_dwell` | proposed | traditional planetary significations (recall) |
| 46 | `jyotish.antardasha`, `.pratyantardasha` | Period turn | `motion.period_boundary` | A forced `projectio` transition at every boundary | proposed | OBJECTIVE:258 |
| 47 | `jyotish.sade_sati_phase`, `jyotish.dhaiya` | Gravity | `motion.gravity` (section 11) | Heaviness: sinks lower, rises slower, `elevation − 0.5·gravity` | proposed | lexicon `nigredo`, `metal_lead`, `senex` ← Sade Sati |

## 4. Drivers

Five scalars, each clamped 0-1, computed per snapshot and re-interpolated along the timeline.

```
I  instability = 0.25·b + 0.20·dsm6 + 0.15·dsm3 + 0.15·mood + 0.10·episodic + 0.10·reg + 0.05·retreat
P  pain        = 0.16·dsm3 + 0.14·dsm6 + 0.12·dsm7 + 0.10·b + 0.10·c_net + 0.08·comp_tension
               + 0.08·reg + 0.08·gap + 0.05·face_neg + 0.05·stage_entropy + 0.04·nsc
T  tension     = 0.25·comp_tension + 0.20·rep_max + 0.15·negaff + 0.10·dsm1 + 0.10·f18
               + 0.10·screen + 0.10·soir_gap
A  anger       = 0.45·dsm8 + 0.20·antag + 0.20·f10 + 0.15·cold
S  security    = (1 − R) · (0.5 + 0.5·G)
                 R = 0.5·max(b, P, T, A, I) + 0.5·mean(b, P, T, A, I)
                 G = mean(1 − comp_tension, 1 − face_neg, stage_mean, 1 − gap, 1 − dsm3, 1 − episodic)
```

Per frame:

```
stress(t)  = clamp(0.4·T + 0.3·I + 0.3·P + gravity(t) + 0.3·pressure(t))
regress(t) = reg · smoothstep(0.4, 0.9, stress(t))
S_eff(t)   = S · (1 − 0.5·flare_env(t)) · (1 − gravity(t))
settle(t)  = smoothstep(0.55, 0.80, S_eff(t))
```

`regress(t)` follows pas.md:29: the Contact level "is the first to break down under stress. A
return of the Primitive components is profound regression."

## 5. The emotion space: any emotional state, any blend

The movement between forms can carry any human emotional state or combination. Every emotion is a
point (or a small cloud of points) in a continuous space, and its motion signature is generated
from where it sits, so named emotions, weighted blends and unnamed raw states all move coherently.

### 5.1 Coordinates

The core is the pleasure-arousal-dominance space of Mehrabian & Russell (1974), whose first two
axes are Russell's circumplex (1980):

| Coordinate | Range | Meaning |
|---|---|---|
| `v` valence | −1 … +1 | unpleasant … pleasant |
| `a` arousal | 0 … 1 | still … activated |
| `d` dominance | −1 … +1 | overwhelmed, controlled … in control, controlling |

Six features ride on the core. Each is generated from the coordinates; a named emotion may override
any of them (5.3):

| Feature | Range | Generated as | Meaning in motion |
|---|---|---|---|
| `approach` | −1 … +1 | `clamp(0.4·v + 0.8·d)` | advance toward the viewer vs recoil, avoid (anger approaches, fear avoids: approach motivation tracks dominance more than valence) |
| `focus` | −1 … +1 | `0` | self-directed (curls around its own core) vs other-directed (oriented on the viewer) |
| `expansion` | −1 … +1 | `clamp(0.6·d + 0.4·v + 0.3·(a − 0.5))` | spreads, rises, opens vs contracts, folds |
| `heading` | −1 … +1 | `clamp(0.5·v + 0.3·d)` | vertical carriage: lifted vs sinking |
| `gaze` | −1 … +1 | `clamp(0.5·focus + 0.5·approach)` | front turned toward the viewer vs away |
| `tremor` | 0 … 1 | `clamp(1.2·a·(1 − d)/2 + 0.15·max(0, −v)) · (1 − 0.5·max(0, v))` | high arousal without control shakes |

From these the signature:

```
motion.emo.tempo   = 0.5 + 1.1·a                              (multiplies every speed)
motion.emo.amp     = 0.4 + 0.9·a + 0.2·expansion              (multiplies every amplitude)
motion.emo.smooth  = clamp(1 − 0.8·a·(0.5 + 0.5·max(0, −v)))  (1 legato easing … 0 staccato, abrupt)
motion.seam_glow   = max(0, v) · (0.4 + 0.6·a) · seam(t)
motion.seam_strain = max(0, −v) · (0.4 + 0.3·(1 − d)) · seam(t)
motion.seam_flinch = tremor · max(0, −approach) · seam(t)
```

Every transition reads through the signature: tempo and amplitude scale it, `approach` and `gaze`
orient it toward or away from the viewer, `expansion` and `heading` set its posture, `smooth` sets
its easing, and the seam between partial forms glows (pleasant), strains (unpleasant) or flinches
(fearful). Separatio under rapture bursts open; under terror it is ripped away; under tenderness
it is a quiet parting.

### 5.2 Resolving a state

- **A named emotion** resolves to its row in 5.3. With an intensity `i` (default 1) it is scaled
  from the neutral point `N = (0, 0.25, 0)`: `p = N + i·(p_named − N)`.
- **A weighted list** `[{name, w}]` resolves to a cloud: the point is the weighted mean of the
  members' points; each feature is the weighted mean of the members' features (overrides
  included); the spread is `σ = sqrt(Σ w·|p_m − p̄|²)`.
- **Raw coordinates** `{v, a, d}` with optional feature values resolve directly.
- **Mode.** If the members' valence spread exceeds 0.35, or their `approach` values differ by more
  than 1.0, the state is held as a cloud: `motion.emo.mode = oscillate`, and the signature
  alternates between members once per breath (crossfade 0.3 of the breath), each member shown for a
  share of time equal to its weight, the seam showing glow and strain together. Otherwise
  `motion.emo.mode = blend`. Bittersweet is joy and sadness alternating within one breath, not a
  grey average of the two.

### 5.3 Named vocabulary

The backbone is Plutchik's wheel (Plutchik 1980, 2001): eight primaries at three intensities each,
and the primary, secondary and tertiary dyads. To it are added the 27 categories of Cowen & Keltner
(2017, *PNAS* 114(38)), the self-conscious and social emotions (Tangney & Tracy; Lewis), the
clinical affects this project's modules measure, and mixed states held as clouds. Placement in the
space is this design's own, ordered as in Russell (1980) and Mehrabian & Russell (1974); the NRC
VAD Lexicon (Mohammad 2018) gives per-word values the owner can substitute. Overrides replace the
generated feature. Source tags: P Plutchik primary or intensity, P1 / P2 / P3 Plutchik
primary / secondary / tertiary dyad, CK Cowen & Keltner, SC self-conscious or social, M module
affect of this project.

| Emotion | v | a | d | Overrides | Source |
|---|---|---|---|---|---|
| serenity | 0.50 | 0.20 | 0.20 | | P |
| joy | 0.80 | 0.55 | 0.40 | | P, CK |
| ecstasy | 0.95 | 0.95 | 0.30 | expansion 1, heading 0.8 | P, M |
| acceptance | 0.40 | 0.20 | 0.00 | focus 0.3 | P |
| trust | 0.60 | 0.30 | 0.10 | focus 0.5 | P |
| admiration | 0.70 | 0.50 | −0.10 | focus 0.8, gaze 0.8, heading 0.4 | P, CK |
| apprehension | −0.40 | 0.50 | −0.30 | | P |
| fear | −0.70 | 0.80 | −0.60 | | P, CK |
| terror | −0.90 | 0.98 | −0.90 | gaze −0.8 | P, M |
| distraction | 0.00 | 0.40 | −0.10 | gaze −0.3 | P |
| surprise | 0.10 | 0.80 | −0.20 | | P, CK |
| amazement | 0.40 | 0.90 | −0.20 | gaze 0.8 | P |
| pensiveness | −0.30 | 0.15 | −0.20 | focus −0.5 | P |
| sadness | −0.65 | 0.25 | −0.40 | focus −0.3, heading −0.6 | P, CK |
| grief | −0.90 | 0.55 | −0.70 | focus −0.3, heading −0.8 | P |
| boredom | −0.30 | 0.05 | 0.00 | gaze −0.4 | P, CK |
| disgust | −0.70 | 0.50 | 0.30 | approach −0.6 | P, CK |
| loathing | −0.90 | 0.70 | 0.40 | approach −0.7, focus 0.6 | P |
| annoyance | −0.40 | 0.50 | 0.30 | | P |
| anger | −0.65 | 0.80 | 0.60 | approach 0.6, focus 0.6 | P, CK, M |
| rage | −0.85 | 0.98 | 0.80 | approach 0.9, focus 0.7 | P |
| interest | 0.30 | 0.45 | 0.20 | approach 0.4, gaze 0.6 | P, CK |
| anticipation | 0.30 | 0.60 | 0.30 | heading 0.3 | P |
| vigilance | 0.00 | 0.75 | 0.30 | gaze 0.9, tremor 0.1 | P |
| love | 0.85 | 0.45 | 0.20 | focus 0.8, approach 0.8 | P1 |
| submission | −0.10 | 0.35 | −0.70 | heading −0.4, focus 0.4 | P1 |
| awe | 0.40 | 0.70 | −0.50 | heading 0.8, expansion 0.5, gaze 0.7, focus 0.5 | P1, CK |
| disapproval | −0.40 | 0.45 | 0.10 | approach −0.3, focus 0.5 | P1 |
| remorse | −0.70 | 0.35 | −0.50 | focus −0.8, gaze −0.5 | P1 |
| contempt | −0.50 | 0.40 | 0.70 | approach −0.2, gaze −0.3, heading 0.3, focus 0.6 | P1, SC |
| aggressiveness | −0.30 | 0.85 | 0.70 | approach 0.9, focus 0.7 | P1 |
| optimism | 0.60 | 0.50 | 0.40 | heading 0.4 | P1 |
| guilt | −0.60 | 0.45 | −0.50 | focus −0.8, gaze −0.6 | P2, SC |
| curiosity | 0.40 | 0.60 | 0.20 | approach 0.6, gaze 0.8 | P2 |
| despair | −0.90 | 0.35 | −0.90 | heading −0.9 | P2 |
| unbelief | −0.20 | 0.60 | −0.10 | approach −0.2 | P2 |
| envy | −0.60 | 0.55 | −0.20 | focus 0.7, gaze 0.6, approach 0.2 | P2, SC |
| cynicism | −0.40 | 0.30 | 0.40 | gaze −0.2 | P2 |
| pride | 0.70 | 0.60 | 0.80 | focus −0.4, expansion 0.9, heading 0.6 | P2, SC |
| hope | 0.60 | 0.45 | 0.10 | heading 0.5 | P2 |
| delight | 0.85 | 0.75 | 0.30 | | P3 |
| sentimentality | 0.20 | 0.30 | −0.20 | focus −0.3 | P3 |
| shame | −0.75 | 0.50 | −0.80 | focus −0.9, gaze −0.9, expansion −0.9 | P3, SC, M |
| outrage | −0.75 | 0.95 | 0.60 | approach 0.8, focus 0.7 | P3 |
| pessimism | −0.50 | 0.30 | −0.30 | heading −0.4 | P3 |
| morbidness | 0.10 | 0.50 | 0.20 | gaze 0.4 | P3 |
| dominance | 0.20 | 0.60 | 0.90 | expansion 0.7, approach 0.5 | P3 |
| anxiety | −0.60 | 0.75 | −0.50 | tremor 0.7 | P3, CK |
| adoration | 0.90 | 0.50 | 0.00 | focus 0.9, approach 0.8, gaze 0.9 | CK |
| aesthetic appreciation | 0.70 | 0.35 | 0.10 | gaze 0.5, heading 0.3 | CK |
| amusement | 0.80 | 0.65 | 0.40 | | CK |
| awkwardness | −0.30 | 0.55 | −0.50 | focus −0.5, gaze −0.5 | CK |
| calmness | 0.50 | 0.05 | 0.30 | | CK |
| confusion | −0.20 | 0.55 | −0.40 | heading 0 | CK |
| craving | 0.20 | 0.75 | −0.10 | approach 0.9, focus 0.6 | CK |
| empathic pain | −0.60 | 0.55 | −0.30 | focus 0.8, approach 0.3 | CK |
| entrancement | 0.50 | 0.30 | −0.40 | gaze 0.9, tremor 0 | CK |
| excitement | 0.75 | 0.90 | 0.40 | | CK |
| horror | −0.90 | 0.90 | −0.80 | approach −1, gaze 0.5 | CK |
| nostalgia | 0.20 | 0.30 | −0.10 | focus −0.5, gaze −0.4 | CK, SC |
| relief | 0.60 | 0.25 | 0.30 | expansion 0.5 | CK |
| romance | 0.80 | 0.50 | 0.10 | focus 0.8, approach 0.7, gaze 0.8 | CK |
| satisfaction | 0.70 | 0.30 | 0.50 | | CK |
| sexual desire | 0.60 | 0.80 | 0.30 | approach 0.9, gaze 0.9, expansion 0.5, focus 0.6 | CK, M |
| embarrassment | −0.40 | 0.60 | −0.50 | focus −0.6, gaze −0.7 | SC |
| humiliation | −0.85 | 0.65 | −0.90 | focus −0.7, gaze −0.9, expansion −0.8 | SC |
| jealousy | −0.60 | 0.75 | 0.10 | focus 0.8, approach 0.4, gaze 0.8, tremor 0.5 | SC |
| longing | −0.10 | 0.45 | −0.30 | focus 0.6, approach 0.5, gaze 0.6 | SC, M |
| tenderness | 0.70 | 0.25 | 0.10 | focus 0.9, approach 0.6, expansion 0.3 | SC |
| gratitude | 0.75 | 0.35 | −0.10 | focus 0.8, gaze 0.7 | SC |
| compassion | 0.30 | 0.40 | 0.20 | focus 0.9, approach 0.6 | SC |
| loneliness | −0.60 | 0.20 | −0.50 | focus 0.3, gaze 0.2, approach 0.1 | SC |
| resentment | −0.60 | 0.50 | 0.00 | focus 0.6, approach −0.2, gaze 0.5 | SC |
| schadenfreude | 0.40 | 0.50 | 0.50 | focus 0.6, approach −0.1 | SC |
| hubris | 0.60 | 0.70 | 0.95 | expansion 1, heading 0.7, gaze −0.2 | SC |
| defiance | −0.20 | 0.70 | 0.80 | approach 0.4, gaze 0.9, focus 0.7 | SC |
| devotion | 0.70 | 0.35 | −0.40 | focus 0.9, heading 0.6, gaze 0.6 | SC |
| dread | −0.70 | 0.55 | −0.70 | gaze −0.4 | SC |
| panic | −0.85 | 1.00 | −0.90 | approach −0.9 | SC |
| melancholy | −0.40 | 0.15 | −0.30 | focus −0.4, heading −0.4 | SC |
| rapture | 0.95 | 0.85 | −0.30 | heading 0.9, expansion 0.8 | SC |
| thrill | 0.30 | 0.95 | −0.30 | approach 0.5 | SC |
| pain (anguish) | −0.85 | 0.70 | −0.60 | focus −0.6 | M |
| contentment | 0.65 | 0.15 | 0.40 | | M |
| tension | −0.20 | 0.60 | 0.00 | expansion −0.5, tremor 0.3 | M |
| emptiness | −0.40 | 0.05 | −0.60 | expansion −0.2, gaze 0 | M |
| reverence | 0.50 | 0.30 | −0.50 | heading 0.8, focus 0.6 | M |
| numbness | −0.20 | 0.02 | −0.30 | tremor 0, gaze −0.2 | M |
| calm | 0.20 | 0.15 | 0.10 | | M |

**Mixed states (clouds).** Names for opposite and multi-member states; they resolve by 5.2.

| Mixed state | Members |
|---|---|
| bittersweet | joy 0.5, sadness 0.5 |
| ambivalence | trust 0.5, disgust 0.5 |
| frozenness | fear 0.5, anger 0.5 |
| love-hate | love 0.5, loathing 0.5 |
| guilty pleasure | delight 0.6, guilt 0.4 |
| saudade | longing 0.5, nostalgia 0.3, sadness 0.2 |
| vertigo | thrill 0.5, terror 0.3, rapture 0.2 |
| wistfulness | nostalgia 0.6, tenderness 0.4 |
| triumph with shame | pride 0.6, shame 0.4 |
| anxious desire | sexual desire 0.6, anxiety 0.4 |

### 5.4 The profile's own affects as presets

The thirteen affects the profile supports are levels computed from the modules; each names a preset
in 5.3. Their palette weights `w_a = level_a² / Σ level²` (floor `calm` at 0.05) make the profile's
resting state, a cloud resolved by 5.2.

| Preset | Level | Status | Basis |
|---|---|---|---|
| pain (anguish) | `P` (section 4) | proposed | identity disturbance, affective instability, emptiness, network centrality, compensation, regression, polarity gap, face, stage spread |
| ecstasy | `0.30·turb + 0.25·vert + 0.20·des + 0.15·ec + 0.10·ds_high` (`ds_high` h+ 1, h 0.5) | proposed | borderline.md:29 storms "feverishly embraced"; :35 "the catastrophic feels enlivening"; pas.md:221 |
| terror | `0.25·dsm1 + 0.20·dsm9 + 0.20·st_anx + 0.15·st_ptsd + 0.10·f8 + 0.10·f15` | proposed | borderline.md:45, :56, :140-141, :192-193 |
| contentment | `settle` | proposed | section 4 |
| tension | `T` | sourced | pas.md:238 |
| anger | `A` | sourced | borderline.md:55, :68, :143 |
| emptiness | `0.5·dsm7 + 0.3·fullempty + 0.2·f5` | sourced | borderline.md:33, :54, :143 |
| longing | `0.40·dsm1 + 0.25·f15 + 0.20·soir_want + 0.15·f12` | proposed | borderline.md:45, :141-144 |
| shame | `0.6·nsc + 0.4·f2` | sourced | borderline.md:101-102, :140 |
| reverence | `high_stage · (1 − face_neg) · (1 − 0.5·A)` | proposed | anima-animus.md:95-96, :107-108 |
| sexual desire | `0.5·des + 0.3·att + 0.2·beh` | proposed | soi-r.md:11-13 |
| numbness | `0.7·max(dsm9, st_dis) + 0.3·screen` | sourced | borderline.md:34, :56 |
| calm | 0.05 | proposed | — |

### 5.5 Based on that person: expression parameters

The same emotion is expressed differently per person. Each profile yields these parameters, and
the input emotion is passed through them before its signature is generated.

**Baseline (resting mood).** `e0` = the resolved point of the profile's affect presets (5.4),
pulled 0.3·weight toward the centre of the top demeanour (6.1). With no input, `motion.emotion`
rests here.

**Reactivity.**

```
k      = clamp(0.5 + 0.4·I + 0.3·aff + 0.2·episodic − 0.3·screen, 0.2, 1.5) · (1 + 0.5·dsm6) · (1 − 0.6·max(dsm9, st_dis))
τ_up   = 0.3 + 2.0·(1 − I)·(1 − 0.5·vigour)       s, time to move toward an input
τ_down = 1.0 + 5·gyre + 2·(1 − damping)            s, time to return to e0 (positive states: × (1 − 0.6·dsm7))
```

**Range limits and leaks.** Gates `g` (multiplied) say how fully an emotion is reached; what is not
reached leaks.

| Gate | Applies to | Effect | Status, basis |
|---|---|---|---|
| E-I compensation | emotions on the primitive pole's side (E: focus > 0; I: focus < 0) | `g × (1 − 0.5·rep_ei)` | sourced relation: pas.md:28 compensation runs toward the opposite pole; :240 repression |
| R-F arousal ceiling | every emotion | `a ≤ a_max = 0.7 + 0.3·(rf_pole + 1)/2`; excess × 2 added to tremor | sourced: pas.md:22 narrow, insulated vs broad, sensitive reactivity |
| A-U display style | every emotion | `overt = clamp(0.3 + 0.4·(au_pole + 1)/2 + 0.3·mod_au − 0.5·screen − 0.3·comp_au)`: ≥ 0.6 overt (full amplitude); 0.3-0.6 masked (amplitude × (0.5 + 0.5·overt), shown under the mask shell); < 0.3 suppressed (amplitude × 0.3) | proposed; pas.md:23 role-playing adaptability; borderline.md:34 |
| QCAE warmth | focus > 0.4 and v > 0 (love, tenderness, compassion, adoration, romance, desire) | `g × (0.4 + 0.6·aff)`; the leak resolves as `interest` (approach and gaze kept, warmth lost) | sourced reading: OBJECTIVE:231 |
| QCAE flooding | focus > 0.4 and v < 0 | `k × (1 + 0.5·flood)`: the other's distress taken on as one's own | sourced reading: OBJECTIVE:235; borderline.md:172 |
| Negative face | focus > 0.4 and v > 0.3 | `d + 0.4·face_neg`, `approach + 0.3·face_neg`, `smooth − 0.3·face_neg`: love grips, desire seizes | sourced: anima-animus.md:115-117 |
| Splitting | |v| > 0.5 and focus > 0.3 | valence sign flips with hazard `0.05·dsm2` per s, for 2-6 s: adoration turns to loathing and back | sourced: borderline.md:46-47 |
| Emptiness | v > 0 | `τ_down × (1 − 0.6·dsm7)`; `hollow` shows while it fades | sourced: borderline.md:54 |
| Escalation | v < −0.3, d > 0.2, a > 0.5 | drifts toward `rage` at `0.1·dsm8` per s | sourced: borderline.md:55 |
| Turbulence | every emotion | `a + 0.2·turb` | sourced: borderline.md:29 |
| Social relatedness | every emotion | `gaze × (1 − 0.7·sr)`: felt fully, not aimed at the viewer | proposed |
| Language | every emotion | onset delayed `0.2-0.6·idiom` s, off the phrase | proposed |
| Breakthrough | `regress(t) > 0.6` | every gate set to 1 for the event | sourced: pas.md:29; OBJECTIVE:123-124 |

```
g        = product of the gates that apply
e        = e0 + k·g·(p − e0)                     (coordinates; then a clipped to a_max)
features = mix(f(e0), f(p), min(1, k·g)) for overridden features; generated at e for the rest
amp     ×= display factor (1, 0.5 + 0.5·overt, or 0.3)
leak     = 1 − min(1, g) · display factor
leak →     pressure input T + 0.3·leak; tremor + 0.2·leak; a ghost "unexpressed" with h = leak,
           showing the full, ungated signature of p at the back of the form (section 10)
```

What a person cannot show still shows: as pressure, as tremor, and at the back, as a hidden trait
emerging.

**Demeanour.** The demeanour blend (section 6) stays a person-level style: its tempo, amplitude and
approach multiply the emotion signature, and its path, posture and gaze habits shape every emotion
that passes through.

### 5.6 Worked examples: grief and desire, two people

Two contrasting profiles, computed with the formulas above.

- **Open:** PAS E with u compensation, F+, A+ with c modification; Digit Symbol h; QCAE affective
  0.8; screen 0.1; social relatedness 0.1; borderline values about 0.1; positive face. Baseline
  `e0 = (0.35, 0.30, 0.25)`. `k = 0.85`, `a_max = 1.0`, display overt, `τ_up` 1.3 s, `τ_down` 2.1 s.
- **Guarded:** PAS I+ under c+ (repressed E-I), R+, U with c compensation and u modification;
  Digit Symbol l; QCAE affective 0.25; screen 0.7; social relatedness 0.6; dsm2 0.7, dsm6 0.5,
  dsm7 0.6; widening gyre 0.6; negative face. Baseline `e0 = (−0.35, 0.45, −0.20)`. `k = 0.72`,
  `a_max = 0.7`, display suppressed, `τ_up` 1.1 s, `τ_down` 5.2 s.

| | Point (v, a, d) | gate | approach | expansion | heading | gaze | tempo | amp | tremor | smooth | leak |
|---|---|---|---|---|---|---|---|---|---|---|---|
| grief, Open | −0.71, 0.55, −0.56 | 1.00 | −0.73 | −0.60 | −0.64 | −0.34 | 1.11 | 0.78 | 0.62 | 0.62 | 0.00 |
| grief, Guarded | −0.55, 0.55, −0.38 | 0.50 | −0.52 | −0.43 | −0.44 | −0.15 | 1.10 | 0.24 | 0.70 | 0.66 | 0.85 |
| desire, Open | +0.53, 0.69, +0.29 | 0.83 | +0.74 | +0.42 | +0.35 | +0.64 | 1.26 | 1.11 | 0.25 | 0.72 | 0.17 |
| desire, Guarded | +0.03, 0.65, +0.16 | 0.55 | +0.48 | +0.03 | +0.01 | +0.15 | 1.21 | 0.30 | 0.55 | 0.44 | 0.83 |

Read as motion:

- **Grief, Open.** The form folds and sinks openly, turns partly from the viewer, shaking; the seam
  between forms strains wide. It is all on the surface and lifts again in about 2 s.
- **Grief, Guarded.** Almost nothing moves on the surface: amplitude a quarter of the Open one, a
  fine tremor, a slight lowering. The grief is at the back: a ghost carrying the full fold and sink
  of grief, and pressure building toward an implosion. It takes 5 s to fade.
- **Desire, Open.** Advances on the viewer, opening and rising, gaze held, quick and fluid.
- **Desire, Guarded.** Valence barely positive; it edges forward (the negative face adds grip:
  approach up, motion abrupt), gaze sliding past the viewer; most of the desire leaks to the back
  and into tremor. With dsm2 at 0.7 the state flips to loathing for a few seconds roughly every
  half minute.

### 5.7 Input interface: `motion.emotion`

`motion.emotion` accepts:

```json
"grief"
{"name": "grief", "intensity": 0.8}
[{"name": "joy", "w": 0.6}, {"name": "sadness", "w": 0.4}]
{"v": -0.5, "a": 0.7, "d": 0.2, "approach": 0.3}
```

with an envelope and a source:

```json
{"emotion": [{"name": "longing", "w": 0.7}, {"name": "dread", "w": 0.3}],
 "source": "ui | timeline | resting",
 "attack_s": 1.0, "hold_s": 6.0, "release_s": 3.0}
```

| Source | Comes from | Weight in the mix |
|---|---|---|
| `resting` | the profile's presets (5.4), always present | 1 − (sum of active weights), at least 0.1 |
| `timeline` | events on the scrubber: Sade Sati phases (`rising` dread 0.3 · env, `peak` despair 0.3 + dread 0.3 · env, `setting` relief 0.3 · env); a dasha boundary (surprise, hold 1 s); a new snapshot (the change in resting state, as `fermentatio` if Δv > 0, else `mortificatio`) | the event envelope |
| `ui` | the viewer picks an emotion or blend | 1 while held |

The active inputs are resolved (5.2), mixed by weight into one target `p`, and passed through the
person's expression (5.5). The result is written as `motion.emo.v`, `.a`, `.d`, `.approach`,
`.focus`, `.expansion`, `.heading`, `.gaze`, `.tremor`, `.tempo`, `.amp`, `.smooth`, `.spread`,
`.mode`, `.gate`, `.leak`, `.display`, and the top named neighbours as `motion.emo.nearest` (the
three vocabulary entries closest to the expressed point, for the explain view).

### 5.8 Combining with the rest of the motion

```
motion.tempo_mult       = motion.emo.tempo · demeanour_tempo · era_tempo
motion.amp_mult         = motion.emo.amp · demeanour_amp · era_amp
motion.approach         = clamp(0.6·motion.emo.approach + 0.4·demeanour_approach, −1, 1)
motion.heading          = motion.emo.heading − 0.5·gravity, around the elevation set by axis 24
motion.posture          = {expansion: motion.emo.expansion, heading: motion.heading} shaped by the top demeanour's posture
gaze shown              = axis gaze (axis 1) + 0.7·motion.emo.gaze, clamped
motion.affect_intensity = (|v| + a)/2 · (0.35 + 0.65·seam(t)) + spike(t)
```

`motion.affect` remains the profile's preset palette (5.4) as a weighted list, for the explain
view.

## 6. Demeanours: behaviour from combinations of flags

A demeanour fires when flags on several axes coincide. Conditions use:

- `hi(x) = smoothstep(0.55, 0.80, x)`, `lo(x) = 1 − smoothstep(0.20, 0.45, x)` on 0-1 values;
- `[key ∈ {…}]` = 1 when a PAS symbol or categorical value is in the set, else 0.

A rule's weight is the product of its terms. `motion.demeanour` is the list of rules with weight
above 0.05, normalised to sum to 1, top three kept. The dominant demeanour sets posture, path and
gaze; the blend of the top three sets `demeanour_tempo`, `demeanour_amp` and `demeanour_approach`,
which multiply with the emotion signature (section 5.8). All rules are `proposed`.

| # | Demeanour | Condition (weight = product) | Signature | Basis |
|---|---|---|---|---|
| 1 | sultry | `hi(des)·hi(att)·[pas.ei.primitive ∈ {I, I+}]·[pas.au.primitive ∈ {A, A+}]·[pas.ei.compensation ∈ {u, u+}]·lo(dsm8)` | tempo 0.7, amp 1.1; undulation × 1.6; gaze half-turned toward the viewer; approach +0.4 slow with pauses; long curving paths; posture open, arched; teasing partial reach 0.7 held 1-2 s then completed; `solutio` | Owner's example. High desire and attitude; inward, relaxed (uncompensated) E-I (pas.md:236-239); socially adaptive A (pas.md:23) |
| 2 | overtly sexually aggressive | `hi(beh)·hi(des)·[pas.ei.primitive ∈ {E, E+}]·[pas.au.primitive ∈ {U, U+}]·[pas.rf.primitive ∈ {R, R+}]·(0.5 + 0.5·max(hi(dsm4), hi(antag)))` | tempo 1.4, amp 1.3; straight paths at the viewer; approach +0.9; lunges × 2; squared stance; spikes point forward; no pauses; `calcinatio`, `projectio` | Owner's example. Behaviour and desire high; outward E, narrow R, few-role U (pas.md:21-23); impulsivity, antagonism |
| 3 | withdrawn | `[pas.ei.primitive ∈ {I, I+}]·hi(sr)·lo(beh)` | tempo 0.6, amp 0.5; approach −0.6; gaze −0.8; back three-quarters turned; stays far; dwell × 1.5 | Inward E-I; social relatedness score; low sociosexual behaviour |
| 4 | radiant | `hi(S)·[face = positive]·hi(stage_mean)·[pas.digit_symbol ∈ {m, h}]` | tempo 0.8, amp 1.1; heading up; open; approach +0.2; glow pulses on the breath; `coniunctio`, `coagulatio` | Security; positive face; developed figure; even functioning |
| 5 | predatory | `hi(cog)·lo(aff)·[pas.rf.primitive ∈ {R, R+}]·hi(antag)` | near-stillness with tracking × 1.5; slow orbit at mid distance; a lunge every 6-12 s; approach +0.6 in steps; amp 0.6 between strikes; `separatio` at duration × 0.5 | OBJECTIVE:231 cold signature; narrow focus R; antagonism |
| 6 | devotional | `hi(high_stage)·[face = positive]·lo(dsm8)` | tempo 0.5; elevation + 0.3; bowed then rising; gaze up; approach +0.2; `sublimatio` | Stages 3-4 (Mary, Sophia; word, meaning) |
| 7 | brittle | `[rep_max ≥ 0.62]·[pas.rf.compensation ∈ {c, c+}]·hi(dsm3)` | stiffness 1; amp 0.4; snaps rather than flows; fractures at any perturbation (fracture threshold − 0.2); tremor × 1.5; `separatio`, `mortificatio` | Repression (pas.md:240-241); rigid compensation; identity disturbance |
| 8 | playful | `[pas.digit_symbol ∈ {h, h+}]·[pas.au.primitive ∈ {A, A+}]·[pas.rf.primitive ∈ {F, F+}]·lo(b)` | tempo 1.3; bouncy; darting with quick reversals; approach oscillating ±0.5 at 0.5 Hz; `solve_et_coagula`, `distillatio` | High activity (pas.md:221); versatile A; flexible F; low coordinate |
| 9 | dissociated | `hi(max(dsm9, st_dis))` | tempo 0.9 with lag; lateral drift; layers out of phase; tracking × 0.2; approach 0; `sublimatio` | borderline.md:56, :192-193 |
| 10 | imperious | `hi(st_narc)·[pas.ei.primitive ∈ {E, E+}]·[pas.rf.primitive ∈ {R, R+}]·hi(cog)` | still, squared to the viewer; elevation + 0.2; slow and deliberate; never approaches (approach −0.1); display × 1.5; `projectio`, `coagulatio` | Narcissistic state; outward, rigid; high cognitive empathy |
| 11 | clinging | `hi(dsm1)·hi(f15)·hi(aff)` | follows the viewer: distance × 0.5, tracking × 1.3; approach +0.7; snap-back × 1.3; tempo 1.1 | borderline.md:45, :141 can't handle separation |
| 12 | tempestuous | `hi(turb)·hi(dsm6)·[pas.digit_symbol ∈ {l+, h+}]` | tempo 1.5, amp 1.6; transitions back to back (dwell × 0.5); storm-seeking × 1.5; fracture glows | borderline.md:29, :52-53; pas.md:225 episodic |
| 13 | austere | `lo(glob)·[pas.rf.primitive ∈ {R, R+}]·[pas.ei.primitive ∈ {I, I+}]·lo(b)` | minimal motion; vertical; symmetric; tempo 0.6; approach 0; mid-far distance | Low sociosexuality; inward, rigid; low coordinate |
| 14 | haunted | `hi(max(st_ptsd, cp_ad))` | glances back every 3-6 s; startle × 1.5; shadow trail strong (shadow `h` + 0.3); approach −0.5; irregular tempo | borderline.md:96-103, :192-193 |
| 15 | mercurial | `[pas.rf.primitive ∈ {F, F+}]·[pas.au.primitive ∈ {A, A+}]·hi(f1)·hi(cog)` | rapid form changes; role range 1; tracking high; transitions short (× 0.6); `solutio`, `projectio` | Flexible, versatile; sudden mood shifts; reads the viewer |
| 16 | daredevil | `hi(vert)·hi(dsm4)` | runs at the viewer then veers off at the last moment; teeter × 1.5; overshoot 1.3 | borderline.md:35, :49-50 |
| 17 | melancholic | `hi(st_dep)·[pas.ei.primitive ∈ {I, I+}]·[pas.digit_symbol ∈ {l, l+}]` | sinking; head bowed; tempo 0.5; sagging; `putrefactio` | borderline.md:192-193; pas.md:222 low Digit Symbol |
| 18 | tender | `hi(aff)·hi(prox)·lo(dsm8)·[face = positive]` | leans close; small, gentle gestures; approach +0.5 slow; mirrors the viewer softly (contagion × 1.3) | QCAE affective and proximal responsivity |
| 19 | feral | `[op_spread.stage.1 ≥ 0.5]·[face = negative]·hi(beh)` | crouched low; elevation 0; quick, sudden; lunges × 1.5 | anima-animus.md:93, :105, :115-117 (Eve, physical power; negative face) |
| 20 | oracular | `[op_spread.stage.4 ≥ 0.4]·[anima_animus.type.dominant ∈ {IN, EN}]` | still, floating high; slow rotation; eyes on the viewer; rare, deliberate gestures; `sublimatio` | anima-animus.md:96, :108 (Sophia, man of meaning); intuitive dominant |
| 21 | masked | `hi(screen)·[pas.au.compensation ∈ {c, c+}]·lo(aff)` | flat affect; mask shell rigid; fixed polite distance; syncopation × 0.3 (metronomic) | borderline.md:34 contractual false self; compensated A-U |
| 22 | wounded-seductive | `hi(merger)·hi(des)·hi(dsm2)` | approaches showing its fractures; offers then recoils (swing × 1.5); seam strain and seam glow at once | borderline.md:32 merger through affliction, :46-47 |

When no rule passes 0.05, `motion.demeanour` is `[{id: "unformed", weight: 1}]`: neutral signature,
which is also how a sparse profile looks before enough axes are measured.

### 6.1 Demeanours as regions of the emotion space

Each demeanour has a centre in the emotion space (5.1). The top demeanour pulls the resting point
`e0` toward its centre by 0.3 × its weight, so a sultry person rests nearer desire and a withdrawn
one nearer melancholy; its signature multipliers then shape every emotion the person shows.

| Demeanour | v | a | d | Nearest named emotions |
|---|---|---|---|---|
| sultry | 0.50 | 0.45 | 0.30 | sexual desire, romance |
| overtly sexually aggressive | 0.20 | 0.85 | 0.80 | sexual desire, aggressiveness, dominance |
| withdrawn | −0.30 | 0.15 | −0.40 | melancholy, loneliness |
| radiant | 0.80 | 0.50 | 0.40 | joy, optimism |
| predatory | 0.10 | 0.55 | 0.80 | dominance, schadenfreude |
| devotional | 0.70 | 0.35 | −0.40 | devotion, reverence |
| brittle | −0.40 | 0.65 | −0.50 | anxiety, tension |
| playful | 0.80 | 0.70 | 0.30 | amusement, delight |
| dissociated | −0.20 | 0.05 | −0.40 | numbness, emptiness |
| imperious | 0.30 | 0.40 | 0.95 | pride, hubris, contempt |
| clinging | −0.30 | 0.60 | −0.50 | longing, anxiety |
| tempestuous | −0.20 | 0.95 | 0.10 | thrill, outrage |
| austere | 0.10 | 0.10 | 0.40 | calmness, serenity |
| haunted | −0.60 | 0.60 | −0.60 | dread, fear |
| mercurial | 0.40 | 0.70 | 0.20 | curiosity, surprise |
| daredevil | 0.40 | 0.90 | 0.00 | thrill, excitement |
| melancholic | −0.50 | 0.15 | −0.40 | melancholy, sadness |
| tender | 0.70 | 0.25 | 0.10 | tenderness, compassion |
| feral | −0.10 | 0.85 | 0.40 | aggressiveness, craving |
| oracular | 0.40 | 0.20 | 0.30 | awe, serenity |
| masked | 0.00 | 0.20 | 0.30 | calm, cynicism |
| wounded-seductive | −0.10 | 0.60 | −0.20 | anxious desire, longing |

## 7. Emergence from undefined to defined

The avatar is never simply present: it condenses. `motion.definition` (0-1) is how far it has
come from haze to form on screen; `def_cap` (the clarity layer's fidelity value) is the ceiling.

| Definition | What is on screen |
|---|---|
| 0.00-0.25 | Point haze: scattered vertices jittering around the form's volume, no surface |
| 0.25-0.50 | Smeared silhouette: the outline as a persistent afterimage, trails long |
| 0.50-0.80 | Low-poly form: the surface closes with coarse facets, vertices snapping |
| 0.80-1.00 | Detail: facets refine, motion qualities show at full strength |

```
on start and on each new snapshot:  definition rises from 0 toward def_cap over 4 + 4·(1 − S) s (ease out)
during transit:                     target = def_cap · (1 − 0.5·seam(t)·(1 − settle))
after arrival:                      recovers toward def_cap with time constant 0.5 + 2·(1 − S) s
qualities:                          every axis quality, affect and demeanour amplitude × smoothstep(0.3, 0.8, definition)
ghosts:                             a ghost's own definition = def_cap · visibility^0.7
```

So the avatar first appears as a haze that already pulses, then a silhouette that already leans
toward or away from the viewer, then a form that behaves fully. Each attempt to change form loosens
it toward haze again; a secure soul stays defined through its transitions.

## 8. The state machine

Per frame: advance timeline inputs (section 11); recompute `stress`, `regress`, `S_eff`, `settle`;
update affect weights and demeanour blend (these move with time constant 2 s); advance the morph
phase; integrate pressure; compute pain/affect, rest, emergence, rhythm fields; write `motion.*`.
Randomness uses a noise source seeded by `hash(profile id, snapshot timestamp)` so the same profile
replays the same motion.

### 8.1 Morph phases

| Phase | What happens | Enters when | Leaves to |
|---|---|---|---|
| `materialise` | definition rises from 0 (section 7); no departures | start, new snapshot | `dwell` when definition ≥ 0.5·def_cap |
| `dwell` | Holds a form or partial form; breath, tremor, undulation, orbit run | arrival, snap-back done | `depart` with hazard `1 / dwell_s` per s |
| `depart` | Wind-up `0.15·τ` (× 2 under tension): swell for dissolve styles, contraction for tearing styles | departure drawn | `split` with `p_split`, else `transit` |
| `transit` | `blend` 0 → `reach` over `τ` with the style's easing; teeter holds at 0.4-0.6 | from `depart` | `snapback` with `p_fail` (at blend = `reach·U(0.3, 0.7)`), else `arrive` |
| `split` | Two partial forms offset by `split_offset`, held 1.5-4 s; the second is the other figure when `doubling = 1` | from `depart` | fuse by `coniunctio` if its score ≥ 0.5, else tear (one torn off, affect spike 0.4) |
| `snapback` | Reverse to origin over `0.25·τ`, elastic overshoot 1.15, affect spike 0.3 | transit failure | `collapse` if `P ≥ 0.6 − 0.3·fall_pull`, else `dwell` |
| `collapse` | Scale × 0.7, cracks, sinks 0.1 radius, inert 0.5-1.5 s, re-forms by `coagulatio`; affect spike 0.5 | from `snapback` | `dwell` |
| `arrive` | Lands at `blend = reach`; reach < 1 leaves a partial form with `seam = 4·reach·(1 − reach)` | transit or split | `dwell` |
| `settled` | Rests on `form.primary` (section 9) | `settle ≥ 0.5` while dwelling on the primary | `dwell` when `settle < 0.35` |

Overlays in every phase: flares (section 9.2), lunges, inferior lurches, retreats, breakthroughs
(section 10).

### 8.2 Fluctuation parameters

| Parameter | Formula |
|---|---|
| `motion.dwell_s` | `max(0.8, 6 · (1 − 0.8·dsm6) · sqrt(w_f / w_primary) · (1 + 4·settle) · lord_dwell / tempo_mult)` |
| candidates | the top `ceil(role_range · N)` attempts by weight |
| next form | draw f ≠ current with p ∝ `w_f^γ · track_bonus(f) · (1 + 2·storm_seek·track_distance(f))`; `γ = motion.focus_gamma = 1 + 3·settle + 2·repetition` |
| `motion.transition_s` (τ) | `(3.8 − 2.4·vigour) · style.duration_mult · (1 + 0.5·settle) / tempo_mult` |
| `motion.reach` | `clamp(0.85 + 0.15·w_rel − 0.75·dsm3 − 0.15·emptiness + 0.2·settle·[target = primary], 0.2, 1)` |
| `motion.p_fail` | `clamp(0.7·dsm1 + 0.2·regress + 0.2·terror − 0.6·settle, 0, 0.85)` |
| `motion.p_split` | `clamp((0.6·dsm2 + 0.4·doubling) · (1 − settle), 0, 0.8)` |
| `motion.split_offset` | `0.15 + 0.30·max(dsm2, doubling)` of radius |
| `motion.style` | operation drawn by softmax (temperature 0.12) over style scores (8.3); kept from the last transition with probability `0.6·repetition` |
| `motion.velocity` | per-frame speed of the surface centroid, normalised by radius per second |

`track_bonus(f) = 1 + 1.5·[f adjacent to form.track.position on form.track]·(1 + [step agrees with motion.track_direction])`.

### 8.3 Transition styles: the alchemical operations

| Operation | Score | Base look | Lexicon binding used |
|---|---|---|---|
| `solutio` | `0.15 + 0.35·reg + 0.35·gyre + 0.30·ec` | surface liquefies and flows into the next form; duration × 1.3 | `solutio` ← regression, Widening gyre, emotion contagion |
| `calcinatio` | `0.6·dsm8 + 0.4·antag` | old form flares, dries to ash, flakes off; duration × 0.6 | `calcinatio` ← dsm.8, Antagonism |
| `separatio` | `0.6·dsm2 + 0.4·div` | cut along a plane, halves pull apart; duration × 0.5 | `separatio` ← dsm.2, divergent |
| `coniunctio` | `0.5·(1 − gap) + 0.5·merger` | two partial forms interpenetrate and fuse; pulses lock into phase | `coniunctio` ← gap small, Merger through affliction |
| `coagulatio` | `0.5·settle + 0.3·(1 − dsm3) + 0.2·comp_tension` | thickens and sets into the target; duration × 1.2 | `coagulatio` ← compensation present, dsm.3 low |
| `mortificatio` | `0.5·dsm5 + 0.3·catas + 0.2·ss_peak` | halts, dries, cracks, falls inert | `mortificatio` ← dsm.5, Catastrophe affinity, Sade Sati peak |
| `putrefactio` | `0.5·st_dep + 0.5·ss_peak` | sags, softens, darkens; duration × 1.8 | `putrefactio` ← Sade Sati peak; `nigredo` ← depressive |
| `sublimatio` | `0.6·dsm9 + 0.4·st_dis` | outer layer vaporises, rises, condenses above as the new form | `sublimatio` ← dsm.9 |
| `solve_et_coagula` | `0.5·retreat + 0.5·f1` | opens and closes two or three times before committing | `solve_et_coagula` ← Retreat and return, Sudden mood shifts |
| `circulatio` | `0.6·gyre + 0.4·ci` | rotates through several track steps and returns near the start | proposed |
| `distillatio` | `0.8·(1 − I)·(1 − settle)` | repeated short approaches, reach + 0.15 per pass, up to 3 | proposed |
| `fermentatio` | `clamp(5·Δstage_mean) + 0.3·(1 − face_neg)·stage_mean` | swells from inside, bubbling, rises | `individuation` ← spread moving upward across observations |
| `projectio` | forced at a dasha boundary | single decisive stroke, surface changes in one beat | proposed |
| `fmab_human_transmutation` | replaces `snapback` when the attempt fails and `P ≥ 0.6` | tears inward, dark hands pulling it apart, then stops; into `collapse` | proposed |

The emotion signature (5.1) re-reads each base look: tempo and amplitude scale it, approach and
gaze orient it, expansion and heading set its posture, and the seam takes the emotion's look.

## 9. Contentment, tension and anger

### 9.1 Contentment when secure

As `settle` rises the soul returns to `form.primary` and stays (dwell × (1 + 4·settle), γ up to 4),
with brief excursions (reach 0.2-0.35) that return, so the other forms are still faintly seen; it
arrives by `coagulatio` with reach near 1; and:

```
motion.breath_amp       = 0.015 · (0.5 + 0.5·settle)  of radius
motion.breath_period_s  = 4 · 60 / motion.pulse_bpm
motion.vessel_closure   = settle            (1 = envelope sealed and round, the vas_hermeticum)
motion.sheen_stability  = 0.3 + 0.7·settle
motion.tremor_amp      ×= (1 − 0.8·settle)
```

### 9.2 Tension and anger

```
d pressure / dt          = 0.25·T·(1 + gravity) − 0.08·pressure·(1 + 2·S)
motion.flare_threshold   = 0.75 − 0.45·A
on flare:                  pressure ← 0.3·pressure; flare_env ← 1, decaying with time constant 0.8 s / damping
motion.flare_kind        = outward if A ≥ 0.35, else inward (implosion by 0.15 radius)
motion.contraction       = 0.04·T + 0.10·min(pressure, 1)·(1 − 0.5·A)
motion.spike_amp         = (0.5·dsm8 + 0.5·A) · (0.05 + 0.25·flare_env)   of radius
motion.spike_count       = round(6 + 18·A); share self_turn of them point inward
motion.heat              = clamp(0.6·A + 0.3·pressure + 0.5·flare_env)
```

Steady pressure is `3.125·T·(1 + gravity) / (1 + 2·S)`. Simulated at 60 fps: T 0.5, S 0.2, A 0.35
flares about every 5 s; the same with A 0 implodes about every 8 s; T 0.2, S 0.7 never flares.

### 9.3 Pain geometry

```
seam(t)            = 4·blend·(1 − blend) in transit; 1 in split; 4·reach·(1 − reach) in a short dwell; 0 on a full form
motion.fracture    = smoothstep(0.45, 0.90, w_pain·P·(0.35 + 0.65·seam) + spike)
motion.tremor_amp  = (0.002 + 0.03·max(affect_intensity, motion.emo.tremor)) · (1 − 0.8·settle)
motion.tremor_hz   = 3 + 9·affect_intensity + 4·A
motion.collapse_depth = 0.3 · (1 + P) while collapsed
```

## 10. Hidden traits emerging

| Source | `h` | `θ` | Where and how it shows | Status, basis |
|---|---|---|---|---|
| PAS primitive under suppressed compensation | `rep_d` when suppressed | 0.20 | Presses from just inside the surface as a relief of the primitive-pole form; depth 0.15 | proposed; OBJECTIVE:63-64 |
| PAS primitive under repressed compensation | `rep_d` when repressed | 0.50 | Dark core seen through fractures; when `regress > 0.6` it breaks through: the surface peels and the primitive form stands 0.5-2 s | sourced; pas.md:29, :240-241; OBJECTIVE:123-124 |
| Inferior function | `1 − inf_dev` | 0.30 | On the far side; turns into view in rotating transitions | proposed; anima-animus.md:153-156 |
| Operative figure | `1 − stage_mean` | 0.25 | Shapes the in-between partial forms; visibility × seam | proposed; anima-animus.md:19-21 |
| Divergent figure | `0.8·div` | 0.25 | The second partial form in a split | proposed; lexicon `separatio`, `syzygy` |
| Shadow | `max(face_neg, gap)` | 0.35 | Dark copy trailing the motion by 0.25-0.6 s, off the beat | proposed; lexicon `shadow` binding and rhythm "trailing, offbeat" |
| Self / observer gap | `gap` | 0.15 | Back shows the observer's form (`back_divergence`) | sourced; anima-animus.md:129-131 |
| Dissociation | `max(dsm9, st_dis)` | 0.40 | Outer layer floats off, out of phase (`detach`) | sourced; lexicon `sublimatio` ← dsm.9 |
| Unexpressed emotion | `motion.emo.leak` | 0.10 | The full, ungated signature of the current emotion plays on the back of the form | proposed; section 5.5 |

```
E_drive(t)       = clamp(0.35·stress + 0.25·regress + 0.20·seam + 0.20·timeline_emerge)
v_i(t)           = clamp(h_i · smoothstep(θ_i, θ_i + 0.3, E_drive) + 0.4·h_i·seam)
motion.emergence = max_i v_i
motion.ghosts    = [{source, form, visibility, depth, place, definition}] for v_i > 0.05
```

## 11. Time scales

### 11.1 On screen

Per frame: tremor, flicker, pulse, breath, undulation, blend, pressure, flare envelope, ghosts,
definition. Per event (0.5-6 s): departures, transits, splits, snap-backs, collapses, flares,
lunges, lurches, breakthroughs. Per 10-20 s: retreats, fill cycles. Snapshot drivers, affect weights
and demeanour weights reach new values with time constant 2 s.

### 11.2 The soul's rise

Tap the soul and it rises. Tap beside it and it goes back. The code is
`modules/visualizer/renderer/tree.js`. The look is in `style.md` 8a and 8b.

| State | What happens |
|---|---|
| idle | The soul as it always is. |
| rising, 2.6 s | It lifts off the plinth and turns to face you. Its arms go out. The circle lights round its feet. The spheres come forward last. The camera draws back to hold it all. |
| open | It stays up, breathing. The spheres, the paths and the figures can be tapped. |
| returning, 1.5 s | The same movement backwards. |

- A tap during the rise turns it round from where it is. It never jumps.
- The parts overlap: the lift ends at about half way, the arms at two thirds, the circle and the
  spheres at the end. All the spheres light together.
- The arms swing from where they hang to just above the shoulders. Sleeves fall open from the
  wrists.
- A soul that is still a blob or a solid has no arms of its own. It draws in a little and puts out
  two arms of light.
- A melting soul gathers itself as it rises.
- With reduced motion nothing moves. The old picture fades into the new one in 0.6 s.
- It works while the soul is paused.

### 11.3 Along the timeline scrubber

Profile values at date `t` are interpolated linearly between observations; categoricals switch at
the midpoint with a forced transition and a fresh `materialise` from definition 0.6·def_cap.

| Timeline input | Motion effect |
|---|---|
| Sade Sati `rising (12th)` | `motion.gravity = 0.10·env`; track direction −1 (toward nigredo) |
| Sade Sati `peak (1st)` | `motion.gravity = 0.20·env`; `ss_peak = 1` |
| Sade Sati `setting (2nd)` | `motion.gravity = 0.05·env`; track direction +1 (toward albedo); `solutio` duration × 1.3 |
| Dhaiya (4th or 8th) | `motion.gravity = 0.08·env` |
| `env` | `sin(π · progress)` over the `saturn_transits` segment containing `t` |
| Antardasha boundary | ±14 days: hazard × 1.5; `motion.period_boundary = 1 − |days| / 14`; forced `projectio` at the boundary |
| Pratyantardasha boundary | ±3 days: hazard × 1.2; forced `projectio` at reach 0.5 |
| Successive observations | `motion.track_direction = sign(Δstage_mean − ΔP)` when the magnitude exceeds 0.05, else 0; Δstage_mean drives `fermentatio` |

Era gait by Mahadasha lord (`motion.era_gait`; multiplies with `tempo_mult` and `amp_mult`):

| Lord | tempo | amp | lord_dwell | Character |
|---|---|---|---|---|
| Saturn | 0.8 | 0.8 | 1.3 | heavy, deliberate |
| Mars | 1.2 | 1.2 | 0.9 | sharp, forward |
| Moon | 1.0 | 1.1 | 0.8 | ebbing and flowing |
| Rahu | 1.1 | 1.1 | 1.0 | restless; `timeline_emerge` + 0.15 |
| Ketu | 0.9 | 0.8 | 1.0 | detached; `detach` + 0.15 |
| Sun | 1.0 | 1.1 | 1.1 | upright, centred |
| Jupiter | 0.9 | 1.2 | 1.1 | expansive, slow |
| Venus | 0.9 | 1.1 | 1.0 | graceful; undulation + 0.15 |
| Mercury | 1.2 | 0.9 | 0.9 | quick, darting |

`timeline_emerge = 0.5·gravity + Rahu offset`.

## 12. Rhythm

OBJECTIVE:259 assigns rhythm to the SOI-R facets and the borderline coordinate. In this design the
global SOI-R score sets the tempo (axis 14), the coordinate sets grid instability (axis 28), and the
three facets set advance, openness and undulation, which ride on the pulse.

| Parameter | Formula |
|---|---|
| `motion.pulse_bpm` | `(44 + 52·glob) · tempo_mult · demeanour_tempo · era_tempo`, held within 36-140 |
| `motion.syncopation` | `b` (share of beats displaced by a half step) |
| `motion.jitter` | `0.03 + 0.30·b` (fraction of a beat) |
| `motion.accent` | `0.25 + 0.75·vigour` (scale kick `0.01·accent` on the downbeat) |
| `motion.pulse_phase` | integrates `pulse_bpm / 60` per s with syncopation and jitter applied |
| `motion.breath_period_s` | `4 · 60 / pulse_bpm` |

## 13. Mapping table

Axis flags are listed in section 3 (47 rows, one quality each) and demeanours in section 6. The
composite mappings:

| Profile key | Scene parameter | Rule / formula | Status | Basis |
|---|---|---|---|---|
| `borderline.coordinate`, `dsm.6`, `dsm.3`, `features.1/4/7`, `pas.digit_symbol`, regression, `bollas.retreat_and_return` | `motion.instability` | section 4 | proposed | borderline.md:48, :52-53, :139-144; pas.md:225 |
| `dsm.3`, `dsm.6`, `dsm.7`, coordinate, `features.1/4/5/12`, compensation, regression, `polarity.gap`, face, stage spread, `cptsd.negative_self_concept` | `motion.pain` | section 4 | proposed | borderline.md:48-54, :101-102, :125-133; pas.md:238; anima-animus.md:111-117, :129-131 |
| compensation, repression, `ampd.negative_affectivity`, `dsm.1`, `features.18`, `bollas.screen_objects_and_the_contractual_false_self`, `soir.behavior − soir.desire` | `motion.tension` | section 4 | proposed | pas.md:238-241; borderline.md:34, :45, :68, :144, :169 |
| `dsm.8`, `ampd.antagonism`, `features.10`, `qcae.cognitive − qcae.affective` | `motion.anger` | section 4 | proposed | borderline.md:55, :68, :143; OBJECTIVE:231 |
| all drivers and ground terms | `motion.security` | `(1 − R)·(0.5 + 0.5·G)` | proposed | pas.md:236-237 uncompensated = relaxed |
| per section 5.4 | `motion.affect` (profile presets) and the resting point `e0` | `w_a = level_a² / Σ level²`; resolved by 5.2 | proposed | section 5.4 |
| `motion.emotion` input (UI, timeline, resting) | `motion.emo.*` | sections 5.1-5.7 | proposed | Mehrabian & Russell (1974); Russell (1980); Plutchik (1980, 2001); Cowen & Keltner (2017) |
| PAS E-I compensation, R-F primitive, A-U levels; QCAE affective, flood; face; dsm2, dsm6, dsm7, dsm8, dsm9; turbulence; widening gyre; RAADS-R social relatedness, language; Digit Symbol | person expression `k`, `τ_up`, `τ_down`, gates, `a_max`, display style, leak | section 5.5 | sourced / proposed per gate | section 5.5 |
| per section 6 | `motion.demeanour` | products of `hi`, `lo` and symbol terms | proposed | section 6 |
| `pas.<d>.primitive` × `.compensation` | `motion.ghosts` (PAS) | `rep_d`, thresholds 0.30 / 0.62 | sourced relation | pas.md:240-241 |
| `type.inferior`, `figure.*`, face, gap, `dsm.9`, `states.dissociative` | `motion.ghosts` (others) | section 10 | as in section 10 | section 10 |
| style scores | `motion.style` | section 8.3 | as in 8.3 | lexicon bindings |
| clarity layer fidelity | `motion.definition` ceiling | section 7 | proposed | OBJECTIVE:261 clarity ← fidelity |
| successive observations | `motion.track_direction`, `fermentatio` | section 11.2 | proposed | lexicon `individuation`, `transmutation` |

## 14. Worked profiles

Computed from the formulas above (every borderline value set to `b`, so the borderline-fed presets
tie; SOI-R at 0.5; QCAE and RAADS-R absent, so no demeanour fires and the demeanour multipliers are
1). The resting point `e0` is the resolved cloud of the profile's presets; `σv` is its valence
spread.

| Profile | I | P | T | A | S | Top presets | e0 (v, a, d) | σv, mode | tempo × | approach | dwell | τ | reach | p_fail | bpm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Settled: b 0.1; PAS u / u / u+ compensation; Digit Symbol m; positive face; stage mean 0.68 | 0.10 | 0.14 | 0.10 | 0.09 | 0.83 | contentment 0.51, reverence 0.30, desire 0.13 | 0.56, 0.31, 0.08 | 0.26, blend | 0.85 | +0.21 | 33 s | 3.1 s | 1.00 | 0.00 | 59 |
| Mid: b 0.4; c / c / u; Digit Symbol h; face unknown; gap 0.3 | 0.38 | 0.43 | 0.39 | 0.34 | 0.46 | desire 0.15, ecstasy 0.12, pain 0.11 | −0.17, 0.60, −0.22 | 0.63, oscillate | 1.16 | −0.06 | 3.5 s | 1.7 s | 0.64 | 0.38 | 81 |
| Storm: b 0.8; E+ / R+ primitives under c+; Digit Symbol h+; negative face; divergent; gap 0.6 | 0.82 | 0.81 | 0.79 | 0.68 | 0.12 | pain, terror, emptiness 0.12 each | −0.33, 0.56, −0.31 | 0.55, oscillate | 1.12 | −0.16 | 1.9 s | 1.4 s | 0.28 | 0.85 | 78 |

The settled soul rests in one warm, slow state. The mid and storm souls rest in mixed clouds: from
breath to breath they alternate between desire and pain, ecstasy and terror, so the resting state
is already a fluctuation.

The settled profile with soir.desire and attitude at 0.8, PAS I under u compensation and A
primitive fires `sultry` at weight 1.0: the resting point moves toward (0.50, 0.45, 0.30) and the
avatar sways slowly toward the viewer. The same SOI-R with E+, U and R primitives and dsm.4 at 0.8
fires `overtly sexually aggressive` instead: the resting point moves toward (0.20, 0.85, 0.80) and
it advances straight at the viewer with lunges. Section 5.6 shows one emotion through two people.
