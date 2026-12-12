# SOI-R: the author's published files

Pulled on 2026-12-12, on the owner's instruction ("SOI-R pull the published files & reproduce
them in the repo"). Lars Penke publishes the SOI-R on his own page,
https://www.larspenke.eu/en/research/soi-r.html (the German page is
https://www.larspenke.eu/de/forschung/soi-r.html). Every file below was linked from that page and
downloaded over HTTPS with no error. "Last modified" is the server's `Last-Modified` header.

| File | What it is | URL | Last modified | Pages | SHA-256 |
|---|---|---|---|---|---|
| `Penke_Asendorpf_2008_-_SOI-R.pdf` | "The JPSP publication on the SOI-R": Penke & Asendorpf (2008), *JPSP* 95, 1113–1135 | https://www.larspenke.eu/pdfs/Penke_Asendorpf_2008_-_SOI-R.pdf | 2011-11-14 | 23 | `2a36401c503bf2621fb1769730dc90af3cd722afc869c113fb6b5c8b5cdaa734` |
| `SOI-R Manual.pdf` | "A short manual for the SOI-R": scoring, item keys, the 5-point version, the 9-point items | https://www.larspenke.eu/pdfs/SOI-R%20Manual.pdf | 2011-11-14 | 3 | `2edd3fcffd3056ac5d3a7c82817f6a31590f58096412fef8393d45d52178c111` |
| `SOI-R_english_9.doc` | "SOI-R items with 9-point response scales" | https://www.larspenke.eu/pdfs/SOI-R_english_9.doc | 2011-11-14 | 2 | `65a7239c7cc21cb016af9b1de951fcdad761aa455ec06e69ad5eeac7de063047` |
| `SOI-R_english_5.doc` | "SOI-R items with 5-point response scales" | https://www.larspenke.eu/pdfs/SOI-R_english_5.doc | 2011-11-28 | 2 | `b06025e275a21b8bc67396571b229b3146a8b050248369fe908ca1495ad8e248` |
| `SOI-R_norms_-_9-point_response_scale.pdf` | "Norms for the 9-point response scale version of the SOI-R" | https://www.larspenke.eu/pdfs/SOI-R_norms_-_9-point_response_scale.pdf | 2011-11-14 (PDF made 2008-11-06) | 3 | `b339bc191a405a389d5b9ff35b4e2517c2bae63055eafbb6f94aacaa721d0351` |
| `SOI-R_norms_-_5-point_response_scale.pdf` | "Norms for the 5-point response scale version of the SOI-R" | https://www.larspenke.eu/pdfs/SOI-R_norms_-_5-point_response_scale.pdf | 2011-11-14 (PDF made 2008-11-06) | 4 | `a6a46b129bd20abb219f9797e8c8d42beaeccbfa8a056a7483cc2484440f8dca` |

The page also links translations of the SOI-R into other languages
(https://www.larspenke.eu/en/translated-soi-r.html); they were not pulled.

## Terms of use, as the author states them

On the SOI-R page:

> On this site you can find the official English items of the SOI-R. **Please feel free to use
> them in your research!** In addition, you can find a short manual (incl. item keys) and norms
> for the SOI-R.

> **A note on scoring the SOI-R:** Sociosexuality is a dimensional construct and thus measured
> continuously with the SOI-R. There is no natural cut-off for a categorization of individuals as
> "restricted" vs. "unrestricted". I strongly recommend that you analyze SOI-R data
> dimensionally.

> If you have any further questions, or if you want to provide an adaptation of the SOI-R in a
> different language, please don't hesitate to write me an email. I would also be happy to learn
> about studies that use the SOI-R.

In the Short Manual: "The SOI-R can be cited as: Penke, L., & Asendorpf, J. B. (2008). Beyond
global sociosexual orientations: A more differentiated look at sociosexuality and its effects on
courtship and romantic relationships. Journal of Personality and Social Psychology, 95,
1113-1135."

The article's first page reads "Copyright 2008 by the American Psychological Association". The
norm files and the manual carry no copyright or licence line.

## What is in the repository

- `modules/soir/norms.json`: every table of both norm files (216 rows: alpha, N, M, SD and
  Cohen's d), with the file name, URL, page, sample description and size of each. The items and
  scoring were already in `docs/modules/soi-r.md`; the article and the files themselves are not
  copied into the repository.
- `modules/soir/norms.py`: the reading of a score against the tables (`docs/modules/soi-r.md`,
  Norms).

## The norm files

**9-point version.** "Sample: 2,708 German-speaking participants of a online study hosted on
www.PSYTESTS.de. This is the sample on which Study 1 in Penke and Asendorpf (2008) is based. Age
range 18-50. This sample did not include homosexual or sexually inexperienced individuals."
Tables: all subjects (1,026 men, 1,682 women); by highest educational degree (four groups); by age
(18-20, 21-25, 26-30, 31-35, 36-40, >40).

**5-point version.** "Sample: 8,549 German-speaking participants of a online study hosted on
www.PSYTESTS.de." No age range is given. Tables: all subjects (2,728 men, 5,821 women on
Behavior); by self-reported sexual orientation (heterosexual, bisexual, homosexual); by highest
educational degree (five groups) and by age (18-20, 21-25, 26-30, 31-35, 36-40, 41-45, >45), both
"only self-reported heterosexual participants".

Each table gives, per scale (SOI-R Behavior, Attitude, Desire, and the total "SOI-R") and sex,
Alpha, N, M and SD, and Cohen's d of the sex difference. They are means and standard deviations,
not percentiles.

**Scoring basis.** The files do not say whether a scale score is a sum or an average. Every mean
lies inside the item range (1-9, 1-5), and Behavior means below 3 cannot be sums of three items
coded from 1, so the figures are item averages, the basis the repository uses (average, 9-point
form by default). A score stored as a sum is divided by its item count before it is read against
them (`norms.to_item_mean`). The 5-point form has its own tables; nothing is converted between
forms.

**What adds up.** The age groups add up to their parent table exactly, for every scale and sex (9-point:
all subjects; 5-point: heterosexual participants). The education groups do not (9-point: 1,016 of
1,026 men, 1,639 of 1,682 women), nor do the orientation groups (5-point: 2,700 of 2,728 men,
5,801 of 5,821 women); the files do not say why. Cohen's d agrees with the means and SDs to 0.02
or better on the 9-point file, and to 0.06 on the 5-point file (bisexual participants, Desire:
0.75 published, 0.69 from the means and pooled SD). The figures are kept as published.

**Not on the page.** The task brief names Penke (2011), the SOI-R chapter in the *Handbook of
Sexuality-Related Measures*, as the norms' source. The author's page does not carry it; the norm
files cite only Penke & Asendorpf (2008) and the PSYTESTS samples.

## How the transcription was checked

1. `pdftotext -layout`, page by page, parsed into rows (every row of every table, 216 in all).
2. A second reading with an independent extractor (pdfplumber), compared row by row with the
   first, page included: no difference.
3. The 9-point "All subjects" table compared with Table 2, Study 1, of the article: equal.
4. `modules/soir/tests/test_norms.py` checks what the source implies: eight rows (four scales,
   two sexes) in every group; means inside the item range; the age groups present for every sex and
   adding up to their parent; the samples' sizes; Cohen's d's sign and size against the means; the
   article's Table 2.
