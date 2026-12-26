# Polar axes: every line we measure, and one 3-D view that shows them all

Internal document for the owner. It answers VISION statements 14, 15, 18 and 19: list every axis
as a two-pole line that matters to people, say how a person's place on each line comes straight
from their answers, design the 3-D tool and its weekly print for the sky, and say what becomes of
the derived keys.

**Status, 2026-12-13.** Built (commit 3e158b4, finished 2026-12-13): the rule, the key and the scorer
(`modules/polar`) and the explorer (`tools/explorer`), with a generated population. Built since: the six
one-sphere lines in their home modules (X4, group 7), the shares (group 7), and the pooling of the 15
cross-sphere positions at the Yesod gather (resolution T1, group 8, 2026-12-26), and in step T7 (2026-12-26) real people's
positions read from their own gather (T7, T5, X2, X30). `modules/polar` still works generated people's positions out from the answers. The open points of section (h) were resolved under statement 21; each item there says how.

Counts come from the 11 exam definitions (465 items) and from scripts kept beside the builders'
spec (`fmap.py` holds the whole item-to-line key, `fstats.py` the counts, `frame.py` and
`assign.py` the geometry, `examples.py` the worked examples). The builders' spec is
`polar-spec.json`, written alongside this document. Where the files do not settle something, the
text says so.

**Key review, 2026-12-12.** Six checkers went through every item assignment; each dispute was
decided against the item's wording, and the key is now **key-2** (`polar-key-review.md` lists every
dispute, the decision and the reason). The counts and examples below are key-2's. The module's
data files are in `modules/polar/data/` (lines, key, rule, frame, views).

---

## (a) The answer in short

- **21 two-pole lines.** Each runs between two opposite ways of being that a person would say about
  themself or someone they know: "happy on my own ↔ wants people around me", "goes by rules and
  logic ↔ goes by feeling", "holds together under pressure ↔ comes apart". Each line is built from
  the questions whose wording speaks to it, from whichever questionnaire they come. Fifteen lines
  draw on questions from two to four spheres (two to six of the question sets in `key.json`). The
  six one-sphere lines draw on one sphere each: MANNER and SENSES on RAADS-R (Gevurah), DRAW and
  FACE on the Anima/Animus stage and face items, MF on the AACS and the Anima/Animus TMF and
  presentation items (all three in Yesod), and SEX on all nine SOI-R items (Netzach). SEX is
  therefore the SOI-R global score rescaled to −1 … +1 when all nine are answered (section f; item
  19 of section h).
  Each line still runs between two named poles.
