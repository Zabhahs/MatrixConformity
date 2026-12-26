#!/usr/bin/env python3
"""Abjad: the value of an Arabic word or phrase, letter by letter.

    cd modules && python3 -m symbols.abjad "بسم الله الرحمن الرحيم"
    cd modules && python3 -m symbols.abjad --western "صبر"
    python3 modules/symbols/abjad.py "علي"

Standard library only. The register of numbers that uses it is numbers.json beside this file; its
reading copy is docs/symbols/numbers.md. Tests: cd modules && python3 -m unittest symbols.tests.test_abjad -v

How the letters are counted (the "written" convention; every abjad entry of numbers.json uses it):

- Only written letters count. Short-vowel signs (fatha, damma, kasra, the tanwin signs), sukun,
  tatweel, Quranic annotation marks, spaces, digits and punctuation are skipped.
- Hamza: a hamza on a seat counts as its seat. أ إ آ ٱ (and the bare alif ا) are alif, 1. ؤ is waw, 6.
  ئ is ya, 10. The madda on آ adds nothing: آ is one alif, 1. A hamza standing on its own (ء, or the
  separate hamza sign above or below a letter) counts 1 by default, as an alif; pass hamza=0 to drop it.
- Ta marbuta ة counts 5, as the ha it is written as. Pass ta_marbuta=400 to count it as ta.
- Alif maqsura ى counts 10, as the ya it is written as (without dots).
- The dagger alif (superscript alif, U+0670) is a vowel sign, not a written letter, so it is not counted
  by default. Pass dagger_alif=True to count it as alif, 1. So الرحمن written with or without the dagger
  alif gives 329 by default.
- Shadda doubles a letter in speech but the letter is written once, so it is counted once by default.
  Pass shadda=2 to count the letter under a shadda twice.
- The definite article ال is counted as written: alif 1 and lam 30, also before the "sun" letters where
  the lam is not pronounced, and also where the alif is an alif wasla (ٱ).
- Persian kaf (ک) and Persian ya (ی) are the same letters as Arabic kaf and ya and take their values.
  Letters that are not among the 28 (for example پ چ ژ گ) raise ValueError rather than being guessed.
- Text is first put through Unicode NFKC, so presentation forms (for example the lam-alif ligature, or
  the single-character "Allah" ligature) are read as their letters.

Values are the common eastern (mashriqi) ones. With system="western" the six maghribi values that
differ are used instead (see WESTERN_DIFFERS).
"""
import argparse, sys, unicodedata

# The 28 letters in abjad order (abjad hawwaz hutti kalaman sa'fas qarashat thakhadh dazagh), eastern values.
EASTERN = [
    ("ا", 1), ("ب", 2), ("ج", 3), ("د", 4), ("ه", 5), ("و", 6), ("ز", 7), ("ح", 8), ("ط", 9),
    ("ي", 10), ("ك", 20), ("ل", 30), ("م", 40), ("ن", 50), ("س", 60), ("ع", 70), ("ف", 80), ("ص", 90),
    ("ق", 100), ("ر", 200), ("ش", 300), ("ت", 400), ("ث", 500), ("خ", 600), ("ذ", 700), ("ض", 800),
    ("ظ", 900), ("غ", 1000),
]
EASTERN_VALUE = dict(EASTERN)
# The maghribi (western) values that differ from the eastern ones: letter -> western value.
WESTERN_DIFFERS = {"ص": 60, "ض": 90, "س": 300, "ظ": 800, "غ": 900, "ش": 1000}
NAMES = {"ا": "alif", "ب": "ba", "ج": "jim", "د": "dal", "ه": "ha", "و": "waw", "ز": "zay", "ح": "ḥa",
         "ط": "ṭa", "ي": "ya", "ك": "kaf", "ل": "lam", "م": "mim", "ن": "nun", "س": "sin", "ع": "ayn",
         "ف": "fa", "ص": "ṣad", "ق": "qaf", "ر": "ra", "ش": "shin", "ت": "ta", "ث": "tha", "خ": "kha",
         "ذ": "dhal", "ض": "ḍad", "ظ": "ẓa", "غ": "ghayn"}

