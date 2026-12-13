"""Final polar map: every item -> (line, d) or left out with a reason.

d: one-sided statement: pole (+1 / -1) that agreeing pulls toward.
   forced choice a/b: pole option (a) pulls toward.
   bipolar scale: +1 (high end of the scale at the +1 pole).
   ideal-point items (DRAW stages, FACE): location on the line (-1, -1/3, +1/3, +1).
"""
import csv, json, os
from collections import defaultdict, Counter

P = '/tmp/claude-0/s/459751242621/scratchpad/polar/'
OUT = os.path.dirname(os.path.abspath(__file__))

LINES = [
 # id, triad, pole_a (-1), pole_b (+1), meaning
 ('PEOPLE', 'T1', 'Happy on my own', 'Wants people around me',
  'Whether you seek company and enjoy being with people, or are content on your own.'),
 ('EASE', 'T1', 'Shy, nervous with people', 'At ease with people',
  'Whether meeting people, groups and first impressions come easily, or bring nerves and fear of rejection.'),
 ('OPEN', 'T1', 'Keeps my feelings to myself', 'Shows and shares my feelings',
  'Whether what you feel shows and gets talked about, or stays inside.'),
 ('READ', 'T2', 'People are a puzzle to me', 'Reads people easily',
  'Whether you can tell what others feel, mean and expect, and see things from their side.'),
 ('FEEL', 'T2', 'Unmoved, hard-hearted', 'Moved by others, tender-hearted',
  "Whether other people's feelings and pain get into you and soften you, or leave you untouched or harsh."),
 ('BONDS', 'T2', 'Steady, secure relationships', 'Stormy, clinging relationships',
  'Whether your close relationships are calm and lasting, or swing, storm, cling and leave you hurt.'),
 ('MF', 'T3', 'Masculine', 'Feminine',
  'Where you place yourself, and are seen, between masculine and feminine in feeling, looks, interests and behaviour.'),
 ('FITS', 'T3', 'Changes myself to fit in', 'Stays my own self',
  'Whether you reshape how you come across to suit each group, or stay the same person wherever you are.'),
 ('MANNER', 'T3', 'Comes across like most people', 'Comes across as odd',
  'Whether your voice, movements and way of talking strike people as ordinary, or as unusual or blunt.'),
 ('SELF', 'T4', 'Sure of who I am', 'Unsure of who I am, empty inside',
  'Whether you have a steady sense of who you are and what you are worth, or feel changeable, inferior and hollow.'),
 ('MOOD', 'T4', 'Even-keeled', 'Moods and temper swing',
  'Whether your mood and temper stay level, or shift fast and flare.'),
 ('STRESS', 'T4', 'Holds together under pressure', 'Comes apart under pressure',
  'Whether under strain you stay yourself and in touch, or lose your footing, your perspective or your sense of what is real.'),
 ('MIND', 'T5', 'Down to earth, here and now', 'Lives in ideas and possibilities',
  'Whether your attention goes to the practical here and now and to doing, or to ideas, inner images and what could be.'),
 ('HEART', 'T5', 'Goes by rules and logic', 'Goes by feeling',
  'Whether rules, facts and logic decide what you do, or your own feelings and values do.'),
 ('FOCUS', 'T5', 'Deep in a few things', 'Spread across many things, easily distracted',
  'Whether your attention stays narrow, deep and detailed, or ranges widely and drifts.'),
 ('CHANGE', 'T6', 'Likes life calm and settled', 'Craves change and intensity',
  'Whether you want sameness, routine and calm, or novelty, risk and strong feeling.'),
 ('CARE', 'T6', 'Careful, keeps myself safe', 'Impulsive, acts against myself',
  'Whether you think before acting and keep yourself safe, or act on impulse in ways that harm you.'),
 ('SENSES', 'T6', 'Little bothers my senses', 'My senses are easily overwhelmed',
  'Whether sounds, textures, smells and lights pass you by, or get through too sharply and overwhelm you.'),
 ('SEX', 'T7', 'Sex only with commitment', 'Sex without commitment',
  'Whether sex for you belongs inside a committed relationship, or is wanted, approved of and had outside one.'),
 ('DRAW', 'T7', 'Drawn by the body', 'Drawn by meaning and spirit',
  'What draws you in the feminine and masculine figures you meet or imagine: body and strength, or wisdom and meaning.'),
 ('FACE', 'T7', 'My other side brings out my best', 'My other side brings out my worst',
  'Whether your feminine or masculine side, when it comes forward, makes you more alive and clear, or moody, harsh or self-harming.'),
]
TRIADS = {
 'T1': 'Meeting people', 'T2': 'Close to others', 'T3': 'How I come across',
 'T4': 'Holding together', 'T5': 'How I think and choose', 'T6': 'Stimulation and risk',
 'T7': 'Desire and the other side of me',
}
IDEAL = {'DRAW', 'FACE'}

