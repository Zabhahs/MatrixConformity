# SOI-R: Revised Sociosexual Orientation Inventory

**Source of record:** Penke, L., & Asendorpf, J. B. (2008). Beyond global sociosexual
orientations: A more differentiated look at sociosexuality and its effects on courtship and
romantic relationships. *Journal of Personality and Social Psychology, 95*, 1113–1135.
Items, manual and norms are published by the author at
https://www.larspenke.eu/research/soi-r.html ("Please feel free to use them in your research!").

## Construct

Sociosexual orientation is the tendency to engage in sexual relationships without deeper
emotional commitment. The SOI-R measures three facets separately: **Behavior**, **Attitude**
and **Desire**.

## Items (9-point version)

Instruction: "Please respond honestly to the following questions:"

| # | Item | Response scale |
|---|---|---|
| 1 | With how many different partners have you had sex within the past 12 months? | 0, 1, 2, 3, 4, 5–6, 7–9, 10–19, 20 or more |
| 2 | With how many different partners have you had sexual intercourse on one and only one occasion? | same as item 1 |
| 3 | With how many different partners have you had sexual intercourse without having an interest in a long-term committed relationship with this person? | same as item 1 |
| 4 | Sex without love is OK. | 1 (strongly disagree) to 9 (strongly agree) |
| 5 | I can imagine myself being comfortable and enjoying "casual" sex with different partners. | 1 to 9, as item 4 |
| 6 | I do not want to have sex with a person until I am sure that we will have a long-term, serious relationship. | 1 to 9, as item 4 |
| 7 | How often do you have fantasies about having sex with someone you are not in a committed romantic relationship with? | 1 to 9 frequency scale |
| 8 | How often do you experience sexual arousal when you are in contact with someone you are not in a committed romantic relationship with? | 1 to 9 frequency scale |
| 9 | In everyday life, how often do you have spontaneous fantasies about having sex with someone you have just met? | 1 to 9 frequency scale |

Frequency scale for items 7–9: 1 never; 2 very seldom; 3 about once every two or three
months; 4 about once a month; 5 about once every two weeks; 6 about once a week; 7 several
times per week; 8 nearly every day; 9 at least once a day.

## Scoring (from the Short Manual)

1. Code items 1–3 as: 0 = 1, 1 = 2, 2 = 3, 3 = 4, 4 = 5, 5–6 = 6, 7–9 = 7, 10–19 = 8,
   20 or more = 9.
2. Reverse-code item 6.
3. Aggregate (sum or average):

| Score | Items | Internal consistency (α) |
|---|---|---|
| Behavior | 1–3 | .85 |
| Attitude | 4–6 (6 reversed) | .87 |
| Desire | 7–9 | .86 |
| Global sociosexual orientation | 1–9 | .83 |

If items 1–3 are given with an open response format, recode the answers to the rating scale
(0 = 1, 1 = 2, … 20 to max = 9) before scoring. In that format, items 2, 4 and 7 of the
original SOI can be added so the original SOI total can also be calculated.

## 5-point version

The manual offers this version for less test-experienced samples.

| Items | Alternatives (coded 1–5) |
|---|---|
| Behavior (1–3) | 0; 1; 2–3; 4–7; 8 or more |
| Attitude (4–6) | 1 (strongly disagree) to 5 (strongly agree) |
| Desire (7–9) | never; very seldom; about once a month; about once a week; nearly every day |

In an online sample of 8,549, α was .83 (total), .81 (Behavior), .82 (Attitude) and
.85 (Desire).

## Interpretation, per the author

"Sociosexuality is a dimensional construct and thus measured continuously with the SOI-R.
There is no natural cut-off for a categorization of individuals as 'restricted' vs.
'unrestricted'. I strongly recommend that you analyze SOI-R data dimensionally."

Norms for both versions are published as PDFs on the author's page.

## Norms

The author's norm tables for both versions are in `modules/soir/norms.json`, transcribed as
published; files, URLs, dates and terms in `docs/research/soir-norms/source.md`.

- **What they give.** Mean (M), SD, alpha and N per scale (Behavior, Attitude, Desire, global) and
  sex (male, female), with Cohen's d of the sex difference. Means and SDs, not percentiles.
- **Samples.** 9-point: 2,708 German-speaking participants of an online study on PSYTESTS.de,
  aged 18-50, heterosexual and sexually experienced (Study 1 of Penke & Asendorpf, 2008); tables
  for all subjects, by education and by age (18-20, 21-25, 26-30, 31-35, 36-40, >40). 5-point:
  8,549 participants of the same site, no age range given; tables for all subjects, by sexual
  orientation, and, for heterosexual participants, by education and by age (18-20 to 36-40, 41-45,
  >45).
- **Basis.** Item averages: the files do not say so, but every mean lies inside the item range and
  Behavior means below 3 cannot be sums. This is the repository's basis. A score stored as a sum is
  divided by its item count before it is read (`modules/soir/norms.py`, `to_item_mean`); the
  5-point form is read against its own tables.
