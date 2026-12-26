"""What the comparison runs: the same steps on both trees (docs/design/essence.md section 10).

A scenario is a list of steps run through the server's own request entry (App.dispatch) on a fresh
pair of stores. Some scenarios have a `prefix`: steps run once, by the OLD build only, whose stores
are then copied for each tree to continue from (an old take, an old combined consistency take, an
old store). Every step that reads records outputs; each output is tagged with the check it belongs to.

Steps (dicts):
  clock    {"at": ISO}                        set the fixed clock
  login    {"subject": str}                   POST /api/auth/dev
  birth    {"body": {...}}                    PUT /api/me/birth
  about    {"body": {...}}                    PUT /api/me/demographics ("About you")
  session  {"exams": [...], "answer": name, "skip": name, "label": str}
                                              create, answer every question, finish
  explain  {"session": label, "index": n}     POST .../explanations on the session's n-th follow-up
  seed_take {"module", "fixture", "observers": n, "id"}
                                              a take scored by the tree's own scorer, stored with
                                              ProfileStore.append (no server path exists for it)
  writing  {"journal": path, "manifest": path} the journal fixture through the tree's intake store and
                                              `intake stats --journal` (`--entries` where the tree has it),
                                              and a chat export manifest, through the profile store's ingest
  read     {"label", "as_of", "http": bool, "module": bool, "readings": bool, "readback": bool}
"""

SEATTLE_FULL = {"date": "1990-01-01", "time": "12:00", "time_uncertainty_min": 15, "place": {"query": "Seattle"}}
DATE_ONLY = {"date": "1990-01-01", "time": None, "place": None}
DATE_PLACE = {"date": "1990-01-01", "time": None, "place": {"query": "Seattle"}}  # the Babylonian reading only
# birth data corrected: both charts are made again (the stub drivers replay only the charts they recorded, so the
# correction is to another of them)
SYDNEY_FULL = {"date": "1985-07-13", "time": "06:30", "time_uncertainty_min": 15, "place": {"query": "Sydney"}}
ABOUT = {"sex_at_birth": "male", "gender_identity": "man"}
ALL = ["anima_animus", "type_modes", "qcae", "raadsr", "soir", "pasq", "pasqb", "pas_wechsler", "borderline_pas", "aacs"]

D = ["2026-12-%02dT10:00:00Z" % d for d in range(1, 13)]  # D[0] = 1 December ... D[11] = 12 December
READ_AT = "2026-12-13T12:00:00Z"                           # every read happens "today"


def c(at):
    return {"do": "clock", "at": at}


def login(subject="battery"):
    return {"do": "login", "subject": subject}


def session(exams, label, answer="pick", skip=None):
    return {"do": "session", "exams": exams, "label": label, "answer": answer, "skip": skip}


def read(label, as_of=None, http=True, module=True, readings=True, readback=False):
    return {"do": "read", "label": label, "as_of": as_of, "http": http, "module": module,
            "readings": readings, "readback": readback}


def battery(birth=SEATTLE_FULL, skip=None, about=False):
    steps = [c(D[0]), login()]
    if birth is not None:
        steps.append({"do": "birth", "body": birth})
    if about:
        steps.append({"do": "about", "body": ABOUT})
    steps += [c(D[1]), session(ALL, "s1", skip=skip)]
    return steps


# Each scenario: id -> {"checks": {output name: check} or one check for all, "steps": [...],
#                       "prefix": [...] (optional), "cross": [(old output, new output)] (optional)}
# Output names: finish, explain, insights, writeup_json, writeup_md, writeup_html, scene, export, profile,
# readings, gather, module (insights_full, write-up and resolve() with explain, in process), readback.
C1 = {"readings": 1, "finish": 1, "module": 2, "gather": 2}
# The person's writing (the journal and the chat intake): the fixture's entries and a chat export manifest,
# read from the old build's tree.
WRITING = {"do": "writing", "journal": "modules/intake/tests/fixtures/journal/text",
           "manifest": "modules/profile/uprofile/tests/fixtures/intake_manifest.json"}