M = {}
def put(exam, ids, line, d):
    for i in ids:
        k = (exam, str(i))
        assert k not in M, k
        M[k] = (line, d)

LEFT = {}
def out(exam, ids, why):
    for i in ids:
        k = (exam, str(i))
        assert k not in M and k not in LEFT, k
        LEFT[k] = why

# ---------------- AACS / TMF / presentation (bipolar, feminine high)
put('aacs', [2, 3, 4, 5, 6], 'MF', 1)
out('aacs', [1], 'ideal self ("where you think you should be"): asks where you would like to be, not where you are; shown as an ideal ghost on MF')
put('anima_animus', ['tmf_1', 'tmf_3', 'tmf_4', 'tmf_5', 'tmf_6'], 'MF', 1)
out('anima_animus', ['tmf_2'], 'ideal self ("Ideally, I would like to be"): shown as an ideal ghost on MF')
put('anima_animus', ['presentation'], 'MF', 1)
out('anima_animus', ['sex_at_birth', 'sex_now', 'gender_identity', 'orientation'], 'routing / About-you field: filter and marker shape')
out('anima_animus', ['partner_presentation'], 'a preference about a partner, not a place of the person on a line: filter')
out('anima_animus', ['aa_pol_obs_%d' % i for i in range(1, 7)], 'answered by an observer: drawn as a hollow observer twin on MF')
# ---------------- stages (ideal point) and faces (ideal point, +-1)
for fig in ('anima', 'animus'):
    for s, loc in ((1, -1), (2, -1/3), (3, 1/3), (4, 1)):
        put('anima_animus', ['aa_%s_s%d_%d' % (fig, s, j) for j in (1, 2, 3)], 'DRAW', loc)
    put('anima_animus', ['aa_%s_face_pos_%d' % (fig, j) for j in (1, 2)], 'FACE', -1)
    put('anima_animus', ['aa_%s_face_neg_%d' % (fig, j) for j in ((1, 2) if fig == 'anima' else (1,))], 'FACE', 1)
