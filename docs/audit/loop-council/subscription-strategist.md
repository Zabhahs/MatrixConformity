# Loop council: subscription and tiering strategist

Position paper for the council the owner convened on 2026-12-12 to design the ideal user loop
(`docs/VISION.md`, second statement). The other two seats are the retention and core-loop designer
and the conversational-companion product lead. Their papers were written in parallel and were not
seen. The reconciled ruling will be `resolution.md` in this directory.

**Inputs read:** `CLAUDE.md`; `docs/VISION.md`; `TODO.md` §2, §5, §7; `docs/OBJECTIVE.md`;
`docs/research/daily-practice/progression.md`; `docs/research/daily-practice/ux-audit.md` §3;
`docs/modules/insights.md` (§7, §10, §11); `docs/modules/writeup.md`;
`docs/audit/architecture-council/resolution.md` (the Hod analyser); `modules/structure/tree.json`
(`ruling.namespace_stations`).

**How to read the numbers.** Every number below is marked as one of three kinds:

- **[repo]** read from this repository, with the file named;
- **[sourced]** an outside fact, with its source and the date of that source;
- **[judgement]** my own estimate or recommendation as a monetization strategist.

Where a store or a law requires something, it is reported in §5 as an outside fact. Nothing in this
paper proposes a rule, guardrail or disclaimer for the product itself (`CLAUDE.md`).

---

## 0. The position in one paragraph

Everything the owner described as the daily loop is free, always, for everyone: the login, the
daily horoscope with its synchronicity, the first hand of seven cards and both extra hands, the soul
render, tapping the soul, every sphere of the Tree with what its own instrument has revealed, the
anima/animus figure, the Homunculus as a presence and a guide, and the journal as a place to write.
The owner's thesis is that engagement builds the soul. If engagement is sold, the thesis breaks.
What is sold is **depth across the tree and depth over time**: the paths between the spheres (the
cross-module readings), the synthesis at the centre, the Homunculus's memory and his sight across
the whole profile, the reading of what the journal actually says, and the soul's history. The short
form, which is also how the offer is presented inside the product: **the sefirot are yours; the
paths are the Work.** Launch with one paid tier and design a second, opened once real Homunculus
usage is known. Sell nothing in the daily loop: not hands, not streak repairs, not clarity.

---

## 1. The owner's loop, step by step, and where value is free and where paid begins

The owner's loop (`docs/VISION.md`, second statement), with what the repository can produce at each
step today, and my placement.

| # | Step (owner's words) | What the repo produces | Free or paid | Why |
|---|---|---|---|---|
| 1 | Login | Google, Apple, guest sign-in [repo: `TODO.md` §2, `progression.md` §1.7] | Free | A gate before value loses the user. |
| 2 | "a daily horoscope based on astrological data + your personality data to date (cross referenced for relevant synchronicities)" | The Babylonian sky of the day and the Jyotish card: running Mahadasha, Antardasha, Pratyantardasha with exact dates, Sade Sati phase, the 11 timing insights [repo: `progression.md` §4.1-4.2]; the personality side from fired insights [repo: `insights.md` §7] | **Free**, including one synchronicity line a day | This is the reason to open the app each morning. The daily card is the habit's anchor and the product's best advertisement. A paid user gets the *reason* behind the synchronicity from the Homunculus (step 7). |
| 3 | "answer 7 questions presented as tarot cards where you can swipe left or right" | One hand = 7 items of the ~382-item battery [repo: `progression.md` §1.1] | Free | Answers are the raw material every paid feature is made from. Charging for them would be charging users to give the product its data. |
| 4 | "pull extra hands of 7 cards as you wish, up 2 extra hands a day" | Up to 21 items a day | Free, same cap for every tier | §3. |
| 5 | "you'll see the soul render" | The scene, its six emergence stages (membrane, struggle, melt, shake_off, figure, manifest) driven by clarity [repo: `progression.md` §1.3 item 5] | Free | The soul is the reward for the day's work. A reward behind a paywall is no longer a reward for work. |
| 6 | "clickable anima/animus to access that information" | Stage, polarity, type and routing; the AA-* insights [repo: `insights.md` §11.1, 15 rules] | Free | It is one module's reading of the user's own answers (§2.1 principle). |
| 7 | "the UI available to guide you to your insights or to converse with the Homunculus" | Insights in five groups [repo: `insights.md` §7]; the Homunculus is not built [repo: `TODO.md` §7] | Guide free; conversation partly free; **memory and cross-sight paid** | §2.2 (b). |
| 8 | "If you tap the soul it should rise … the tree of life spheres take prominence - you can click them and see what has been revealed at each sefirot" | Each module sits at a station [repo: `tree.json`]: Keter subject, Chokhmah Jyotish and Babylonian, Binah PAS, Da'at consistency and clarity, Chesed QCAE, Gevurah RAADS-R, Tiferet Borderline, Netzach SOI-R, Hod journal and chat intake, Yesod Anima/Animus, Malkhut insights, write-up and scene | **Every sphere opens free**, with every single-module reading of its own instrument. **The paths between spheres are paid**, as is Da'at's reading of contradictions | §2.1. This is where paid begins. |
| 9 | Chakras mirror (to do) | Not built [repo: `TODO.md` §7] | Paid when built | A second lens on the same data is depth, not engagement. |
| 10 | "They can journal in app or import daily journals kept in the notes app" | Journal intake exists; writing rules on volume and rhythm fire today; content analysis is blocked until the Hod analyser is built [repo: `TODO.md` §5, §6; `insights.md` §11.1 `writing.json`] | **Writing and import free; the reading of content paid** | Writing is engagement and builds the soul (journal coverage feeds fidelity, `progression.md` §7 phase 6). Reading the content costs model calls and is depth. |

