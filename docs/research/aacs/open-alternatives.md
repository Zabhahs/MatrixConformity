# AACS: openly licensed alternatives (search record)

Target: an instrument that could stand in for the Anima-Animus Continuum Scale (Chow & Jeffery
2018; 6 items, 11-point, observer-rated, masculine ↔ feminine) and that may be used and
reproduced freely. The project owner asked for "the AACS or an open source version"
(`docs/VISION.md`, tenth statement). This record covers the open-source version. The search for
the AACS's own text is in `paper.md` and `citing-works.md`, and the project's proposed AACS-form
wordings are in `proposed-form.md`.

Date of search: 2026-12-12.

## Access marks

- **read**: I read it from the source in this session: the article's full text on PMC, its
  Europe PMC full-text XML, or its supplementary file.
- **search extract**: seen only in web-search result text, not opened.

## Network limits met

These hosts were refused by this session's network policy or did not resolve. Nothing was done
to get round the blocks.

| Host | What it would have given |
|---|---|
| ipip.ori.org | IPIP scale pages and item keys (CPI-keyed masculinity/femininity scales) |
| www.midss.org | Measurement Instrument Database for the Social Sciences search |
| api.osf.io | OSF licence fields (Gender Self-Report project, GERAS data) |
| journals.sagepub.com (HTTP 403), www.asanet.org, core.ac.uk | Magliozzi, Saperstein & Westbrook (2016), *Socius*: item text and licence |
| miss.psychopen.eu | Japanese adaptation of the Magliozzi et al. scales |
| www.surveypractice.org | Cassino (2020), gender-identity scales in telephone surveys |
| wwwn.cdc.gov | NCHS cognitive testing report on gender-identity items |
| d.lib.msu.edu | Mosher (1987) dissertation with an "Anima-Animus Scale" appendix |
| openpsychometrics.org | Not retried. `docs/instruments/jungian.md` §0 records it as refused. Open Sex Role Inventory (OSRI) and its terms |

Reached: pmc.ncbi.nlm.nih.gov (some pages served a bot check to curl, but WebFetch got through),
www.ebi.ac.uk (Europe PMC REST: search, full-text XML, supplementary files). PsyArXiv and OSF
were searched only through web search.

---

## 1. What the gap is

From `docs/instruments/jungian.md` §1, `docs/modules/anima-animus.md` §2,
`docs/modules/anima-animus-scorer.md` §3, `docs/modules/consistency.md` and
`modules/consistency/registry/` as they stand on 2026-12-12:

- **Adopted:** the TMF (Kachel, Steffens & Niedlich 2016) self form, 6 items, 1 very masculine …
  7 very feminine, for `anima_animus.polarity.self`. A drafted 6-item observer form
  (`aa_pol_obs_1`…`6`, also 7-point, TMF stems in the third person) serves
  `anima_animus.polarity.observer`. The AACS is not adopted.
- **The six `aacs` slots:** exam `aacs` in `items.json` is labelled "Anima-Animus Continuum
  Scale (AACS), self-rated". It has 6 items with text null and scale `aacs11` (11 points, no
  values in the repo), and the slots now hold the article's contents in its order (should be,
  would place themself, looks, feels, does, interests). Their one overlap group,
  `anima_presentation-aacs_self`, is off until the slots have wordings, numbered points and a
  confirmed direction. The scorer, however, reads `aacs` items 1–6 as `tmf_1`…`tmf_6` (self,
  7-point). So the slots are claimed twice: by the registry as an 11-point AACS-form self block,
  and by the scorer as the TMF.
- **What is left open:** an instrument for those slots that the project may reproduce, with
  wording, numbered points and a sign. The AACS article prints none of these and is not openly
  licensed (`paper.md`).

---

## 2. Comparison of candidates

"Commercial use" means use in a product that is sold, as the licence text states it. "Not
established" means no licence or terms were seen.