out('anima_animus', ['aa_animus_face_neg_2'], 'fixed opinions or cold thoughts held stubbornly: names no masculine side and no figure, so endorsing it says nothing about what a side of the person does when it comes forward (key review 2026-12-12)')
# ---------------- SOI-R
put('soir', [1, 2, 3, 4, 5, 7, 8, 9], 'SEX', 1)
put('soir', [6], 'SEX', -1)
# ---------------- type modes
put('type_modes', ['aa_type_ES_1', 'aa_type_ES_2', 'aa_type_ES_3'], 'MIND', -1)
put('type_modes', ['aa_type_IS_1', 'aa_type_IS_2'], 'MIND', 1)
put('type_modes', ['aa_type_IS_3'], 'MIND', -1)  # judging from what I have experienced: here and now, not sameness (key review 2026-12-12)
put('type_modes', ['aa_type_EN_1', 'aa_type_EN_3'], 'MIND', 1)
put('type_modes', ['aa_type_EN_2'], 'CHANGE', 1)
put('type_modes', ['aa_type_IN_1', 'aa_type_IN_2', 'aa_type_IN_3'], 'MIND', 1)
put('type_modes', ['aa_type_IT_1', 'aa_type_IT_2', 'aa_type_IT_3'], 'MIND', 1)
put('type_modes', ['aa_type_ET_1', 'aa_type_ET_2', 'aa_type_ET_3'], 'HEART', -1)
put('type_modes', ['aa_type_EF_1'], 'READ', 1)
put('type_modes', ['aa_type_EF_2'], 'FITS', -1)
put('type_modes', ['aa_type_EF_3'], 'OPEN', 1)
put('type_modes', ['aa_type_IF_1', 'aa_type_IF_3'], 'HEART', 1)
put('type_modes', ['aa_type_IF_2'], 'OPEN', -1)
# ---------------- QCAE
put('qcae', list(range(1, 17)) + [18, 19], 'READ', 1)
put('qcae', [17, 27], 'READ', -1)  # 27 "hard for me to see why": understanding (key review 2026-12-12)
put('qcae', [20, 21, 22, 23, 26, 28, 29, 30, 31], 'FEEL', 1)
put('qcae', [24, 25], 'FEEL', -1)
# ---------------- RAADS-R
R = {
 'FEEL': {1: 1, 37: 1, 48: 1, 53: 1, 38: -1},
 'READ': {6: 1, 18: 1, 68: 1, 3: -1, 15: -1, 25: -1, 27: -1, 28: -1, 39: -1, 44: -1,
          45: -1, 60: -1, 76: -1, 7: -1, 35: -1, 66: -1},  # 12 to MANNER (key review 2026-12-12)
 'FOCUS': {8: -1, 9: -1, 13: -1, 24: -1, 32: -1, 40: -1, 41: -1, 50: -1, 56: -1, 78: -1},
 'PEOPLE': {11: 1, 26: 1, 72: 1, 77: 1, 14: -1, 31: -1, 61: -1, 69: -1},
 'OPEN': {43: 1},
 'EASE': {23: 1, 47: 1, 58: 1, 5: -1, 21: -1, 55: -1, 64: -1},
 'FITS': {20: -1, 22: -1, 54: -1},
 'MANNER': {2: 1, 4: 1, 12: 1, 16: 1, 17: 1, 49: 1, 51: 1, 65: 1, 79: 1, 80: 1, 33: -1, 62: -1},
 'CHANGE': {30: -1, 63: -1, 75: -1},
 'SENSES': {10: 1, 19: 1, 29: 1, 36: 1, 42: 1, 57: 1, 67: 1, 73: 1, 74: 1, 59: -1},
}
for ln, dd in R.items():
    for i, d in dd.items():
        put('raadsr', [i], ln, d)
out('raadsr', [52], 'interests unlike those of the people I know: says nothing about reshaping how I come across or staying the same in every group; no line holds unusual interests (key review 2026-12-12)')
out('raadsr', [70], 'thoughts kept like filing cards (or another unique way): how memory is organised, not how narrow or wide attention is (key review 2026-12-12)')
out('raadsr', [34, 46, 71], 'senses that swing between sharp and dull: not a place between "little bothers my senses" and "overwhelmed"')
# ---------------- PAI-BOR
B = {'MOOD': {1: 1, 4: 1, 10: 1, 18: 1, 7: -1}, 'SELF': {2: 1, 5: 1, 11: 1},
     'BONDS': {3: 1, 6: 1, 8: 1, 9: 1, 15: 1, 16: 1, 12: -1, 20: -1},
     'CARE': {13: 1, 17: 1, 21: 1, 22: 1, 23: 1, 24: -1}, 'CHANGE': {19: -1}}
for ln, dd in B.items():
    for i, d in dd.items():
        put('paibor', [i], ln, d)