**Where the paid tiers begin, and why there.** They begin at the first moment the user wants to know
*how two things they have already seen relate*. In this product that moment has a physical form: a
path lighting between two spheres. It appears only after two instruments are complete, so it comes
after the user has had days of free value and has given the product enough data for the paid reading
to be good. That ordering (value first, data second, offer third) is what makes a freemium astrology
product convert without resentment, and it is the only ordering consistent with the owner's words
"positive reinforcement".

**When the first path can light.** [repo + judgement] Cross-module rules need both instruments
complete. QCAE (31 items) with PASQ (70 items) carries five cross rules; QCAE with RAADS-R (31 + 80)
carries five [repo: `insights.md` §11.1 "By pair"]. At one hand a day (7 items) QCAE + PASQ takes
about 15 days; at three hands a day, about 5. SOI-R with QCAE (9 + 31 items) carries one rule and
could complete in about 6 days at one hand. A rule fires only when its condition holds, so "complete"
is necessary, not sufficient. My recommendation to the progression design: order the first
instruments so that at least one path with several rules can light inside the first week for a
user who pulls all three hands, and inside the first three weeks for a user who pulls one. That is
the conversion window. These counts assume one card is one item; how a binary swipe carries the
battery's 4- to 9-point scales belongs to the other seats, but it changes these numbers.

---

## 2. Tier design

### 2.1 The principle that decides every line

**A reading of one instrument, made from the user's own answers, is never behind a price.** A reading
that *relates* instruments, *remembers* across time, or *reads the user's writing* is the paid layer.

This principle does four things. It keeps the free product complete and honest, which the App Store
requires of an astrology app before it will list it at all (§5.4). It keeps sensitive single-module
findings (the Borderline readings at Tiferet, including the self-harm flag the owner placed in the
analysis, `TODO.md` §2) out of any sales funnel, which is a matter of trust and of refunds, not a rule
I am adding. It matches cost: single-module insights are deterministic rule output and cost nothing to
serve, while the paid layer is where model calls and long context live. And it gives the paid layer a
shape the user can see in the world: lines between spheres they already know.

### 2.2 Tiers

**Recommendation: three tiers designed, two launched.** Free and one paid tier at launch; the second
paid tier designed now and opened once the distribution of Homunculus use among paying users is known
(§6). Names are proposals in the product's own vocabulary; the owner may prefer others.

