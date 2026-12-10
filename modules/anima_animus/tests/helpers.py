import copy
import json
import os

from anima_animus.config import Config

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")


def cfg(**overrides):
    """Defaults only (the rulings file is not read), with overrides."""
    return Config(rulings_path=None, overrides=overrides or None)


def fixture(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as f:
        return json.load(f)


def straight_man():
    return copy.deepcopy(fixture("straight_man.json"))