# Its outputs: every reading (check 1), the gather and the outputs over its profile (check 2), the export and
# the export read back (check 5).
C125 = {"readings": 1, "finish": 1, "module": 2, "gather": 2, "insights": 2, "writeup_json": 2, "writeup_md": 2,
        "writeup_html": 2, "scene": 2, "profile": 2, "export": 5,
        **{"readback_" + n: 5 for n in ("readings", "gather", "insights", "writeup_json", "writeup_md",
                                        "writeup_html", "scene", "fidelity")}}
C3 = {"finish": 3, "insights": 3, "writeup_json": 3, "writeup_md": 3, "writeup_html": 3, "scene": 3, "export": 3,
      "profile": 3, "readings": 3}

SCENARIOS = {
    # ---- check 1: every reading over the full battery and its variants (check 2: its profiles) ----
    "battery": {"checks": C1, "steps": battery() + [c(READ_AT), read("end", http=False)]},
    "battery_partial": {"checks": C1, "steps": battery(skip="every5") + [c(READ_AT), read("end", http=False)]},
    "pas_pasq_only": {"checks": C1, "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                              c(D[1]), session(["pasq"], "s1"),
                                              c(READ_AT), read("end", http=False)]},
    # PASQ answers whose shares fall between 0.55 and 0.75 (ei), between the pole cut and one half (rf) and above 0.75
    # (au): the primitive's '+' mark and its pole cut are exercised (answer "shares", run_tree.py)
    "pas_pasq_shares": {"checks": C1, "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                c(D[1]), session(["pasq"], "s1", answer="shares"),
                                                c(READ_AT), read("end", http=False)]},
    "pas_wechsler_only": {"checks": C1, "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                  c(D[1]), session(["pas_wechsler"], "s1"),
                                                  c(READ_AT), read("end", http=False)]},
    "pas_pasq_then_supplements": {"checks": C1, "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                          c(D[1]), session(["pasq"], "s1"),
                                                          c(D[3]), session(["borderline_pas"], "s2", skip="supplements_only"),
                                                          c(READ_AT), read("end", http=False)]},
    "babylonian_only": {"checks": C1, "steps": battery(birth=DATE_ONLY) + [c(READ_AT), read("end", http=False)]},
    "babylonian_place": {"checks": C1, "steps": battery(birth=DATE_PLACE) + [c(READ_AT), read("end", http=False)]},
    "no_birth": {"checks": C1, "steps": battery(birth=None) + [c(READ_AT), read("end", http=False)]},

    # ---- check 3: end to end (sign in, About you, every exam, finish, every output) ----
    "e2e": {"checks": C3, "steps": battery(about=True) + [c(READ_AT), read("end", module=False)]},
    # The same with some items skipped: after the full battery GET /api/me/scene answers 500 in both
    # builds (a KeyError in visualizer/resolver/form.py merge_and_converge), so this one carries the scene.
    "e2e_partial": {"checks": C3, "steps": battery(about=True, skip="every5") + [c(READ_AT), read("end", module=False)]},

    # ---- check 4: sequences ----
    "qcae_retake": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["qcae"], "s1"),
                                             c(D[3]), session(["qcae"], "s2", answer="alt"),
                                             c(READ_AT), read("end")]},
    "qcae_retake_item5_skipped": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["qcae"], "s1"),
                                                           c(D[3]), session(["qcae"], "s2", answer="alt", skip="qcae_5"),
                                                           c(READ_AT), read("end")]},
    "aacs_5_of_6_after_6": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["aacs"], "s1"),
                                                     c(D[3]), session(["aacs"], "s2", answer="alt", skip="aacs_6"),
                                                     c(READ_AT), read("end")]},
    "wechsler_then_pasq": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["pas_wechsler"], "s1"),
                                                    c(D[3]), session(["pasq"], "s2"),
                                                    c(READ_AT), read("end")]},
    "wechsler_then_pasqc": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["pas_wechsler"], "s1"),
                                                     c(D[3]), session(["borderline_pas"], "s2", answer="low", skip="pasqc_only"),
                                                     c(READ_AT), read("end")]},
    "supplements_only_session": {"checks": "4", "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                          c(D[1]), session(["pasq", "pasqb", "pas_wechsler"], "s1"),
                                                          c(D[2]), read("before"),
                                                          c(D[3]), session(["borderline_pas"], "s2", skip="supplements_only"),
                                                          c(READ_AT), read("after")]},
    "observer_rating": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(ALL, "s1"),
                                                 c(D[2]), {"do": "seed_take", "module": "anima_animus",
                                                           "fixture": "modules/anima_animus/tests/fixtures/straight_man.json",
                                                           "observers": 0, "id": "anima_animus-seed-self"},
                                                 c(D[3]), read("without_observer"),
                                                 c(D[4]), {"do": "seed_take", "module": "anima_animus",
                                                           "fixture": "modules/anima_animus/tests/fixtures/straight_man.json",
                                                           "observers": 2, "id": "anima_animus-seed-observed"},
                                                 c(READ_AT), read("with_observer")]},
    "old_pas_take_then_pasqb_only": {"checks": "4",
                                     "prefix": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                c(D[1]), session(["pasq", "pas_wechsler"], "s1")],
                                     "steps": [c(D[3]), login(), session(["pasqb"], "s2"), c(READ_AT), read("end")]},
    "borderline_rescore_after_pas_retake": {"checks": "4", "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                                     c(D[1]), session(ALL, "s1"),
                                                                     c(D[3]), session(["pasq"], "s2", answer="alt"),
                                                                     c(READ_AT), read("end")]},
    "borderline_without_dcs_after_with": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["borderline_pas", "paibor"], "s1"),
                                                                   c(D[3]), session(["borderline_pas"], "s2", answer="alt", skip="no_dcs"),
                                                                   c(READ_AT), read("end")]},
    "consistency_explanations": {"checks": "4", "steps": [c(D[0]), login(), c(D[1]), session(["anima_animus", "raadsr"], "s1", answer="contradict"),
                                                          c(D[3]), session(["qcae", "raadsr"], "s2", answer="contradict"),
                                                          c(D[4]), {"do": "explain", "session": "s2", "index": 0},
                                                          c(D[5]), read("latest_explained"),
                                                          c(D[6]), {"do": "explain", "session": "s1", "index": 0},
                                                          c(READ_AT), read("earlier_explained")]},
    "session_on_old_combined_consistency": {"checks": "4",
                                            "prefix": [c(D[0]), login(), c(D[1]), session(["qcae", "raadsr"], "s1", answer="contradict")],
                                            "steps": [c(D[3]), login(), session(["anima_animus", "soir"], "s2", answer="contradict"),
                                                      c(READ_AT), read("end")]},
    "as_of_dates": {"checks": "4", "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                             c(D[1]), session(ALL, "s1"),
                                             c(D[5]), session(["qcae", "aacs"], "s2", answer="alt"),
                                             c(READ_AT), read("today"),
                                             read("before_retake", as_of="2026-12-03"),
                                             read("at_2028_06_01", as_of="2028-06-01"),
                                             read("at_2031_01_01", as_of="2031-01-01")]},
    "old_jyotish_take": {"checks": "4",
                         "prefix": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL}],
                         "steps": [c(READ_AT), login(), read("today"),
                                   read("at_2028_06_01", as_of="2028-06-01"),
                                   read("at_2031_01_01", as_of="2031-01-01")]},

    # ---- checks 1, 2 and 5: the journal and the chat intake, ingested by each tree (the working tree keeps the journal's entries)
    "journal_and_chat": {"checks": C125, "steps": [c(D[0]), login("writer"), {"do": "birth", "body": SEATTLE_FULL},
                                               c(D[1]), WRITING, c(READ_AT), read("end", readback=True)],
                    "cross": [("end/" + a, "end/readback_" + b) for a, b in (
                        ("readings", "readings"), ("gather", "gather"), ("module_insights", "insights"),
                        ("module_writeup_json", "writeup_json"), ("module_writeup_md", "writeup_md"),
                        ("module_writeup_html", "writeup_html"), ("module_scene", "scene"),
                        ("module_fidelity", "fidelity"))]},

    # ---- check 5: an old store read by the tree; an export read back into an empty store ----
    "old_store": {"checks": "5",
                  "prefix": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL}, {"do": "about", "body": ABOUT},
                             c(D[1]), session(ALL, "s1"),
                             c(D[3]), session(["qcae", "pasq", "borderline_pas"], "s2", answer="alt"),
                             c(D[4]), WRITING],
                  "steps": [c(READ_AT), login(), read("end")]},
    "export_read_back": {"checks": "5", "steps": [c(D[0]), login(), {"do": "birth", "body": SEATTLE_FULL},
                                                  c(D[1]), session(ALL, "s1"),
                                                  c(D[3]), session(["qcae", "raadsr", "soir", "pasq", "anima_animus"], "s2", answer="alt"),
                                                  c(READ_AT), read("end", readback=True)],
                         # the working tree's outputs after the read-back against the old build's own outputs
                         "cross": [("end/" + a, "end/readback_" + b) for a, b in (
                             ("readings", "readings"), ("gather", "gather"), ("module_insights", "insights"),
                             ("module_writeup_json", "writeup_json"), ("module_writeup_md", "writeup_md"),
                             ("module_writeup_html", "writeup_html"), ("module_scene", "scene"),
                             ("module_fidelity", "fidelity"))]},
    # birth data entered three times (date only, then in full, then corrected): each chart's earlier takes are in
    # the export's history, and the export is read back (group 2, 2026-12-13)
    "birth_entered_again": {"checks": "5", "steps": [c(D[0]), login(), {"do": "birth", "body": DATE_ONLY},
                                                     c(D[1]), {"do": "birth", "body": SEATTLE_FULL},
                                                     c(D[2]), {"do": "birth", "body": SYDNEY_FULL},
                                                     c(READ_AT), read("end", readback=True)],
                            "cross": [("end/" + a, "end/readback_" + b) for a, b in (
                                ("readings", "readings"), ("gather", "gather"), ("module_insights", "insights"),
                                ("module_writeup_json", "writeup_json"), ("module_writeup_md", "writeup_md"),
                                ("module_writeup_html", "writeup_html"), ("module_scene", "scene"),
                                ("module_fidelity", "fidelity"))]},
}