| | **Prima Materia** (free) | **Athanor** (paid, launch) | **Opus** (paid, later) |
|---|---|---|---|
| Daily horoscope (Babylonian + Jyotish card, timing insights) | Full | Full | Full |
| Synchronicity line | One a day, the top-ranked | All that fire, with the Homunculus able to explain each | Same, plus the Homunculus writes to you when a period changes or a synchronicity appears |
| Hands of 7 cards | 1 + 2 extra a day | Same | Same |
| Soul render, emergence stages, tap the soul, armillary | Full | Full | Full |
| **(a) Depth of analysis** | | | |
| Spheres (single-module insights at each station) | All, in full: PAS 29, QCAE 18, RAADS-R 9, SOI-R 10, Anima/Animus 15, Borderline 33, Jyotish 12, Babylonian 9 rules [repo: `insights.md` §11.1] | All | All |
| `next_step` group (what to take or retake next) | Full | Full | Full |
| The paths (cross-module insights) | The path is visible and named once it can light; its reading is closed. One path's reading given free, once (§4.2) | **All 31 cross-module readings** [repo: `insights.md` §11.1: `cross.json` 30 + X-JOURNAL-BEFORE-SADE-SATI] | All |
| Da'at: "where your answers disagreed" | Closed | Open [repo: write-up section 10, `consistency.json`] | Open |
| Write-up | Its per-module paragraphs appear inside each sphere | **The whole write-up**: the synthesis (section 1), what the insights point to (12), where your answers disagreed (10), changes since the last take (13), HTML export [repo: `writeup.md` §2] | Same, plus a yearly bound reading (the year's periods, the soul's changes, the journal's arc) |
| The soul's history | Today's soul | Timeline scrubber of how the soul evolved; before and after views [repo: `OBJECTIVE.md` §4 output modes] | Same |
| Chakras mirror (when built) | Closed | Open | Open |
| **(b) The Homunculus** | | | |
| Presence | In the flask on every screen; explains the interface (the helper of `TODO.md` §7); speaks the day's line | Same | Same |
| Conversation | Short daily conversation about what is on screen, on a light model | Daily conversation without a visible counter, under a fair-use ceiling [judgement: about 40 replies a day]; replies routed to a stronger model when the question needs it | High ceiling; "deep sessions" on the strongest model; he may write first |
| What he knows | Today's screen and a summary of the single-module readings | The whole profile, including the paths and Da'at | Same |
| Memory | Today only | 90 days of conversation and journal [judgement] | All of it |
| **(c) Journal analysis** | | | |
| Write in app, import from Notes | Free | Free | Free |
| Volume and rhythm readings (writing rules that fire today) | Free [repo: `writing.json`] | Free | Free |
| Content reading (the Hod analyser, `journal.content.*`, when built) | One sample reading after the first week of writing | A weekly reading of the week's entries; journal findings joined to the profile and the sky | Every entry read the next morning; the journal's long arc |
| **(d) Everything else** | | | |
| Verified birth time and the "what changed" diff | Free | Free | Free |
| Retake courses | Free | Free | Free |
| JSON export with scores [repo: `TODO.md` §2] | Free | Free | Free |
| Streak, grace day | Free; nothing to buy | Same | Same |

**What a free user always keeps:** the entire daily loop, every sphere's own reading, the horoscope,
the soul and its stages, the Homunculus as a guide who speaks every day, the journal as a place to
write and import, retakes, verified-time recalculation, and their own data in full. A lapsed
subscriber keeps all of this, and everything they unlocked stays computed: if they return, the paths
light again at once. Nothing they built is taken away.

### 2.3 Why two paid tiers, and why not at launch

The product spans two categories that the market prices differently. Astrology and self-knowledge
apps cluster around **$9 to $12 a month**; companion apps with heavy conversation cluster around
**$20 a month** (§2.4). Conversation is also the only feature whose cost grows with use (§2.5). A
single tier priced for astrology would lose money on the heaviest talkers; a single tier priced for
companionship would price out the astrology audience. Two paid tiers let each pay for what they
use. But the size of the heavy-talker group is unknown until the Homunculus exists, so the second tier
should open on evidence: when the top tenth of Athanor users by Homunculus cost exceed the cost
envelope in §2.5 for two consecutive months [judgement].

### 2.4 Prices and billing periods

**Recommendation [judgement]:**

| Tier | Monthly | Annual | Trial |
|---|---|---|---|
| Athanor | **$9.99** | **$69.99** (about 42% below twelve months) | 14 days, annual plan, started by the user from an in-world moment (§4) |
| Opus | **$19.99** | **$129.99** | None at first; upgrade from Athanor with the remaining time credited (both stores support upgrades within a subscription group) |

No weekly plans. No lifetime plan at launch (the Homunculus has a running cost for life). No
consumable currency, no tokens, no pay-per-question.

**Evidence [sourced; all found by web search on 2026-12-12, prices vary by country and date, and the
listings should be checked before final pricing]:**

| Product | Prices found | Source |
|---|---|---|
| CHANI (astrology guide) | $11.99/month, $107.99/year (US App Store listing; earlier listing $15.99 / $134.99) | App Store listing and price trackers |
| Co-Star | Pro-Star $8.99/month; "5 Questions" $2.99; "Your Year Ahead" $11.99 | App Store listing |
| The Pattern | "Go Deeper" quarterly $20.99-$29.99, annual $59.99; "Go Deeper+" annual $83.99 | App Store listings; Adapty paywall library (Sept 2024) |
| Replika (companion) | Pro $19.99/month, $69.99/year; lifetime $299.99 in some regions | third-party pricing guides, 2026 |
| Character.AI | c.ai+ $9.99/month, $94.99/year; regional range about $3.56 to $13.60 a month; c.ai lite $4.99 | third-party pricing guides citing Character.AI, 2026 |
| Duolingo Super, Headspace, Calm | about $12.99/month for Duolingo Super; $69.99/year for Headspace and Calm | **from memory, not re-verified** |

Reasoning:

- **$9.99 monthly** sits between Co-Star's $8.99 and CHANI's $11.99, which is where a depth layer on
  top of a full free product belongs. It is below the companion price because the Athanor
  Homunculus is a reader of your tree, not a companion product priced on attachment.
- **$69.99 annual** matches the most common annual anchor in self-knowledge and wellness (Headspace,
  Calm, Replika Pro). Annual plans should be the default in the offer: the product's value compounds
  over weeks (the soul sharpens, retakes unlock at 14, 30 and 180 days [repo: `progression.md` §3.3]),
  and a monthly subscriber may leave before the first retake shows them change.
- **$19.99 Opus** is the companion-category price, for the heaviest Homunculus users.
- **Regional prices.** Use each store's local price points, set lower than straight conversion in
  lower-income markets. India matters in particular because Jyotish has its largest audience there;
  test a substantially lower Indian price [judgement]. Character.AI's own range ($3.56 to $13.60)
  shows how far regional prices are spread in this category.
- **Gifting.** Astrology is a gift culture (birthdays, the year ahead). A giftable annual Athanor is
  worth building on the web checkout once there is one [judgement].

### 2.5 The cost envelope for the Homunculus and the journal reading

The owner left open whether the Homunculus is a local small model or makes model calls
(`docs/VISION.md`). From the money side, here is what model calls cost.

**Prices [sourced: Anthropic API model table as cached in the Claude API reference on 2026-11-03]:**
Claude Opus 5.5 $4 input / $20 output per million tokens, cache reads $0.20; Claude Sonnet 5.5 $2 /
$10, cache reads $0.10; Claude Haiku 5.5 $0.10 / $0.50 (prompts up to 100K tokens). The Message Batches
API runs at half price.

**Per reply [judgement, assuming about 10,000 cached tokens of persona and profile, 4,000 fresh tokens
of memory, journal and recent turns, and about 550 output tokens including brief thinking]:**

| Model | Cost per reply | One user, 15 replies a day, 30 days |
|---|---|---|
| Haiku 5.5 | about $0.0007 | about $0.30 |
| Sonnet 5.5 | about $0.015 | about $6.75 |
| Opus 5.5 | about $0.03 | about $13.50 |

**Net revenue per subscriber [sourced commissions from §5; arithmetic is mine]:** Athanor annual at
$69.99 is $5.83 a month before commission; about $4.96 after a 15% store commission. If model cost
should stay under about **30% of net revenue** [judgement], an Athanor user's Homunculus and journal
reading together must average under about **$1.50 a month**. A Sonnet-class reply on every turn would
cost four times that. The design that fits: most replies on a light model, the stronger model only
when the question needs the paths or the journal, and the weekly journal reading run through the
Batch API at half price (a week of entries read on Opus 5.5 in batch is roughly $0.05 to $0.10
[judgement]). That keeps Athanor inside the envelope. It is also why the free Homunculus can talk at
all: on a light model, ten replies a day cost about $0.20 a month per free user.

**On a local small model:** it removes the marginal cost of free conversation and avoids the App
Store's consent step for sending personal data to third-party AI (§5.4), but it adds a large
download, narrows the range of devices, and cannot carry the paid depth (whole-profile reasoning,
months of journal). My recommendation from the money side: cloud models with routing at launch; a
local model later for the free tier if its quality holds.

---

## 3. Should the extra hands, or anything in the daily loop, ever be sold?

**No. Nothing in the daily loop should ever be sold: not extra hands, not refills, not streak
freezes or repairs, not clarity, not a faster soul.** Four reasons, in order of weight.

1. **It inverts the owner's aim.** The owner wrote that "daily engagement builds the soul". If money
   builds the soul, engagement no longer does, and the soul stops being evidence of the user's own
   practice. Every paying user's soul becomes suspect to themselves.
2. **The cap is doing work.** The owner set "up to 2 extra hands a day". The battery is finite:
   about 382 items [repo: `progression.md` §1.1]. At three hands a day the first full cycle ends in
   about 18 days; at one hand, about 55. Retakes reopen only at 14, 30 and 180 days. Selling more
   hands would let a user exhaust the battery in a week and then find nothing to do each morning.
   The cap is what keeps the daily loop alive for two months; it is the retention mechanism and
   must not become a revenue lever.
3. **It would damage the data the paid tier sells.** Paid depth is only as good as the answers. Rushed
   answers in bulk raise fatigue and inconsistency, which Da'at would then report as contradictions.
   A user who paid for speed would be buying a worse paid reading.
4. **It changes how the product feels.** Paid refills and streak repairs are the mechanics users most
   associate with manipulation in Duolingo-style apps. The owner asked for positive reinforcement.
   A streak that can be bought back is a threat; a grace day that is simply given (as
   `progression.md` D10 already recommends) is reinforcement.

**The same cap for every tier.** Paying users do not get more hands. They get more meaning out of the
same hands.

**One possible exception, and I recommend against it:** à la carte purchases outside the loop, such
as Co-Star's "Your Year Ahead" ($11.99) or a printed yearly book. These do not touch the loop, but
they add a second purchase path and a second price to reason about. Hold them until the subscription
is proven; then test a giftable yearly reading on the web only.

---

## 4. Paywall moments and how an offer appears in this world

The owner dislikes traditional UIs. So the offer must not be a pricing table that slides over the
soul. It should be an event in the alchemical world, using objects the user already knows: the flask,
the spheres, the paths, the furnace.

### 4.1 The object: the Athanor beneath the flask

The **athanor** is the alchemist's furnace that keeps the work at a steady heat for as long as the
Work takes. It is already a form in the visualizer (`docs/visualizer/forms.md`, `athanor`: the furnace
tower around the flask). In the free product the flask stands on a cold athanor. Subscribing lights
it: the fire opening glows, and the paths that could already light begin to shimmer one after another.
The flame stays lit as long as the subscription runs. This makes the subscription a visible, warm,
ongoing thing in the world rather than a badge.

### 4.2 The moments, in order of when they arrive

| Moment | What the user sees | Offer |
|---|---|---|
| **A path can light** (usually week 1 for a three-hand user, weeks 2-3 for a one-hand user, §1) | When the soul rises and the spheres come forward, a faint channel appears between two spheres that both now hold readings, with its letter. It does not open. | Tapping it opens the exchange (§4.3). **The first path ever** is given free, once: the user reads it in full, sees what a path is, and then the others shimmer closed. |
| **Da'at stirs** (the first time consistency finds answers pointing different ways) | A faint sphere between Chokhmah and Binah, where none was drawn. | Tap → the exchange. |
| **A week of journal** | The Homunculus says he has read the week once for them: one sample content reading (when the Hod analyser exists). | After the sample, the weekly reading is offered. |
| **He offers to remember** (after several days of conversation) | The Homunculus, in his own words, offers to keep what they tell him. | The exchange, framed as memory. |
| **The soul's history** | On a stage change (membrane to struggle, and on), the soul is celebrated free. The next day, a quiet "see how it took shape" appears. | Tap → the exchange. Never during the celebration itself. |

**Frequency [judgement]:** the product makes at most one unprompted offer a week. Every other offer
appears only when the user taps something closed. The Homunculus never brings up the subscription
inside a conversation unless the user asks about something closed or asks what it costs. A companion
who sells is a companion users stop trusting, and the Homunculus's trust is worth more than any one
conversion.

### 4.3 The exchange screen

The offer is drawn as a **transmutation circle** around the flask, in the PS1-Valheim style. The
symbol lexicon already holds *Fullmetal Alchemist: Brotherhood* and its law of equivalent exchange
(`OBJECTIVE.md` §2.8), so the offer can speak in that law: to gain, something of equal value is given.

- Left of the circle, what is given: the price and period, the trial and when it ends, renewal.
- Right of the circle, what is received: the paths, Da'at, the memory, the journal reading, the soul's
  history, described in a sentence each, in the second person.
- The annual plan is the circle's default; monthly is the smaller circle beside it.
- One gesture to complete the circle (a press-and-hold that draws the ring), which then hands over to
  the store's own purchase sheet.
- The store's required disclosures (§5.4) are part of the left side, written plainly, with the links
  the store requires. They are an outside requirement, reported as such, not product policy.

**After purchase:** the athanor lights, the first newly opened path draws itself, and the Homunculus
says one line of welcome. No confetti, no table of features.

**Trial end:** two days before a trial converts, the Homunculus tells the user, in one line, when it
will renew and what it costs. This is my recommendation as a strategist, not a rule: honest notice
measurably reduces refunds, chargebacks and one-star reviews, and it is positive reinforcement.

---

## 5. Store and payment facts that shape the design

All of this has been changing quickly through 2025 and 2026. Dates are those of the sources, found by
web search on 2026-12-12. Where I am unsure, it is marked. The owner should have these re-checked in
the store terms before launch.

### 5.1 Apple App Store

| Region | Fact | Source and date | Certainty |
|---|---|---|---|
| Worldwide | Standard commission 30%; 15% for members of the Small Business Program (under $1M proceeds in the prior year) and for auto-renewable subscriptions after a subscriber's first year | Apple developer terms; long-standing | High (from memory, stable for years) |
| **United States** | Apps may link to an outside web checkout. After the April 2025 contempt order, Apple may not charge a commission on linked-out purchases. The Ninth Circuit (11 Dec 2025, No. 25-2935) upheld the contempt finding but held that Apple may charge a commission tied to costs "genuinely and reasonably necessary" for the hand-off, and sent the rate back to the district court. The Supreme Court refused Apple a stay (May 2026) and agreed to hear Apple's appeal (reported early July 2026). Until the district court sets a rate, linked-out purchases carry no Apple commission | Ninth Circuit opinion (Justia); MacRumors, 9to5Mac, The Next Web, PYMNTS (Apr-Jul 2026) | **Changing.** I found nothing after July 2026; the rate may have been set since |
| **European Union** | New single business terms announced 18-19 Aug 2026, effective 1 Oct 2026: In-App Purchase 26%, falling to 15% for the Small Business Program and for subscriptions after the first year; alternative payment processing 20%; link-out to a web purchase 15% (10% in the reduced programmes); a 5% commission for apps distributed outside the App Store, replacing the Core Technology Fee. Developer groups contested these terms in a September 2026 open letter | Apple Newsroom (Aug 2026); The Next Web (18 Aug 2026); Article 19 open letter (Sept 2026) | Medium: rates from news summaries of Apple's announcement |
| **Japan** | Under the Mobile Software Competition Act (effective December 2025): App Store commission 10% for most developers including small businesses, plus 5% if Apple's In-App Purchase is used; link-out to a website 15%; alternative distribution 5% | Apple Newsroom, December 2025 | Medium: some snippets were cut off |
| **South Korea** | Alternative in-app payment allowed at a 26% commission | Apple terms since 2022 | Medium (from memory) |

### 5.2 Google Play

| Region | Fact | Source and date | Certainty |
|---|---|---|---|
| Worldwide (until the new fees reach a region) | Subscriptions 15% from the first day; other in-app purchases 15% on the first $1M a year, then 30% | Google Play policy since 2022 | High (from memory) |
| **New fees, staggered** | Announced 4 Mar 2026, with Google's settlement of its disputes with Epic: a 10% service fee on recurring subscriptions; in-app purchase fee 20% for new installs; a separate billing fee if Google Play Billing is used, 5% in the EEA, UK and US. Rollout: EEA, UK and US by 30 June 2026; Australia by 30 Sept 2026; Korea and Japan by 31 Dec 2026; the rest of the world by 30 Sept 2027 | Android Developers Blog (4 Mar 2026); TechCrunch (4 Mar 2026) | Medium-high for the rates; court approval of the US settlement was not confirmed in what I found |
| **United States, outside billing** | External content links and alternative billing programmes launched 9 Dec 2025. Reported fees: 10% on auto-renewing subscriptions and 20% on other digital goods for external payments, and a per-install fee for external content links. Google gave notice on 22 July 2026 that US developers in these programmes must report transactions and pay these fees | Google Play Console Help (snippet); news reports | **Low-medium.** I could not open Google's help page; sources disagree (9% versus 10%) |

### 5.3 Selling on the web

- A web checkout with a card processor costs about 3% plus a fixed fee per charge (Stripe's standard
  US card price is 2.9% + $0.30, **from memory**). A merchant of record that also handles VAT and sales
  tax costs more, about 5% plus a fixed fee (**from memory**).
- **The product is a web prototype today** (`ui/prototype/`, a PWA is planned in `progression.md` §7
  phase 5). A web launch with a web checkout pays no store commission at all. This is the cheapest way
  to learn whether the tiers convert before any store build exists.
- **Net per $9.99 monthly subscription [arithmetic]:** web about $9.40; Google Play in the US, EEA or
  UK on Play Billing about $8.49 (10% + 5%); Apple Small Business Program or year two about $8.49;
  Apple standard first year about $6.99; Apple US link-out about $9.40 for as long as no commission
  applies.

### 5.4 What the stores require that touches this design

Reported as outside facts. None of this is product policy.

- **Apple guideline 4.3(b), saturated categories.** Apple lists fortune telling among saturated
  categories and rejects such apps unless they give a unique, high-quality experience; developers
  report astrology and horoscope apps rejected under it, and Apple tightened the wording in June 2026,
  adding that apps in saturated categories that are not updated or improved may be removed (MacRumors,
  9 June 2026; Apple Developer Forums threads, 2025-2026; the forum reports are anecdotes). **This
  shapes the tiers:** the free experience, and the store listing, must lead with what no other
  astrology app has (the soul render, the psychometric battery read through the Tree, the
  Homunculus), not with the horoscope. A thin free tier with everything good behind a paywall would
  raise the rejection risk.
- **Apple guideline 3.1.1:** digital features unlocked inside an iOS app must use In-App Purchase,
  except where the US link-out entitlement and the regional terms above allow otherwise (from memory;
  long-standing).
- **Apple guideline 3.1.2 (auto-renewable subscriptions):** a subscription period of at least seven
  days; ongoing value; availability on all of the user's devices; and a clear statement before
  purchase of what the user gets, the price, the period and renewal, with links to terms of use and
  the privacy policy (from memory; long-standing). This is what the left side of the exchange screen
  (§4.3) must carry. Apple also expects a way to restore purchases.
- **Apple guideline 5.1.2(i), third-party AI.** Since 13 Nov 2025 apps must disclose, and obtain the
  user's permission, before sharing personal data with third-party AI (TechCrunch, 13 Nov 2025;
  developer forum rejections in 2026). A cloud Homunculus that reads profile and journal data falls
  under it. The permission can be asked in the world (the Homunculus asking to read the journal) as
  long as it is explicit.
