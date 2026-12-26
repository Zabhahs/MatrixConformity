import json
from collections import defaultdict, OrderedDict
from fmap import M, LEFT, LINES, TRIADS, ROWS, sphere, IDEAL

P = '/tmp/claude-0/s/459751242621/scratchpad/polar/'
stats = json.load(open('fstats.json'))
dirs = json.load(open('dirs.json'))
nb = json.load(open('neighbours.json'))
ex = json.load(open('sphere_example.json'))
byid = {(r['exam'], r['id']): r for r in ROWS}

BOTH_FALSE = {'SELF': 'No statement of its own toward "Sure of who I am"; only PASQB E20 (b) and F27 (b), shown to E-pole and F-pole people. For others the pole is reached only by denying the +1 statements.',
              'MANNER': 'Only RAADS-R 33 and 62 (normal rhythm, normal tone) speak for "Comes across like most people"; otherwise the pole is the denial of the +1 statements.',
              'SENSES': 'Only RAADS-R 59 (pain not registering) speaks for "Little bothers my senses"; otherwise the pole is the denial of the +1 statements.',
              'SEX': 'Only SOI-R 6 speaks for "Sex only with commitment"; otherwise the pole is low counts, low frequencies and disagreement.'}
THIN = {'BONDS': '3 statements (PAI-BOR 12, 20; bollas.2) and PASQ 38 option (a) toward "Steady, secure"',
        'MOOD': '1 statement (PAI-BOR 7) and PASQ 47 and 68 option (a) toward "Even-keeled"',
        'STRESS': '3 statements (pasqc.15, ptarousal.2, .5) and, for I-pole people, PASQB I14 option (b)',
        'CARE': '1 statement (PAI-BOR 24), PASQ 5 option (a) and PASQ 59 option (b)',
        'OPEN': '1 statement (type mode IF_2) and the (b) options of PASQ 17, 44 and, for F-pole people, PASQB F21, F22, F28'}
COL_A, COL_B, COL_0 = '#1F8A8A', '#D99A1E', '#A0A0A0'
_combos = [(e, r, a) for e in 'EI' for r in 'RF' for a in 'AU']
_per = [sum(1 for (ex_, i) in M if ex_ != 'pasqb' or i[0] in c) for c in _combos]
PER_PERSON = [min(_per), max(_per)]

axes = []
for ln, tri, a, b, mean in LINES:
    s = stats[ln]
    spheres = s['spheres']
    made = 'Da\'at (cross-sphere)' if len(spheres) > 1 else 'worked out where read, from %s answers only' % spheres[0]
    axes.append(OrderedDict([
        ('id', ln), ('pole_a', a), ('pole_b', b), ('meaning', mean), ('parent', None),
        ('triad', tri), ('triad_name', TRIADS[tri]),
        ('both_poles_evidenced', ln not in BOTH_FALSE),
        ('evidence_note', BOTH_FALSE.get(ln) or (('Thin at pole_a: ' + THIN[ln]) if ln in THIN else 'Both poles have their own questions.')),
        ('scoring_kind', 'ideal_point' if ln in IDEAL else 'signed_mean'),
        ('direction', dirs[ln]), ('colour_a', COL_A), ('colour_b', COL_B), ('colour_centre', COL_0),
        ('definitions', s['n']), ('shown_per_person', list(s['per'])),
        ('spheres', spheres), ('made_at', made),
        ('nearest_lines', [{'line': n[0], 'angle_deg': n[1], 'relation': n[2]} for n in nb[ln][:3]]),
    ]))