out('paibor', [14], '"always a pretty happy person": how happy, not how steady; a steadily low person answering False would be pulled toward "moods and temper swing"; no line holds happy against unhappy (key review 2026-12-12)')
# ---------------- borderline_pas
bp = 'borderline_pas'
put(bp, ['dcs.1a', 'dcs.1b', 'dcs.2a', 'dcs.2b'], 'BONDS', 1)
put(bp, ['dcs.3a', 'dcs.3b', 'dcs.7a', 'dcs.7b'], 'SELF', 1)
put(bp, ['dcs.4a', 'dcs.4b', 'dcs.5a', 'dcs.5b', 'icd11bp.1', 'icd11bp.2'], 'CARE', 1)
put(bp, ['dcs.6a', 'dcs.6b', 'dcs.8a', 'dcs.8b'], 'MOOD', 1)
put(bp, ['dcs.9a', 'dcs.9b', 'icd11bp.3', 'icd11bp.4'], 'STRESS', 1)
put(bp, ['bollas.1', 'bollas.4', 'bollas.7', 'bollas.8', 'bollas.16', 'bollas.18'], 'BONDS', 1)
put(bp, ['bollas.2'], 'BONDS', -1)
put(bp, ['bollas.10'], 'MOOD', 1)
put(bp, ['bollas.3', 'bollas.13', 'bollas.15'], 'CHANGE', 1)
put(bp, ['bollas.14'], 'CHANGE', -1)
out(bp, ['bollas.5'], 'going over an upset again and again (dwelling): no line for dwelling; not coming apart, not a mood swing')
out(bp, ['bollas.6'], 'going on about an upset while the listener is overwhelmed: the same dwelling as bollas.5, told aloud; it does not say the relationship is stormy or clinging (key review 2026-12-12)')
out(bp, ['bollas.17'], 'withdrawing from everyone after an emotional storm until recovered: a way of coping, not a place between steady and stormy relationships (bollas.18, going back to the same person, stays on BONDS) (key review 2026-12-12)')
put(bp, ['bollas.9'], 'SELF', 1)
put(bp, ['bollas.11'], 'HEART', -1)
put(bp, ['bollas.12'], 'FITS', -1)  # saying the right things while feeling little: a front to come across right, as PASQ 48 (a) (key review 2026-12-12)
put(bp, ['pasqc.1', 'pasqc.2', 'pasqc.3'], 'FOCUS', 1)
put(bp, ['pasqc.4'], 'FOCUS', -1)
put(bp, ['pasqc.5'], 'MIND', -1)  # practical good sense in everyday matters, as PASQ 2 (a) (key review 2026-12-12)
put(bp, ['pasqc.6'], 'READ', 1)
put(bp, ['pasqc.7'], 'HEART', -1)
put(bp, ['pasqc.8'], 'READ', -1)
put(bp, ['pasqc.9', 'pasqc.10', 'pasqc.11'], 'FITS', -1)
put(bp, ['pasqc.12'], 'FITS', 1)
put(bp, ['pasqc.13', 'pasqc.14'], 'STRESS', 1)
put(bp, ['pasqc.15'], 'STRESS', -1)
put(bp, ['ptarousal.1', 'ptarousal.3', 'ptarousal.4', 'ptarousal.6'], 'STRESS', 1)
put(bp, ['ptarousal.2', 'ptarousal.5'], 'STRESS', -1)
out(bp, ['pasqbs.%d' % i for i in range(1, 13)], 'worded from the person\'s own PAS pole ({natural}/{acquired}), so one answer means opposite things for opposite poles; reads compensation, not a place between two ways of being')
# ---------------- PASQ (d = pole of option a)
Q = {
 'MIND': {2: -1, 9: -1, 16: -1, 45: -1, 51: -1, 65: -1, 66: -1},
 'PEOPLE': {10: 1, 30: 1, 31: 1, 37: 1, 52: 1, 58: 1},
 'OPEN': {17: 1, 44: 1},
 'BONDS': {38: -1},
 'FOCUS': {24: 1, 61: -1, 67: -1},
 'HEART': {18: -1, 19: -1, 33: -1, 39: -1, 40: -1, 46: -1, 53: -1, 54: -1},
 'CARE': {5: -1, 59: 1},  # 59: (a) action rather than planning / (b) think before acting (key review 2026-12-12)
 'CHANGE': {32: -1},
 'MOOD': {47: -1, 68: -1},  # 68: stable, hard to arouse to anger, calm / easily aroused (key review 2026-12-12)
 'EASE': {6: 1, 7: 1, 13: 1, 14: 1, 20: 1, 27: 1, 41: 1, 42: 1, 49: 1, 55: 1, 56: 1, 62: 1},
 'READ': {34: 1},
 'FITS': {21: -1, 35: -1, 48: -1, 69: -1},
}
for ln, dd in Q.items():
    for i, d in dd.items():
        put('pasq', [i], ln, d)