- **Google Play subscriptions:** clear disclosure of trial and renewal terms and an easy way to cancel
  are required by Google Play policy (from memory; re-check the current policy text).
- **Login.** The repository already offers Apple sign-in beside Google. Apple's guideline 4.8 was
  relaxed in 2024 to accept any login option meeting its privacy criteria (from memory).
- **Billing grace periods** exist on both stores and recover failed renewals; they should be turned on
  (from memory; Apple offers grace periods of several lengths).

### 5.5 Laws outside the stores that touch a subscription companion

Reported as outside facts for the owner's counsel; I add nothing to the product.

- **California SB 243 (companion chatbots).** Core obligations in force from 1 Jan 2026: operators of
  companion chatbots must make clear the user is talking to AI, maintain crisis-response protocols for
  suicidal ideation, and from 1 July 2027 report annually to the California Office of Suicide
  Prevention; it gives a private right of action, with penalties up to $1,000 per violation; a
  follow-on bill, SB 300, was pending in January 2026 (TechCrunch, 13 Oct 2025; Perkins Coie and
  Jones Walker summaries; Senate Judiciary analysis, Jan 2026). Whether the Homunculus counts as a
  "companion chatbot" under the statute is a legal question. **This bears on the owner's standing
  decision that self-harm is handled in the analysis only** (`TODO.md` §2); I report the law, I do not
  propose a change.