# keying guidance per exam
EXAMS = ['aacs', 'anima_animus', 'borderline_pas', 'paibor', 'pas_wechsler', 'pasq', 'pasqb', 'qcae', 'raadsr', 'soir', 'type_modes']
kg = OrderedDict()
for e in EXAMS:
    toward = defaultdict(lambda: {'toward_pole_b': [], 'toward_pole_a': []})
    for (ex_, i), (ln, d) in sorted(M.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        if ex_ != e: continue
        if ln in IDEAL:
            toward[ln].setdefault('location', {}); toward[ln]['location'][i] = round(d, 4)
            continue
        toward[ln]['toward_pole_b' if d > 0 else 'toward_pole_a'].append(i)
    for ln in toward:
        if ln in IDEAL:
            toward[ln].pop('toward_pole_b', None); toward[ln].pop('toward_pole_a', None)
    left = OrderedDict((i, why) for (ex_, i), why in sorted(LEFT.items()) if ex_ == e)
    kg[e] = OrderedDict([('assign', {k: v for k, v in toward.items()}), ('left_out', left)])

kg['aacs']['how'] = '0-10 bipolar items, 10 = extremely feminine = MF pole_b. Items 2-6 on MF; item 1 (where you should be) is the ideal self, kept out and drawn as the ideal ghost with TMF 2. No reverse keys.'
kg['anima_animus']['how'] = ('TMF 1, 3-6 and own presentation (1-7, 7 = very feminine, "unknown" = unanswered) on MF toward pole_b. TMF 2 = ideal self (ghost). '
    'Observer form aa_pol_obs_1-6 = hollow observer twin on MF, never in the person\'s own position. Stage items s1..s4 of both figures on DRAW as locations -1, -1/3, +1/3, +1, scored by endorsement (ideal point). '
    'Face items on FACE: face_pos at location -1, face_neg at +1, scored by endorsement. aa_animus_face_neg_2 (fixed opinions, cold thoughts) is left out: it names no side and no figure. Trap: the def flags the face_neg items reverse_keyed; that flag stands for the minus in the scorer\'s positive-minus-negative face, it does not mean "reverse the answer". Their location (+1, toward "brings out my worst") already carries it. Both figure banks are counted for everyone (the questionnaire\'s own integration counts only the operative figure unless the route is both). Routing fields are filters and marker shape.')
kg['borderline_pas']['how'] = ('Block by block: dcs criteria 1-2 BONDS, 3 and 7 SELF, 4-5 CARE, 6 and 8 MOOD, 9 STRESS; icd11bp 1-2 CARE, 3-4 STRESS; bollas by item (see assign); pasqc by wording (1-3 and reversed 4 FOCUS, 5 MIND, 6 and reversed 8 READ, 7 HEART, 9-11 and reversed 12 FITS, 13-14 and reversed 15 STRESS); ptarousal all STRESS (2 and 5 reversed). '
    'bollas.5, bollas.6 (dwelling on an upset) and bollas.17 (withdrawing to recover) left out; bollas.12 on FITS. pasqbs left out. Reverse-keyed traps: bollas.2, bollas.14, pasqc.4, .8, .12, .15, ptarousal.2, .5 are worded toward the calm or steady end; their direction is already in the lists (toward_pole_a or toward_pole_b as their wording says). Do not reverse the answer value a second time. ptarousal answers use the QCAE 1-4 scale.')
kg['paibor']['how'] = ('Read the raw answer 0-3 (0 False ... 3 Very true), never the published reversal. Items 7, 12, 19, 20, 24 are worded toward the steady end and are listed toward_pole_a of their line; item 14 (a pretty happy person) is left out; the scorer\'s reverse_applied switch must not be applied before this reading. '
    'When PAI-BOR is not taken, borderline.features keys filled from DCS and Bollas answers are copies, not PAI-BOR answers: read only answers whose exam is paibor.')
kg['pas_wechsler']['how'] = 'Not used. Ten subtest scores are entered test results, read in PAS only against the Normal Level (a value made from all ten); the form is a field.'
kg['pasq']['how'] = ('Forced choice. y = +1 for option (a), -1 for (b); d = the pole option (a) pulls toward, listed as toward_pole_b (a pulls to pole_b) or toward_pole_a. '
    'Placement is by the wording of both options, not by the PAS dimension: the E-I, R-F and A-U blocks are spread over PEOPLE, OPEN, EASE, READ, FITS, BONDS, MOOD, CARE, CHANGE, HEART, MIND and FOCUS. '
    'Trap: option (a) is always E, R, A or H in PAS terms; do not infer the line from that. PASF counts 8 of 20 first-pole answers as the pole line, not 10 of 20; no line here equals a PAS dimension, so no PASF tick is drawn on a line. The PAS view (modules/polar/data/views.json) reads the same 60 E-I, R-F and A-U answers a second time by the PAS key; it stands outside the 21-line frame.')
kg['pasqb']['how'] = ('Forced choice, same rule as PASQ. Only the 36 variants written for the person\'s primitive poles are shown, so the shown count per line depends on those poles (the export carries the poles). '
    'Placement is by the wording of the two options. 25 variants are left out because their options do not stand at two ends of one line. The PAS reading (a = uncompensated, b = compensated) is not used here.')
kg['qcae']['how'] = ('1-4 agree. Items 1-16, 18, 19 READ toward pole_b; 17 and 27 (reversed) READ toward pole_a. Items 20-23, 26, 28-31 FEEL toward pole_b; 24, 25 (reversed) FEEL toward pole_a. '
    'Trap: the published scorer turns 17, 24, 25, 27 into 5 - x; here the raw answer is read and the direction comes from the list.')
kg['raadsr']['how'] = ('Time-frame choice. y: true now and when young +1, true only now +1/3, true only before 16 -1/3, never true -1 (the published 3/2/1/0 order and spacing). '
    'The runner stores the choice as a pair (answer, before_16); the four choices are recovered from the pair (confirm the stored values against the runner before building). '
    'Trap: the 17 normative items (1, 6, 11, 18, 23, 26, 33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77) score 0/1/2/3 in the published key; here the raw choice is read and the direction comes from the list (they sit at the non-autistic pole of their line). '
    'SENSES and MANNER are made only of RAADS-R items, so the explorer can draw a before-16 ghost on them (true when young = +1, else -1), display only.')
kg['soir']['how'] = ('9-point codes: y = (code - 5)/4; 5-point form: y = (code - 3)/2. Items 1-5, 7-9 toward pole_b of SEX, item 6 (reversed) toward pole_a. '
    'Trap: code 5 is "4 partners" on the counts and "about once every two weeks" on the frequencies: the centre of the code range, not a natural midpoint. On the 9-point form with all nine answered, SEX = (mean of the nine keyed codes - 5)/4, a fixed rescaling of soir.global as an average.')
kg['type_modes']['how'] = ('1-5 never..always statements. ES 1-3 and IS 3 MIND toward pole_a; IS 1-2, EN 1 and 3, IN 1-3, IT 1-3 MIND toward pole_b; EN 2 CHANGE toward pole_b; ET 1-3 HEART toward pole_a; IF 1 and 3 HEART toward pole_b; EF 1 READ toward pole_b; EF 2 FITS toward pole_a; EF 3 OPEN toward pole_b; IF 2 OPEN toward pole_a. '
    'Each statement counts on one line only. Trap: the eight modes are not paired by the repo; no line here is a mode or a pair of modes.')

FORMATS = OrderedDict([
    ('aacs11', {'codes': '0..10', 'y': '(x - 5) / 5'}),
    ('polarity7', {'codes': '1..7', 'y': '(x - 4) / 3'}),
    ('presentation7', {'codes': '1..7 or unknown', 'y': '(x - 4) / 3; unknown = unanswered'}),
    ('agree5', {'codes': '1..5', 'y': '(x - 3) / 2'}),
    ('freq5', {'codes': '1..5', 'y': '(x - 3) / 2'}),
    ('stage5', {'codes': '1..5', 'y': 'not used (ideal point); endorsement e = (x - 1) / 4'}),
    ('freq5_2y', {'codes': '0..4', 'y': '(x - 2) / 2'}),
    ('qcae4', {'codes': '1..4', 'y': '(x - 2.5) / 1.5  (steps -1, -1/3, +1/3, +1)'}),
    ('paibor4', {'codes': '0..3 raw, before any reversal', 'y': '(x - 1.5) / 1.5'}),
    ('raadsr4', {'codes': 'now_and_young / only_now / only_young / never', 'y': '+1 / +1/3 / -1/3 / -1'}),
    ('soir_count9, agree9, freq9', {'codes': '1..9', 'y': '(x - 5) / 4'}),
    ('soir 5-point form', {'codes': '1..5', 'y': '(x - 3) / 2'}),
    ('pasq_ab', {'codes': 'a / b', 'y': 'a = +1, b = -1'}),
])

scoring = OrderedDict([
    ('answers_used', 'For each item on the line that the person was shown: the latest answer given on or before the as-of date. Skipped, missing and "unknown" answers are left out, never filled in. PASQB variants not shown to the person are not part of their line.'),
    ('formats', FORMATS),
    ('signed_mean', OrderedDict([
        ('applies_to', [l[0] for l in LINES if l[0] not in IDEAL]),
        ('contribution', 'c_i = d_i * y_i, with d_i = +1 if agreeing / option (a) / the high end pulls toward pole_b, -1 if toward pole_a'),
        ('position', 'P = sum(c_i) / n, n = answered items on the line; P in [-1, +1]'),
        ('weights', 'every answered item counts once; no learned weight'),
        ('spread', 'sd = sqrt(sum((c_i - P)^2) / n)'),
        ('half_width', 'h = 1.96 * sd / sqrt(n)'),
    ])),
    ('ideal_point', OrderedDict([
        ('applies_to', sorted(IDEAL)),
        ('endorsement', 'e_i = (x_i - 1) / 4 for the 1..5 truth scale'),
        ('location', 'l_i: DRAW stage 1 = -1, stage 2 = -1/3, stage 3 = +1/3, stage 4 = +1 (both figures); FACE face_pos = -1, face_neg = +1'),
        ('position', 'P = sum(e_i * l_i) / sum(e_i); not placed if sum(e_i) = 0'),
        ('why', 'These items describe figures, or a side of the person, that may not exist for them: "not at all true" means "does not apply", so it must not pull toward the other pole. A figure bank the person does not endorse gets no weight. Endorsing only stage 1 gives exactly -1.'),
        ('spread', 'sd = sqrt(sum(e_i * (l_i - P)^2) / sum(e_i))'),
        ('n_eff', '(sum e_i)^2 / sum(e_i^2)'),
        ('half_width', 'h = 1.96 * sd / sqrt(n_eff)'),
    ])),
    ('coverage', 'kappa = answered / shown on the line, for this person'),
    ('confidence', 'q = kappa * max(0, 1 - h)'),
    ('placed_when', 'answered >= ceil(shown / 2) and answered >= 3 (ideal point also needs sum(e) > 0). Below that the line is "not yet placed": its partial position is drawn hollow and faint.'),
    ('one_sided_flag', 'true when the answered items on the line include no forced choice or bipolar item and every answered one-sided statement has the same d (all worded toward one pole): agreeing with everything then cannot be told from a real lean'),
    ('centre', 'P = 0 means the answers pull equally both ways, measured on each scale\'s own middle. It is not the average person. SOI-R code 5 is the middle of the code range, not a natural midpoint. PASQ and PASQB forced choices: PASF treats 8 of 20 first-pole answers as its dividing line, which suggests option (a) is chosen less often than (b); on lines with many forced choices this may tilt people toward whichever pole the (b) options sit at. The size of that tilt is not known from the files.'),
    ('display_only', OrderedDict([
        ('observer_twin', 'MF only: signed mean of aa_pol_obs_1..6 with the MF rule, drawn hollow and joined to the person\'s point; not stored'),
        ('ideal_ghost', 'MF only: signed mean of aacs.1 and tmf_2, drawn as a ghost; not stored'),
        ('before16_ghost', 'SENSES and MANNER only: each RAADS-R answer read as true before 16 (+1) or not (-1), same signed mean; not stored'),
    ])),
    ('sphere_view', OrderedDict([
        ('point', 'x = (U^T U)^-1 U^T p over the placed lines (rows of U = their direction vectors); needs at least 3 placed lines not all in one plane. With all 21 placed, x = (1/7) * sum(p_k * u_k), which equals the mean of the seven triad scatters each turned to its place.'),
        ('fit', '1 - sum((p_k - u_k . x)^2) / sum(p_k^2), over placed lines; for a profile with no pattern the expected fit is 3/21 = 0.14'),
        ('visible_share', 'r = |sum(p_k * u_k)| / sum(|p_k|): near 1 when the pulls point one way, near 0 when they cancel'),
        ('hidden_share', '1 - fit'),
        ('max_radius', 1.541),
        ('triad_view', 'the three positions of the triad\'s lines read straight off x, y, z: exact'),
    ])),
    ('test_vectors', [
        OrderedDict([('line', 'OPEN'), ('person_poles', 'F (PASQB F21, F22, F28 shown)'),
                     ('answers', {'pasq.17': 'b', 'pasq.44': 'a', 'type_modes.aa_type_IF_2': 5, 'type_modes.aa_type_EF_3': 4,
                                  'raadsr.43': 'only_now', 'pasqb.F21': 'b', 'pasqb.F22': 'b', 'pasqb.F28': 'b'}),
                     ('contributions', {'pasq.17': -1, 'pasq.44': 1, 'type_modes.aa_type_IF_2': -1, 'type_modes.aa_type_EF_3': 0.5,
                                        'raadsr.43': 0.3333, 'pasqb.F21': -1, 'pasqb.F22': -1, 'pasqb.F28': -1}),
                     ('position', -0.3958), ('sd', 0.7987), ('half_width', 0.5535), ('coverage', 1.0), ('confidence', 0.4465)]),
        OrderedDict([('line', 'DRAW'),
                     ('answers', 'anima s1: 2,2,1; s2: 4,3,4; s3: 4,4,3; s4: 2,3,2; all 12 animus stage items answered 1'),
                     ('sum_e', 5.5), ('sum_e_times_l', 0.5), ('position', 0.0909), ('sd', 0.588), ('n_eff', 9.31), ('half_width', 0.377)]),
        OrderedDict([('sphere_positions', ex['p']), ('x', ex['x']), ('fit', ex['fit']), ('visible_share', ex['r']),
                     ('x_with_T7_unplaced', ex['x_missing_T7']), ('fit_with_T7_unplaced', ex['fit_missing_T7'])]),
    ]),
])

frame = OrderedDict([
    ('lines', 21), ('triads', [OrderedDict([('id', t), ('name', TRIADS[t]), ('lines', [l[0] for l in LINES if l[1] == t])]) for t in sorted(TRIADS)]),
    ('default_triad', 'T1'),
    ('right_angles', 'the three lines of each triad are exactly at right angles'),
    ('tight', 'sum of u u^T over the 21 lines = 7 I exactly'),
    ('smallest_angle_deg', 27.1), ('mean_nearest_angle_deg', 27.6),
    ('how_built', 'Six rotated copies of the x, y, z triad, chosen by search to make the smallest angle between any two lines as large as found (27.1 deg; not proven best). Script: frame.py.'),
    ('placement_rule', 'T1 on x, y, z. The other six triads, and the order of lines within each, are placed to minimise the sum over line pairs in different triads of (shared questionnaire share) x cos^2(angle), so lines drawing on the same questionnaire are kept far apart. Script: assign.py. Nearness of two lines carries no finding; each line\'s nearest lines are listed in axes[].nearest_lines and shown in the tool. frame-1 was placed with the shares of key-1. Re-run with the shares of key-2, the same search finds a layout that turns SELF, MOOD, CHANGE and CARE and lowers the cost from 9.109 to 9.048 (random layouts average 10.73); frame-1 is kept unchanged, so directions do not move with each key correction.'),
    ('version', 'frame-1'),
])

table_contract = OrderedDict([
    ('note', 'One dated JSON file per export. The scorer computes positions with the rule above at each take; the page recomputes from the included answers for any other as-of date (time slider, trails) with the same rule and key, and checks that at a take date its result equals the scorer\'s.'),
    ('shape', OrderedDict([
        ('export', {'made_at': 'ISO-8601', 'as_of': 'ISO-8601', 'key_version': 'string', 'frame_version': 'string', 'rule_version': 'string'}),
        ('key', {'lines': '[the axes array above, without nearest_lines]', 'items': '[{exam, item, line, d | location, format, wording, options, reverse_keyed}]'}),
        ('frame', {'directions': '{LINE: [x, y, z]}', 'triads': '[{id, name, lines}]'}),
        ('people', [OrderedDict([
            ('person_id', 'string (internal)'),
            ('star_id', 'string: salted hash of person_id, stable across prints'),
            ('about_you', {'birth_date': 'YYYY-MM-DD', 'birth_time': 'HH:MM or null', 'birth_time_uncertainty': 'string or null',
                           'birth_place': {'name': 'string', 'lat': 'number', 'lon': 'number'}, 'sex_at_birth': 'male|female|intersex|unknown',
                           'gender_identity': 'man|woman|non-binary|unknown'}),
            ('filters', {'orientation': 'string or null', 'sex_now': 'string or null', 'partner_presentation': '1..7 or null',
                         'raadsr_cover': {'marital_status': 'string or null', 'children': 'string or null', 'drivers_license': 'string or null',
                                          'education': 'regular class|special education|null', 'prior_diagnoses': 'string or null',
                                          'speech_onset': 'usual|late|no information|null'}}),
            ('pasqb_poles', {'ei': 'E|I|null', 'rf': 'R|F|null', 'au': 'A|U|null'}),
            ('answers', [{'session_id': 'string', 'exam': 'string', 'item': 'string', 'answer': 'string|number|null', 'before_16': 'string|null',
                          'skipped': 'bool', 'via': 'string|null', 'answered_at': 'ISO-8601'}]),
            ('takes', [OrderedDict([
                ('as_of', 'ISO-8601 (end of a day on which the person answered anything)'),
                ('age_at_take', 'years, decimal, from birth_date and as_of; null if no birth date'),
                ('lines', {'LINE': OrderedDict([
                    ('placed', 'bool'), ('position', 'number in [-1, 1] or null'), ('answered', 'int'), ('shown', 'int'),
                    ('coverage', 'number'), ('half_width', 'number'), ('confidence', 'number'), ('one_sided', 'bool'),
                    ('made_at', "Da'at | read time"),
                    ('answers_behind', [{'exam': 'string', 'item': 'string', 'answer': 'as stored', 'answered_at': 'ISO-8601',
                                         'y': 'number (or e for ideal point)', 'd': '+1|-1 (or l for ideal point)', 'contribution': 'number',
                                         'reverse_keyed': 'bool'}]),
                ])}),
                ('sphere', {'x': '[x, y, z] or null', 'fit': 'number or null', 'visible_share': 'number or null', 'lines_placed': 'int'}),
                ('ghosts', {'observer_MF': 'number or null', 'ideal_MF': 'number or null', 'before16_SENSES': 'number or null', 'before16_MANNER': 'number or null'}),
            ])]),
        ])]),
    ])),
])

explorer = [
    {'step': 1, 'feature': 'Static page, plain WebGL2, no libraries; reuse modules/visualizer/renderer/gl.js helpers (shader compile, textures, vector maths). Loads one dated export file (table_contract) and the frame and key inside it.'},
    {'step': 2, 'feature': 'In-page scorer implementing scoring exactly; run the test_vectors on load and refuse to draw if they fail; at each take date compare with the export\'s positions.'},
    {'step': 3, 'feature': 'Scene: faint sphere, 21 thin lines through the centre, 42 pole labels as an HTML or 2-D canvas overlay in the pole colours, far-side labels faded; the current triad\'s three lines bold with ticks at -1, -0.5, 0, 0.5, 1.'},
    {'step': 4, 'feature': 'Triad view (default T1): an exact 3-axis scatter. Snap buttons for the seven triads; points glide when switching.'},
    {'step': 5, 'feature': 'People as point sprites. Channels: hue = one chosen line as a two-colour gradient through grey at 0 (default MF); size = number of answers (log); shape = sex at birth (switchable to gender identity or orientation); opacity = mean confidence of the shown lines (triad view) or fit (sphere view).'},
    {'step': 6, 'feature': 'Orbit, zoom, recentre; CPU screen-space picking; hover card: id, birth date, the three strongest positions in words, confidence.'},
    {'step': 7, 'feature': 'Click: side panel with 21 pole bars (dot, p +- h band, n of N, one-sided flag, "not yet placed"); click a bar: every answer behind it with wording, answer, date, y, d, contribution, reverse-keyed mark, sorted by contribution.'},
    {'step': 8, 'feature': 'Spikes on hovered and selected points: one per line, along +u or -u by sign, length |p|, pole colour; dashed when not yet placed.'},
    {'step': 9, 'feature': 'Sphere view (least squares over placed lines), with fit, visible share and hidden share in the readout; free view (any three lines on screen at right angles); double-click a line to look along it; drag a line to explore (view only, reset restores the frame).'},
    {'step': 10, 'feature': 'Companion: 21 tug-of-war lines (-1 to +1, pole words at the ends), one dot and band per selected person; brushing a range highlights people in 3-D and the reverse.'},
    {'step': 11, 'feature': 'Filters and sorting: birth date range, age at the as-of date, birth time known or not, birth place region, sex at birth, gender identity, orientation, sex now, presentation, partner presentation, RAADS-R cover fields where given, take date, number of answers, minimum confidence, any line\'s range. List panel sorts by any of these or any line; "sort by birth date" lays people along a timeline. Selection linked both ways.'},
    {'step': 12, 'feature': 'Time: an as-of slider for the whole view; trails per person (weekly points joined, coloured by date, older faint); per-line time series in the panel for one person, with each take marked.'},
    {'step': 13, 'feature': 'Partial points: lines below the placing minimum shown hollow and faint, so the daily seven cards visibly fill a person in.'},
    {'step': 14, 'feature': 'One or many: solo (one person, spikes, trail, companion); compare (2-5 people; two side by side as large stars); cloud (everyone passing filters, spikes off, a density haze when large). Group marker: the mean of each line over a filtered group, worked out on screen, with its own spikes. Per-line histograms of the shown people, brushable. Parallel-coordinates strip. Isolate line (recolour by one line, hide other spikes). Nearest people over all 21 lines, with their places lit in 3-D (if they are scattered, the view misleads there). Small multiples split by one filter field.'},
    {'step': 15, 'feature': 'Ghosts: observer twin and ideal ghost on MF; before-16 ghost on SENSES and MANNER (pure RAADS-R lines), joined to the person\'s point by a dashed line.'},
    {'step': 16, 'feature': 'Legend listing each line\'s nearest lines and angles (frame.placement_rule).'},
    {'step': 17, 'feature': '"Fit to these people" view: directions from the shown cloud\'s own correlations (principal directions); view only, never the sky frame, clearly labelled.'},
    {'step': 18, 'feature': 'Weekly print writer (starmap format), run at a fixed time from a descent at that as-of date.'},
]

starmap = OrderedDict([
    ('file', 'one JSON file per week, kept; never rewritten'),
    ('shape', OrderedDict([
        ('print_id', 'YYYY-Www'), ('as_of', 'ISO-8601 (fixed weekly moment, owner\'s choice)'), ('made_at', 'ISO-8601'),
        ('key_version', 'string'), ('frame_version', 'string'), ('rule_version', 'string'),
        ('orientation', 'ecliptic | local (owner decision)'), ('rotation_R', '3x3 matrix from the pole-sphere frame to the skybox frame (east -z, up +y, south +x)'),
        ('magnitude_rule', 'lean = |x| / 1.541'), ('hold_radius', 'number: below this |x| a star keeps last print\'s direction'),
        ('colour_line', 'line id used for colour (default MF)'),
        ('stars', [OrderedDict([
            ('star_id', 'salted hash of person_id, stable'), ('dir', '[x, y, z] unit vector in the skybox frame = R x / |x|'),
            ('lean', 'number 0..1'), ('magnitude', 'number from lean'), ('colour', 'hex from the colour line\'s position'),
            ('confidence', 'mean confidence of placed lines (twinkle)'), ('fit', 'number'), ('lines_placed', 'int'),
            ('held', 'bool: direction kept from the previous print because |x| < hold_radius'), ('first_print', 'print_id'),
        ])]),
    ])),
    ('stability', 'Directions, R, key and rule are versioned constants, never refitted to the population. A star moves only when that person\'s answers changed; new people add stars and move no one. A change of frame, key or rule starts a new version; earlier prints keep theirs.'),
    ('renderer_gap', 'renderer.js draws background stars as a per-pixel hash in the dome fragment shader (uniforms u_starP, u_starSeed); it has no star-catalogue path, and the yogatara of skybox.json and resolver/sky.py are not drawn there. Drawing the print needs a new point-sprite pass over or instead of the procedural field.'),
    ('gather_rule_gap', 'skybox.json reads every profile key from the Yesod gather; a population file is not one person\'s gathered key. How a sky.population parameter enters is an owner decision.'),
    ('surround', 'The print is surrounding light: it sets no figure-shaping parameter.'),
])

spec = OrderedDict([
    ('title', 'Polar axes: builders\' spec'), ('companion_doc', 'docs/design/polar-axes.md'),
    ('versions', {'key': 'key-2', 'frame': 'frame-1', 'rule': 'rule-1'}),
    ('counts', {'definitions': 465, 'placed': len(M), 'left_out': len(LEFT), 'placed_per_person': PER_PERSON,
                'cross_sphere_lines': [a['id'] for a in axes if len(a['spheres']) > 1],
                'one_sphere_lines': [a['id'] for a in axes if len(a['spheres']) == 1]}),
    ('axes', axes), ('frame', frame), ('scoring', scoring),
    ('keying_note', 'In keying_guidance, toward_pole_b / toward_pole_a name where agreeing pulls for a statement, where the high end pulls for a bipolar scale, and where option (a) pulls for a forced choice (option (b) then pulls the other way). For DRAW and FACE, location gives the item\'s place on the line. Every item is on one line only; items not listed and not under left_out do not exist. key-2 is key-1 after the key review of 2026-12-12 (docs/design/polar-key-review.md). The PAS view (modules/polar/data/views.json) is outside the 21-line frame and is the only place where an answer counts on a second line.'),
    ('keying_guidance', kg),
    ('table_contract', table_contract), ('explorer', explorer), ('starmap', starmap),
])
json.dump(spec, open(P + 'polar-spec.json', 'w'), indent=1, ensure_ascii=False)
json.load(open(P + 'polar-spec.json'))
print('ok', len(axes), 'axes', len(M), 'placed', len(LEFT), 'left')
