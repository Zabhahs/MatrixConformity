# Instrument council: the owner's vision

Read from `docs/VISION.md` (S1–S12). 2026-12-12.

## 1. What the SOI-R norm comparison is for

The product is a daily mirror: sky crossed with personality (S2), hands that build clarity (S2,
S3), spheres that show what is revealed (S2), a Homunculus who presses (S2, S3), later the owner's
matrix (S10). The tables serve it by placing Behavior, Attitude and Desire **among people of the
same sex and age**, so the facets read against each other on one footing. "soi-r no cut offs"
(S11): a position, not a verdict.

- **Profile:** distance from the group mean per facet and global, with the group used; data only,
  never on screen (TODO §2). The matrix (S10) re-tunes from it.
- **Insight:** the four SOIR-*-NORM rules lose their one-SD cut and become one reading: which facet
  sits furthest from its peers, and on which side.
- **Soul:** the Netzach glow follows the distances continuously.
- **Homunculus and horoscope:** the same order and direction in words, as context (S2, S3; phase 10).

**Group:** the identity answer first, sex at birth second: that is the identity prompt's purpose
(S11), the RAADS-R gender ruling (TODO §2), and how the Homunculus addresses people (S3).
**No row fits:** neither answer male or female, read both rows and use their mean; age outside a
table, the nearest group. Age comes from the profile's birth date.

## 2. The two demographic prompts

Once, at profile creation on first login, beside birth date, time and place, before the first
horoscope and hand (S2):

1. "Sex at birth": Male / Female / Intersex / Prefer not to say.
2. "What sex or gender do you identify with" (S11): A man / A woman / Non-binary / Prefer not to
   say. It fills `gender_identity`, and `sex_now` for man and woman.

Stored once under `subject.*`, edited only in the profile. Never asked again at: Anima / Animus
routing (`sex_at_birth`, `sex_now`, `gender_identity`); the RAADS-R cover's gender and age; the
SOI-R norm lookup; the Homunculus's gendered line (S3, phase 16) and his pronouns; the clickable
anima / animus (phase 11b); the dealer and hands (phases 6–8, routing as givens); the observer
invite (L12).

## 2b. The AACS as a new module (S11, S12)

The owner likes it (S11 C) and asked only that its questions not repeat the BPD testing (S12). So
the AACS is built as its own module beside the TMF-based Anima / Animus form, which stays as it is.

- **Questions:** the article's six contents, self form first, from
  `docs/research/aacs/proposed-form.md`: should be; would place yourself; looks; feels; does;
  interests. 11 points, 0 extremely masculine, 5 equally masculine and feminine, 10 extremely
  feminine. Observer form when the observer invite is built (L12).
- **Where met:** in hands (S2, S3). The six self items are one thematic group (phase 6), dealt as
  cards on the 11-point face (L2), never as a page of six.
- **What it feeds:** its own `aacs.*` reading at Yesod, opened by the clickable anima / animus on
  the soul (S2; S3, phase 11b) in words, beside the TMF polarity; where the two agree or part is
  itself an insight. Data in the export, never on screen (TODO §2).
- **Kept apart from the BPD questions** (S12): every AACS item asks for a place on the
  masculine–feminine line. Item 4 reads "How masculine or feminine do you feel?", not "How do you
  feel?", which would repeat the emptiness items (PAI-BOR 5; `dcs.7a`; `bollas.9`, `.10`). Item 1
  stays on the line ("Where do you think you should be on this scale?"), apart from PAI-BOR 2 and
  11 and `dcs.3a` on a changing self. The AACS reading feeds Yesod, not the Borderline composite,
  whose identity questions already cover that ground.

## 3. Open items closed or changed

- TODO §3 Thresholds, "SOI-R norms (set 2026-12-12)": **ruled** as §1.
- TODO §3 Scorers, "AACS: what fills the six `aacs` slots": **ruled**: the TMF form stays as it
  is; the AACS is a new module in slots of its own (`aacs_self_*`, `aacs_obs_*`), as in §2b; the
  proposed wordings are adopted with items 1 and 4 as worded there.
- TODO §6 "Instrument item banks … AACS": **ruled**, the bank is the six wordings of §2b.
- TODO §3 Tree decision 4, "Inputs below Keter": **changed**, `subject.*` is the single source.
- open-points §2 gaps "The AACS has no wordings", "SOI-R norm tables are missing": **closed**.
- open-points §4 "AACS", §5 "Item wordings for AACS, and the SOI-R norm tables": **ruled** as above.
- Plan phase 4 (`0004_daily.sql`): **changed**, the account holds the two answers; phase 16
  "chosen by the person's gender" reads the identity answer.

## 4. Redundancies in the plan

- The AACS draft's item 4 as "How do you feel?" (or "in yourself?") would repeat the BPD emptiness
  items; reworded in §2b.
- A norm-based Desire-minus-Behavior gap would repeat `soir.desire_behavior_gap`.

## Decisions

1. The SOI-R norm comparison places each facet among people of the same sex and age, as a position, with no cut.
2. It feeds the profile as data, one insight on order and direction, the Netzach glow, and the Homunculus's and horoscope's context.
3. The identity answer selects the norm group, sex at birth second.
4. With neither answer male or female both rows are read and averaged; ages outside a table take the nearest group.
5. Both prompts are asked once at profile creation on first login, before the first horoscope and hand, worded as in §2.
6. No instrument, hand, Homunculus line, anima / animus routing or observer invite asks sex, gender or age again.
7. The AACS is built as a new module with the article's six contents on an 11-point scale, self form first and observer form with the invite, beside the TMF-based Anima / Animus form, which stays as it is.
8. Its questions are met as one thematic group dealt in hands, and its `aacs.*` reading at Yesod opens from the clickable anima / animus on the soul, beside the TMF polarity.
9. Every AACS item asks for a place on the masculine–feminine line ("How masculine or feminine do you feel?" for item 4), so none repeats a PAI-BOR, DCS or Bollas question, and the AACS feeds Yesod, not the Borderline composite.
10. No second Desire-Behavior gap is built from the norms.
11. The open items in §3 now read as ruled or changed as stated, the AACS slots and item bank ruled as the new module of §2b.