| # | Instrument | Items, scale, anchors | Construct; closeness to the AACS and to the project's use | Reliability and validity | Where the items are published | Licence or terms (quoted) | Commercial use | Access |
|---|---|---|---|---|---|---|---|---|
| 1 | **Traditional Masculinity-Femininity scale (TMF)**. Kachel, S., Steffens, M. C., & Niedlich, C. (2016). Traditional masculinity and femininity: Validation of a new scale assessing gender roles. *Frontiers in Psychology*, 7, 956. doi:10.3389/fpsyg.2016.00956 | 6. Bipolar 7-point: Table 1 gives "1—'very masculine' to 7—'very feminine'"; Appendix A1 gives "1 (totally masculine) to 7 (totally feminine)" for the pilot and Studies 2–3 (the two wordings differ; see §3.1). Study 1 used two unipolar 1–7 ratings. | Self-ascribed position between masculine and feminine on one continuum ("gender-role self-concept"). Closest open match to the AACS: same item count, one factor, bipolar, and the same contents for looks, behaviour and interests. Differs from the AACS in having no "feels" item, an ideal-self item and an attitudes item, the "Traditionally, … would be considered as…" frame, 7 points not 11, and self-rating not observer-rating. | Pilot n = 306, α = .94, one factor 77%. Study 1 (126 women): α .89/.90, separated lesbian, bisexual and heterosexual women where the BSRI did not. Study 2: α .86/.89, one-year retest in men r = .75 (all from `jungian.md` §1.1, read). Later uses: Weirich & Simpson (2018, *PLoS ONE*, CC BY), speakers α = .94 (n = 37), listeners α = .89 (n = 21), self-ascribed and listener-attributed masculinity correlated (abstract); Büttner, Rudert & Kachel (2025, *PSPB*, CC BY), α = .91 in 72 targets. | Article Table 1 (PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC4932111/); Appendix A1 in the supplement DataSheet1.docx, with the original German wording | "This is an open-access article distributed under the terms of the Creative Commons Attribution License (CC BY). The use, distribution or reproduction in other forums is permitted, provided the original author(s) or licensor are credited and that the original publication in this journal is cited, in accordance with accepted academic practice. No use, distribution or reproduction is permitted which does not comply with these terms." Licence link in the XML: https://creativecommons.org/licenses/by/4.0/. "Copyright © 2016 Kachel, Steffens and Niedlich." | **Yes**. CC BY 4.0 allows any purpose, commercial included, and adaptation, on condition of attribution, a link to the licence and an indication of changes. | read (Europe PMC XML `permissions` element; supplement read) |
| 2 | **Sex/gender self-concept items of the INGER project (KORA study)**. Kraus, U., Jacke, K., Dandolo, L., Debiak, M., Fichter, S., et al. (2023). Operationalization of a multidimensional sex/gender concept for quantitative environmental health research and implementation in the KORA study. *Frontiers in Public Health*, 11, 1128918. doi:10.3389/fpubh.2023.1128918 | 4 items, all 7-point with every point labelled: "very masculine, mainly masculine, little masculine, as feminine as masculine, a little feminine, mainly feminine, very feminine". Two are TMF items 1–2 (self, ideal); two are "how would other people generally describe you", by appearance and by behaviour, "Modified from Wylie et al." | Self-placement plus **reflected appraisal**: how the subject thinks others see them. The second pair is the nearest open counterpart to the AACS's "where P would place themself", seen the other way round. Same direction as the TMF (masculine low). | N = 3,742 (KORA, Germany): distributions only; missing 4.7–6.9% on the continuum items. No reliability or validity coefficients for these items. | Article Table 1 (PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC10152671/) | "This is an open-access article distributed under the terms of the Creative Commons Attribution License (CC BY). The use, distribution or reproduction in other forums is permitted, provided the original author(s) and the copyright owner(s) are credited and that the original publication in this journal is cited, in accordance with accepted academic practice. No use, distribution or reproduction is permitted which does not comply with these terms." | **Yes** (CC BY, as row 1). The two Wylie-derived items are the authors' modification of a work not under CC BY (row 3). The article's licence covers its own wording. | read |
| 3 | **Socially assigned gender nonconformity**. Wylie, S. A., Corliss, H. L., Boulanger, V., Prokop, L. A., & Austin, S. B. (2010). *Sex Roles*, 63, 264–276. doi:10.1007/s11199-010-9798-y | 2 items (appearance, style or dress; mannerisms), 7-point "Very feminine" … "Equally feminine and masculine" … "Very masculine", every point labelled. Note: feminine is the low end, the reverse of the TMF. | How the subject thinks others would describe their gender expression (reflected appraisal). An observer perspective given by the subject, not a true observer rating. | Cognitive interviews, n = 82 (ages 18–30). Inter-item Spearman r = .74 (non-transgender females) and .68 (males), .39 in transgender subgroups. Separated transgender from non-transgender respondents. No α or retest. A school-specific one-item variant is an optional question on some district YRBS questionnaires (search extract; PMC5836796 read for the wording). | PMC author manuscript, Table IV (https://pmc.ncbi.nlm.nih.gov/articles/PMC3783339/) | No licence or terms of use seen. PMC labels it an NIH Public Access author manuscript; the final version is the publisher's (Springer). | Not established | read |
| 4 | **Gradational femininity and masculinity scales**. Magliozzi, D., Saperstein, A., & Westbrook, L. (2016). Scaling up: Representing gender diversity in survey research. *Socius*, 2. doi:10.1177/2378023116664352 | Reported as four unipolar 7-point (0–6) ratings: how feminine and how masculine you see yourself, and how feminine and how masculine others see you | Self-placement and reflected appraisal, on two unipolar scales rather than one continuum | Two US national pilot studies (search extract); coefficients not seen | *Socius* (open-access journal); page refused (403) | Not seen. *Socius* is an open-access journal, but this article's licence was not read. | Not established | search extract |
| 5 | **Gender Self-Report (GSR)**. Strang, J. F., et al. (2023). *American Psychologist*. doi:10.1037/amp0001117 | 30 items (28 scored), 4-point "always true" … "never true". Female-Male Continuum factor of 16 items (e.g. "I think of myself as female."). | Gender identity in a multidimensional model; its Female-Male Continuum is identity (female/male), not masculine/feminine expression or role | Study 1 N = 1,654 (ages 10–77); FMC EAP reliability .87; no retest | PMC author manuscript (https://pmc.ncbi.nlm.nih.gov/articles/PMC10697610/); items and calculator at an OSF view-only link (OSF refused) | No licence stated on the PMC page as read; the article does not say the GSR is free to use | Not established | read (PMC); OSF not reached |
| 6 | **Multi-Gender Identity Questionnaire (Multi-GIQ)**. Joel, D., et al. (2013), *Psychology & Sexuality*, 5, 291–321. Items printed in Jacobson, R., & Joel, D. (2018), *Archives of Sexual Behavior*, 47, 2407–2426 (CC BY 4.0) | 24 items, 5-point frequency (Always … Never), some with "Not relevant" | Feeling as a woman, as a man, as both or neither, and dysphoria. Not a masculine-feminine continuum: no item asks for a placement on one. | Paired-item r .75–.91; N = 4,756. No validity coefficients. | Jacobson & Joel 2018 appendix (PMC6245116) | Jacobson & Joel: "This article is distributed under the terms of the Creative Commons Attribution 4.0 International License". The questionnaire is from an earlier Taylor & Francis paper, so the CC BY grant covers that article's reproduction of it, not the questionnaire's own copyright. | CC BY for the 2018 article; not established for the instrument | read |
| 7 | **Open Sex Role Inventory (OSRI)**, Open Psychometrics | 44 beta items, 1–5; masculinity and femininity scored separately (search extracts disagree on 20 or 44 items in v1.0) | Gender-role traits on two scales (BSRI-style, androgyny model), not one continuum; self only | Online sample of about 316,000 (secondary source); no peer-reviewed validation seen | openpsychometrics.org (refused) | Not seen. One secondary site says "permissions and fees are generally waived for individual use"; that is not a licence. | Not established | search extract |
| 8 | **IPIP scales keyed to the CPI**: Forcefulness/Masculinity (B-MS), Timidity/Femininity (B-FM), Sentimentality/Femininity | 10 items each (B-MS 4+/6−, B-FM 2+/8−); IPIP standard 5-point accuracy scale (not seen here) | Personality-trait content correlated with CPI masculinity and femininity, not a self-placement on a continuum | IPIP–CPI r = .65 (B-FM) and .66 (Sentimentality/Femininity), Eugene-Springfield sample n = 501 (search extract) | ipip.ori.org (refused) | IPIP statement as given in the search extract: the items and scales "are in the public domain, which means that one can copy, edit, translate, or use them for any purpose without asking permission and without paying a fee" (search extract, not read) | Yes, if the public-domain statement holds (search extract) | search extract |
| 9 | **GERAS**. Gruber, F. M., Distlberger, E., Scherndl, T., Ortner, T. M., & Pletzer, B. (2020). *European Journal of Psychological Assessment*, 36(4), 612–623 | Masculinity and femininity scales over personality, cognition, and activities and interests; 7-point (search extract) | Gender-related attributes on separate scales | Psychometric paper (not read) | PMC7116055 (not retrieved; Europe PMC full text empty) | Europe PMC metadata: licence "cc by-nc-nd". No-derivatives would bar an observer adaptation or an 11-point form. | No (NC) | search extract and metadata |
| 10 | **Anima-Animus Scale (AAS)**. Mosher, D. G. (1987). *Jungian typology in relation to gender and psychopathology: An exploratory study* (PhD dissertation, Michigan State University) | Not seen. Scale printed in the dissertation's Appendix A (search extract). | The only Jungian anima/animus instrument found apart from the AACS. Construct validity "supported" in 120 undergraduates (search extract). | Not seen | d.lib.msu.edu (refused) | Not seen. A dissertation without a stated open licence stays under the author's copyright. | Not established | search extract |
| — | BSRI (Bem 1974), PAQ / PAQ-8 | See `jungian.md` §1.1 | Two separate scales, not one continuum | — | — | BSRI is published commercially (Mind Garden); no open licence was found for the PAQ or PAQ-8 | No / not established | per `jungian.md`; search extract (PAQ-8) |

No openly licensed instrument measuring anima or animus as Jung described them was found. The
only Jungian-specific candidates are the AACS (copyrighted, item text not printed) and Mosher's
1987 AAS (not reached; terms not seen).

---

## 3. Item text of the best candidates

Quoted exactly from the sources. Both articles are under CC BY, which allows reproduction with
attribution.

### 3.1 TMF (row 1)

Source: Kachel, Steffens & Niedlich (2016), *Frontiers in Psychology* 7, 956, Table 1 and
Appendix A1 (supplement DataSheet1.docx). Licence: CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/), © 2016 Kachel, Steffens and Niedlich. Read.

| No. | English (Table 1 / Appendix A1) | Original German (Appendix A1) |
|---|---|---|
| 1 | I consider myself as … | Ich empfinde mich selbst als… |
| 2 | Ideally, I would like to be… | Idealerweise wäre ich gern… |
| 3 | Traditionally, my interests would be considered as… | Traditionellerweise würden meine Interessen angesehen werden als… |
| 4 | Traditionally, my attitudes and beliefs would be considered as… | Traditionellerweise würden meine Einstellungen und Ansichten angesehen werden als… |
| 5 | Traditionally, my behavior would be considered as… | Traditionellerweise würde mein Verhalten angesehen werden als… |
| 6 | Traditionally, my outer appearance would be considered as… | Traditionellerweise würde meine äußere Erscheinung angesehen werden als… |

Anchors as printed:
- Table 1 note: "Scale ranged from 1—'very masculine' to 7—'very feminine.'"
- Appendix A1: "Scales ranged from 1 (not at all masculine) to 7 (totally masculine) and from 1
  (not at all feminine) to 7 (totally feminine) in Study 1 and from 1 (totally masculine) to 7
  (totally feminine) in the pilot study and in Studies 2-3."

The two end labels differ ("very" in Table 1, "totally" in Appendix A1). `jungian.md` §1.3 uses
"very". The article prints no participant instruction; the adopted instruction is the
project's own. The acknowledgements say: "The TMF was originally developed by MS and Kornelia
Schertzl."

### 3.2 INGER self-concept items (row 2)

Source: Kraus et al. (2023), *Frontiers in Public Health* 11, 1128918, Table 1. Licence: CC BY.
Read. These are the authors' English renderings of items fielded in German.

Internalized sex/gender roles (from TMF items 1–2):

> "The following statements relate to how feminine or masculine you perceive yourself to be.
> Please describe yourself by selecting the answer that best fits you. a) I mostly perceive
> myself as.. b) Ideally I would like to be…"