out('pasq', [1, 8, 15, 22, 29, 36, 43, 50, 57, 64], 'self-rated intelligence ("above average" / "about average"): no opposite pole offered, PASF gives them weight 0')
out('pasq', [23], 'self-rated intelligence at school ("not very smart" / "as smart as my classmates"): same reason as the 10 H/L items')
out('pasq', [3], 'both options want friends; they differ in breadth (many, slight) against depth (few, intimate): no line holds that')
out('pasq', [4], 'schedule set by someone else / setting my own time: outside structure against autonomy, not rules against feeling')
out('pasq', [11], 'start on time by schedule / when everyone is ready: punctuality against waiting for people, no line holds it')
out('pasq', [12], 'learn by memorising / by understanding first: a learning style, not rules against feeling')
out('pasq', [26], 'liked school subjects (mathematics, science, grammar, drawing / history, social studies, literature, music): a taste in subjects, not what decides what you do; same reason as PASQ 12 and 25 (key review 2026-12-12)')
out('pasq', [25], 'not artistic by nature / artistic by nature: a talent, not rules against feeling')
out('pasq', [28], '"life of the party" / "proud of being just myself": the options lie on two lines (sociable; true to self)')
out('pasq', [60], 'judge people as good or bad / depending on the situation: black-and-white thinking, no line holds it')
out('pasq', [63], 'able / unable to get people to do what I wanted: leading and influence, no line holds it (only item)')
out('pasq', [70], 'liked because I acted as the group wanted / nervous in a new group: the options lie on two lines (fitting in; nerves)')
# ---------------- PASQB (d = pole of option a), by wording
QB = {
 'FOCUS': {'E2': 1, 'E13': 1, 'I20': 1, 'R22': -1, 'E26': 1},
 'FEEL': {'F9': 1, 'F3': 1, 'A6': 1, 'R9': -1, 'R10': -1, 'R15': -1, 'F15': 1, 'F16': 1,
          'U18': 1, 'A24': 1, 'E32': 1, 'F33': 1, 'R34': -1, 'U36': 1},
 'CHANGE': {'F4': -1},
 'EASE': {'U5': -1, 'U6': -1, 'U30': -1, 'U35': -1},
 'PEOPLE': {'E8': 1, 'A12': 1, 'E14': -1, 'E19': 1, 'I19': -1, 'I26': -1, 'A30': 1, 'E31': 1, 'I31': -1},
 'READ': {'R3': -1},
 'OPEN': {'F21': 1, 'F22': 1, 'F28': 1},
 'FITS': {'U12': 1, 'U17': 1, 'A35': -1},
 'STRESS': {'I14': 1},
 'MIND': {'R16': -1, 'I25': 1, 'R27': -1, 'R28': -1},
 'SELF': {'E20': 1, 'F27': 1},
}
for ln, dd in QB.items():
    for i, d in dd.items():
        put('pasqb', [i], ln, d)