- **New York** enacted an AI companion law in 2025 with similar disclosure and crisis-referral duties
  (Morrison Foerster summary, Nov 2025; details from memory, not verified).
- **Automatic-renewal laws.** California's amended Automatic Renewal Law (effective 1 July 2025)
  tightened consent, notice and online cancellation for subscriptions sold directly, which includes a
  web checkout; the US FTC's "click-to-cancel" rule was vacated by a federal appeals court in July 2025
  (both from memory; re-check). Germany has required a cancellation button for online subscriptions
  since July 2022 (from memory).
- **Data access in the EU and UK.** The GDPR rights of access and portability apply to the profile and
  journal; the free JSON export already meets the spirit of this (from memory).

---

## 6. Metrics, and the first experiments

### 6.1 What tells the owner the tiers are working

**The guard metric comes first.** Paywalls must not reduce soul-building. Keep a 10% holdout of new
users who never see an unprompted offer, and compare their days-practised per week, hands per day and
30-day return with everyone else's. If the offered group practises less, the offers are too loud.

| Metric | What it shows | Benchmark or target |
|---|---|---|
| Install to paid by day 35, 60, 90 | Freemium conversion | RevenueCat 2026: median day-35 conversion for freemium apps 2.1%, hard paywalls 10.7% [sourced: RevenueCat State of Subscription Apps 2026]. Target for a deep free product: 3-5% by day 60 [judgement] |
| Trial starts per user who saw a lit path | Whether the path is a good moment | [judgement] 15%+ |
| Trial to paid | Whether the paid layer delivers | RevenueCat 2026: trials of 17-32 days convert at a median 42.5%, trials under 4 days at 25.5% [sourced] |
| Where purchases begin (path, Da'at, memory, journal, history, Homunculus asked) | Which depth sells | No benchmark; this tells the owner what to build next |
| Annual share of new subscriptions | Commitment | [judgement] 60%+ |
| Month-1 and month-3 churn; annual renewal | Lasting value | RevenueCat 2026: annual plans retain at about a 28% median for freemium [sourced]; RevenueCat also finds AI apps earn about 41% more per user but churn about 30% faster [sourced via ppc.land summary] |
| Model cost per paying user as a share of net revenue | Whether the Homunculus is affordable | Under 30% [judgement]; the trigger for opening Opus (§2.3) |
| Model cost per free user | Whether free conversation is affordable | Under $0.30 a month [judgement] |
| Refund and chargeback rate | Whether people feel tricked | Watch the trend; trial-end notice should keep it low |
| Return after a lapse | Whether lapsed users come back to their lit paths | No benchmark |

### 6.2 First experiments, in the order I would run them

1. **When the trial is offered.** Arm A: a soft, dismissible offer on day 1 after the first hand and
   the first soul render. Arm B: the first lit path (my recommendation). Arm C: only when the user taps
   something closed. Measure paid by day 60 *and* the guard metric. I expect B to win on both; A tests
   the hard-paywall data honestly.
2. **Trial length:** 14 days against one month. The longer trial reaches the first retake window
   (QCAE at 14 days) and the RevenueCat data favours longer trials.
3. **Price:** $7.99, $9.99 and $12.99 monthly, with the annual price at a fixed ratio. Run on the web
   first, where prices change instantly.
4. **The free path:** one path given free once, against none.
5. **Free Homunculus allowance:** about 5 replies a day against about 15. Measure conversion,
   retention and cost. A more generous free Homunculus may raise conversion by making his memory worth
   wanting.
6. **Default plan in the exchange:** annual against monthly.
7. **US iOS web link-out against In-App Purchase only:** net revenue per payer and completion rate.
8. **Indian price:** a regional price test for the Jyotish audience.

---

## 7. Disagreements expected in advance

**With the retention and core-loop designer.**

- *They may propose monetising the streak* (paid freezes or repairs) or selling hands beyond the cap,
  as Duolingo-style products do with hearts, gems and refills. I oppose both, for the reasons in §3:
  the cap keeps a finite battery alive for weeks, and buying back a streak turns reinforcement into
  threat.
- *They may want no offer at all until a late milestone* (day 30, or the first full cycle), to protect
  the habit. I agree that the habit comes first, but the first lit path is a natural, earned moment
  that usually arrives in week one to three; waiting to day 30 loses most users before they ever see
  what the paid layer is (most freemium conversion happens early; RevenueCat measures at day 35 for
  that reason). The holdout in §6.1 settles this with data.
- *They may want the extra hands to be earned rather than simply available.* That is their call and
  costs the paid tier nothing, provided no tier gets more hands than another.

**With the conversational-companion product lead.**

- *They may want the Homunculus free and unlimited*, to build attachment before anything is sold. I
  agree he must be present and speak freely every day, and that a message counter is the worst lever.
  But unlimited strong-model conversation is the one cost that scales with use; what I sell is his
  memory and his sight across the paths, not his voice. With cheap routing the free allowance can be
  generous (§2.5), which narrows our gap.
- *They may want the Homunculus to be the main paid product*, as in companion apps. I disagree: the
  owner's product is an astrology app whose soul is built by engagement, with the Homunculus as its
  interpreter. Making conversation the product would pull pricing to $20 and make the soul a
  decoration. That is why conversation volume is the second tier's lever, not the first's.
- *They may want the Homunculus to deliver offers inside conversation*, because a character who
  suggests an upgrade converts well. I hold that he presents the offer only when asked or when the user
  taps something closed. The "pushing the user's buttons to stimulate growth" the owner describes
  must never be turned toward the purchase button; once users suspect that, nothing he says is
  trusted.
- *They may favour relationship purchases common in companion apps* (gifts for the character,
  affection levels, paid personas). I oppose them as consumables in disguise that sit badly with
  "grounded advice".

**With the market data generally.** The strongest counter-argument to my design is RevenueCat's: hard
paywalls convert about five times better than freemium at day 35, while annual retention is about the
same. I do not adopt a hard paywall because this product's value is built by the user's own answers
over weeks, so at install there is nothing yet to sell but a promise; because Apple's 4.3(b) makes a
thin free astrology app a listing risk; and because the owner's thesis is engagement first. Experiment
1 tests the soft version honestly.

---

## 8. Decisions for the owner

Each item gives my recommendation first.

1. **The daily loop is free, whole and for ever.** Login, the daily horoscope with one synchronicity,
   all three hands, the soul and its stages, tapping the soul, every sphere's own reading,
   anima/animus, the Homunculus as guide, journal writing and import. *Alternative:* put some
   single-module readings behind the paywall; I advise against it (§2.1, §5.4).
2. **Paid begins at the paths.** The cross-module readings, Da'at, the full write-up, the soul's
   history, the Homunculus's memory and whole-profile sight, and the journal content reading.
   *Alternative:* paid begins at the Homunculus only.
3. **Launch with free plus Athanor at $9.99 a month or $69.99 a year; design Opus at $19.99 or
   $129.99 and open it when Homunculus costs show the need** (§2.3). *Alternative:* one paid tier for
   good, with a fair-use ceiling.
4. **Never sell anything in the daily loop:** no hands, refills, streak repairs, clarity or soul
   progress, and no consumable currency. The same hand cap for every tier.
5. **No weekly plans; no lifetime plan at launch.**
6. **The offer is an exchange drawn as a transmutation circle around the flask, and the subscription
   is the lit athanor beneath it.** At most one unprompted offer a week; the Homunculus raises the
   subscription only when asked or when the user taps something closed.
7. **Trial: 14 days on the annual plan, started by the user from an in-world moment, with the
   Homunculus giving notice two days before it renews.** Test against one month.
8. **One path given free, once.**
9. **Payments: web first.** Launch the PWA with a web checkout to validate the tiers at about 3% cost;
   then the stores with In-App Purchase, enrolled in Apple's Small Business Program and on Google's
   new subscription fee; add the US iOS web link-out while it carries no commission. Keep one
   entitlement record on the server for all channels.
10. **The Homunculus from the money side: cloud models with routing at launch** (a light model for
    most replies and for the free tier, a stronger one for questions that need the paths or the
    journal, the journal reading by batch), and a local model for the free tier later if its quality
    holds. Keep model cost under about 30% of net revenue.
11. **The JSON export with scores stays free** (already the owner's decision; it should not become a
    paid feature).
12. **Tier names:** Prima Materia, Athanor, Opus, or names of the owner's choosing.
13. **Have the store and law facts of §5 re-checked before launch,** above all the US Apple link-out
    rate, Google's US fees, Apple 4.3(b) and 5.1.2(i), and whether California SB 243 applies to the
    Homunculus.

---

## Sources (outside facts, as found on 2026-12-12)

- Ninth Circuit, *Epic Games v. Apple*, No. 25-2935, 11 Dec 2025: https://cases.justia.com/federal/appellate-courts/ca9/25-2935/25-2935-2025-12-11.pdf
- MacRumors, 29 Apr 2026: https://www.macrumors.com/2026/04/29/epic-games-wins-reversal-app-store-fee-battle/
- 9to5Mac, 6 May 2026: https://9to5mac.com/2026/05/06/supreme-court-rejects-apples-stay-request-epic-games-case-to-head-back-to-district-court/
- The Next Web, Supreme Court to hear Apple's appeal: https://thenextweb.com/news/supreme-court-apple-epic-contempt-app-store-commission
- Apple Newsroom, EU changes, Aug 2026: https://apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union
- The Next Web, 18 Aug 2026: https://thenextweb.com/news/apple-eu-app-store-fees-dma-core-technology-commission
- Article 19 et al., open letter, Sept 2026: https://www.article19.org/wp-content/uploads/2026/09/Open-letter-Apples-new-EU-business-terms-FINAL.pdf
- Apple Newsroom, Japan changes, Dec 2025: https://www.apple.com/newsroom/2025/12/apple-announces-changes-to-ios-in-japan/
- Android Developers Blog, 4 Mar 2026: https://android-developers.googleblog.com/2026/03/a-new-era-for-choice-and-openness.html
- TechCrunch, 4 Mar 2026: https://techcrunch.com/2026/03/04/google-settles-with-epic-games-drops-its-play-store-commissions-to-20/
- Google Play Console Help, US programmes: https://support.google.com/googleplay/android-developer/answer/15582165 (could not be opened from this session)
- MacRumors, guideline update, 9 June 2026: https://macrumors.com/2026/06/09/app-store-guidelines-low-quality-apps/
- Apple Developer Forums on 4.3(b) and astrology: https://developer.apple.com/forums/thread/852875 ; https://developer.apple.com/forums/thread/855260
- TechCrunch, guideline 5.1.2(i), 13 Nov 2025: https://techcrunch.com/2025/11/13/apples-new-app-review-guidelines-clamp-down-on-apps-sharing-personal-data-with-third-party-ai
- RevenueCat, State of Subscription Apps 2026: https://www.revenuecat.com/state-of-subscription-apps-2026/
- ppc.land on RevenueCat AI-app findings: https://ppc.land/ai-apps-earn-41-more-per-user-but-churn-30-faster-revenuecat-finds/
- CHANI App Store listing: https://apps.apple.com/us/app/-/id1532791252
- Co-Star App Store listing: https://apps.apple.com/app/id1264782561
- The Pattern App Store listing: https://apps.apple.com/us/app/id1071085727 ; Adapty paywall library: https://adapty.io/paywall-library/the-pattern/
- Replika pricing (third party): https://www.eesel.ai/blog/replika-ai-pricing
- Character.AI pricing (third party): https://www.eesel.ai/blog/en/character-ai-pricing.md
- TechCrunch on California SB 243, 13 Oct 2025: https://techcrunch.com/2025/10/13/california-becomes-first-state-to-regulate-ai-companion-chatbots
- Perkins Coie, SB 243 in effect: https://perkinscoie.com/insights/update/california-companion-chatbot-law-now-effect
- Morrison Foerster, New York and California AI companion laws: https://www.mofo.com/resources/insights/251120-new-york-and-california-enact-landmark-ai
- Anthropic model prices: the Claude API reference's model table, cached 2026-11-03.
