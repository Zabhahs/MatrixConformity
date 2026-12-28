"""A thematic group's reading: the cards of one group read together as a band in words.

It is no instrument score: no norm, no cut-off of the instrument, no number (docs/modules/exams.md, The groups).
"""
from .loader import groups, load

# The band edges, on the group's mean position from its low end (0) to its high end (1). Proposed.
CLEAR, LEANING = 0.8, 0.6

BANDS = {"clear": "clearly toward {a}", "leaning": "leaning toward {a}", "between": "between {high} and {low}"}
TEXTS = {
    "scale": {"clear": "Your answers point clearly to {a}.", "leaning": "Your answers lean toward {a}.",
              "between": "Your answers sit between {high} and {low}."},
    "forced_choice": {"clear": "You chose {a} almost every time.", "leaning": "You chose {a} more often than {b}.",
                      "between": "You chose {high} about as often as {low}."},
}


def _position(item, fmt, value):
    """Where an answer stands between the low end (0) and the high end (1), in the item's scored direction."""
    values = [o["value"] for o in fmt["options"]]
    if value not in values:
        raise ValueError(f"item {item['id']}: {value!r} is not an answer of {item['response_format']}")
    p = values.index(value) / (len(values) - 1)
    # A scale lists its low end first. RAADS-R's choices and the forced choices list the high end ("true now and
    # when I was young", option a) first.
    if fmt["type"] in ("choice", "forced_choice"):
        p = 1 - p
    return 1 - p if item["reverse_keyed"] else p


def reading(group_id, answers):
    """The reading of one group, or None when the group has none or fewer of its cards are answered than its minimum.

    answers: {item id: stored value} of the group's exam, in the order they were answered; items outside the group
    or left unread by it are ignored and None is a skipped card. SOI-R answers are on the 9-point form.
    -> {"band", "text", "answered", "of", "order"}; order is the group's items as they were answered."""
    g = groups()[group_id]
    read = [i for i in g["items"] if i not in g.get("unread", [])]
    order = [i for i, v in answers.items() if i in read and v is not None]
    if g.get("reading") is False or len(order) < g["minimum"]:
        return None
    exam = load(g["exam"])
    items = {i["id"]: i for i in exam["items"]}
    fmts = [exam["response_formats"][items[i]["response_format"]] for i in order]
    mean = round(sum(_position(items[i], f, answers[i]) for i, f in zip(order, fmts)) / len(order), 6)
    high, low = g["high"], g["low"]
    a, b, toward = (high, low, mean) if mean >= 0.5 else (low, high, 1 - mean)
    band = "clear" if toward >= CLEAR else "leaning" if toward >= LEANING else "between"
    texts = TEXTS["forced_choice" if fmts[0]["type"] == "forced_choice" else "scale"]
    words = {"a": a, "b": b, "high": high, "low": low}
    return {"band": BANDS[band].format(**words), "text": texts[band].format(**words),
            "answered": len(order), "of": len(read), "order": order}