Externalized sex/gender expressions ("Modified from Wylie et al."):

> "How would other people generally describe you… … based on your appearance, clothing style,
> and other visual characteristics?" "… based on your behaviors?"

Scale for all four: "7-point scale: very masculine, mainly masculine, little masculine, as
feminine as masculine, a little feminine, mainly feminine, very feminine".

The Wylie et al. (2010) items (row 3) are not quoted, because no licence for them was seen.

---

## 4. Is the adopted TMF itself the open version?

**Yes, by its published terms.** The article carries CC BY 4.0 (row 1, read from the
`permissions` element of the Europe PMC XML). The six stems and the anchors are in the article
body (Table 1), so they are under that licence. The supplement (Appendix A1, with the German
wording) is distributed with the article. Its licence is not stated separately; I take it to be
covered by the article's licence, but no source says so.

What CC BY 4.0 allows, and what it requires (from the licence the article links to):
- Use, reproduction and distribution for any purpose, **commercial included**.
- **Adaptation**, so a third-person observer form, a reworded stem or an 11-point response scale
  is allowed.
- Conditions: credit the authors, cite the original article, link the licence, and **indicate if
  changes were made**. The drafted observer form (`aa_pol_obs_*`) is such a change. The repo
  does not yet carry the licence line or a change notice for it.