QB_OUT = {
 'I1': 'two kinds of independence', 'I2': 'apathetic / idealistic lie on different lines',
 'R4': 'a choice of seminar topic, not a way of being', 'A5': 'two ways to make friends',
 'I7': 'loyalty to a system / to a group', 'I8': 'detached-passive / active lie on different lines',
 'A11': 'trusts too easily / suspicious: too few such items in the battery for a trusting-wary line',
 'U11': 'moody / anxious: two kinds of distress',
 'R21': 'rote learning / learning by understanding: a learning style, not here-and-now against ideas; same reason as PASQ 12 (key review 2026-12-12)',
 'A17': 'what others expect of you', 'A18': 'fickle / suspicious lie on different lines',
 'A23': 'free-wheeling / disciplined socially: which line is unclear',
 'U23': 'retreat / feel wronged lie on different lines', 'U24': 'two kinds of suspicion',
 'E25': 'moody / anxious: two kinds of distress', 'A29': 'skills / treatment of people questioned',
 'U29': 'retreat / hostile lie on different lines', 'I32': "others' view of your performance",
 'F34': 'two ways feelings come out (steady / control then explosion)',
 'A36': "attitude to the idea of 'personality'",
 'E1': 'mentally tired by intellectual work: stamina, not depth against spread',
 'E7': 'dislike isolation / dislike exposure of the inner self: the options lie on two lines (company; privacy)',
 'F10': 'resent control / work within it to keep emotions in check: the options lie on two lines',
 'I13': 'productive under outside direction / with own control: structure against autonomy, not rules against feeling',
 'R33': 'devotion to moral or religious codes: no line holds it',
}
for i, why in QB_OUT.items():
    out('pasqb', [i], why)
out('pasqb', ['primd1', 'primd2', 'primd3'], 'routing: decides which PASQB variants are shown')
# ---------------- Wechsler, RAADS-R cover
out('pas_wechsler', ['form'], 'test form: a field')
out('pas_wechsler', ['D', 'A', 'I', 'BD', 'S', 'C', 'PA', 'PC', 'OA', 'DSy'], 'test results entered from a report, read in PAS only against the Normal Level (a value made from all ten)')

def load():
    return list(csv.DictReader(open(P + 'items.tsv'), delimiter='\t'))

ROWS = load()
for r in ROWS:
    k = (r['exam'], r['id'])
    if r['exam'] == 'raadsr' and r['block'] == 'cover':
        out('raadsr', [r['id']], 'RAADS-R cover field: a filter where kept, not a reading')

def sphere(exam, iid):
    if exam in ('pasq', 'pasqb', 'pas_wechsler'): return 'Binah'
    if exam == 'borderline_pas':
        if iid.startswith(('pasqc', 'pasqbs')): return 'Binah'
        if iid.startswith('ptarousal'): return 'Chesed'
        return 'Tiferet'
    return {'qcae': 'Chesed', 'raadsr': 'Gevurah', 'paibor': 'Tiferet', 'soir': 'Netzach',
            'type_modes': 'Yesod', 'aacs': 'Yesod', 'anima_animus': 'Yesod'}[exam]

def pasqb_pole(iid):
    return iid[0]  # E/I/R/F/A/U

if __name__ == '__main__':
    keys = {(r['exam'], r['id']) for r in ROWS}
    assert all(k in keys for k in M), [k for k in M if k not in keys]
    assert all(k in keys for k in LEFT), [k for k in LEFT if k not in keys]
    miss = [k for k in keys if k not in M and k not in LEFT]
    print('placed', len(M), 'left', len(LEFT), 'unaccounted', miss, 'total', len(M) + len(LEFT))
    byid = {(r['exam'], r['id']): r for r in ROWS}
    # reverse-keyed check listing
    rk = [(k, M.get(k)) for k, r in byid.items() if r['reverse_keyed'] == 'True']
    print('reverse keyed', len(rk))
    for k, v in sorted(rk): print('  ', k, v, '|', byid[k]['text'][:60])
    json.dump({'%s|%s' % k: v for k, v in M.items()}, open(os.path.join(OUT, 'fmap.json'), 'w'))
    json.dump({'%s|%s' % k: v for k, v in LEFT.items()}, open(os.path.join(OUT, 'fleft.json'), 'w'))
    print(Counter(k[0] for k in LEFT))
    print(Counter(k[0] for k in M))
