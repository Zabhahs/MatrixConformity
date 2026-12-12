# Jungian instruments: polarity, stage item bank and type modes

This document fills three of the instrument gaps that the consistency module found
([../modules/consistency.md](../modules/consistency.md), section 1) for the Anima / Animus
module ([../modules/anima-animus.md](../modules/anima-animus.md)):

1. the polarity scale (AACS in the module document);
2. the anima/animus stage item bank;
3. the eight type modes (SL-TDI in the module document).

For each gap it gives the survey of extant instruments, a verdict, the drafted items where the
verdict calls for them, and the validation status of those items. The machine-readable form of
every drafted item, the adopted TMF items and the source list is
[../../modules/instruments/jungian.json](../../modules/instruments/jungian.json).

Research date: 2026-12-10.

## 0. Access

Access marks follow the lexicon's convention ([../modules/symbols.md](../modules/symbols.md)):
`full text` (read in this session), `quotation` (read as quoted or described in another text
that was read), `search result` (abstract, catalogue record or search-result text only),
`recall` (stated from knowledge of the work, not re-read here).

| Host | Result |
|---|---|
| pmc.ncbi.nlm.nih.gov | Opened (WebFetch). Kachel et al. 2016 and Lee & Kim 2024 read. |
| eric.ed.gov | Opened. Record EJ1171602 (Chow & Jeffery) and the ERIC search for Singer-Loomis read. |
| files.eric.ed.gov | Opened. ED414335 (Arnau, Thompson & Rosen 1997) read in full; ED356253 (Shou 1993) read through its partial text layer. |
| doi.org | Opened; redirects to the publisher, which was refused (next row). |
| onlinelibrary.wiley.com | Refused by the network policy (Arnau, Rosen & Thompson 2000). |
| www.frontiersin.org | Refused by the network policy (the same articles were read on PMC). |
| archive.org | Refused by the network policy, although the brief listed it as reachable. |
| openpsychometrics.org | Refused by the network policy (OEJTS development report). |
| marketplace.unl.edu | Refused by the network policy (Buros listings for the SL-TDI, BSRI, PMAI and the Gray-Wheelwright). |
| experts.arizona.edu | Refused by the network policy (Davis & Mattoon 2006 record). |
| movingboundaries.com | Refused by the network policy (SL-TDI publisher). |

Other facts below come from web search results and are marked `search result`. The search was
done without subagents; every citation in this document was checked against a page opened in
this session or is marked with the weaker access level it rests on.

---

## 1. Gap 1: the polarity scale

The module calls for a masculine ↔ feminine polarity read, taken once by the subject and once
by an observer, with the gap stored (`anima_animus.polarity.self`, `.observer`, `.gap`). The
routing research also uses the self read for the conscious gender position and leaves the sign
convention and the neutral band open until the item wording and norms are in hand
(`docs/research/anima-animus-routing.md`, section 3.2 and open question 1).

### 1.1 Survey