What CC BY does not settle: the TMF is not the AACS. Its contents and frame differ (§2, row 1;
`jungian.md` §1.6), and its evidence is for the 7-point self form in German samples.

## 5. Would an 11-point observer form built on the TMF fill the six slots?

**Legally yes, structurally only in part.**

- **Licence:** CC BY 4.0 allows rescaling the TMF to 11 points and putting it in the third
  person, with a change notice. No permission is needed.
- **Format:** it would match the AACS's format (6 items, 11 points, observer).
- **But the slots are registered as self-rated.** `items.json` labels exam `aacs` "self-rated":
  "these slots are for a self-rated use, the self-report form the article calls for". An
  observer form does not fit them as registered. The registry's own route (`jungian.md` §1.6)
  gives the observer form slots of its own.
- **Content order clash:** the slots now hold the AACS's contents (should be, would place
  themself, looks, feels, does, interests). The TMF has attitudes and beliefs where the AACS has
  "feels", and an ideal item where the AACS has "should be". A TMF-based form would cover looks,
  does and interests; it would not cover "feels".
- **Scorer clash:** the scorer already maps `aacs` 1–6 to `tmf_1`…`tmf_6` (7-point self). An
  11-point form in the same slots would need that mapping changed.
- **Duplication:** a 7-point TMF-based observer form already exists (`aa_pol_obs_1`…`6`).
  Rescaling it to 11 points gives a second observer form.