- **Reading a score** (`norms.z`): `(item average - M) / SD` in the age table of the form taken: a
  position, with no cut-off (docs/VISION.md eleventh statement; `docs/audit/instrument-council/resolution.md`
  A). No percentile is derived. Proposed (`norms.json`, `use`): the age table of each file; '>40'
  read as 41-50 (the 9-point sample's age range), '>45' with no upper end (none is stated).
- **The row** (`norms.row_sex`): `subject.gender_identity` (man → male, woman → female), else
  `subject.sex_at_birth` if male or female, else the pooled row of both sexes for the age group,
  exact from the published N, M and SD (`norms.pooled_row`): M = (n₁M₁ + n₂M₂)/N, SD² =
  [(n₁−1)SD₁² + (n₂−1)SD₂² + n₁n₂/N·(M₁−M₂)²]/(N−1). Only the `subject.*` keys are read: they are
  the one store of both answers; Anima / Animus session answers are not.
- **Age**: whole years from `subject.birth.date` to the take. Outside a table's groups (under 18;
  over 50 on the 9-point form) the nearest group is read and marked `age_outside_table`, and the
  insight names that group in words. A negative age (a birth date after the take) is refused.
- **Where it is stored.** The scorer writes the row used and z per scale on the observation,
  `extra.norm` (`{row: {sex, sex_from, age, group, age_outside_table, table, page, file, form}, z,
  m, sd}`), when the profile holds a birth date; nothing is added to the profile keys. A refusal
  is kept as `extra.norm_refused`. This is the one computation of the norm position: the gather
  carries `extra.norm` with the SOI-R `measure`, and the insight `SOIR-NORM-POSITION` reads that
  stored block and says in words which facet sits furthest from its group's mean and on which side
  (`docs/modules/insights.md` 11.4). It does not recompute it from the profile at read time.

## Profile dimensions

`soir.behavior`, `soir.attitude`, `soir.desire`, `soir.global`, `soir.desire_behavior_gap` (behaviour minus desire)

The norm position (see Norms) is a set of keys since 2026-12-12; since T8 (2026-12-19) a new take stores none of them and they are worked out when the take is opened, from its answers and the About you answers it points to, while a take stored before keeps them (docs/VISION.md,
fifteenth statement; before, the take's `extra.norm`): `soir.norm.sex` (male, female or pooled: the row
read), `soir.norm.group` (its age group), `soir.norm.age_outside_table`, `soir.norm.z.behavior`,
`soir.norm.z.attitude`, `soir.norm.z.desire`, `soir.norm.z.global` (standard deviations from the group's
mean), `soir.norm.mean.behavior`, `soir.norm.mean.attitude`, `soir.norm.mean.desire`,
`soir.norm.mean.global` (the group's published means), and `soir.norm.refused` (why no position could be
read). Where the row was found (table, page, file, form, the age and the key that chose the sex) and the
group's SDs are provenance, in `extra.norm_source`.

**What a new take stores (2026-12-19, docs/design/essence.md, Build plan group 3; T8 of docs/OPEN-ITEMS.md, decided by
delegation).** The nine answers (`extra.item_codes`, filed as answer rows), the provenance (`extra.norm_source`
included), `readings_version` (the version of modules/soir/readings.py) and `about_you_from`: for the birth date and
for each answer the norm row's sex is read from, the observation it was given in at the take (none when "About you"
was not yet answered). No `soir.*` value. `work_out` in modules/soir/readings.py makes the facets and the gap from the
answers, and the norm position (`soir.norm.sex`, `group`, `age_outside_table`, `refused`, `z.behavior`, `z.attitude`,
`z.desire` and `mean.*`) from the answers, the pointed-to answers and the published table, when the vessel is opened.
Because the take points to the answers it was scored with, a gender identity saved later, or a birth date entered
again, does not change its position. `soir.norm.z.global` and `soir.norm.mean.global` are removed (nothing reads
them). A take stored before keeps the norm keys it stored; one whose pointers cannot be followed keeps them too.

SOI-R is no longer a Borderline feed (seventeenth statement: it lies below Tiferet). The 0-1 sex-area and
avoidance readings that Borderline derived from the gap are not stored (nineteenth statement); the insights
that read SOI-R beside Borderline compute them from `soir.behavior` and `soir.desire`.

## Decisions council rulings (proposed)

`docs/audit/decisions-council/resolution.md` §4 and `rulings.json` `formulas.soir`; proposed until the owner ratifies them.

- **Aggregation: average, 9-point form by default.** Facet = mean of its three coded items;
  global = mean of all nine (item 6 reversed: 10 − x on the 9-point form, 6 − x on the 5-point
  form). Range 1-9 (1-5 on the 5-point form) for facets and global alike.
- **Minimum answered:** 2 of 3 items per facet, 7 of 9 for the global.
- **Form:** the 5-point form is accepted and recorded as `observation.form`; `observation.aggregation`
  is `average`. One range for facets and global serves the Borderline feed
  `soir.desire_behavior_gap` and retest agreement, and a mean tolerates a missing item.

Added on 2026-12-20 (group 7 of the essence change, docs/design/essence.md; resolutions X4 and T1 of docs/OPEN-ITEMS.md, decided by delegation): SOI-R works out the polar line SEX, `soir.polar.sex` (X4), the record of the line from the nine answers on the form the take was answered on (9-point or 5-point). It leaves on Tzadi. Nothing of this is stored by any take: it is worked out when the vessel is opened, by `modules/polar/home.py` (a library over `modules/polar/score.py`), held `passage` in the registry, and leaves on Tzadi with its other readings. A person's screen shows none of it. A take with no answers of the sphere has none, and an old take (stored before its answers) none. See docs/modules/polar.md and docs/design/polar-axes.md section (g).