| Instrument | Items, format, subscales | Validation studies | Item text availability | Access |
|---|---|---|---|---|
| **Anima-Animus Continuum Scale (AACS)**, Chow & Jeffery 2018 | 6 items, 11-point continuum from extremely masculine, through equally masculine and feminine at the centre, to extremely feminine; unidimensional. Item contents: where the rater thinks P should be, where the rater thinks P would place themself, how P looks, how P feels, what P does, what P's interests are | One study: Chow & Jeffery (2018), *Education* 138(3), 264–270. n = 245 (of 301), each rating P, someone extremely close to them and known for at least three years (observer rating). One principal component, 86% of variance; α = .964; loadings .961–.974, interests .687. The factor score predicted P's biological sex (Nagelkerke R² = .93, 97.1% correct). No test-retest or convergent validity reported. | The article describes the six items but does not print their verbatim wording or the numbers on the 11 points (`docs/research/aacs/paper.md`). | `full text` (the article's text, supplied by the owner on 2026-12-12) |
| **Traditional Masculinity-Femininity scale (TMF)**, Kachel, Steffens & Niedlich 2016 | 6 items, 7-point; bipolar form 1 "very masculine" to 7 "very feminine" (pilot and Study 2); a two-unipolar form (separate masculinity and femininity ratings, 1–7) in Study 1. Single factor. | Kachel et al. (2016), *Frontiers in Psychology* 7, 956. Pilot: n = 306 German students (188 women, 118 men), α = .94, one factor 77% of variance; means 2.56 (men) and 5.28 (women); gender classified with 97% accuracy. Study 1: 126 women (47 heterosexual, 32 bisexual, 47 lesbian), α = .90 (femininity) and .89 (masculinity), one factor 61%; TMF femininity lower in lesbian (3.20) than bisexual (4.47) and heterosexual women (5.13), where the BSRI showed no group difference; r = .71 with childhood gender-role behaviour, .42 with BSRI femininity, .41 with gender-role behaviour femininity; related to an IAT measure. Study 2: n ≈ 96 (lesbian, heterosexual women, gay, heterosexual men), α = .86 (women) and .89 (men), one factor 71%; distinguished all four groups (gender × orientation interaction); related to perceived straightness from faces and voices and to voice pitch in women; test-retest after one year in men r = .75. | The six item stems and the bipolar anchors are printed in the article (Pilot Study, Table 1). | `full text` |
| **Bem Sex Role Inventory (BSRI)**, Bem 1974 | 60 items (20 masculine, 20 feminine, 20 filler), 7-point self-description; short form 30 items. Masculinity and femininity scored as two separate scales (androgyny model), not one continuum. | Bem (1974), *J. Consult. Clin. Psychol.* 42, 155–162 (`recall`); many later studies. In Kachel et al. 2016 Study 1 it did not separate lesbian, bisexual and heterosexual women (`full text`). | Published by Mind Garden; the short form is offered on Mind Garden's hosting. | `search result` (Mind Garden pages), `recall` |
| **Personal Attributes Questionnaire (PAQ)**, Spence, Helmreich & Stapp 1974 | 24 bipolar trait items, 5-point; Masculinity (M+), Femininity (F+) and Masculinity-Femininity (M-F) subscales of 8 items each. Instrumental and expressive traits, two scales. | Spence, Helmreich & Stapp (1974), JSAS Catalog of Selected Documents; Spence & Helmreich (1978), *Masculinity and Femininity* (`recall`). A 1982 study of 1,007 male and 78 female West Point cadets reports high reliability (`search result`). | Item text availability not established. | `search result`, `recall` |

Other candidates named in the brief or the research document were checked and set aside for
this gap: Walker's Double, Hopcke, Kulkarni, McKenzie and the other routing sources are
theoretical or clinical and contain no instrument (`docs/research/anima-animus-routing.md`); the
dream-content studies (Dietze, Schredl & Gisch 2024; Saiz et al. 2023) use coding of dream
reports, not a self-report scale.

### 1.2 Verdict

**Adopt extant plus a short project supplement.**

- **Adopt the TMF** (Kachel, Steffens & Niedlich 2016) in its
  bipolar 1–7 form for `anima_animus.polarity.self`. Reasons: it measures exactly the read the
  module and routing need, self-ascribed position between the masculine and feminine poles, on
  one bipolar continuum; its item text is printed in the article; it has three samples, a one-year
  retest and evidence that it separates sexual-orientation groups that the BSRI does not, which
  matters for the routing rules that act on gay, lesbian and bisexual subjects. It has the
  same item count as the AACS (6), so the six `aacs` slots in the consistency registry map onto
  it one to one.
- **Supplement: a 6-item observer form** (below), adapted from the TMF,
  for `anima_animus.polarity.observer`. The TMF has no published observer form.
- **The AACS is not adopted**: its verbatim item text is not printed in the article and it has
  one study. The article, now in hand, describes the six items (section 1.6 compares them with the
  TMF and lays out the owner's options); the choice is put to the owner (`TODO.md` §3).
- BSRI measures two separate scales; PAQ also scores two scales. Neither gives the single continuum the module defines.

**Sign convention fixed by this adoption:** 1 = very masculine, 7 = very feminine, the same
direction as the `presentation` routing input (1 very masculine … 7 very feminine), and the
consistency module's normalisation for presentation, (x − 1) / 6, applies unchanged.

**Change from the module document:** the scale is 7-point, not the AACS's 11-point. The
neutral band (routing research, section 3.2) is still the owner's to set; the TMF pilot means
(2.56 men, 5.28 women, on 1–7) and the Study 1 and 2 group means are the published norms
available for it.

### 1.3 Adopted items (TMF, self form)

Wording as printed in Kachel et al. (2016), Pilot Study, Table 1. Response scale 1 "very
masculine" to 7 "very feminine". Instruction (project wording): "Please rate yourself on each
statement."

| Id | Item |
|---|---|
| `tmf_1` | I consider myself as… |
| `tmf_2` | Ideally, I would like to be… |
| `tmf_3` | Traditionally, my interests would be considered as… |
| `tmf_4` | Traditionally, my attitudes and beliefs would be considered as… |
| `tmf_5` | Traditionally, my behavior would be considered as… |
| `tmf_6` | Traditionally, my outer appearance would be considered as… |

### 1.4 Drafted supplement: observer form (6 items)

Instruction: "Think of the person you are rating. Rate them on each statement." Response scale
1 "very masculine" to 7 "very feminine"; all items keyed toward the feminine pole. Items 1 and
3–6 are the TMF stems put in the third person. Item 2 replaces the TMF's "Ideally, I would like
to be…", which asks for the respondent's own ideal and cannot be answered by an observer.

| Id | Item | Keyed | Subscale | Profile key | Captures |
|---|---|---|---|---|---|
| `aa_pol_obs_1` | I consider this person as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | Observer's overall placement of the subject (TMF item 1 in third person). |
| `aa_pol_obs_2` | People who know this person well would consider them as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | How the subject is seen by those close to them. Replaces TMF item 2 ('Ideally, I would like to be…'), which asks for the respondent's own ideal and cannot be answered by an observer. |
| `aa_pol_obs_3` | Traditionally, this person's interests would be considered as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | Interests (TMF item 3 in third person). |
| `aa_pol_obs_4` | Traditionally, this person's attitudes and beliefs would be considered as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | Attitudes and beliefs (TMF item 4 in third person). |
| `aa_pol_obs_5` | Traditionally, this person's behavior would be considered as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | Behaviour (TMF item 5 in third person). |
| `aa_pol_obs_6` | Traditionally, this person's outer appearance would be considered as… | positive (higher = more feminine) | polarity observer | `anima_animus.polarity.observer` | Outer appearance, the persona as shown (TMF item 6 in third person). |

### 1.5 Scoring

- `anima_animus.polarity.self` = (mean of `tmf_1`…`tmf_6` − 1) / 6. Range 0–1; 0 = very
  masculine, 1 = very feminine. Requires 5 of 6 items.
- `anima_animus.polarity.observer` = (mean of `aa_pol_obs_1`…`6` − 1) / 6, same direction;
  requires 5 of 6 items. With more than one observer, the mean of their scores.
- `anima_animus.polarity.gap` = `polarity.self` − `polarity.observer`. Range −1 to 1; positive
  means the subject places themself further toward the feminine pole than the observer does.
  The self form includes an ideal item (`tmf_2`) that the observer form does not; the gap
  therefore mixes a small ideal-self component into the self side.

### 1.6 The AACS's six items beside the TMF and the observer form

The article (Chow & Jeffery 2018; `docs/research/aacs/paper.md`) describes the AACS's items:
the rater places P on an 11-point continuum, from extremely masculine through equally masculine
and feminine at the centre to extremely feminine, on six items. The table sets each beside the
adopted TMF self form (1.3) and the drafted observer form (1.4).

| AACS item (article's description; Table 1 name, loading) | TMF self form | Observer form |
|---|---|---|
| Where the rater thinks P should be (R_P, my reading; .961) | Partly: `tmf_2` "Ideally, I would like to be…" asks the subject's own ideal, not someone else's view of where they should be. If "should be" means where P should be placed on the continuum, the item is the rater's overall placement, and `tmf_1` is its self-form counterpart | Not covered as an ideal; if read as overall placement, `aa_pol_obs_1` "I consider this person as…" |
| Where the rater thinks P would place themself (P_P, my reading; .963) | In a self form this is the subject's own placement: `tmf_1` "I consider myself as…" | Not covered. `aa_pol_obs_2` asks how people who know the subject would see them, not how the subject sees themself |
| How P looks (PLOOK.S; .967) | `tmf_6` outer appearance | `aa_pol_obs_6` |
| How P feels (PFEELS; .974) | Not covered. The nearest, `tmf_4` attitudes and beliefs, is a different content | Not covered (`aa_pol_obs_4` is attitudes and beliefs) |
| What P does (PDOES; .961) | `tmf_5` behaviour | `aa_pol_obs_5` |
| What P's interests are (PINTERES; .687) | `tmf_3` interests | `aa_pol_obs_3` |

**Covered:** looks, does and interests in both forms; the placement items in part. **Not covered:**
how P feels, in either form. **In the TMF and not the AACS:** attitudes and beliefs (`tmf_4`,
`aa_pol_obs_4`) and, in the observer form, how others see the subject (`aa_pol_obs_2`).

**What differs besides the contents:**

- **Points.** AACS 11, TMF and observer form 7. The AACS labels its centre ("equally masculine
  and feminine") as well as its ends ("extremely"); the TMF labels its ends ("very"). The AACS's
  numbers and its low end are not given; the TMF's are 1 very masculine … 7 very feminine.
- **Wording frame.** The TMF stems say "Traditionally, … would be considered as…", which asks
  for the socially conventional reading; the AACS contents ask directly (how P looks, feels).
- **Rater.** The AACS was published as an observer rating only, by someone extremely close to P
  and known for at least three years. The TMF is a self form; the project's observer form sets
  no length of acquaintance. The article itself calls for a self-report replication.
- **Two perspective items.** The AACS's "should be" and "would place themself" items ask the
  rater to take a normative and a second-person perspective; the TMF has an ideal-self item
  (`tmf_2`) and the observer form a third-party item (`aa_pol_obs_2`).
- **Loadings.** Five AACS items load .961–.974; interests loads .687. The TMF pilot is one
  factor at 77%, α = .94.

**What the slots are now.** The six `aacs` slots of the consistency registry are claimed
twice. The registry labels them "AACS, self-rated", 11 points, text null; the anima / animus
scorer reads `aacs` items 1–6 as `tmf_1`…`tmf_6`, the TMF self form on 7 points (1.2;
`docs/modules/anima-animus-scorer.md` 3). The AACS article's contents are therefore recorded
beside the slots (`aacs_article` in `modules/consistency/registry/items.json`), not in them, and
the scorer is unchanged.

**What the waiting comparisons would need.** The registry's one AACS group,
`anima_presentation-aacs_self` (`presentation` against the six slots, scale level), is off
because the slots' scale has no values (`values_in_repo` false) and the direction is not
confirmed. To switch it on, whatever fills the slots:

1. wording in the slots, with its source (published and attributed, or the project's own and
   marked proposed);
2. numbered points with feminine high, so the scale normalises: `(x − 1) / 6` for a 1–7 form,
   `x / 10` for a 0–10 form;
3. the group's `direction_confirmed` set true (feminine high on both sides, no flip);
4. the slot order matching what the scorer reads, or the scorer's mapping changed with it.

The convergent checks in 5.1 that name the AACS (the observer form against the AACS) would need
an AACS-form observer block given by the same observers.

**The open stand-in.** `docs/research/aacs/open-alternatives.md` finds the TMF itself to be the
closest openly licensed instrument: the article is CC BY 4.0 (© 2016 Kachel, Steffens and
Niedlich), which allows reproduction, adaptation and commercial use with credit, a licence link
and a note of changes. Formal adoption would need that attribution line wherever the TMF text
is reproduced, a change notice for the observer form and the project's instruction, a choice
between the two end labels the article prints ("very" in Table 1, "totally" in Appendix A1),
and `direction_confirmed` on `anima_presentation-aacs_self`. It also notes two optional CC BY
items from Kraus et al. (2023), "How would other people generally describe you…" by appearance
and by behaviour (7-point, every point labelled), the nearest open counterpart of the AACS's
"would place themself".

**The choice, side by side** (put to the owner in `TODO.md` §3; nothing is decided here):

| | A. TMF in the slots, with attribution | B. AACS-form block, project wordings | C. Both |
|---|---|---|---|
| What fills the six `aacs` slots | The six TMF stems, 7 points, CC BY line; the slots relabelled as the TMF or kept as its alias | The slots stay as they are; the AACS form gets slots of its own (self and/or observer) | A in the slots; B in its own slots |
| Points | 7 | 11, numbered 0–10, feminine high | both |
| Contents | consider, ideal, interests, attitudes, behaviour, appearance | the article's six (should be, would place themself, looks, feels, does, interests) | both; "feels" only through B |
| Evidence | three samples, one-year retest, later uses α .89–.94 | none for these wordings; the article's α .964 belongs to its own unprinted wording and observer frame | as each |
| Scorer change | none (it already reads `aacs` 1–6 as `tmf_1`…`6`) | a new block to read; the TMF mapping untouched | as B |
| `anima_presentation-aacs_self` | can be switched on at once | switched on only if the group is moved to the new slots | on through A |
| Added length | none | 6 items per form | 6 items per form |

**Recommendation: C, with the AACS form as a self form first.** A turns the waiting comparison on
with a validated, openly licensed instrument at no cost in length; B adds what the TMF lacks (how
the person feels, the labelled centre, 11 points) and is the self-report form the article calls
for, and the observer AACS form can follow when the observer invite is built. Draft wordings for
both AACS forms, for the owner to approve or change, are in `docs/research/aacs/proposed-form.md`.

---

## 2. Gap 2: the anima/animus stage item bank

The module stores, for each figure, a spread over four stages and a face
(`anima_animus.anima.stage.1`…`.4`, `.anima.face`, `anima_animus.animus.stage.1`…`.4`,
`.animus.face`), scored for every subject. Stages: anima Eve, Helen, Mary, Sophia (Jung CW 16;
von Franz 1964); animus physical power, action, word, meaning (Emma Jung 1957; von Franz 1964).
Face: positive or negative (von Franz's negative animus: brutality, recklessness, empty talk,
silent obstinate ideas).

### 2.1 Survey

| Instrument | What it measures | Validation | Item text availability | Access |
|---|---|---|---|---|
| AACS (Chow & Jeffery 2018) | Masculine ↔ feminine position of a person, observer-rated. Not developmental stage. | See 1.1. | Items described in the article, verbatim wording not printed. | `full text` |
| TMF, BSRI, PAQ | Gender-role self-concept or traits. Not stage. | See 1.1. | See 1.1. | see 1.1 |
| **Pearson-Marr Archetype Indicator (PMAI)**, Pearson & Marr | Twelve archetypes (Innocent, Orphan, Warrior and so on) from Pearson's hero's-journey model. Does not measure anima/animus or its stages. | Manual published by CAPT (2003); a 2020 re-release. No independent psychometric study was found; item count and reliability not confirmed. | Published by CAPT / StoryWell. | `search result` |
| Dream-figure coding (Saiz et al. 2023; Dietze, Schredl & Gisch 2024) | Frequency of anima, animus and androgynous figures, or of male and female characters, in dream reports. | Saiz: 141 dreams of 9 dreamers; Dietze et al.: 55 homosexual and 64 heterosexual men. | Coding schemes, not self-report items. | `search result` (via the routing research) |
| Archetypal Integration & Individuation Assessment (AIIA) | Named in the module as a framework. | No published source found (module document). | — | — |

A web search for a validated anima/animus stage questionnaire returned none. One result
mentions an "Anima-Animus Scale" built in the 1980s for research use; no citation, items or
validation for it were found, and it is not counted here (`search result`).

### 2.2 Verdict

**Generate a new short instrument.** No extant instrument measures the stage of the anima or
animus, The drafted bank has two blocks of 16 items: 12 stage items (3 per
stage) and 4 face items (2 positive, 2 negative) per figure. Both blocks are given to every
subject, as the module requires.

Design notes:
- Items ask about the figures that move the subject (people they are drawn to or admire,
  dream figures, and figures in stories, art and religion), so that the same item reads the
  figure whether it is carried by a partner, a fantasy or an inner image. This follows the
  module's definition of the figure as what is projected and then integrated.
- Feminine and masculine figures are named as such, not as "women" and "men" only, so that a
  subject can answer whichever routing step decides their operative figure. The stage-1 and
  stage-2 items still name "a woman" and "a man" where the source's figure is a sexual or
  bodily one.
- Each stage's three items take one aspect of the source's description (for Eve: the body,
  care and comfort, dream and fantasy). The "Captures" column ties each item to the module's
  stage table.

### 2.3 Drafted items: anima block (16 items)

Instruction: "The statements below are about feminine figures that move you: real people you
are drawn to or admire, figures in your dreams, and figures in films, books, art or religion.
Answer for how things are now."
Response scale: 1 not at all true of me, 2 slightly true of me, 3 moderately true of me, 4 very
true of me, 5 completely true of me.

| Id | Item | Keyed | Subscale | Profile key | Captures |
|---|---|---|---|---|---|
| `aa_anima_s1_1` | What draws me to a woman or a feminine figure is mostly physical: her body, her closeness, her warmth. | positive | anima stage 1 | `anima_animus.anima.stage.1` | Eve: purely instinctual and biological relatedness; the feminine as body. |
| `aa_anima_s1_2` | I want a feminine presence near me to care for me or comfort me more than I want to know her as a person. | positive | anima stage 1 | `anima_animus.anima.stage.1` | Eve: relatedness at the level of need and care, the mother-stamped early form. |
| `aa_anima_s1_3` | The feminine figures in my dreams and fantasies are mostly about bodily desire or physical comfort. | positive | anima stage 1 | `anima_animus.anima.stage.1` | Eve: the image as it appears in fantasy and dream. |
| `aa_anima_s2_1` | I am drawn to feminine figures whose beauty seems almost like a work of art. | positive | anima stage 2 | `anima_animus.anima.stage.2` | Helen: the aesthetic level. |
| `aa_anima_s2_2` | A feminine figure can captivate me through romance and allure, and for a while I idealise her. | positive | anima stage 2 | `anima_animus.anima.stage.2` | Helen: the romantic level, still carrying sexual elements. |
| `aa_anima_s2_3` | The feminine figures who move me most are found in love stories, poetry, music or art. | positive | anima stage 2 | `anima_animus.anima.stage.2` | Helen: the figure carried by romantic and aesthetic forms. |
| `aa_anima_s3_1` | I feel a devotion toward a feminine figure, real or sacred, that is more reverent than romantic. | positive | anima stage 3 | `anima_animus.anima.stage.3` | Mary: love raised to spiritual devotion. |
| `aa_anima_s3_2` | A feminine figure I admire makes me want to be a better and kinder person. | positive | anima stage 3 | `anima_animus.anima.stage.3` | Mary: the figure as moral and spiritual ideal. |
| `aa_anima_s3_3` | I want to serve what a feminine figure stands for without asking anything back. | positive | anima stage 3 | `anima_animus.anima.stage.3` | Mary: devotion without possession. |
| `aa_anima_s4_1` | The feminine figures that matter most to me are those who carry wisdom: they see through to what is true. | positive | anima stage 4 | `anima_animus.anima.stage.4` | Sophia: wisdom beyond the holy and pure. |
| `aa_anima_s4_2` | When I am lost, an inner feminine voice or image guides me toward understanding. | positive | anima stage 4 | `anima_animus.anima.stage.4` | Sophia: the figure as inner guide to understanding. |
| `aa_anima_s4_3` | I relate to the feminine less as someone to love or worship than as a source of insight into life itself. | positive | anima stage 4 | `anima_animus.anima.stage.4` | Sophia: the step past devotion (stage 3) to wisdom. |
| `aa_anima_face_pos_1` | Contact with the feminine figures that fascinate me leaves me more alive, creative and in touch with my feelings. | positive | anima face positive | `anima_animus.anima.face` | Positive anima: the figure as giver of life, feeling and creativity. |
| `aa_anima_face_pos_2` | When a feminine side of me comes forward, I become more open and related to other people. | positive | anima face positive | `anima_animus.anima.face` | Positive anima: the function of relatedness. |
| `aa_anima_face_neg_1` | When a feminine side of me takes over, I become moody, touchy or resentful. | negative | anima face negative | `anima_animus.anima.face` | Negative anima: moods, irritability, touchiness. |
| `aa_anima_face_neg_2` | A feminine figure I am drawn to lures me toward choices that harm me. | negative | anima face negative | `anima_animus.anima.face` | Negative anima: the destructive lure (femme fatale). |

### 2.4 Drafted items: animus block (16 items)

Instruction: as for the anima block, with "masculine figures". Same response scale.

| Id | Item | Keyed | Subscale | Profile key | Captures |
|---|---|---|---|---|---|
| `aa_animus_s1_1` | What draws me to a man or a masculine figure is mostly physical strength and an imposing body. | positive | animus stage 1 | `anima_animus.animus.stage.1` | Man of physical power (Tarzan): the masculine as body and force. |
| `aa_animus_s1_2` | I admire masculine figures most when they are physically powerful: athletes, fighters, people who work with their bodies. | positive | animus stage 1 | `anima_animus.animus.stage.1` | Man of physical power: the 'muscle man' as ideal. |
| `aa_animus_s1_3` | The masculine figures in my dreams and fantasies are mostly about raw physical force. | positive | animus stage 1 | `anima_animus.animus.stage.1` | Man of physical power: the image in fantasy and dream. |
| `aa_animus_s2_1` | I am drawn to masculine figures who take the initiative and make things happen. | positive | animus stage 2 | `anima_animus.animus.stage.2` | Man of action (deed): initiative. |
| `aa_animus_s2_2` | A masculine figure who plans his course and carries it through boldly captivates me. | positive | animus stage 2 | `anima_animus.animus.stage.2` | Man of action: the capacity for planned action. |
| `aa_animus_s2_3` | I am drawn to the romantic, adventurous man who throws himself into life. | positive | animus stage 2 | `anima_animus.animus.stage.2` | Man of action, romantic variant (von Franz: Hemingway as man of action, Shelley as romantic man). |
| `aa_animus_s3_1` | I am drawn to masculine figures who think and speak well: teachers, writers, speakers, scholars. | positive | animus stage 3 | `anima_animus.animus.stage.3` | Man of the word: the professor, the clergyman, the orator. |
| `aa_animus_s3_2` | A masculine figure wins my respect mainly through his knowledge and his command of words. | positive | animus stage 3 | `anima_animus.animus.stage.3` | Man of the word: authority through word and knowledge. |
| `aa_animus_s3_3` | The masculine figures I admire most are those whose ideas and arguments change how I think. | positive | animus stage 3 | `anima_animus.animus.stage.3` | Man of the word: the figure as carrier of logos. |
| `aa_animus_s4_1` | The masculine figures that matter most to me are guides who open a spiritual path. | positive | animus stage 4 | `anima_animus.animus.stage.4` | Man of meaning (Gandhi): mediator of spiritual experience. |
| `aa_animus_s4_2` | An inner masculine figure helps me find the meaning in what happens to me. | positive | animus stage 4 | `anima_animus.animus.stage.4` | Man of meaning: the figure through which life takes on new meaning. |
| `aa_animus_s4_3` | I relate to the masculine less as strength or cleverness than as a source of purpose and spiritual direction. | positive | animus stage 4 | `anima_animus.animus.stage.4` | Man of meaning: the step past power, deed and word. |
| `aa_animus_face_pos_1` | When a masculine side of me comes forward, it gives me courage, focus and the power to act. | positive | animus face positive | `anima_animus.animus.face` | Positive animus: initiative, courage, enterprise. |
| `aa_animus_face_pos_2` | Contact with the masculine figures that fascinate me helps me think clearly and stand by my own judgement. | positive | animus face positive | `anima_animus.animus.face` | Positive animus: objectivity and the power of reflection. |
| `aa_animus_face_neg_1` | When a masculine side of me takes over, I become harsh, reckless or cutting. | negative | animus face negative | `anima_animus.animus.face` | Negative animus: brutality and recklessness. |
| `aa_animus_face_neg_2` | I get caught in fixed opinions or cold thoughts that I hold onto stubbornly, even when they cut me off from others. | negative | animus face negative | `anima_animus.animus.face` | Negative animus: empty talk and silent, obstinate ideas. |

### 2.5 Scoring

For each figure (shown for the anima; the animus is the same on its own items):

- d_k = (mean of the three stage-k items − 1) / 4, for k = 1…4.
- `anima_animus.anima.stage.k` = d_k / (d_1 + d_2 + d_3 + d_4). The four values sum to 1, so
  the read is a spread, and movement between stages shows as a shift of weight. Null if the
  sum is 0 (every stage item answered 1) or if any stage has fewer than 2 answered items.
- Face score F = mean(positive face items) − mean(negative face items), range −4 to 4.
  `anima_animus.anima.face` = `positive` if F > 0, `negative` if F < 0, null if F = 0 or
  unanswered. F itself is kept in the observation's derived scores.

The spread is relative: a subject who endorses every stage weakly and one who endorses every
stage strongly get the same spread. The raw stage means are kept in the observation's derived
scores so the write-up can say how strongly the figure is present.

---

## 3. Gap 3: the eight type modes (SL-TDI)

The module calls for independent continuous scores on the eight attitude-function modes
(`anima_animus.type.IS`, `.ES`, `.IN`, `.EN`, `.IT`, `.ET`, `.IF`, `.EF`), with no forced choice
between opposites, and a full ranking giving `.dominant`, `.auxiliary` and `.inferior` (the
least-deployed mode, which carries the anima/animus in Beebe's model).

### 3.1 Survey

| Instrument | Items, format, subscales | Validation studies | Item text availability | Access |
|---|---|---|---|---|
| **Singer-Loomis Type Deployment Inventory (SL-TDI)**, version 4.1 (Singer, Loomis, Kirkhart & Kirkhart 1996) | 20 hypothetical situations, each followed by 8 reactions, one per mode: 160 items. Each reaction rated for how often the respondent would make it, 1 = never to 5 = always. Scores the eight modes independently; aggregates to four functions and to introversion and extraversion. | Arnau, Thompson & Rosen (1997, ERIC ED414335): n = 305 undergraduates (40% male, mean age 19); α per mode .64 (IF) to .75 (EF) (IT .74, ET .74, EF .75, IS .67, ES .67, IN .74, EN .70); functions .79–.85; introversion and extraversion .90 each. Construct validity against the NEO-FFI: SL-TDI Extraversion–NEO Extraversion r = .36, Introversion–Neuroticism .31, Thinking–Conscientiousness .31, Intuition–Neuroticism .31, Feeling–Agreeableness .14; Intuition–Openness not found (r = .07). Against the PPSDQ: Feeling–T/F r = .34, Extraversion–E/I r = −.28, Intuition–S/N r = .13. Arnau, Rosen & Thompson (2000), *J. Anal. Psychol.* 45, 409–426: abstract reports strong support for reliability and validity and a test-retest analysis (`search result`; full text refused). Arnau et al. (1999), *Meas. Eval. Couns. Dev.*: SL-TDI and PPSDQ scores "reasonably reliable and valid" (`search result`, ERIC). Lee & Kim (2024), Korean version: n = 521 adults; α total .94, per mode EF .74, IF .61, ET .69, IT .73, ES .71, IS .69, EN .69, IN .76; MDS and classification supported the four bipolar dimensions (S–N not significant in the higher-distress cluster). | Published by Moving Boundaries (Gresham, OR); item text not publicly released. | `full text` (Arnau 1997; Lee & Kim 2024); `search result` (Arnau 2000) |
| Singer-Loomis Inventory of Personality (SLIP), 1984 experimental edition (the SL-TDI's predecessor) | 15 situations × 8 items, 120 responses; 5-point Likert-type scale. | Manual data reported in Shou (1993, ERIC ED356253): α per mode .56–.71 (mean .64), functions .73–.80, introversion .85, extraversion .88. | Published by Consulting Psychologists Press (1984); superseded by the SL-TDI. | `full text` (partial text layer of the ERIC PDF) |
| **Open Extended Jungian Type Scales (OEJTS)**, Jorgenson 2014/2015, version 1.2 | Described as 60 items in two sections (bipolar descriptions on a 5-point scale, then first-person statements); scores four MBTI-style dichotomies. Does not score the eight attitude-function modes. | Jorgenson's online development report (openpsychometrics.org, refused). No peer-reviewed validation found. | Released by Open Psychometrics as an open alternative to the MBTI. | `search result`, `recall` |
| **Gray-Wheelwright Jungian Type Survey (GW/JTS)**, 16th revision 1964 | 81 forced-choice items; three bipolar scales (I–E, S–U, T–F). No J–P, no eight modes. | Davis & Mattoon (2006), *European Journal of Psychological Assessment* 22(4), 233: n = 187 adults, with the MBTI and self- and peer-ratings; reliability I–E .72, S–U .70, T–F .38; I–E and S–U reasonable construct validity, T–F limited. Not reviewed by Buros (does not meet its criteria). A Korean 45-item short form (2018). | Availability not established. | `search result` |
| **Myers-Briggs Type Indicator (MBTI)**, Form M | Forced choice between opposites on four dichotomies (Form M: 93 items, `recall`). Gives a four-letter type; the eight modes are inferred from type dynamics, not scored. | Extensive literature (`recall`); its dichotomous assumption is the criticism the SL-TDI was built to answer (Arnau et al. 1997, `full text`). | Published by The Myers-Briggs Company. | `search result` |
| Personal Preferences Self-Description Questionnaire (PPSDQ), Thompson 1996 | 55 word-pair items and 38 sentence items, 7-point; four bipolar scales. | Arnau et al. (1997): α .83–.90; strong correlations with the NEO-FFI (e.g. E/I with Extraversion r = −.77). | "Unpublished instrument" (Arnau et al. 1997 reference list); no release found. | `full text` (as described in Arnau 1997) |
| Pearson-Marr Archetype Indicator | Twelve archetypes, not type modes. | See 2.1. | Published by CAPT. | `search result` |

### 3.2 Verdict

**Generate a new short instrument.** The SL-TDI is the only instrument with published
validation that scores all eight modes independently, and its items are not
released. Every open or semi-open alternative (OEJTS, GW/JTS, PPSDQ) and the MBTI score
bipolar dichotomies, which is the forced-choice structure the module rejects.

The drafted instrument keeps the SL-TDI's design principles (eight modes, each scored on its
own, frequency ratings from never to always, no forced choice) and none of its content or its
situation-and-reaction format: the items are first-person statements written from Jung's
definitions of the attitude-types (CW 6). Three items per mode, 24 in all. The SL-TDI is the convergent target for the pilot (section 5), if it is obtained.

### 3.3 Drafted items (24 items)

Instruction: "How often is each statement true of you? There are no right answers, and each
statement is rated on its own."
Response scale: 1 never, 2 rarely, 3 sometimes, 4 often, 5 always. All items keyed positive
for their mode.

| Id | Item | Keyed | Subscale | Profile key | Captures |
|---|---|---|---|---|---|
| `aa_type_ES_1` | I notice the physical details of a place the moment I walk in: colours, sounds, smells, who is there. | positive | ES | `anima_animus.type.ES` | Extraverted sensation: perception of the concrete object as it is. |
| `aa_type_ES_2` | I would rather do something hands-on right now than plan it or talk about it. | positive | ES | `anima_animus.type.ES` | Extraverted sensation: orientation to present, tangible reality. |
| `aa_type_ES_3` | I enjoy food, music, movement and surroundings for exactly what they are, without needing them to mean something. | positive | ES | `anima_animus.type.ES` | Extraverted sensation: enjoyment of sensation without reading meaning into it. |
| `aa_type_IS_1` | A smell, a sound or a texture brings back an old moment so vividly that I feel I am in it again. | positive | IS | `anima_animus.type.IS` | Introverted sensation: the subjective sensory impression and its stored traces. |
| `aa_type_IS_2` | When I take something in, what stays with me is my own inner impression of it more than the thing itself. | positive | IS | `anima_animus.type.IS` | Introverted sensation: the subjective component of perception. |
| `aa_type_IS_3` | I rely on what I have personally experienced before to judge what is in front of me now. | positive | IS | `anima_animus.type.IS` | Introverted sensation: the present compared against stored concrete experience. |
| `aa_type_EN_1` | When I meet a new person or situation, I see at once what it could turn into. | positive | EN | `anima_animus.type.EN` | Extraverted intuition: perception of the possibilities in the outer object. |
| `aa_type_EN_2` | Once a project is settled, I grow restless and want to move on to the next possibility. | positive | EN | `anima_animus.type.EN` | Extraverted intuition: leaving the realised for the possible. |
| `aa_type_EN_3` | I spot opportunities in the world around me that other people have not noticed yet. | positive | EN | `anima_animus.type.EN` | Extraverted intuition: scanning the environment for what is not yet there. |
| `aa_type_IN_1` | Images, symbols or dreams come to me that seem to point to where things are heading. | positive | IN | `anima_animus.type.IN` | Introverted intuition: perception of inner images and their direction. |
| `aa_type_IN_2` | I have hunches about the hidden meaning of events that I could not explain step by step. | positive | IN | `anima_animus.type.IN` | Introverted intuition: perception through the unconscious, not by steps. |
| `aa_type_IN_3` | My inner world of images and visions feels as real to me as the outer one. | positive | IN | `anima_animus.type.IN` | Introverted intuition: the inner object as reality. |
| `aa_type_ET_1` | I sort out a messy situation by setting out the facts, the goal and the steps to reach it. | positive | ET | `anima_animus.type.ET` | Extraverted thinking: ordering by objective data and external aims. |
| `aa_type_ET_2` | I judge an idea by whether it works and can be checked against evidence. | positive | ET | `anima_animus.type.ET` | Extraverted thinking: criteria taken from outside the subject. |
| `aa_type_ET_3` | I organise people and resources so that a job gets done efficiently. | positive | ET | `anima_animus.type.ET` | Extraverted thinking: logic applied to the outer world. |
| `aa_type_IT_1` | I keep working an idea over in my head until its logic fits together, whether or not it is useful. | positive | IT | `anima_animus.type.IT` | Introverted thinking: thinking toward the idea, not the fact. |
| `aa_type_IT_2` | I question the definitions and assumptions behind what others take for granted. | positive | IT | `anima_animus.type.IT` | Introverted thinking: the subjective, critical examination of premises. |
| `aa_type_IT_3` | I build my own frameworks for understanding things rather than adopting the standard ones. | positive | IT | `anima_animus.type.IT` | Introverted thinking: inner conceptual structure. |
| `aa_type_EF_1` | I sense the mood of a group and act to keep things warm and harmonious. | positive | EF | `anima_animus.type.EF` | Extraverted feeling: feeling in accord with the situation and others. |
| `aa_type_EF_2` | I take care to say and do what is fitting for the people and the occasion. | positive | EF | `anima_animus.type.EF` | Extraverted feeling: valuation by collective and situational standards. |
| `aa_type_EF_3` | I express appreciation and sympathy to people openly. | positive | EF | `anima_animus.type.EF` | Extraverted feeling: feeling expressed toward the object. |
| `aa_type_IF_1` | I hold values so deep that I rarely speak of them, yet they decide what I will and will not do. | positive | IF | `anima_animus.type.IF` | Introverted feeling: inner valuation that is seldom shown. |
| `aa_type_IF_2` | I feel things intensely inside while showing little on the surface. | positive | IF | `anima_animus.type.IF` | Introverted feeling: 'still waters run deep'. |
| `aa_type_IF_3` | I know at once whether something is right or wrong for me, even when I cannot give reasons. | positive | IF | `anima_animus.type.IF` | Introverted feeling: valuation by an inner standard. |

### 3.4 Scoring

- `anima_animus.type.<MODE>` = (mean of the mode's three items − 1) / 4, range 0–1, for each of
  IS, ES, IN, EN, IT, ET, IF, EF. Requires 2 of 3 items.
- Rank the eight scores. `anima_animus.type.dominant` = the highest, `.auxiliary` = the second
  highest, `.inferior` = the lowest (the module's "least-deployed" mode). Where modes tie for a
  rank, every tied mode is listed for it.
- Because every item is keyed in the same direction, a respondent's general tendency to agree
  raises all eight scores together. The ranking, which is what names the inferior function, is
  not changed by it; the absolute scores are.

---

## 4. Summary

| Gap | Extant candidates | Verdict | Drafted items |
|---|---|---|---|
| 1. Polarity | AACS (items described, wording not printed); TMF; BSRI (Mind Garden); PAQ | Adopt the TMF self form plus a 6-item observer supplement | 6 (observer form) + 6 adopted TMF items |
| 2. Stage item bank | None measures stage. Adjacent: AACS, TMF, BSRI, PAQ (gender role); PMAI (CAPT; other archetypes); dream coding schemes | Generate new | 32: anima 16 (12 stage, 4 face), animus 16 (12 stage, 4 face) |
| 3. Type modes | SL-TDI (Moving Boundaries, not released); SLIP (superseded, CPP); OEJTS (bipolar); GW/JTS (bipolar); MBTI (bipolar); PPSDQ (unpublished) | Generate new | 24 (3 per mode) |

---

## 5. Validation status

**None of the 62 drafted items (6 polarity observer, 16 anima, 16 animus, 24 type) has any
published reliability or validity evidence.** They have not been administered to anyone. The
adopted TMF self form carries the evidence in section 1.1; its observer adaptation does not
inherit it.

### 5.1 Evidence each set needs

| Set | Internal consistency | Test-retest | Convergent correlation | Structure | Pilot size |
|---|---|---|---|---|---|
| Polarity observer form (6) | α or ω for the 6 items | Same observer, 2–4 weeks | With the TMF self form completed by the same subject (self–observer agreement), and with an AACS-form block if the owner adopts one (1.6); with the `presentation` routing input | One factor, as in the TMF | 100 subject–observer pairs; 85 pairs detect r = .30 at 80% power (α = .05, two-tailed) |
| Anima block (16) and animus block (16) | α or ω per stage triplet and per face pair (a 3-item scale needs inter-item r ≈ .40 to reach α ≈ .67) | 2–4 weeks for the spread and face; the stage model predicts slow change, so later retakes test movement, not error | No stage instrument exists. Proposed: stage 1 with SOI-R Desire, stage 4 with the TMF and with ego development where measured; face with the borderline composite's affective-instability axes; the AACS and TMF for discriminant evidence (stage should not reduce to polarity) | 4-factor model per figure (CFA) against a 1-factor model | 200 minimum, 300 for an 8-factor CFA over both blocks |
| Type modes (24) | α or ω per mode | 2–4 weeks | With the SL-TDI, per mode; failing that, at the function and attitude level with the OEJTS or the GW/JTS, and with NEO-FFI or BFI Extraversion and Openness as Arnau et al. (1997) did | 8 correlated factors (CFA); and the SL-TDI's three aggregation levels | 300 (8-factor CFA with 24 items) |

### 5.2 How the system's own data could accumulate it

The Universal Profile stores every answer as an immutable, timestamped observation, and the
consistency module compares overlapping questions (`docs/OBJECTIVE.md` section 3;
`docs/modules/consistency.md`). From those:

1. **Internal consistency.** Item-level responses are already stored. Once a block has
   n ≥ 200 first administrations, compute α and ω per subscale and the item-total
   correlations, and recompute at each further 100.
2. **Test-retest.** Retakes append. For subjects with two administrations 14–60 days apart,
   compute the intraclass correlation per subscale score and per profile key; the dominant and
   inferior modes and the operative-figure stage peak can be checked for agreement (kappa).
3. **Self–observer agreement.** Each observer rating is a separate observation of
   `polarity.observer`; the correlation of `polarity.self` with `polarity.observer` across
   subjects is the convergent coefficient for the observer form.
4. **Convergent evidence inside the system.** Register these as overlap groups in
   `modules/consistency/registry/overlaps.json`, status `proposed`, for the owner to decide:
   - `presentation` (routing input) ↔ TMF self, scale level; this replaces the pending
     `anima_presentation-aacs_self` group, which waits on a numbered AACS-form block (1.6);
   - TMF self item 6 (outer appearance) ↔ `presentation`, item level;
   - observer form ↔ TMF self, scale level (the gap itself);
   - SOI-R Desire (items 7–9) ↔ anima and animus stage 1, scale level;
   - QCAE Affective Empathy ↔ the EF mode, scale level.
   The consistency module's divergence rate and the subject's written explanations then show
   which items are misread.
5. **Structure.** At n ≥ 300, fit the CFA models in 5.1 and drop or rewrite items whose
   loadings fall below .40.
6. **External convergence.** A one-off administration of the SL-TDI to a pilot
   subsample (n ≥ 85) is the only route to the convergent coefficient the type block needs;
   the system cannot generate it from its own data.