- **Evidence:** none. The TMF's α, factor structure and norms belong to the 7-point self form.
  An 11-point version can be rescaled linearly for comparison, `(x − 1)/6` against `x/10`, but it
  is a new form until administered.

**Two coherent ways to fill the six slots with open material.** Both are the owner's choice.
1. **TMF self, 7-point (what the scorer already assumes).** Put the six TMF stems in the `aacs`
   slots with their CC BY attribution. Set `aacs11` to the TMF's 1–7, feminine high. Relabel the
   exam as the TMF, or keep the slots as a TMF alias. This fills the slots with a validated open
   instrument and lets `anima_presentation-aacs_self` run. It gives up the AACS's 11 points and
   its contents.
2. **TMF stems on 11 points, self-rated (keeps the registry's 11-point AACS-shaped slots).** Use
   CC BY adaptation, 0 very masculine … 10 very feminine, with a change notice. The scorer
   mapping must change, and the form has no validation. An 11-point observer twin would need its
   own slots.

The wordings in `proposed-form.md` are project text written from the article's descriptions,
not the AACS's printed items. They raise no licence question, but they are not an open version
of a validated instrument either.

---

## 6. Recommendation

**Use the TMF (Kachel, Steffens & Niedlich 2016, CC BY 4.0) as the open-source stand-in for the
AACS.** Fill the six `aacs` slots with it in its published 7-point self form (§5, way 1). This
is what the scorer already does, and it adds no new instrument.

Reasons:
1. **Licence:** it is the only candidate whose licence I read and which allows reproduction,
   adaptation and commercial use (CC BY 4.0). Rows 3–10 have no licence seen, a non-commercial
   no-derivatives licence (GERAS), or were not reachable.
2. **Construct:** it is the closest open match: a single bipolar masculine ↔ feminine continuum,
   6 items, one factor, sharing three of the AACS's six contents (looks, does, interests).
3. **Evidence:** it has the strongest evidence of any open candidate: three samples, a one-year
   retest, separation of sexual-orientation groups, and later uses at α .89–.94.
4. **No duplication:** it is already adopted and already mapped by the scorer, so the slots need
   wording and scale metadata, not a new form.

**Optional addition:** the two INGER "how would other people generally describe you" items
(row 2, CC BY, same 7-point direction and every point labelled). They add the reflected-appraisal
perspective the AACS has in its "where P would place themself" item, which neither the TMF nor
the observer form asks. Their evidence is descriptive only (N = 3,742).

**Not recommended as the open version:** an 11-point TMF-based observer form in these slots
(§5). It is allowed by the licence, but the slots are registered as self-rated, it duplicates
`aa_pol_obs_*`, and it has no evidence. If the owner wants the AACS's 11 points, way 2 (self,
11-point, change notice) fits the slots better.