- **358 of the 465 question definitions are on a line, each on exactly one.** One person who
  takes everything has 331 to 338 answers on the lines (PASQB shows only the variants for the
  person's own PAS poles). The other 107 definitions are fields, routing, an observer's answers,
  entered test scores, or questions whose wording does not sit at two ends of one line; each is
  named with its reason at the end of section (b). The one exception to "one line each" is outside
  the 21 lines: the PAS view (section (b2)) reads 60 PASQ answers a second time on the PAS's own
  three axes.
- **A position is worked out straight from the answers.** Each answer becomes a number from −1 to
  +1 in the direction its wording points; the position on a line is their average. No subscale,
  total, band or score sits in between. Section (c) has the rule and a worked example.
- **One 3-D view shows all 21.** The 21 lines fall into **seven groups of three that stand at
  exact right angles**. Each group of three is an ordinary 3-axis scatterplot, read off its axes.
  The default view is one such group ("Meeting people": alone ↔ people, shy ↔ at ease, private ↔
  open). Seven buttons swing the sphere to any other group. A "sphere view" places each person by
  all 21 lines at once: the average of the seven scatterplots, each turned to its place. Every
  point carries 21 spikes, a click opens every answer behind every line, and hue, size, shape and
  opacity carry more. What is lost when 21 lines share three dimensions is measured for each point
  and shown (section d). One more button shows the PAS's own axes (E-I, R-F, A-U) as an eighth,
  separate scatterplot; it is not one of the 21 lines and takes no part in the sphere view.
- **The weekly print** freezes the sphere view once a week as a star map for the sky: one star per
  person, a direction from their leanings, never refitted, so a star moves only when that person's
  answers change (section e).
- **Derived keys, statement 19.** Each sphere keeps the person's answers as its essence. The 75
  values made from other values drop to 6 by the existing reduction table (268 values per person
  become 199). The recommended second step also stops storing the 69 sums of answers, which are
  worked out where they are read: then only **5** stored values are made from other values (the 5
  kept passage values), against 144 today. The 15 cross-sphere positions are not among them: under
  T1 they are worked out at the Yesod gather and not stored (section f).
- **Where positions are made** (resolutions T1 and X4). The 15 lines whose questions come from more
  than one sphere are **pooled at the Yesod gather** at every descent and never stored: each sphere
  works out its own share of each line from its own answers, and the gather adds the shares up. The
  6 lines drawn from one sphere's answers alone are worked out where they are read, by their home
  module, and never stored (section g). The pooling step is built (group 8): `modules/descent/pool.py`.

---

## (b) The lines

How to read each entry. "Own statements" are statements worded toward one pole: agreeing pulls
toward it, disagreeing pulls the other way. "Choices" are forced choices (PASQ, PASQB) or scales with
both ends named (masculine … feminine): each answer is a vote for one pole or the other. PASQB
counts are definitions; one person sees only the variants of their own PAS poles, so the number they
see is given in brackets. Quotes are the definitions' own wording, with the answer that pulls toward
the pole. "(absence)" marks an example that reaches a pole only by denying the other.

**No computed levels.** No line is made from other lines: a major line built from finer ones would
be a total of totals, which statement 19 asks to reduce. The seven groups below are the right-angled
groups of the picture. They are headings, not values.

### Group 1. Meeting people

**1. PEOPLE: Happy on my own ↔ Wants people around me**
Whether you seek company and enjoy being with people, or are content on your own.
23 questions (17 to 20 shown to one person). Own statements: 4 toward each pole (RAADS-R). Choices:
6 PASQ and 9 PASQB (3 to 6 shown).
- Toward "Happy on my own":
  - RAADS-R 69 "I like to be by myself as much as I can." (true now and when I was young)
  - PASQ 58, option (b) "am able to stay in my room for a long time, listening to my music alone, or just day-dreaming."
  - PASQ 52 "When I am tired, I often", option (b) "withdraw and just want to be left alone."
- Toward "Wants people around me":
  - RAADS-R 77 "I like to have close friends." (true now and when I was young)
  - PASQ 30 "After an active day with people I usually feel", option (a) "responsive to others, still enjoy being with people."
  - PASQB E31, option (a) "You embrace the opportunity to have a close relationship"
- Both poles have their own questions. PASQB I31 (others think of you as "passive" or "quite
  involving") reaches "happy on my own" through "passive", a stretch kept.

**2. EASE: Shy, nervous with people ↔ At ease with people**
Whether meeting people, groups and first impressions come easily, or bring nerves and fear of
rejection.
23 questions (19 to 23 shown). Own statements: 4 toward "shy", 3 toward "at ease" (RAADS-R).
Choices: 12 PASQ and 4 PASQB (0 to 4 shown, to U-pole people).
- Toward "Shy, nervous":
  - RAADS-R 21 "It can be very intimidating for me to talk to more than one person at the same time."
  - PASQ 62 "When speaking in front of a group, I", option (b) "would get nervous, before I got up to speak."
  - PASQ 56, option (b) "afraid of rejection and often felt 'left out'."
- Toward "At ease":
  - RAADS-R 23 "Meeting new people is usually easy for me."
  - PASQ 13 "As I was growing up, I usually", option (a) "felt at ease, even with people I didn't know very well."
  - PASQB U35 "Some people are naturally charming", option (b) "I think that most of the time that includes me"
- Both poles have their own questions. PASQB U5 ("I make a lot of social mistakes / I am quite good
  socially") and U30 ("can be socially inept / quite charming") are kept here for their (b)
  options; their (a) options are closer to "comes across as odd" than to nerves, a stretch kept.

**3. OPEN: Keeps my feelings to myself ↔ Shows and shares my feelings**
Whether what you feel shows and gets talked about, or stays inside.
8 questions (5 to 8 shown). Own statements: 1 toward "keeps to myself" (type modes), 2 toward
"shows" (type modes, RAADS-R). Choices: 2 PASQ and 3 PASQB (0 to 3 shown, to F-pole people).
- Toward "Keeps my feelings to myself":
  - Type mode IF_2 "I feel things intensely inside while showing little on the surface." (always)
  - PASQ 17 "When I feel troubled, my feelings are", option (b) "kept to myself."
  - PASQB F21 "When your emotions just flow out freely,", option (b) "You are a bit irritated at yourself for your lack of control"
- Toward "Shows and shares":
  - RAADS-R 43 "I like to talk things over with my friends."
  - Type mode EF_3 "I express appreciation and sympathy to people openly."
  - PASQ 44 "I usually", option (a) "want to talk to others about my feelings and thoughts."
- Both poles have their own questions, but "keeps to myself" is thin: one statement and the (b)
  options of 2 to 5 choices.

### Group 2. Close to others

**4. READ: People are a puzzle to me ↔ Reads people easily**
Whether you can tell what others feel, mean and expect, and see things from their side.
41 questions (40 to 41 shown). Own statements: 16 toward "puzzle" (QCAE 2, RAADS-R 13, PAS contact
1), 23 toward "reads" (QCAE 18, RAADS-R 3, type modes 1, PAS contact 1). Choices: 1 PASQ and 1 PASQB
(shown to R-pole people).
- Toward "People are a puzzle":
  - RAADS-R 25 "It is difficult for me to understand how other people are feeling when we are talking."
  - RAADS-R 66 "The phrase, 'He wears his heart on his sleeve,' does not make sense to me."
  - QCAE 17 "I sometimes find it difficult to see things from the 'other guy's' point of view." (strongly agree)
- Toward "Reads people easily":
  - QCAE 7 "I can pick up quickly if someone says one thing but means another."
  - QCAE 2 "I can tell if someone is masking their true emotion."
  - Type mode EF_1 "I sense the mood of a group and act to keep things warm and harmonious."
- Both poles have their own questions. The six QCAE "I try to …" items (11–15, 18) report the
  effort of taking another's side, not the ease of it; they are kept, as perspective-taking, and
  reach "reads people easily" by habit rather than by ease (see the key review).

**5. FEEL: Unmoved, hard-hearted ↔ Moved by others, tender-hearted**
Whether other people's feelings and pain get into you and soften you, or leave you untouched or
harsh.
30 questions (22 to 24 shown). Own statements: 3 toward "unmoved" (QCAE 2, RAADS-R 1), 13 toward
"moved" (QCAE 9, RAADS-R 4). Choices: 14 PASQB (6 to 8 shown).
- Toward "Unmoved":
  - QCAE 24 "I usually stay emotionally detached when watching a film."
  - RAADS-R 38 "I do not connect with characters in movies and cannot feel what they feel."
  - PASQB R10 "When you see (or are told about) an injustice done,", option (a) "You can hear it and just 'move on' with your business"
- Toward "Moved":
  - QCAE 31 "I get very upset when I see someone cry."
  - RAADS-R 53 "I am considered a compassionate type of person."
  - PASQB F16 "Are you better at", option (a) "Truly comforting someone who is hurting emotionally"
- Both poles have their own questions. PASQB A6 and E32 ("Do people say you are hostile?") reach
  "moved" only by "No" (absence); "Yes" reaches "harsh".

**6. BONDS: Steady, secure relationships ↔ Stormy, clinging relationships**
Whether your close relationships are calm and lasting, or swing, storm, cling and leave you hurt.
20 questions (20 shown). Own statements: 3 toward "steady" (PAI-BOR 2, Bollas 1), 16 toward
"stormy" (PAI-BOR 6, DSM 4, Bollas 6). Choices: 1 PASQ.
- Toward "Steady, secure":
  - PAI-BOR 20 "Once someone is my friend, we stay friends." (very true)
  - Bollas 2 "I am content when my relationships are quiet and uneventful."
  - PASQ 38, option (a) "seldom been concerned with my own personal security, since I feel I can take care of myself." (a stretch: self-reliance, not calm relationships; option (b), needing someone to take care of me, reaches "clinging" well)
- Toward "Stormy, clinging":
  - PAI-BOR 3 "My relationships have been stormy."
  - DSM 1b "The thought of being left by someone I depend on filled me with panic." (very often)
  - Bollas 7 "I feel closest to someone after we have been through an upset together."
- Both poles have their own questions; "steady" is thin (3 statements and 1 option), and two of
  them reach it by a stretch: PASQ 38 (a), and PAI-BOR 12 "I rarely feel very lonely" (not feeling
  lonely is not the same as calm, lasting relationships).

### Group 3. How I come across

**7. MF: Masculine ↔ Feminine**
Where you place yourself, and are seen, between masculine and feminine in feeling, looks, interests
and behaviour.
11 questions, all scales with both ends named: AACS 5 (0 extremely masculine … 10 extremely
feminine), TMF 5 (1 very masculine … 7 very feminine) and own presentation (1 … 7).
- Toward "Masculine":
  - AACS 4 "How masculine or feminine do you feel?" → 0
  - TMF 1 "I consider myself as…" → 1
  - TMF 6 "Traditionally, my outer appearance would be considered as…" → 1
- Toward "Feminine":
  - AACS 3 "How do you look?" → 10
  - AACS 6 "What are your interests?" → 10
  - Own presentation ("1 very masculine … 4 neither … 7 very feminine") → 7
- Both poles in every question. AACS 1 ("Where do you think you should be?") and TMF 2 ("Ideally,
  I would like to be…") ask where you would like to be, not where you are; they are kept out of
  the position and drawn as an "ideal" ghost beside the person's point.

**8. FITS: Changes myself to fit in ↔ Stays my own self**
Whether you reshape how you come across to suit each group, or stay the same person wherever you
are.
16 questions (14 to 15 shown). Own statements: 8 toward "changes myself" (RAADS-R 3, PAS contact 3,
type modes 1, Bollas 1), 1 toward "stays" (PAS contact 1). Choices: 4 PASQ and 3 PASQB (1 to 2
shown).
- Toward "Changes myself to fit in":
  - RAADS-R 22 "I have to 'act normal' to please other people and make them like me."
  - PAS contact 9 "As an adult I set out to change the way I come across to people."
  - PASQ 69, option (a) "could easily behave like most of the others in any group I was in."
  - Bollas 12 "In some of my relationships I say the right things while feeling very little." (as PASQ 48 (a), "express the 'proper' feelings, even if I didn't really feel that way")
- Toward "Stays my own self":
  - PAS contact 12 "I am comfortable with the way I deal with people and see no need to change it."
  - PASQ 21, option (b) "am more comfortable just being myself rather than trying to be someone other people accept."
  - PASQB U17 "If you are not socially fitting in, which is your preferred response?", option (a) "Seek a new locale rather than change your social role"
- Both poles have their own questions; "stays" has one statement of its own and the (b) options of
  the choices (PASQ 48 (b), "get along well with only a certain group", reaches it only by
  implication).

**9. MANNER: Comes across like most people ↔ Comes across as odd**
Whether your voice, movements and way of talking strike people as ordinary, or as unusual or
blunt.
12 questions, all RAADS-R. Own statements: 2 toward "like most people", 10 toward "odd".
- Toward "Comes across like most people":
  - RAADS-R 33 "I speak with a normal rhythm."
  - RAADS-R 62 "I usually speak in a normal tone."
  - RAADS-R 17 "Others consider me odd or different." → never true (absence)
- Toward "Comes across as odd":
  - RAADS-R 17 "Others consider me odd or different."
  - RAADS-R 49 "I have been told that I have an unusual voice (for example flat, monotone, childish, or high-pitched)."
  - RAADS-R 79 "I am often told that I ask embarrassing questions."
  - RAADS-R 12 "Sometimes I offend others by saying what I am thinking, even if I don't mean to."
- **One pole is mostly absence.** Only the two speech items speak for "like most people". RAADS-R
  65 (spinning or rocking to calm down) is kept as an unusual movement, like 51, but its wording
  speaks of the calming, not of how it strikes others: a stretch.

### Group 4. Holding together

**10. SELF: Sure of who I am ↔ Unsure of who I am, empty inside**
Whether you have a steady sense of who you are and what you are worth, or feel changeable, inferior
and hollow.
10 questions (8 to 10 shown). Own statements: 8 toward "unsure" (PAI-BOR 3, DSM 4, Bollas 1), none
toward "sure". Choices: 2 PASQB (0 to 2 shown, to E-pole and F-pole people).
- Toward "Sure of who I am":
  - PASQB E20 "Are you more", option (b) "Self-sufficient and self-confident"
  - PASQB F27, option (b) "While have some inferiority, it is not a general issue with me" (wording as in the definition)
  - DSM 3a "My sense of who I am changed sharply from one period to the next." → never (absence)
- Toward "Unsure, empty":
  - DSM 7b "I felt a hollowness that nothing seemed to fill."
  - PAI-BOR 2 "My attitude about myself changes a lot."
  - DSM 3b "I was unsure what I really valued or wanted from my life."
- **One pole is mostly absence.** For a person whose poles are I and R, "sure of who I am" has no
  question of its own at all. The ten PASQ "above average / about average intelligence" items are
  no longer on this line (they were in an earlier draft); see the left-out list.

**11. MOOD: Even-keeled ↔ Moods and temper swing**
Whether your mood and temper stay level, or shift fast and flare.
12 questions (12 shown). Own statements: 1 toward "even" (PAI-BOR), 9 toward "swing" (PAI-BOR 4,
DSM 4, Bollas 1). Choices: 2 PASQ.
- Toward "Even-keeled":
  - PAI-BOR 7 "My mood is very steady."
  - PASQ 47 "As far back as I can remember, I have been", option (a) "slow to arouse to anger."
  - PASQ 68 "I think of myself as being", option (a) "strong, stable, hard to arouse to anger, calm, and even insensitive." (mostly about temper; "insensitive" / "sensitive" and "a 'feeling' person" also touch FEEL and HEART)
- Toward "Swing":
  - PAI-BOR 1 "My mood can shift quite suddenly."
  - DSM 8b "I had trouble controlling my temper."
  - Bollas 10 "I swing between being flooded with feeling and feeling nothing at all."
- Both poles have their own questions; "even" is thin (1 statement and 2 options). PAI-BOR 14
  ("I've always been a pretty happy person") is no longer on this line: it asks how happy, not how
  steady.

**12. STRESS: Holds together under pressure ↔ Comes apart under pressure**
Whether under strain you stay yourself and in touch, or lose your footing, your perspective or your
sense of what is real.
14 questions (13 to 14 shown). Own statements: 3 toward "holds" (PAS contact 1, perspective under
arousal 2), 10 toward "comes apart" (DSM 2, ICD-11 2, PAS contact 2, perspective under arousal 4).
Choices: 1 PASQB (shown to I-pole people).
- Toward "Holds together":
  - PAS contact 15 "Under stress I come across to people much the same as I usually do."
  - Perspective under arousal 5 "Even when I am hurt, I can usually tell what someone meant."
  - PASQB I14 "Under stress", option (b) "Usually maintain your emotional status"
- Toward "Comes apart":
  - DSM 9b "When I was under stress, I felt unreal, cut off from myself, or as if things around me were not real."
  - ICD-11 4 "When my feelings were running very high, I became convinced of things about people that I later realised were not true."
  - Perspective under arousal 3 "Once my feelings run high, I cannot imagine what the other person might be thinking."
- Both poles have their own questions; "holds" is thin.

### Group 5. How I think and choose

**13. MIND: Down to earth, here and now ↔ Lives in ideas and possibilities**
Whether your attention goes to the practical here and now and to doing, or to ideas, inner images
and what could be.
26 questions (22 to 26 shown). Own statements: 5 toward "down to earth" (type modes 4, PAS contact
1), 10 toward "ideas" (type modes). Choices: 7 PASQ and 4 PASQB (0 to 4 shown).
- Toward "Down to earth":
  - Type mode ES_2 "I would rather do something hands-on right now than plan it or talk about it."
  - Type mode ES_3 "I enjoy food, music, movement and surroundings for exactly what they are, without needing them to mean something."
  - PASQ 2 "I am generally more", option (a) "realistic or practical in solving everyday problems."
- Toward "Ideas and possibilities":
  - Type mode IN_3 "My inner world of images and visions feels as real to me as the outer one."
  - PASQ 16 "I respond more to", option (b) "my own ideas and day-dreams."
  - Type mode EN_1 "When I meet a new person or situation, I see at once what it could turn into."
- Both poles have their own questions. Also toward "down to earth": type mode IS_3 "I rely on what
  I have personally experienced before to judge what is in front of me now" and PAS contact 5 "In
  everyday practical matters, I know the sensible thing to do and I do it." Three choices reach
  "down to earth" through attention to others rather than practicality (PASQ 16, 45 and 51 (a));
  type mode IS_1 (a smell or sound brings back an old moment) reaches "ideas" through inner images
  only. Both are kept and marked as stretches in the key review.

**14. HEART: Goes by rules and logic ↔ Goes by feeling**
Whether rules, facts and logic decide what you do, or your own feelings and values do.
15 questions (15 shown). Own statements: 5 toward "rules and logic" (type modes 3, Bollas 1, PAS
contact 1), 2 toward "feeling" (type modes). Choices: 8 PASQ.
- Toward "Rules and logic":
  - Type mode ET_2 "I judge an idea by whether it works and can be checked against evidence."
  - Bollas 11 "I prefer to settle things with people through clear agreements rather than through feelings."
  - PASQ 40 "When the 'chips are down', I usually react", option (a) "by following the rules."
- Toward "Feeling":
  - Type mode IF_3 "I know at once whether something is right or wrong for me, even when I cannot give reasons."
  - PASQ 18 "I see myself more often as", option (b) "guided by my own feelings."
  - PASQ 39 "I prefer to be", option (b) "a poet." (a preference for what to be; engineer against poet reaches logic against feeling by the plain reading of the two words, a stretch kept)
- Both poles have their own questions. PASQ 26 (liked school subjects) is no longer on this line;
  type mode ET_3 ("I organise people and resources so that a job gets done efficiently") is kept
  but reaches "rules and logic" only indirectly.

**15. FOCUS: Deep in a few things ↔ Spread across many things, easily distracted**
Whether your attention stays narrow, deep and detailed, or ranges widely and drifts.
22 questions (18 to 21 shown). Own statements: 11 toward "deep" (RAADS-R 10, PAS contact 1), 3
toward "spread" (PAS contact). Choices: 3 PASQ and 5 PASQB (1 to 4 shown).
- Toward "Deep in a few things":
  - RAADS-R 13 "I only like to think and talk about a few things that interest me."
  - PASQ 67 "I normally have been able to", option (a) "focus on one subject until I completed it."
  - PAS contact 4 "Outside my own interests, I pay little attention to news or general knowledge."
- Toward "Spread, easily distracted":
  - PAS contact 2 "Since leaving school I have built up a broad store of general knowledge."
  - PASQ 61 "Even in school I", option (b) "had to try hard to keep from being distracted by what was going on around me."
  - PASQB R22 "Would others say that you tend to", option (b) "Have a wide range of interests"
- Both poles have their own questions. PASQB E26 (mentally undisciplined and "prone to be fickle"
  against "able to grind out intellectual work") is kept for drifting against staying with a thing;
  its "poor ability to memorize" is off the line, a stretch kept.

### Group 6. Stimulation and risk

**16. CHANGE: Likes life calm and settled ↔ Craves change and intensity**
Whether you want sameness, routine and calm, or novelty, risk and strong feeling.
11 questions (10 to 11 shown). Own statements: 5 toward "calm" (RAADS-R 3, PAI-BOR 1, Bollas 1), 4
toward "craves" (type modes 1, Bollas 3). Choices: 1 PASQ and 1 PASQB (shown to F-pole people).
- Toward "Calm and settled":
  - RAADS-R 63 "I like things to be exactly the same day after day and even small changes in my routines upset me."
  - Bollas 14 "I prefer a life that is calm and predictable."
  - PASQ 32 "I am", option (a) "a person of habits or patterns." (its option (b), "a more flexible person, able to change easily", reaches "craves change" only by a stretch: coping with change is not seeking it)
- Toward "Craves change and intensity":
  - Type mode EN_2 "Once a project is settled, I grow restless and want to move on to the next possibility."
  - Bollas 13 "I feel most alive when things are close to falling apart."
  - Bollas 3 "There is a grievance or cause I can return to whenever I want to feel something strongly."
- Both poles have their own questions.

**17. CARE: Careful, keeps myself safe ↔ Impulsive, acts against myself**
Whether you think before acting and keep yourself safe, or act on impulse in ways that harm you.
14 questions (14 shown). Own statements: 1 toward "careful" (PAI-BOR), 11 toward "impulsive"
(PAI-BOR 5, DSM 4, ICD-11 2). Choices: 2 PASQ.
- Toward "Careful":
  - PAI-BOR 24 "I'm carefully about how I spend my money." (wording as in the definition)
  - PASQ 59 "I am", option (b) "always a person who tends to think before acting." (option (a), "more interested in action than in just planning", reaches "impulsive" but carries no harm to oneself)
  - PASQ 5 "I choose things, such as clothing,", option (a) "very carefully."
- Toward "Impulsive, acts against myself":
  - PAI-BOR 23 "I'm a reckless person."
  - DSM 4a "I acted on impulse in ways that harmed me, for example with money, sex, alcohol or drugs, driving, or eating."
  - ICD-11 1 "When I was very upset, I acted before I thought."
- Both poles have their own questions; "careful" is thin (1 statement and 2 options). The self-harm
  items (DSM 5a, 5b, PAI-BOR 17) are on this line; the existing self-harm alert still reads the
  answers themselves. DSM 5b ("I thought about, threatened or attempted ending my life") reaches
  "acts against myself" fully only in its "threatened or attempted" parts: thoughts alone are not an
  act. It stays on the line, as designed (resolution P-25, under statement 21). The self-harm alert
  keeps reading the answers themselves either way.

**18. SENSES: Little bothers my senses ↔ My senses are easily overwhelmed**
Whether sounds, textures, smells and lights pass you by, or get through too sharply and overwhelm
you.
10 questions, all RAADS-R. Own statements: 1 toward "little bothers", 9 toward "overwhelmed".
- Toward "Little bothers my senses":
  - RAADS-R 59 "Sometimes things that should feel painful are not (for instance when I hurt myself or burn my hand on a stove)."
  - RAADS-R 57 "Sometimes I have to cover my ears to block out painful noises …" → never true (absence)
  - RAADS-R 29 "Some ordinary textures that do not bother others feel very offensive when they touch my skin." → never true (absence)
- Toward "Overwhelmed":
  - RAADS-R 57 (as above), true now and when I was young
  - RAADS-R 29 (as above), true now and when I was young
  - RAADS-R 67 "If I am in a place where there are many smells, textures to feel, noises or bright lights, I feel anxious or frightened."
- **One pole is mostly absence.** RAADS-R 74 "I don't like to be hugged or held" is two-sided: the
  instrument counts it as sensory, but it does not say how the touch feels, and many readers would
  take it as being about closeness. It stays here, flagged.

### Group 7. Desire and the other side of me

**19. SEX: Sex only with commitment ↔ Sex without commitment**
Whether sex for you belongs inside a committed relationship, or is wanted, approved of and had
outside one.
9 questions, all SOI-R. Own statements: 1 toward "only with commitment", 8 toward "without".
- Toward "Only with commitment":
  - SOI-R 6 "I do not want to have sex with a person until I am sure that we will have a long-term, serious relationship." → 9, strongly agree
  - SOI-R 4 "Sex without love is OK." → 1, strongly disagree (absence)
  - SOI-R 1 "With how many different partners have you had sex within the past 12 months?" → "0" (absence)
- Toward "Without commitment":
  - SOI-R 5 "I can imagine myself being comfortable and enjoying 'casual' sex with different partners." → 9
  - SOI-R 4 "Sex without love is OK." → 9
  - SOI-R 9 "In everyday life, how often do you have spontaneous fantasies about having sex with someone you have just met?" → "at least once a day"
- **One pole is mostly absence.**

**20. DRAW: Drawn by the body ↔ Drawn by meaning and spirit**
What draws you in the feminine and masculine figures you meet or imagine: body and strength, or
wisdom and meaning.
24 questions (both figures, 12 each). Each stage has a place on the line: stage 1 (Eve) at the
body end, stage 2 (Helen) a third of the way in, stage 3 (Mary) a third of the way from the other
end, stage 4 (Sophia) at the meaning end. 12 questions lie on each half.
- Toward "Drawn by the body":
  - "What draws me to a woman or a feminine figure is mostly physical: her body, her closeness, her warmth." (completely true of me)
  - "I admire masculine figures most when they are physically powerful: athletes, fighters, people who work with their bodies."
  - "The feminine figures in my dreams and fantasies are mostly about bodily desire or physical comfort."
- Toward "Drawn by meaning and spirit":
  - "The feminine figures that matter most to me are those who carry wisdom: they see through to what is true."
  - "The masculine figures that matter most to me are guides who open a spiritual path."
  - "An inner masculine figure helps me find the meaning in what happens to me."
- Both poles have their own questions. One stage-1 item, "I want a feminine presence near me to
  care for me or comfort me more than I want to know her as a person", names no body: it sits at
  the body end because the instrument puts it at stage 1, a stretch kept.

**21. FACE: My feminine or masculine side brings out my best ↔ My feminine or masculine side brings out my worst**
Whether your feminine or masculine side, when it comes forward, makes you more alive and clear, or
moody, harsh or self-harming.
7 questions, 4 toward "best" and 3 toward "worst" (both figures).
- Toward "Brings out my best":
  - "Contact with the feminine figures that fascinate me leaves me more alive, creative and in touch with my feelings."
  - "When a masculine side of me comes forward, it gives me courage, focus and the power to act."
  - "When a feminine side of me comes forward, I become more open and related to other people."
- Toward "Brings out my worst":
  - "When a feminine side of me takes over, I become moody, touchy or resentful."
  - "When a masculine side of me takes over, I become harsh, reckless or cutting."
  - "A feminine figure I am drawn to lures me toward choices that harm me."
- Both poles have their own questions. Three of the seven are about figures outside the person
  ("contact with the feminine figures that fascinate me", "contact with the masculine figures that
  fascinate me", "a feminine figure I am drawn to"), not about the person's own side coming
  forward; they reach the line through the reading that such figures carry the person's other
  side. "I get caught in fixed opinions or cold thoughts …" is no longer on the line: it names no
  side and no figure. Both figure banks count for everyone, so a person's own masculine side counts
  here as well as their feminine side. The pole words were renamed on 2026-12-13 (resolution P-24)
  from "My other side brings out my best / worst", which was narrower than the items, to "My
  feminine or masculine side brings out my best / worst", which matches the meaning. The group name
  "Desire and the other side of me" is unchanged.

DRAW and FACE are the lines closest to Jung's own language. They pass the test only in the way a
person speaks of "my softer side" or "what I fall for", which is why they are kept.

### Direction check

The definitions flag 40 items as reverse-keyed; 38 are on a line (PAI-BOR 14 and the animus
"fixed opinions" face item are left out), and each sits at the pole its wording names, opposite its
unreversed mates on the same line. Examples: QCAE 24, 25 at "unmoved" while QCAE 20–23, 26, 28–31
sit at "moved", and QCAE 27 ("hard for me to see why some things upset people") at "puzzle" on READ
opposite QCAE 1–16, 18, 19; the 17 RAADS-R items worded toward the ordinary end ("I am a
sympathetic person") sit at the ordinary pole of FEEL, READ, PEOPLE, EASE, OPEN and MANNER; PAI-BOR
7, 12, 19, 20, 24 at the steady end of MOOD, BONDS, CHANGE and CARE; PAS contact 4, 8, 12, 15
opposite contact 1–3, 6, 9–11, 13–14. The three negative-face items on FACE sit at "brings out my
worst"; their flag stands for the minus in the old face score, not for reversing the answer. The
key review re-checked the direction of every forced choice by its two options and found no
direction errors.

### Questions re-read against their wording for this design

- **Moved:** RAADS-R 2 (phrases from films), 17 (others consider me odd), 79 (embarrassing
  questions) and 80 (point out mistakes) to MANNER; RAADS-R 7 and 66 (sayings that make no sense)
  and 35 (a saying that makes me very uncomfortable, read as taking it literally: the item says
  discomfort, not that the phrase makes no sense) to READ, beside RAADS-R 27 ("I take things too
  literally"); type mode IF_2, EF_3, PASQ 17,
  44, RAADS-R 43 and PASQB F21, F22, F28 to OPEN (they are about showing feeling or holding it in,
  not about wanting company or deciding by feeling); Bollas 3 (a grievance to feel something
  strongly) to CHANGE; RAADS-R 59 (pain not registering) to the "little bothers my senses" pole.
- **Moved in the key review (key-2):** PASQ 59 (action against thinking before acting) from MIND to
  CARE; PASQ 68 (stable, hard to arouse to anger, calm against sensitive, easily aroused) from FEEL
  to MOOD; PASQB F9 (distracted by a person in need or an injustice) from FOCUS to FEEL; PASQB R3
  (unaware of having missed another's emotions) from FEEL to READ; RAADS-R 12 (offending people by
  saying what I think) from READ to MANNER; PAS contact 5 (the sensible thing in practical matters)
  from CARE to MIND; Bollas 12 (saying the right things while feeling little) from FEEL to FITS;
  type mode IS_3 (judging by what I have experienced) from CHANGE to MIND; QCAE 27 ("hard for me to
  see why some things upset people") from FEEL to READ. PASQB E14 (down after intense company)
  joined PEOPLE. Eight items were left out (listed below).
- **Kept in the key review, with the reason in `polar-key-review.md`:** among others PASQ 10 on
  PEOPLE (like PASQB E8, "dependent upon relationships for psychological satisfaction"), PASQB U5
  and U30 on EASE, PASQB R16 on MIND with R27 and R28 (analogies are ideas, not what people mean),
  Bollas 4 on BONDS, type mode IT_1 on MIND.
- **Kept after re-reading:** PASQB I14, option (a) "become indifferent, apathetic, or inert" under
  stress, against (b) "usually maintain your emotional status": (b) names holding steady, and going
  inert is one way of not holding. Type mode EN_3 "I spot opportunities … that other people have
  not noticed yet" on MIND, now named "ideas and possibilities". Type mode EF_2 ("what is fitting
  for the people and the occasion") at "changes myself to fit in".

### Questions left out: 107

| What | Count | Why |
|---|---:|---|
| RAADS-R cover fields (name, address, phone, date, age, gender, marital status, children, driving, education, prior diagnoses, speech onset) | 12 | Fields, not readings. The six that describe a situation (marital status, children, driving, education, prior diagnoses, speech onset) become filters in the tool. |
| Anima/Animus sex at birth, sex now, gender identity, orientation, partner presentation | 5 | Routing and About-you fields: filters and marker shape. Own presentation is on MF. |
| Anima/Animus observer form | 6 | Answered by someone else: drawn as a hollow "observer twin" on MF, never part of the person's own position. |
| AACS 1 and TMF 2 (ideal self) | 2 | Where you would like to be, not where you are: drawn as an "ideal" ghost on MF. |
| PASQB pole entry | 3 | Routing: decides which PASQB variants are shown. |
| PAS Wechsler form and 10 subtest scores | 11 | Entered test results, read in PAS only against the Normal Level, a value made from all ten. |
| PAS supplement (pasqbs) 1–12 | 12 | Worded from the person's own PAS pole ("I know that I had to learn to be {acquired}"), so one answer means opposite things for opposite poles. |
| PASQ self-rated intelligence: the 10 "above / about average" items and PASQ 23 | 11 | No opposite pole is offered ("about average" is the middle, not the far end); PASF itself gives the 10 weight 0. |
| PASQ 3, 4, 11, 12, 25, 26, 28, 60, 63, 70 | 10 | The two options do not sit at two ends of one line: 3 breadth against depth of friendship; 4 and 11 outside schedule against own time; 12 a learning style; 25 artistic talent; 26 liked school subjects (a taste, not what decides what you do); 28 "life of the party" against "being just myself"; 60 black-and-white judging; 63 getting people to do what I want (the only leading-and-influence item); 70 fitting in by acting against nervousness. |
| PASQB variants | 25 | Same reason: I1, I2, R4, A5, I7, I8, A11, U11, A17, A18, A23, U23, U24, E25, A29, U29, I32, F34, A36, plus E1 (tired by intellectual work: stamina), E7 (isolation against exposure), F10 (resenting control against using it to hold feelings in), I13 (outside direction against own control), R21 (rote learning against learning by understanding: a learning style, as PASQ 12), R33 (devotion to moral or religious codes). |
| RAADS-R 34, 46, 71 | 3 | Senses that swing between sharp and dull: not a place between the two poles of SENSES. |
| RAADS-R 52, 70 | 2 | 52 interests unlike those of the people I know (says nothing about reshaping yourself for a group); 70 thoughts kept like filing cards (how memory is organised, not how narrow or wide attention is). |
| PAI-BOR 14 ("I've always been a pretty happy person") | 1 | How happy, not how steady: a steadily low person answering False would be pulled toward "moods and temper swing". |
| Bollas 5, 6 and 17 | 3 | 5 going over an upset again and again, and 6 going on about it while the listener is overwhelmed: dwelling, which no line holds; 17 withdrawing from everyone after an emotional storm: a way of coping, not a place between steady and stormy relationships. |
| Anima/Animus "I get caught in fixed opinions or cold thoughts …" (animus negative face 2) | 1 | Names no masculine side and no figure, so endorsing it says nothing about a side of the person coming forward. |
| **Total** | **107** | 465 − 107 = 358 on lines. |

### Lines people use that the questions barely touch

Trusting ↔ suspicious (DSM 9a, ICD-11 4 and three PASQB variants, spread thin); calm ↔ anxious in
general (the battery asks only about nerves with people); leads ↔ follows (PASQ 63 alone); sees in
black and white ↔ sees shades of grey (PASQ 60 alone); lets things go ↔ dwells on them (Bollas 5
and 6); happy ↔ unhappy (PAI-BOR 14 alone). None is made a line. Each would need new questions,
and the daily seven cards, swiped left or right, are already a two-pole format.

*Resolved 2026-12-13 (P-17, under statement 21):* none of the six joins the frame now. Whether new
questions are written for them is put to the owner (P-16); meanwhile none are written and the key
stays key-2. If questions are written, whether each line joins is decided once its questions exist,
as a new frame version (earlier prints keep theirs). Self-reliant or dependent, social skill as
others see it, and unusual interests are not added: their answers already count on existing lines.

---

## (b2) The PAS's own axes: one extra view, outside the frame

**What it is.** The PAS names three polar dimensions of its own (`docs/modules/pas.md`): **E-I,
Externalizer ↔ Internalizer** (perceptual, environment-dependent, doing, against ideational,
self-sufficient, thinking); **R-F, Rigid ↔ Flexible** (narrow, focused, insulated reactivity
against wide, sensitive, easily distracted reactivity); **A-U, Acceptable ↔ Unacceptable**
(socially versatile role-playing against being limited to a few roles). The tool offers them as one
more right-angled group view, E-I on x, R-F on y, A-U on z, named as the instrument's own axes.

**How a position is made.** Answers in, positions out, by the PAS's own item key: the PASQ
definition (`modules/exams/defs/pasq.json`) puts 20 of the 70 Primitive items on each dimension,
and PASF's scorer, probed item by item (`modules/instruments/pasq_key.json`), weighs every one of
them the same, with option (a) always the first pole (E, R, A). Each position is the signed mean of
the person's answers on those 20 items, from −1 (all first pole) to +1 (all second pole), by the
same rule as the 21 lines (option (a) counts −1 toward E, R or A, option (b) +1 toward I, F or U),
placed once 10 of the 20 are answered. No stored PAS score is read. The 10 self-rated-intelligence
items (weight 0 in PASF's scorer) and the PASQB variants (which give compensation, not a place on
the dimension) are not used. PASF divides the poles at 8 of 20 first-pole answers, not 10: on this
view that line sits at +0.2. The key is in `modules/polar/data/views.json`.

**Why it stands outside the frame.** The owner delegated the choice of lines on 2026-12-12 ("do
what is best given my instructions"). The 21 lines were kept as the only lines of the sphere,
because each is built from the questions whose wording speaks to it, whatever questionnaire they
come from, and because each PAS dimension bundles things a person would name apart: by their
wording, E-I's 20 items fall on MIND (7), PEOPLE (6), OPEN (2), three other lines (FOCUS, BONDS and
CARE, one each) and no line (2); R-F's on HEART
(8), MOOD, FOCUS, CARE and CHANGE; A-U's on EASE (12), FITS (4) and READ. The PAS view is offered
alongside because these are the instrument's own axes, drawn as the instrument draws them. It is
not one of the 21 lines, takes no part in the sphere view, the fit, the weekly print or the sky,
and is not stored: it is worked out where it is shown.

**The one place a question counts twice.** Everywhere else a question counts on one line only.
Here the 60 PASQ answers count a second time: 49 of them are also on one of the 21 lines by their
wording. The view's note in the data file says so, for the page to show beside the view.

---

## (c) How a position is worked out, straight from the answers

**Step 1. Each answer becomes a number y from −1 to +1, in the direction of the item's own
wording.** The middle of the answer range is 0.

| Answer format | Used by | y |
|---|---|---|
| 1–4 agree | QCAE, perspective under arousal | 1 → −1, 2 → −1/3, 3 → +1/3, 4 → +1 |
| 1–5 agree or frequency | Bollas, PAS contact, type modes | (x − 3) / 2 |
| 0–4 frequency, past two years | DSM, ICD-11 | (x − 2) / 2 |
| 0–3 truth | PAI-BOR (the raw answer, before any reversal) | 0 → −1, 1 → −1/3, 2 → +1/3, 3 → +1 |
| RAADS-R time choice | RAADS-R | true now and when young +1; only now +1/3; only before 16 −1/3; never −1 (the published 3/2/1/0 order and spacing) |
| 1–9 codes | SOI-R | (code − 5) / 4; on the 5-point form (code − 3) / 2 |
| 0–10 | AACS | (x − 5) / 5 |
| 1–7 | TMF, own presentation | (x − 4) / 3; "unknown" counts as unanswered |
| forced choice | PASQ, PASQB | option (a) +1, option (b) −1 |

**Step 2. Each item has a fixed direction d**, written once in the key: +1 if agreeing (or option
(a), or the high end of the scale) pulls toward the second pole of its line, −1 if toward the first.
Reverse-keyed items need no extra step: their d already comes from their wording.

**Step 3. The position** on a line is the average pull: **P = (sum of d × y) / n**, over the n
answered items on that line. P runs from −1 (fully at the first pole) to +1. Every answered question
counts once; no weight is learned. A forced choice always pulls fully, a scale answer by degrees.

**DRAW and FACE are read by endorsement.** Their statements are about figures, or a side of the
person, that may simply not exist for someone; "not at all true" then means "does not apply", not
"the opposite is true". So each answer counts only by how far it is endorsed, e = (x − 1) / 4 (0 for
"not at all true", 1 for "completely true"), and the position is the endorsement-weighted average of
the items' places on the line: stages at −1, −1/3, +1/3, +1; best face at −1, worst at +1. A person
who endorses only stage-1 statements sits at exactly −1. A figure bank the person does not endorse
at all carries no weight, so a man not drawn to masculine figures is not moved by the animus items.

**The answers used** are, for each item, the latest answer on or before the "as of" date. Skipped
or missing answers are left out, never filled in. Retakes and the daily cards move positions as they
arrive.

**When a line is placed.** At least half of the items this person can be shown on the line, and
never fewer than 3, must be answered. Before that the line is "not yet placed", and the tool draws
the partial position hollow and faint.

**Confidence, per line.** Three plain figures, worked out from the same answers when shown:
- coverage: answered out of shown;
- a band ± h, h = 1.96 × (spread of the pulls) / √n: narrow when the answers agree with each other,
  wide when they pull both ways (for DRAW and FACE the spread is endorsement-weighted and n is the
  effective number);
- a **one-sided flag** when every answered item on the line is a statement worded toward the same
  pole: then agreeing with everything cannot be told from a real lean. It is most likely on
  MANNER, SENSES, SEX and SELF, whose first pole has almost no statements of its own.

A single confidence figure for opacity is coverage × (1 − h), floored at 0. No file holds
reliability figures for these items, so the band says only how consistent this person's answers are,
not how well the items measure the line.

**What 0 means.** The answers pull equally both ways, measured on each scale's own middle. It is not
the average person, and nobody else's answers move anyone's position. Two cautions. SOI-R's middle
code is "4 partners" or "about once every two weeks", the middle of the code range rather than a
natural midpoint. And PASF treats 8 of 20 first-pole answers (not 10) as its dividing line, which
suggests option (a) of a PAS choice is picked less often than (b); on lines with many choices this
may tilt people slightly toward whichever pole the (b) options sit at. How large that tilt is, the
files do not say. No line here equals a PAS dimension, so PASF's line cannot be drawn as a tick on
one of ours; the PAS's own dimensions have their own view, outside the frame (section b2).

**Worked example: OPEN, for a person whose PAS R-F pole is F** (so PASQB F21, F22 and F28 are
shown). Items and wording from the definitions; answers invented for the illustration;
`examples.py` reproduces it.

| Item | Wording (short) | Answer | y | d | pull d × y |
|---|---|---|---:|---:|---:|
| PASQ 17 | when troubled, my feelings are (a) open and obvious / (b) kept to myself | (b) | −1 | +1 | −1 |
| PASQ 44 | (a) want to talk to others about my feelings / (b) reluctant to share | (a) | +1 | +1 | +1 |
| Type mode IF_2 | feel things intensely inside while showing little | 5 always | +1 | −1 | −1 |
| Type mode EF_3 | express appreciation and sympathy openly | 4 often | +0.5 | +1 | +0.5 |
| RAADS-R 43 | like to talk things over with my friends | true only now | +1/3 | +1 | +0.333 |
| PASQB F21 | emotions flow freely: (a) truly myself / (b) irritated at my lack of control | (b) | −1 | +1 | −1 |
| PASQB F22 | (a) allowed to be who I am / (b) forced to learn to control my emotions | (b) | −1 | +1 | −1 |
| PASQB F28 | (a) comfort someone even in public / (b) control myself in public | (b) | −1 | +1 | −1 |

Sum of pulls = −3.167; n = 8; **P = −3.167 / 8 = −0.40**: a lean toward "keeps my feelings to
myself". The spread of the pulls is 0.80, so h = 1.96 × 0.80 / √8 = **0.55**: these answers disagree
with each other (the person wants to talk about feelings and likes to talk things over, yet holds
emotion in check), so the lean is not settled. Coverage 8 of 8; confidence 1 × (1 − 0.55) = 0.45.
Reported: **OPEN −0.40 ± 0.55, from 8 of 8.** Clicking the line in the tool lists these eight rows.

A short one for DRAW: a person answers the anima stage items 2, 2, 1 (stage 1), 4, 3, 4 (stage 2),
4, 4, 3 (stage 3), 2, 3, 2 (stage 4), and every animus item "not at all true". Endorsements add to
5.5; endorsement × place adds to 0.5; **DRAW = +0.09**, near the middle, drawn most by stages 2 and
3; the animus bank adds nothing.

---

## (d) The picture: the Pole Sphere

### What the owner sees

A faint sphere. Through its centre run 21 thin lines, each with its two pole names at its two ends,
in two colours (one for each end, the same pair on every line, grey at 0); names on the far side
fade. People are points. The lines are fixed numbers in a versioned file, never moved by the data.

**The 21 lines fall into seven groups of three at exact right angles.** Each group is an ordinary
3-axis scatterplot:

| Group | x | y | z |
|---|---|---|---|
| 1 Meeting people (the default) | PEOPLE | EASE | OPEN |
| 2 Close to others | READ | FEEL | BONDS |
| 3 How I come across | MF | FITS | MANNER |
| 4 Holding together | SELF | MOOD | STRESS |
| 5 How I think and choose | MIND | HEART | FOCUS |
| 6 Stimulation and risk | CHANGE | CARE | SENSES |
| 7 Desire and the other side of me | SEX | DRAW | FACE |

Lines that may well go together (PEOPLE, EASE and OPEN; the two empathy lines with BONDS; the
three "holding together" lines) are put in one group on purpose: at right angles, their relation
shows in that group's scatter instead of being blended.

### Three ways to place a point, one space

1. **Group view (the default).** One group on x, y, z: the point sits at exactly the person's three
   positions. **This is the plain 3-axis scatterplot, as a special case.** Seven buttons swing the
   sphere to any group; points glide to their new places. An eighth button, set apart from the
   seven, shows the PAS's own axes (section b2): the same kind of scatter, but not a group of the
   frame, and labelled as the one place where answers count a second time.
2. **Sphere view.** Each point is placed by every line it has: the best-fitting point for its 21
   positions. With all 21 placed it is simply the average of the seven group scatterplots, each
   turned to its place. With some lines not yet placed, the point is the best fit over the lines
   that are (least squares, at least 3 lines not all in one plane), so missing lines do not drag
   anyone to the centre.
3. **Free view.** Any three lines put on screen at right angles: again an exact scatter of those
   three.

### What each channel carries

| Channel | Carries |
|---|---|
| Position | Three lines exactly (group or free view), or all placed lines (sphere view) |
| 21 spikes per point | Every position exactly: spike k runs from the point along line k toward the pole leaned to, length = the size of the lean, in that pole's colour; dashed when not yet placed. Shown on hovered and selected points, and on everyone at close zoom. |
| Hue | One chosen line as a two-colour gradient through grey at 0 (default MF); or birth date as a sequential gradient |
| Size | How many answers stand behind the point |
| Shape | One About-you category: sex at birth (default), gender identity or orientation |
| Opacity | Confidence (group view) or fit (sphere view) |
| Trails | One person over time: weekly points joined, coloured by date, older parts faint |
| Hollow points | Lines still below the placing minimum, so the daily seven cards visibly fill a person in |
| Ghosts | On MF: the observer twin (when an observer form exists) and the "ideal" ghost. On SENSES and MANNER, which are made only of RAADS-R items: a before-16 ghost from the same answers read as "true when young" |

### Turning, clicking, trends, filters, one or many

- **Turn and zoom** with the mouse. Double-click a line to look straight along it (that line points
  at you; the other 20 spread around it).
- **Hover** a point: id, birth date, its three strongest positions in words ("Reads people easily
  +0.71"), confidence.
- **Click** a point: a side panel with 21 pole bars, each a line from one pole name to the other with
  the person's dot, the ± h band, "n of N", and the one-sided flag where it applies. **Click a bar:
  every answer behind that line**, with the item's wording, the answer given, its date, y, d and the
  pull, sorted by pull, reverse-keyed items marked. Every number in the view traces to the
  questions that made it.
- **The companion strip**: 21 horizontal "tug-of-war" lines from −1 to +1, pole words at the ends,
  one dot and band per selected person. Brushing a range highlights those people in 3-D, and the
  reverse.
- **Trends**: an "as of" slider for the whole view, so the cloud can be played week by week; for one
  person, the trail in 3-D and a small time series per line, each take marked.
- **Filters and sorting**: birth date range; age at the as-of date (worked out on screen from birth
  date and date); birth time known or uncertain; birth place region; sex at birth; gender identity;
  orientation; sex now; own and partner presentation; the RAADS-R cover fields where given; take
  date; number of answers; minimum confidence; any line's range by brushing its histogram. A list
  panel sorts by any of these or any line; "sort by birth date" lays people along a timeline.
- **One or many**: solo (one person: spikes, trail, companion); compare (2 to 5 people, two side by
  side as large stars); cloud (everyone who passes the filters, spikes off, a density haze when
  there are many). A **group marker** shows the mean of each line over a filtered group, worked out
  on screen and not stored (for example people born in one decade against another). Beside the cloud,
  21 small histograms show the spread of the current selection; brushing one filters the cloud. A
  parallel-coordinates strip shows every selected person's 21 values side by side. "Isolate line"
  recolours points by one line and hides the other spikes. Any filter field can split the view into
  small panels.

### What is honestly lost, and how the tool lets you resolve it

- **21 numbers do not fit into 3.** In the sphere view different profiles can land on the same
  point, and strong leans on lines that point apart cancel. For a profile with no pattern the point
  keeps on average 3/21 = 14% of it. The tool shows, for each point, its **fit** (how much of the
  person's 21 positions the point reproduces) and its **visible share** (near 1 when the pulls point
  one way, near 0 when they cancel). Low fit means "read the spikes or a group view, not the place".
- **Each line has two or three near neighbours, 27° to 30° away.** From a distance a lean on either
  looks alike. The pairs are: PEOPLE with HEART, SELF and SENSES; EASE with MANNER, FACE and MIND;
  OPEN with MOOD, CHANGE and DRAW; READ with MOOD, MIND and CARE; FEEL with HEART, MANNER and DRAW;
  BONDS with STRESS, SENSES and FACE; MF with FOCUS and SEX; FITS with MOOD and SENSES; SELF with SEX
  and HEART; STRESS with FACE and FOCUS; MIND with CARE; FOCUS with CHANGE; CHANGE with DRAW; CARE with
  SEX. **Nearness of two lines carries no finding.** The placement follows one stated rule: lines that
  draw on the same questionnaire are kept as far apart as the frame allows, so one questionnaire's
  way of being answered does not make two spikes look alike (MANNER and SENSES, both all RAADS-R,
  sit at 90°). The neighbour list is shown in the tool's legend.
- **A point near the centre** may be balanced everywhere or strong and cancelling: the spikes, the
  fit and the companion strip tell them apart.
- **0 on a line** may mean torn between the poles or neither: the band tells them apart.
- **Distance in 3-D is not distance between people.** The panel lists a person's **nearest people
  over all 21 lines**, computed on screen, and lights them in 3-D; if they are scattered, the view
  misleads there.
- **Hue, size and shape** carry one thing each for everyone on screen.

The tool also offers a **"fit to these people"** view: directions taken from the shown cloud's own
correlations, which spread the cloud best. It moves whenever people join, so it is a view only,
clearly labelled, and never the sky's frame. Lines can also be dragged to new directions to explore;
"reset" restores the fixed frame.

**A worked point** (invented positions, `examples.py`): a person at PEOPLE +0.40, EASE +0.10, OPEN
−0.40 sits at exactly (0.40, 0.10, −0.40) in the default group view. In the sphere view, with all 21
placed, the same person sits at (0.105, 0.285, −0.043), with fit 0.34 and visible share 0.38: the
place says something, but most of the profile is in the spikes. With group 7 not yet answered, the
point moves to (0.198, 0.316, −0.034), with fit 0.49 over the 18 placed lines, and nothing is filled
with zeros.

**The frame's numbers.** Six turned copies of the x, y, z group, found by search so that the
smallest angle between any two lines is as large as found: 27.1° (not proven to be the best
possible). Because every group is at right angles, the 21 lines together are perfectly even in
every direction, which is what makes the sphere view the plain average of the seven scatters. No
profile reaches further than 1.54 from the centre, so pole names sit just outside that. The groups
were placed with the questionnaire shares of key-1. With key-2's shares the same search finds a
layout that turns SELF, MOOD, CHANGE and CARE and lowers its cost from 9.109 to 9.048 (random
layouts average 10.73); the frame is kept as it is (frame-1), so the directions do not move with
each correction of the key.

### How it is built

A static page in plain WebGL2 with no libraries, reusing the renderer's helpers in
`modules/visualizer/renderer/gl.js`: point sprites for people, line segments for lines and spikes,
picking done on the processor in screen space, pole names and panels as an HTML or 2-D canvas layer.
The page cannot query the runner's database or the profile store, so it loads **one dated export
file**: the answers (the runner's answer table already keeps each answer's date and its before-16
part), the About-you fields and the filter fields, the key and the frame. The scorer's positions at
each take are in the file; for any other date (the slider, trails) the page works positions out from
the same answers with the same rule, and checks it gets the scorer's numbers at the take dates. The
store's existing `export --as-of` and `export-bundle --runner-db` commands are the starting point.

---

## (e) The weekly print as the sky's star map

- **The print.** Once a week, at a fixed moment, the tool writes a dated file and keeps it: for each
  person with at least three placed lines, a stable star id (a salted hash of the person id, never
  the account id), the direction of their sphere-view point, how far they lean overall (the point's
  distance from the centre over 1.54), a colour from one fixed line's two colours, a twinkle from
  confidence, the fit, and the versions of the key, frame and rule.
- **On the dome.** The 42 pole ends are fixed places on the sky sphere; a person's star lies toward
  the poles they lean to. A fixed turn carries the pole sphere into the skybox's frame (east −z, up
  +y, south +x). Which way that turn faces is a choice, not a finding.
- **Orientation, two options.** (a) Set the population on the ecliptic sphere, so it turns with each
  person's chart frame as the fixed stars would; the yogatara of `skybox.json` and
  `resolver/sky.py` already define fixed stars in that frame, although the renderer does not draw
  them yet. (b) Set it in the person's local frame, so the poles stand at the same place relative to
  every horizon. *Option (a), the ecliptic, was decided by delegation and confirmed under P-18.* The
  turn itself is put to the owner (P-18t); meanwhile it stays as drafted (group 1 on the skybox's
  south, up and west), with no print in any real sky.
- **Why stars keep their place.** The directions, the turn, the key and the rule are versioned
  constants, never refitted to the population. A position comes from the person's own answers only,
  centred on each scale's middle, so people joining or leaving move no one. A star moves only when
  that person's answers change, and by as much as they changed. New people add stars. Between prints
  the sky shows the last print. A change of frame, key or rule makes a new version; earlier prints
  keep theirs.
- **Near-centre stars.** A star near the centre has an unsteady direction: a small change of answers
  can swing it far. Its brightness comes from its lean, so it is faint; and it keeps last week's
  direction while its lean stays under a set radius: 0.12 of the full lean (decided by delegation,
  confirmed under P-18). A star is held only when last week's print is given to the writer.
- **What the renderer needs.** `renderer.js` draws background stars as a per-pixel hash in the dome
  shader (`u_starP`, `u_starSeed`); it has no path for a catalogue of stars, and the yogatara are not
  drawn there. The print needs a new point-sprite pass, drawn over or instead of the procedural
  field.
- **How it enters the sky.** `skybox.json` reads every profile key from the Yesod gather. A
  population file is not one person's gathered key. Other people's positions do appear in the
  weekly print and in each person's sky; that is what the print is for (resolution T6). How they
  enter is put to a tree council as a proposal: through the Yesod gather, as one surround value (the
  print's week and file), read like any other gathered value. Entering "beside the gather" was found
  to deviate (TC3-23). Until the council's verdict, and until the print goes live (P-20, put to the
  owner), a person's scene shows only that person's own positions. The print is surrounding light:
  it sets no figure-shaping parameter.
- `docs/design/axes.md` (weekly print) already records a proposal about how many people each region
  of the sky holds before a star stops pointing to one person, and the owner's "once we get enough
  users". That remains the owner's call; this design adds nothing to it.

---

## (f) The derived keys under statement 19

Starting point: `docs/design/derived-keys.md`. A person holds at most **268** values today: 103
"essence" (34 single answers and 69 sums of answers), 57 first readings of other given material (32
chart, 25 writing), 33 bookkeeping, and 75 values made from other values. About 400 answers sit
outside the registry, in the runner's answer table.

**Step 1, the reduction table (recommended).** Of the 75 values made from values, 35 are removed
(they restate what is there and nothing reads them), 34 are worked out at the passage where they are
read, 6 stay. 268 becomes **199**.
- Removed: 11 copied Borderline feed values; the 7 ICD-11 descriptors that are DSM criteria under
  another name, plus the ICD-11 count and mean; the PAI-BOR total and its 4 subscales; the QCAE total
  and the Bollas mean; AMPD empathy and intimacy; sexual avoidance; the 2 copied Anima/Animus inputs;
  the GeoNames id, universal time and UTC offset.
- Worked out where read (almost all at Malkhut): QCAE cognitive, affective and split; RAADS-R total;
  SOI-R global; DSM count; type ranking; the anima/animus routing steps and outcome; the Jyotish and
  Babylonian signs, Ketu, omens and eclipse land; the PAS formula; autistic overlap; the 2 read feed
  values. Also worked out where read, on Tzadi and inside Yesod (corrected by the third tree council,
  TC3-24; this step first placed them at Tiferet): the SOI-R behaviour–desire gap, the self–observer
  polarity gap and the operative figure. Which of the three goes to which is not split in the
  ruling; by their home spheres, the SOI-R gap would be on Tzadi (Netzach's channel) and the two
  Anima/Animus readings inside Yesod. The birth time zone at the Keter-to-Chokhmah call.
- Kept: the Borderline coordinate, `insights.active`, `symbol.active` (each made where data meets
  other data), the self-harm flag, birth latitude and longitude.

*Step 1 was confirmed under statement 19 (resolution P-03), with the further reductions named
below (5 writing statistics and `consistency.count`).*

**Step 2, answers as each sphere's essence (recommended).** The 69 sums of answers are themselves
values made from values inside one sphere. With the answers registered, every one of them can be
rebuilt exactly, so they stop being stored: 2 have no reader and go (ICD-11 descriptors 4 and 9),
67 are worked out where they are read (the 9 DSM criteria and 9 Bollas constructs by the coordinate
at Tiferet and by Malkhut; the PAS readings, QCAE, RAADS-R and SOI-R subscales, type modes, stage
shares, faces, TMF polarity and the AACS continuum by their readers at Malkhut). The self-harm flag
becomes the higher of the two self-harm answers, worked out at the gather, which already raises it.
When PASQB is asked, the PAS pole that picks its variants is counted from the 20 PASQ answers at
that moment. The answers themselves are registered once, in **Keter's input record**: the ratified
station table names Keter's occupant as "subject.* input record: birth data, Wechsler scores, answer
sheets, chat exports, journal / blog texts". That also ends "values outside the registry"
(statement 15).

*Superseded in part by statement 20, item 2 (resolution T10; tree council 3, TC3-1).* Step 2 itself
stands: the sums are worked out where read, not stored. But each sphere's answers are kept in that
sphere's own vessel, filed under the sphere whose readings use them, not in Keter's input record.
Keter keeps only the "About you" answers and the birth data. The self-harm flag is worked out on
Resh from Borderline's own two answers, at every opening whatever the gates decide, and the gather
keeps raising it (TC3-19, C13). The table below is read that way: "its answers" now means the
answers kept in that sphere's vessel.

**What each sphere then holds** (counts per person, someone who takes everything):

| Sphere | Today | After step 1 | After step 2 | What it keeps as its essence; what is worked out at a passage |
|---|---:|---:|---:|---|
| Keter | 14 | 10 | 10 | The six About-you answers, birth latitude and longitude, 2 birth-time records. Time zone worked out at the Keter-to-Chokhmah call. (Under T10 the other answers, 393–398 for someone who takes everything, are kept in each sphere's own vessel.) |
| Chokhmah | 41 | 33 | 33 | The 32 chart positions and periods (first readings of the birth moment), 1 bookkeeping. Signs, nakshatra, Ketu, omens, eclipse land worked out at Malkhut. |
| Binah (PAS) | 16 | 15 | 0 | Its answers, in its own vessel. The 15 PAS readings and the formula worked out where read. |
| Da'at | 14 | 14 | 14 | 14 consistency records. (This table first stored the 15 cross-sphere positions here, 29 in all; under T1 they are pooled at the Yesod gather and not stored: section g.) |
| Chesed (QCAE) | 10 | 6 | 0 | Its answers. Subscales, cognitive, affective, split worked out where read. |
| Gevurah (RAADS-R) | 5 | 4 | 0 | Its answers. Subscales and total worked out where read (the total is where the published cut point is applied). |
| Tiferet (Borderline) | 92 | 59 | 14 | Its answers (the 24 PAI-BOR items), in its own vessel. Keeps the coordinate (made at the Tiferet passage, where Borderline meets what descends to it) and 13 feed states. |
| Netzach (SOI-R) | 5 | 3 | 0 | Its answers. Behaviour, attitude, desire, global and gap worked out where read. |
| Hod | 26 | 26 | 26 | 25 writing statistics (first readings of the person's writing), 1 bookkeeping. |
| Yesod | 41 | 25 | 0 | Its answers (the 4 routing answers with them), in its own vessel. Sums, routing, ranks and gaps worked out where read; the 15 pooled positions are worked out at its gather and not stored. |
| The letters | 1 | 1 | 1 | `symbol.active`. |
| Malkhut | 3 | 3 | 3 | `insights.active` and 2 insight records. |
| **Total** | **268** | **199** | **101 + the answers** | |

- **Values made from other values that are stored:** 144 today (the 75, plus the 69 sums); 75 after
  step 1; **5 after step 2 and T1**: the coordinate, `insights.active`, `symbol.active`, latitude
  and longitude. Worked out instead: 123 (the 34, the self-harm flag, the 67 sums and the 6
  one-sphere positions where they are read; the 15 pooled positions at the Yesod gather, from 40
  shares of six numbers worked out in their spheres). Removed: 37.
- **Registered values in all:** 494 to 499 (101 plus the 393–398 answers). The total rises because
  the answers come into the registry; what shrinks is what statement 19 is about.
- *These figures were recounted on 2026-12-13 for T1 (the 15 positions no longer stored: 20 became 5,
  116 became 101, 509–514 became 494–499) and T10 (the answers kept in each sphere's vessel, which
  moves them but does not change the count). The recount is arithmetic on this table's own numbers;
  the essence build will count again from the registry.*
- **Further reductions** that derived-keys.md names outside its table (5 writing statistics that
  restate others, `consistency.count`) take 6 more off (confirmed with step 1, P-03). On the 9-point
  form with all nine items answered, SEX is a fixed rescaling of SOI-R global, so the readers of SOI-R
  global can read SEX and one of the two quantities goes (item 19 of section h, with its all-nine
  condition).
- Step 2 changes what the scoring stage of the tree does: spheres compute on demand instead of
  storing. That is part of the decision. *Settled by statement 20, item 2 (resolution X3): the sums
  of one sphere's answers and the 6 one-sphere positions are worked out when read and not stored.*

---

## (g) Where on the tree the positions are made

*Rewritten on 2026-12-13 for resolutions T1, T5 and X4 (statement 21), which follow the third tree
council (TC3-6, TC3-7, TC3-8 and its corrections C6 to C9 and C18). This section first placed the 15
cross-sphere positions at Da'at and stored them there (option A). That option stays recorded as found
to deviate (TC3-6). Its basis (Da'at as composing station, and Da'at "reads every station and judges
how they agree") was set aside by the council (TC3-24).*

**What is built and what waits.** Built: the rule and the key (`modules/polar`) and the explorer.
Built in group 7 (2026-12-20): the home modules work out their shares (T1) and their one-sphere lines
(X4), by calling `modules/polar/home.py`, a thin library over `score.py`; the names, the six numbers of
a share and where each is worked out are in the paragraphs below. Built in group 8 (2026-12-26): the POOL step
in the gather (T1, `modules/descent/pool.py`). Built in step T7 (2026-12-26): real people's positions read from their gather (T7); `modules/polar`
works the positions of generated people out from the answers.

**The 15 cross-sphere positions are pooled at the Yesod gather at every descent, and never stored.**
They are PEOPLE, EASE, OPEN, READ, FEEL, BONDS, FITS, SELF, MOOD, STRESS, MIND, HEART, FOCUS, CHANGE
and CARE. Each draws on questions from two to four spheres (for example READ: QCAE in Chesed,
RAADS-R in Gevurah, PASQ and PAS contact in Binah, a type mode in Yesod).

**What a share holds** (TC3-7). Each sphere works out its own share of each line it has questions
on, from its own answers, in its own readings code, calling the polar rule and key as a library. A
share is a reading of its home sphere, named in its namespace. For each line it carries six numbers:
the sum of the pulls, the number answered, the number the person could be shown, the sum of the
squared pulls, and the number of answered items worded toward each pole. These are what section (c)
needs for the position, the placement rule, the band and the one-sided flag, so the gather never
reads an answer. Yesod's own share is made inside Yesod when its vessel is opened. Tiferet's share
comes from Borderline's own answers, leaves on Resh and is never added to the coordinate. Each answer
counts once: a share skips an answer it holds only by pointer.

**How a share is named and held (built, group 7).** A share is a key of its home module, named
`<module>.polar_share.<LINE>`: `pas.polar_share.READ`, `qcae.polar_share.READ`, `raadsr.polar_share.READ`,
`anima_animus.polar_share.READ`, and so on. Each is held `passage` in the registry, with a passages row
whose field `polar` says which line it is part of and that it is a share (`{"line": "READ", "as": "share"}`;
a one-sphere line carries `"as": "line"`). The pool will list the shares of a line from those rows: every
row with `polar.as` "share" and the same `polar.line`, and the channel of each from its home's route in
`tree.json`. A share is the vector `{pull_sum, answered, shown, pull_square_sum, toward_a, toward_b}`.
`pull_sum` and `pull_square_sum` are the sum of the item scores (each -1 to +1, as `score.py` works them
out, not rounded) and of their squares, kept to twelve places; `answered` is the number answered and
`shown` the number the person can be shown (a PASQB variant that is not shown is not counted);
`toward_a` and `toward_b` count the answered items worded toward each pole, and a forced choice or a
scale with both ends named counts toward both (so "one-sided" is "no answered item toward one of the
poles"). A sphere with no answer has no share; PAS supplements given in a session with no PAS take count (X27). A share reads the take's own answers
(a PAS share, the latest answer to each question over its takes and supplement sets, which is how PAS reads
its answers), and each answer counts once: an answer a sphere holds only by pointer is not counted in its share:
it counts in the sphere where it was given (the essence marks which answers it holds by pointer, `Essence.pointed`). Adding the shares of a line gives `score.py`'s position, its number answered and, when every
sphere that asks on the line has its share, its whole record (`home.pooled`, which the tests and the proof
use; the gather's POOL step, `modules/descent/pool.py`, calls it).

**How many shares** (C9). 40 shares of six numbers (240 numbers) and 15 pooled positions are worked
out at every descent, and nothing is stored. Option A would have stored 15 positions and worked out
no shares. The 6 one-sphere lines are worked out either way.

**What the pool computes** (C8). The gather gains one step, POOL. For each line listed in the
registry it computes: the sums across the shares; the position; the spread and band (1.96 × spread
/ √n); the placement test (half the items the person can be shown, at least 3); the one-sided flag;
coverage and confidence; and which shares it pooled. It does not reweight, fill in or change a share.
The pooled positions take the namespace `polar` at the station Yesod, route Tav alone; Malkhut reads
them on Tav like every other value. A pooled position replaces no namespace: every sphere's own
readings still reach Malkhut intact, and the pooled shares are named (C18). Which field carries the
confidence was left to the builders: it is a field named `confidence` beside `position`, recorded in
`polar-spec.json` (`where_made`).

**Why Yesod** (TC3-6, as corrected). Six of the lines use Yesod's answers, and no channel rises from
Yesod, so those six can meet the upper spheres nowhere above it. The other nine first meet at Tiferet
on the ruled routes, and statement 17 keeps Tiferet's mixing for the coordinate (C7 weighed a meeting
at Gevurah for four of the lines and found it deviates). So the Yesod gather is the one place on the
descent where all 15 can be made by one rule. Option A deviates because what rose to Da'at would make
a value, and Da'at's ruled work is measure (C6 withdrew the first reason, "it rises"). The council
records this as a named arrangement, "the Yesod gather as the union where the routes meet", for the
owner to ratify; it was resolved this way by delegation under statement 21 (resolution T1).

**A closed gate** (T5). A closed gate withholds that sphere's share. The position is placed if the
answers that reach the gather meet the usual rule (at least half the items the person can be shown,
never fewer than 3). `shown` counts every item on the line the person can be shown, whichever sphere asks it and whether or not it sent a
share (X30, 2026-12-26; group 8 first counted only the arrived shares' items): a sphere that sent none shows what its items show with no
answers, and a withheld share keeps its own `shown`, though its answers are not counted. So the pooled record equals `score.py`'s wherever no gate
is closed. Its record carries a mark, "missing a sphere" (`missing_sphere`, the modules that ask on the line and sent no share: a closed gate, no vessel or no
answer on the line), beside the list of pooled shares (`pooled_from`). The explorer's person panel words it "built without X" and the
print carries it as `built_without` on each star (T7, 2026-12-26). The person's own scene draws such a position like any placed position.

**The 6 one-sphere positions** (X4, TC3-8). Each is a reading of its home sphere, named under its
home namespace and worked out by the home `readings.py` on the home's exit channel, and not stored:

| Line | Home module | Name | Leaves on |
|---|---|---|---|
| MF | anima_animus (inside Yesod) | `anima_animus.polar.mf` | Tav |
| DRAW | anima_animus (inside Yesod) | `anima_animus.polar.draw` | Tav |
| FACE | anima_animus (inside Yesod) | `anima_animus.polar.face` | Tav |
| SEX | soir (Netzach) | `soir.polar.sex` | Tzadi |
| SENSES | raadsr (Gevurah) | `raadsr.polar.senses` | Nun |
| MANNER | raadsr (Gevurah) | `raadsr.polar.manner` | Nun |

The ruling gives `anima_animus.polar.mf`, `soir.polar.sex` and `raadsr.polar.senses` as examples. The
other three names follow its rule that a reading lives under the module whose data it comes from;
they are not written in the ruling. The same home function gives the line and, for the pool, its
share. The rule and key are the same everywhere, so a position reads the same wherever it is worked
out. *Built in group 7.* Each value is the line's record, `{placed, position, answered, shown, coverage,
sd, half_width, confidence, one_sided}` (DRAW and FACE add `sum_e` and `n_eff`), the result of
`score.py` for the line without the answers behind it. MF is made of the AACS answers and the Anima / Animus
answers, both in Yesod; the Anima / Animus essence therefore also holds the latest AACS take's answers
(`SIBLING_ANSWERS` in `anima_animus/readings.py`).

**Nothing derived sits between the answers and the positions.** Two things sit upstream of the
answers and shape what is asked, not how it is read: which PASQB variant a person sees is chosen
from their PAS pole, and (for the left-out supplement only) wording is filled from that pole.

**Where the explorer's positions come from** (T7, built 2026-12-26). Real people's positions come from their own
gather: `modules/polar/table.py` gives each take of a person who has a profile snapshot `gathered`, the 21 positions of
the person's descent at the take's date, with Da'at's gates; the page shows the gathered position of the take in force at the
chosen date (slider, trails, person panel). Generated people (313, seed 786) have no store and no descent: the explorer
works their positions out with the same library function, `modules/polar/score.py` (and the page's port of it), which also does the
answers behind each line, the sphere point and the check at load for everyone.

---

## (h) What the owner must decide

**All nineteen were first decided by delegation on 2026-12-12.** The owner delegated the choice ("do
what is best given my instructions") and asked that numbers left free be taken from the Sufi/Shia
number register (12, 13, 313, 786). Each item below keeps its options and adds the decision; where
this document gave a recommendation, that is what was decided; where it gave none, the simplest
choice was made and is marked "chosen".

**Then resolved under statement 21 on 2026-12-13** ("auto resolve open points in line with my
sensibilities"; `docs/OPEN-ITEMS.md`, machine copy `docs/audit/owner-delegation/resolutions.json`).
Most were confirmed. Three parts were put back to the owner, because the statements pull two ways or
say nothing: new questions (item 16, P-16), the turn of the star map (item 17, P-18t) and the colours
(item 18, P-21c). When the print goes into real skies is also put to the owner (P-20). Items 3 and 6
were changed by the third tree council. Each item says which.

1. **The 21 lines and their key.** Recommended as drafted. Alternative: fold OPEN back into PEOPLE
   and HEART and MANNER back into SENSES (19 lines; the picture then has six right-angled groups and
   one line on its own).
   *Decided by delegation on 2026-12-12:* the 21 lines as drafted, the only lines of the sphere
   frame; the key as corrected by the key review (key-2). In addition, the PAS's own three axes as
   one extra group view outside the frame (section b2).
   *Confirmed on 2026-12-13 (P-01)* under statements 15, 18 and 20 item 1.
2. **The frame.** Recommended: seven right-angled groups, placed by the shared-questionnaire rule,
   group 1 "Meeting people" as the default view. Alternatives: group 5 "How I think and choose" as
   the default (the best-evidenced group); or keep the groups but check the placement once against
   the first real cloud and freeze it, with a version number, before the first sky print.
   *Decided by delegation on 2026-12-12:* as recommended, frame-1, group 1 the default view.
   *Confirmed on 2026-12-13 (P-02), with one addition:* re-run the placement search once before the
   first sky print, on the key as it then stands, and freeze the frame with a version number (frame-1
   if it still wins, otherwise frame-2). After that print, a new frame is a new version and earlier
   prints keep theirs. Not done yet: it happens at the first print.
3. **Register the answers in Keter's input record.** Recommended; it is what the ratified Keter
   assignment names, and the tool's click-through and the Da'at positions both need it.
   *Decided by delegation on 2026-12-12:* as recommended.
   *Superseded on 2026-12-13 by statement 20, item 2 (T10; tree council 3, TC3-1 and TC3-24):* each
   sphere's answers are kept in that sphere's own vessel; Keter keeps only the About-you answers and
   the birth data. The click-through still reads every answer; the positions are pooled from shares
   (section g).
4. **Statement 19, step 1 (the reduction table: 268 → 199).** Recommended.
   *Decided by delegation on 2026-12-12:* as recommended.
   *Settled by statement 19 (P-03), with the further reductions (5 writing statistics,
   `consistency.count`).* Correction from the third council: the three readings step 1 placed at
   Tiferet are worked out on Tzadi and inside Yesod (section f).
5. **Statement 19, step 2 (answers as essence, the 69 sums worked out where read: 20 stored values
   made from values; 5 since T1, below).** Recommended. It changes the scoring stage from storing to computing on
   demand.
   *Decided by delegation on 2026-12-12:* as recommended.
   *Settled by statement 20, item 2 (X3):* the sums of one sphere's answers and the 6 one-sphere
   positions are worked out when read and not stored; the scoring stage computes on demand.
   *Recounted on 2026-12-13 for T1:* the 15 cross-sphere positions are not stored either, so the
   20 stored values made from values became 5 (section f).
6. **Where positions are made.** Recommended: the 15 cross-sphere positions at Da'at, once; the 6
   one-sphere positions not stored, worked out where read. Alternative: the 6 made in their own
   sphere (required if step 2 is not taken). Also: the name of Da'at's new record (for example
   `polar`), and whether a closed Da'at gate withholds the positions.
   *Decided by delegation on 2026-12-12:* as recommended; the record is named `polar` (the example
   given); chosen: a closed Da'at gate treats the positions as it treats Da'at's other records.
   *Changed on 2026-12-13 (T1 and T5, following the third tree council):* the 15 are pooled at the
   Yesod gather at every descent and never stored; the record keeps the name `polar`, now at Yesod,
   route Tav. Option A (made at Da'at and stored) stays recorded as found to deviate. A closed gate
   withholds that sphere's share; the position is placed if the answers that reach the gather meet the
   placement rule (read on every item the person can be shown, X30), and carries the mark "missing a sphere" (choice (b) of T5). The 6 one-sphere lines
   are worked out by their home modules on their exit channels (X4). Section (g) has the whole of it.
   Built: the home modules' code (group 7), POOL (group 8), and the explorer's reading from the gather and its mark (step T7).
7. **Disagreeing with a one-sided statement.** Recommended: it pulls toward the other pole as far as
   agreeing pulls toward its own, with the one-sided flag shown. Alternative, for MANNER, SENSES, SEX
   and SELF only: disagreement pulls only to the centre (those lines then can hardly go below 0).
   *Decided by delegation on 2026-12-12:* as recommended.
   *Confirmed on 2026-12-13 (P-07, under statement 21),* with the one-sided flag shown. No code
   change.
8. **DRAW and FACE by endorsement, both figures counted.** Recommended. Alternative: only the figure
   the routing chooses, which would put a routing result between the answers and the position.
   *Decided by delegation on 2026-12-12:* as recommended.
   *Confirmed on 2026-12-13 (P-08, under statement 21).* No code change.
9. **The ideal-self items (AACS 1, TMF 2) kept off MF and drawn as a ghost.** Recommended.
   Alternative: average them in.
   *Decided by delegation on 2026-12-12:* as recommended.
   *Confirmed on 2026-12-13 (P-09, under statement 21).* No code change.
10. **Weights.** Recommended: every answered question counts once. Alternative: each questionnaire
    counts equally on a line.
    *Decided by delegation on 2026-12-12:* as recommended.
    *Confirmed on 2026-12-13 (P-10, under statement 21).* No code change.
11. **One question, one line.** Recommended (two lines sharing an answer would move together by
    construction). Alternative: name chosen questions that also count on a second line.
    *Decided by delegation on 2026-12-12:* as recommended for the 21 lines. The PAS view (section
    b2), outside the frame, is the only place a question counts on a second line.
    *Confirmed on 2026-12-13 (P-11, under statement 21).* No code change.
12. **When a line is placed.** Recommended: half the items the person can be shown, at least 3.
    *Decided by delegation on 2026-12-12:* as recommended.
    *Confirmed on 2026-12-13 (P-12, under statement 21):* at least half of the questions this person
    can be shown on the line, never fewer than 3; below that the partial position is drawn hollow and
    faint. No code change.
13. **RAADS-R.** Recommended: the published spacing (+1, +1/3, −1/3, −1), with the before-16 ghost on
    SENSES and MANNER as a display only.
    *Decided by delegation on 2026-12-12:* as recommended.
    *Confirmed on 2026-12-13 (P-13, under statement 21).* No code change.
14. **The centre.** Recommended: the middle of each answer range, for every line, in the tool and the
    sky. A population centre would move everyone as people join.
    *Decided by delegation on 2026-12-12:* as recommended.
    *Confirmed on 2026-12-13 (P-14, under statement 21),* in the tool and the sky. No code change.
15. **A "true to my nature ↔ made myself over" line.** Not recommended now. The PAS compensation idea
    is real, but the PASQB answers already count on other lines by their wording, and the supplement
    and contact items' wording does not say "made over". The PAS reading itself can be shown in the
    person panel, worked out where read.
    *Decided by delegation on 2026-12-12:* no such line.
    *Confirmed on 2026-12-13 (P-15, under statement 21).* The PAS reading can still be shown in the
    person panel. No code change.
16. **New questions.** Recommended: two-pole questions, suited to the daily cards, for the thin poles
    ("sure of who I am", "comes across like most people", "little bothers my senses", "sex only with
    commitment", "keeps my feelings to myself", and the steady ends of BONDS, MOOD, STRESS and CARE),
    and for the missing lines (trusting ↔ suspicious, calm ↔ anxious, leads ↔ follows, black and white
    ↔ shades of grey, lets go ↔ dwells).
    *Decided by delegation on 2026-12-12:* as recommended. The key review adds "stays my own self"
    (FITS) to the thin poles, and happy ↔ unhappy (PAI-BOR 14) to the lines the questions barely
    touch.
    *Put back to the owner on 2026-12-13 (P-16):* the owner's statements pull two ways on whether the
    project writes new questions of its own. Meanwhile no new questions are written and the key stays
    key-2. The six lines the questions barely touch wait on this answer (P-17).
17. **The sky.** Recommended: orientation on the ecliptic (option a); brightness from overall lean;
    a hold radius for near-centre stars (the number is yours); the fixed turn into the skybox frame
    (for example group 1 on the skybox's south, up and west); the weekly moment. To decide with it:
    how `sky.population` enters given the gather-only reading rule of `skybox.json`.
    *Decided by delegation on 2026-12-12:* orientation on the ecliptic; brightness from overall lean;
    the fixed turn as in the example (group 1 on the skybox's south, up and west). Chosen: hold
    radius 0.12 of the full lean (from the register's 12); the weekly moment Monday 12:13 UTC (from
    12 and 13); the print enters the sky as one dated file the renderer reads directly as surrounding
    light, beside the gather rather than through it, since it shapes no figure.
    *Resolved on 2026-12-13.* Confirmed (P-18): orientation on the ecliptic; brightness from the
    overall lean (magnitude equals lean); the hold radius 0.12 of the full lean; the weekly moment
    Monday 12:13 UTC; a star is held only when last week's print is supplied. The weekly run is set
    up when the print goes live, not before. Put back to the owner: the turn (P-18t; meanwhile as
    drafted, with no print in any real sky) and when the print goes into real skies (P-20; meanwhile
    it exists only in the explorer). "Beside the gather" was found to deviate (TC3-23); entering
    through the Yesod gather as one surround value is put to a tree council as a proposal (T6;
    section e).
18. **Colours and defaults.** The two pole colours (the draft uses teal and amber on every line, a
    pair that carries no gender meaning), the default hue line (MF) and the default shape (sex at
    birth).
    *Decided by delegation on 2026-12-12:* as drafted: teal (#1F8A8A) and amber (#D99A1E) with grey
    (#A0A0A0) at 0, hue by MF, shape by sex at birth. The generated population for the explorer
    defaults to 313 people with seed 786 (from the register).
    *Resolved on 2026-12-13.* The channels are confirmed (P-21): hue by MF, shape by sex at birth.
    The colours are put back to the owner (P-21c); meanwhile teal, amber and grey as above. Where the
    positions come from (T7): real people's from their own gather; generated
    people's (313, seed 786) worked out in the explorer with the same library function. Built 2026-12-26: `gathered` on each take of a real person. The page bundles a compact sample of 12 generated people
    (seed 313) so it opens with something to show; the full 313 are written by the command line.
19. **SOI-R global and SEX.** Recommended: readers of SOI-R global read SEX instead, leaving one
    quantity.
    *Decided by delegation on 2026-12-12:* as recommended.
    *Confirmed on 2026-12-13 (P-23), with a condition:* readers of SOI-R global read SEX only when all
    nine SOI-R items are answered (the case where SEX is a fixed rescaling of it); with fewer answers
    they get no global value, as today. `modules/soir/norms.py` keeps SOI-R global in its own units
    for the norm position. The readers' code changes with the reduction build.
