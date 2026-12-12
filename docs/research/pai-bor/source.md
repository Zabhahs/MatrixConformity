# PAI-BOR: the Pittsburgh deposit and its codebooks (source record)

The owner pointed to this deposit for the PAI-BOR item wordings (`docs/VISION.md`, tenth
statement). This file records what the deposit is, what its rights statement says, and exactly
what PAI-BOR material it holds. The item table in section 5 is the repository's copy of the
wordings: `python3 -m consistency build` reads it into the registry, and the exam definition
`modules/exams/defs/paibor.json` is built from the registry.

Retrieved: 2026-12-12.

## 1. Retrieval

- Landing page: `https://d-scholarship.pitt.edu/concern/generic_works/809b0828-91bc-484c-a21c-26d77a5cad84`,
  fetched with `curl` once the owner allowed the host (HTTP 200).
- The four file links (`https://d-scholarship.pitt.edu/downloads/<file set id>?locale=en`) answered
  HTTP 403 with a Cloudflare challenge page ("Just a moment... Enable JavaScript and cookies to
  continue"; header `cf-mitigated: challenge`). This came from the site, not the session's network
  policy.
- The owner downloaded the two codebooks in a browser and put them in the session. Text was read
  from the `.docx` XML with a plain extractor. The `.sav` data files were not downloaded and are
  not needed for the wordings.

File set ids are paired with names by their order on the landing page.

| File (deposit name) | File set id | SHA-256 of the copy read |
|---|---|---|
| `35408_Couples_PAIBOR_NEW_FINAL.sav` | `5c080cb6-38c8-4495-8829-bbb5a09239b9` | not downloaded |
| `35408_Couples_PAI-BOR_codebook.docx` | `6a115942-d10f-4fb1-9ee9-ce85c0297cf9` | `c17ef04a2010f65acf43452106d4ac2e0e0abb46a5db26a2703b8fa7279c5bb5` |
| `35408_Emotion_and_Interpersonal_Functioning_PAI_BOR_final.sav` | `07805695-8ed0-4dae-823f-c0569d1eab01` | not downloaded |
| `35408_Emotion_and_Interpersonal_Functioning_PAI-BOR_codebook.docx` | `7273fa51-ce16-4d0c-9762-3680f4001df6` | `6bc3322f8bd44e7785658246779f62a325377ae31af6a6c4670b4d9cac577e2b` |

## 2. The work

| | |
|---|---|
| Title | Personality Assessment Inventory-Borderline Scale (PAI-BOR) - Personality Studies |
| Creator | Pilkonis, Paul |
| Year | 2018 (Date Created 2018-10-11; Collection Date 2007 - 2017; last modified 12/19/2025) |
| Type | Dataset ("Type: Other, Dataset"): data files and codebooks, not a thesis or an article |
| Repository | D-Scholarship@Pitt, University of Pittsburgh (Hyku Commons) |
| Identifier | `https://d-scholarship.pitt.edu/35408` |
| Funder | NIMH |
| Studies | "Emotion and Interpersonal Functioning" (codebook study label EIFB) and "Couples" |
| Codebook authorship (file properties) | created by Giertych, Rachel; last modified by Mattia, Alexis; company UPMC; EIFB codebook 2017-06-12 to 2018-05-15, Couples codebook 2018-01-26 to 2018-05-14 |

The landing page's description quotes Stepp et al. (2014): the PAI-BOR "contains 24 items rated
on a four-point scale (0=false to 3=very true)", with four subscales of six items each, and gives
two example items, "My attitude about myself changes a lot" and "My relationships have been
stormy". Its references are Jackson & Trull (2001); "L.C. Morey, Personality assessment
inventory: professional manual, 1991, Psychological Assessment Resources, Odessa, FL"; and Stepp,
Scott, Morse, Nolf, Hallquist & Pilkonis (2014), *Comprehensive Psychiatry*, 55(3), 657-666.

## 3. Rights, as the landing page states them

- License: "Creative Commons BY-ND Attribution-NoDerivatives 4.0 International"
- Rights statement: "Copyright Not Evaluated"
- "Copyright Holder(s): None"

The instrument is Morey's PAI, published by Psychological Assessment Resources (the landing
page's own reference). The PAI-BOR wordings belong to the PAI's publisher
(`docs/modules/borderline.md` §6). The deposit's licence and rights statement are the
repository's; they do not say who holds the copyright in the item wordings. Licences are settled
later by the owner's ruling ("build first, billing is far away", `docs/VISION.md`, third
statement), and the owner plans to replace this instrument with the project's own matrix
(tenth statement). Using the wordings in a paid product is therefore a licence question the owner
has deferred.