## 7. What adoption in the repo would need

These are the licence's conditions and the registry's own requirements, listed for the owner. No
rule is proposed beyond them.

1. **Attribution and licence line** wherever the TMF text is reproduced (`jungian.md` §1.3, the
   exam definition, `modules/instruments/jungian.json`, the `aacs` slots): authors, title,
   *Frontiers in Psychology* 7:956, doi:10.3389/fpsyg.2016.00956, "CC BY 4.0", and a link to
   https://creativecommons.org/licenses/by/4.0/.
2. **A change notice** for every adaptation: the third-person observer form (`aa_pol_obs_*`,
   item 2 replaced), the project's instruction text, and any 11-point version.
3. **Registry:** in `modules/consistency/registry/items.json`, for exam `aacs` items 1–6:
   - text: the TMF stems;
   - `text_kind`: published, CC BY 4.0;
   - `response_scale`: points 7, anchors 1 very masculine … 7 very feminine, `values_in_repo` true
     (or, for way 2, 11 points 0–10);
   - item order: TMF order;
   - label: no longer "AACS" (or noted as a TMF alias).
4. **Overlap group** `anima_presentation-aacs_self`: set `direction_confirmed` true (feminine high
   on both sides, no flip) once the scale values are in. The council's "not assessable" reason
   then no longer applies.
5. **Scorer:** no change for way 1 (it already maps `aacs` 1–6 to `tmf_1`…`6`). Way 2 needs a new
   mapping and an 11-point normalisation.
6. **Anchor wording:** pick "very" (Table 1, as now) or "totally" (Appendix A1), since the
   article uses both.
7. **Optional:** add the INGER reflected-appraisal pair as two items with their own ids and CC BY
   attribution to Kraus et al. (2023).

---

## 8. Sources

Read:
- Kachel, Steffens & Niedlich (2016). https://pmc.ncbi.nlm.nih.gov/articles/PMC4932111/;
  XML https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4932111/fullTextXML; supplement
  https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4932111/supplementaryFiles
- Kraus et al. (2023). https://pmc.ncbi.nlm.nih.gov/articles/PMC10152671/
- Wylie et al. (2010). https://pmc.ncbi.nlm.nih.gov/articles/PMC3783339/
- YRBS gender-expression item as used in PMC5836796: https://pmc.ncbi.nlm.nih.gov/articles/PMC5836796/
- Strang et al. (2023). https://pmc.ncbi.nlm.nih.gov/articles/PMC10697610/
- Jacobson & Joel (2018). https://pmc.ncbi.nlm.nih.gov/articles/PMC6245116/
- Weirich & Simpson (2018), *PLoS ONE*, doi:10.1371/journal.pone.0209226 (PMC6301784, XML)
- Büttner, Rudert & Kachel (2025), *PSPB* (PMC12361700, XML)
- Bauer et al. (2017), *PLoS ONE*, PMC5444783 (CC BY): checked; no masculine-feminine items

Search extract only:
- Magliozzi, Saperstein & Westbrook (2016), doi:10.1177/2378023116664352
- IPIP CPI table, https://ipip.ori.org/newCPITable.htm
- OSRI: https://scales.arabpsychology.com/?p=322907 (secondary)
- GERAS: https://search.r-project.org/CRAN/refmans/psychTools/html/GERAS.html; Europe PMC metadata
- Mosher (1987): https://d.lib.msu.edu/etd/20099
- PAQ-8: https://strathprints.strath.ac.uk/97968/
