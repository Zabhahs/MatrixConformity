# Reflection: research for phase 13b

Written for the owner on 2026-12-26. This is research and a proposal. Nothing is built.

## Why this exists

The owner's sixth statement asks for journaling and reflection screens that lead a person through self-run DBT, CBT, ABA or ACT exercises, chosen from their profile. The owner decided (O24) that the exercises are researched from sources first, and that the owner then approves the table and the texts. This folder is that research.

| File | What it holds |
|---|---|
| `exercises.md` | 22 exercises: steps, prompts, fields, time, sources |
| `exercises.proposed.json` | the same exercises as data, for the later builder |
| `mapping.md` | the proposed table from profile to exercise (decision J-R1) |

## What was found

1. **All four methods have parts a person can write alone.** There are 5 exercises for DBT, 6 for CBT, 5 for ABA and 6 for ACT.
2. **ABA works alone in one part only: self-management.** `docs/design/open-points.md` asked how much of ABA can be done alone. The answer is choosing one behaviour, recording it, changing the surroundings, agreeing help and ticking off steps. In the studies read, people were usually taught these by someone else.
3. **Most of the wording is ready to approve, and some is missing.** Of 91 prompts, 4 are short phrases from a source and 79 are paraphrases. The other 8 are empty and wait for the owner. Six of the 79 paraphrases rest on a search result only.
4. **Nine of the 27 table rows rest on published evidence.** Only four of those are about something close to the exercise itself. The other 18 rows are judgement, and each is marked.
5. **The evidence comes from a different setting.** The treatment studies used for the table enrolled people in a treatment, mostly with a therapist or trainer. This round found no study of these exercises given without saying what they are, and it did not search for one specifically. So the evidence does not show how well they work in the app.

## How it was checked

- **Opened online: 27 articles**, all on PubMed Central. Nine were read as page text at the cited passage. The others were read through a tool that returns short quotations and summaries, and it did not always reach the end of a long page. None was read in full.
- **Not opened: the books and the public worksheets.** The network settings of this session refuse the sites of Guilford Press, the Centre for Clinical Interventions in Western Australia, the US Veterans Affairs department and others. Search results confirm most titles, and they confirm the worksheet numbers from Linehan and from Greenberger and Padesky. Each of these is marked `verified: false` with the reason.
- **21 of the 22 exercises have steps written from an opened article.** `pros_cons_urge` is the exception. Its steps come from search results.
- **Profile keys and insight ids** were checked by script against the registry (`modules/profile/uprofile/registry/axes.json`) and the files in `modules/insights/rules/`. All exist. `python3 -m insights check` reports 190 rules and 0 problems.
- **Not checked:** no one with clinical training has read this, and no one has tried the exercises.

## What the owner must decide

**1. J-R1: is the table approved?**
The table in `mapping.md` decides who is offered what.
- *Approve it as it stands.* Fast. 18 rows then rest on judgement.
- *Approve rows 1 to 9 and row 27 only.* Every other profile gets row 27, so the choice feels less personal.
- *Send changes, or your own table.*

Recommended: approve it all, and treat rows 10 to 26 as a first version. Until you answer, nothing is chosen from the profile. To undo it later, edit the table. It will be data, not code.

**2. Who writes the 8 missing prompts, and are the paraphrases and titles accepted?**
The rule is that no wording is invented. The paraphrases restate a source, but the words and the 22 titles are the researcher's.
- *You write the 8 prompts and approve the rest.* It takes a short sitting. The steps are described in `exercises.md`.
- *Allow the worksheet sites first (question 5).* Some gaps may then be filled from the sources.
- *Drop the 8 steps.* The exercises still work, but six of them lose their closing or follow-up step, and two lose their opening step.

Recommended: question 5 first, then write what is left. Until then the 8 prompts stay empty, and the 8 exercises that contain them are not ready. The other 14 have every prompt drafted. To undo it, change the text in the data file.

**3. What is offered to a person who marked self-harm?**
This came up because the profile records it, in `borderline.flags.self_harm_positive`. Two of the exercises, `chain_analysis` and `pros_cons_urge`, are used in DBT for exactly this, with a therapist. You have ruled on self-harm in the analysis and in the Homunculus's conversation, but not here.
- *No special case.* The other rows apply. The person may choose to write about self-harm in any exercise.
- *Offer a named exercise.* It would fit the method, but the studies had a therapist there.
- *Offer only exercises that do not start from a difficulty,* such as `values_ratings` and `activity_plan`. This moves away from the hardest subject and also gives less help with it.

Recommended: the third, until someone with DBT training has advised you. Until you answer, the table has no row for it, so the other rows apply. To undo it, change one row.

**4. When does a line count as leaning?**
Rows that use a polar line need a cut-off, and none exists. The same is true of `borderline.states.anxiety` and `borderline.cptsd.negative_self_concept`.
- *Pick a number*, for example a third of the way to a pole. Simple, but arbitrary.
- *Use whichever signal is strongest for the person.* No number is needed. A match is found even when the lean is slight.

Recommended: the strongest signal. Until you answer, only the signals that are insight ids can work, because those have cut-offs already. To undo it, change one setting in the selection.

**5. Should the blocked sites be opened, so the rest can be checked?**
The sites are `www.guilford.com`, `www.cci.health.wa.gov.au`, `cci.health.wa.gov.au`, `www.va.gov`, `iris.peabody.vanderbilt.edu`, `www.actmindfully.com.au` and `www.mindovermood.padesky.com`.
- *Allow them.* It is a change in the session's network settings, and then another short round of checking.
- *Leave them.* The exercises stay as they are, with the books and worksheets unchecked.

Recommended: allow them. Until you answer, those sources stay marked as unverified. To undo it, remove the sites from the settings again. The books by Cooper, Hayes and Linehan would still need a copy in hand for page numbers.