## 4. What the codebooks contain

Both codebooks are two pages long (Word's page count). Each has a header block (instrument name,
study, "Measurement Label: PAI-BOR", "Measurement ID: 45", the `.sav` file name, the valid case
summary) and one table of serial numbers, questions and possible values. The two files are
identical apart from the study name, the `.sav` file name and the number of cases (EIFB: Intake,
Participant, 258 cases).

Page numbers are Word's last rendered layout (a `.docx` has no fixed pages). In the EIFB codebook,
page 1 holds the header and serials 19400-19414 (19414 runs onto page 2), and page 2 holds
19415-19423 and the scoring rows 29000-29004. In the Couples codebook, page 2 starts at 19414.

| Material | In the codebooks? | Where (EIFB codebook) |
|---|---|---|
| Full item wordings, 24 items | Yes, serials 19400-19423 | pp. 1-2 |
| Response anchors | Yes: "0 = False, Not at all true", "1 = Slightly true", "2 = Mainly true", "3 = Very true" (printed in the Possible Values cell at 19400, and again at 19415) | pp. 1, 2 |
| Item-to-subscale key | Yes: scoring rows 29000 Affective Instability, 29001 Identity Problems, 29002 Negative Relationships, 29003 Self-harm, six items each | p. 2 |
| Reverse-scored items | Yes, marked `r` in the scoring rows: 19406, 19413, 19418, 19411, 19419, 19423 | p. 2 |
| Scoring rules | Yes: each subscale is the sum of its six items (reversed where marked); 29004 "PAI Total" = 29000 + 29001 + 29002 + 29003 | p. 2 |
| Norms, T-scores, cut-off | No | |
| Instructions or question stem, time frame | No | |
| Feature labels (the network paper's short labels) | No | |
| PAI item numbers (positions in the full PAI) | No; the codebook numbers items by its own serials | |

The codebook gives no cut-off. The 38 used for the High BPD group is Southward & Cheavens' (2018),
as `docs/modules/borderline.md` §6 records.

## 5. The items

Wordings as printed in the codebooks, including the apostrophes (’) and the slip in 19423
("I’m carefully about how I spend my money."), which is copied as it stands and not corrected.
Item = the repository's feature number (`docs/modules/borderline.md` §6). RS = marked `r` in the
codebook's scoring rows. Subscale = the scoring row that lists the serial. Page = EIFB codebook.

| Item | Serial | Wording | RS | Subscale | Page | Feature label (borderline.md §6) |
|---|---|---|---|---|---|---|
| 1 | 19400 | My mood can shift quite suddenly. |  | Affective Instability | 1 | Sudden mood shifts |
| 2 | 19401 | My attitude about myself changes a lot. |  | Identity Problems | 1 | Attitude about self changes |
| 3 | 19402 | My relationships have been stormy. |  | Negative Relationships | 1 | Stormy relationships |
| 4 | 19403 | My moods get quite intense. |  | Affective Instability | 1 | Intense moods |
| 5 | 19404 | Sometimes I feel terribly empty inside. |  | Identity Problems | 1 | Chronic emptiness |
| 6 | 19405 | I want to let certain people know how much they’ve hurt me. |  | Negative Relationships | 1 | Let people know they've hurt me |
| 7 | 19406 | My mood is very steady. | RS | Affective Instability | 1 | Steady mood (RS) |
| 8 | 19407 | I worry a lot about other people leaving me. |  | Identity Problems | 1 | Worry about people leaving |
| 9 | 19408 | People once close to me have let me down. |  | Negative Relationships | 1 | People let me down |
| 10 | 19409 | I have little control over my anger. |  | Affective Instability | 1 | Little control over anger |
| 11 | 19410 | I often wonder what I should do with my life. |  | Identity Problems | 1 | Wonder about life |
| 12 | 19411 | I rarely feel very lonely. | RS | Negative Relationships | 1 | Rarely lonely (RS) |
| 13 | 19412 | I sometimes do things so impulsively that I get into trouble. |  | Self-harm | 1 | Do things impulsively |
| 14 | 19413 | I’ve always been a pretty happy person. | RS | Affective Instability | 1 | Happy person (RS) |
| 15 | 19414 | I can’t handle separation from those close to me very well. |  | Identity Problems | 1-2 | Can't handle separation |
| 16 | 19415 | I’ve made some real mistakes in the people I’ve picked as friends. |  | Negative Relationships | 2 | Mistakes in picking friends |
| 17 | 19416 | When I’m upset, I typically do something to hurt myself. |  | Self-harm | 2 | Hurt self when upset |
| 18 | 19417 | I’ve had times when I was so mad I couldn’t do enough to express all my anger. |  | Affective Instability | 2 | Can't express all of anger |
| 19 | 19418 | I don’t get bored very easily. | RS | Identity Problems | 2 | Don't get bored (RS) |
| 20 | 19419 | Once someone is my friend, we stay friends. | RS | Negative Relationships | 2 | Stay friends with people (RS) |
| 21 | 19420 | I’m too impulsive for my own good. |  | Self-harm | 2 | Too impulsive |
| 22 | 19421 | I spend money too easily. |  | Self-harm | 2 | Spend money easily |
| 23 | 19422 | I’m a reckless person. |  | Self-harm | 2 | Reckless person |
| 24 | 19423 | I’m carefully about how I spend my money. | RS | Self-harm | 2 | Careful about money (RS) |

Scoring rows as printed (p. 2):

| Serial | Name | Formula |
|---|---|---|
| 29000 | Scoring: Affective Instability | 19400+ 19403 + 19406r + 19409 + 19413r + 19417. |
| 29001 | Scoring: Identity Problems | 19401 + 19404 + 19407 + 19410 + 19414 + 19418r. |
| 29002 | Scoring: Negative Relationships | 19402 + 19405 + 19408 + 19411r + 19415 + 19419r. |
| 29003 | Scoring: Self-harm | 19412 + 19416 + 19420 + 19421 + 19422 + 19423r. |
| 29004 | Scoring: PAI Total | 29000+29001+29002+29003. |

## 6. Verbatim, adaptation or labels; and the mapping

- **What the items are.** The codebooks hold full item wordings, recorded by a University of
  Pittsburgh study as the PAI-BOR it administered. They are not labels. The two example items the
  landing page quotes from Stepp et al. (2014) match serials 19401 and 19402 word for word. The
  publisher's form is not in hand, so it cannot be checked here whether every wording is letter
  for letter the published one. One visible slip, "carefully" in 19423, shows the codebook is a
  transcription.
- **Anchors.** The codebook's 0-3 anchors ("False, Not at all true" ... "Very true") are what the
  repository now uses. `docs/instruments/borderline-and-pas.md` §2 had them from recall as
  "False, Slightly True, Mainly True, Very True".
- **Subscale name.** The codebook calls the second subscale "Identity Problems";
  `docs/modules/borderline.md` §6 (after Southward & Cheavens) says "Identity Disturbance". The
  registry and exam use the codebook's name.
- **Mapping to the repository's feature numbers.** The codebook numbers items 19400-19423 and gives
  no item numbers 1-24. The mapping 19400 = 1 … 19423 = 24 was checked label by label against the
  24 feature labels of `docs/modules/borderline.md` §6 (the labels in the registry's `paibor`
  entries come from that table): every wording corresponds to the label in the same position, and
  the six items marked `r` are exactly the six features marked RS (7, 12, 14, 19, 20, 24). No label
  and wording disagree. The mapping is therefore checked, not stated by either source.