# Written forms that count as one of the 28 letters.
SEATS = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ؤ": "و", "ئ": "ي", "ى": "ي", "ک": "ك", "ی": "ي"}
HAMZA = {"ء", "ٔ", "ٕ"}          # standalone hamza, hamza above, hamza below
TA_MARBUTA = "ة"
DAGGER_ALIF = "ٰ"
SHADDA = "ّ"
# Signs that are skipped: harakat, tanwin, sukun, maddah sign, Quranic marks, tatweel.
SKIP = set(chr(c) for c in range(0x064B, 0x0660)) - {SHADDA, "ٔ", "ٕ"}
SKIP |= set(chr(c) for c in range(0x06D6, 0x06EE)) | set(chr(c) for c in range(0x0610, 0x061B)) | {"ـ"}

CONVENTIONS = {
    "written": {"hamza": 1, "ta_marbuta": 5, "dagger_alif": False, "shadda": 1},
}


def table(system="eastern"):
    """Letter -> value for the 28 letters, eastern or western."""
    t = dict(EASTERN_VALUE)
    if system == "western":
        t.update(WESTERN_DIFFERS)
    elif system != "eastern":
        raise ValueError(f"system must be 'eastern' or 'western', not {system!r}")
    return t


def letters(text, convention="written", system="eastern", **overrides):
    """The counted letters of text, in order, as (letter, value) pairs.

    The letter is given in its base form (أ is reported as ا, ة as ه when it counts 5, ى as ي).
    """
    opts = dict(CONVENTIONS[convention])
    for k, v in overrides.items():
        if k not in opts:
            raise TypeError(f"unknown option {k!r}")
        opts[k] = v
    t = table(system)
    out = []
    for ch in unicodedata.normalize("NFKC", text):
        if ch in SKIP:
            continue
        if ch == SHADDA:
            if opts["shadda"] == 2 and out:
                out.append(out[-1])
            continue
        if ch == DAGGER_ALIF:
            if opts["dagger_alif"]:
                out.append(("ا", t["ا"]))
            continue
        if ch in HAMZA:
            if opts["hamza"]:
                out.append(("ء", opts["hamza"]))
            continue
        if ch == TA_MARBUTA:
            v = opts["ta_marbuta"]
            out.append(("ه" if v == 5 else "ت" if v == 400 else "ة", v))
            continue
        base = SEATS.get(ch, ch)
        if base in t:
            out.append((base, t[base]))
            continue
        if "؀" <= ch <= "ۿ" or "ݐ" <= ch <= "ݿ":
            raise ValueError(f"letter {ch!r} (U+{ord(ch):04X}) is not one of the 28 abjad letters")
        # anything else (spaces, Latin, digits, punctuation) is skipped
    return out


def value(text, convention="written", system="eastern", **overrides):
    """The abjad value of text: the sum of its counted letters."""
    return sum(v for _, v in letters(text, convention, system, **overrides))


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m symbols.abjad", description="Abjad value of an Arabic word or phrase.")
    p.add_argument("phrase", nargs="+", help="Arabic text (several arguments are joined with spaces)")
    p.add_argument("--western", action="store_true", help="use the maghribi values for the six letters that differ")
    p.add_argument("--hamza", type=int, default=1, help="value of a standalone hamza (default 1; 0 drops it)")
    p.add_argument("--ta-marbuta", type=int, default=5, choices=(5, 400), help="value of ta marbuta (default 5)")
    p.add_argument("--dagger-alif", action="store_true", help="count the dagger alif as alif, 1")
    p.add_argument("--shadda-double", action="store_true", help="count a letter under shadda twice")
    a = p.parse_args(argv)
    text = " ".join(a.phrase)
    ls = letters(text, system="western" if a.western else "eastern", hamza=a.hamza, ta_marbuta=a.ta_marbuta,
                 dagger_alif=a.dagger_alif, shadda=2 if a.shadda_double else 1)
    for ch, v in ls:
        print(f"{ch}\t{NAMES.get(ch, 'hamza' if ch == 'ء' else '')}\t{v}")
    print(f"total\t{len(ls)} letters\t{sum(v for _, v in ls)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
