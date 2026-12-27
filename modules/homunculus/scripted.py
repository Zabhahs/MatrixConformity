"""The scripted response: when a phrase of stance.json's self_harm trigger is in the person's message, the answer
comes from scripted/ and no provider is called."""
import json
import re

from .context import STANCE, _read

RESPONSE = json.loads(_read("scripted/self_harm.json"))
SERVICES = json.loads(_read("scripted/support_services.json"))["services"]


def _plain(text):
    return " ".join(text.lower().replace("\u2019", "'").split())


TRIGGER = re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(re.escape(_plain(p)) for p in STANCE["self_harm"]["phrases"]))


def triggered(message):
    return bool(TRIGGER.search(_plain(message)))


def response(country=None):
    """The response, with the services of the person's country (ISO code), or all of them when it has none or is unknown."""
    return {"resources": [s for s in SERVICES if s["country"] == country] or SERVICES,
            "ended": RESPONSE["ends_conversation"], "referral_card": RESPONSE["referral_card"]}