# Check 2's sample profiles (read from the old build's tree, so both trees get the same files).
SAMPLE_PROFILES = {
    "sample_full": "modules/visualizer/samples/sample_full.json",
    "sample_jyotish_only": "modules/visualizer/samples/sample_jyotish_only.json",
    "sample_babylonian_only": "modules/visualizer/samples/sample_babylonian_only.json",
    "sample_babylonian_place": "modules/visualizer/samples/sample_babylonian_place.json",
    "insights_babylonian_date": "modules/insights/tests/fixtures/babylonian_date.json",
    "insights_babylonian_place": "modules/insights/tests/fixtures/babylonian_place.json",
    "insights_babylonian_eclipse": "modules/insights/tests/fixtures/babylonian_eclipse.json",
    "insights_profile_cross": "modules/insights/tests/fixtures/profile_cross.json",
}
# sample_full with the insights fixtures' intake observation as its intake vessel (insights tests' with_intake)
SAMPLE_WITH_INTAKE = ("sample_full_with_intake", "modules/visualizer/samples/sample_full.json",
                      "modules/insights/tests/fixtures/intake_observation.json")
# The old Jyotish take of sample_full read at later dates (verify/asof_old.py)
SAMPLE_AS_OF = [("sample_full", "2028-06-01"), ("sample_full", "2031-01-01")]

# Check 6: the charts whose running periods are read on every boundary date.
CHART_SAMPLES = {"sample_full": "modules/visualizer/samples/sample_full.json",
                 "sample_jyotish_only": "modules/visualizer/samples/sample_jyotish_only.json"}
CHART_ENGINE_FIXTURE = "modules/profile/uprofile/tests/fixtures/jyotish_engine_synthetic.json"
DATED_KEYS = ("jyotish.mahadasha", "jyotish.antardasha", "jyotish.pratyantardasha", "jyotish.sade_sati_phase",
              "jyotish.dhaiya", "jyotish.pratyantardasha_window")
