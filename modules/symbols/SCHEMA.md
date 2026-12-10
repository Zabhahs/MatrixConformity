# Symbol lexicon: entry format

Each file in `lexicon/` is a JSON array of entries. One entry is one symbol: a semantic store of
value that modules can point to and the visualizer can render.

```json
{
  "id": "nigredo",
  "name": "Nigredo",
  "aliases": ["blackening", "melanosis"],
  "tradition": "alchemy.classical",
  "kind": "stage",
  "definition": "Two to five sentences: what the symbol is and what it stands for in its tradition.",
  "sources": [
    {"work": "Jung, Psychology and Alchemy (CW 12)", "locator": "par. 333-334", "access": "recall"}
  ],
  "relations": [
    {"type": "follows", "target": "prima_materia"},
    {"type": "precedes", "target": "albedo"},
    {"type": "echoes", "target": "dante_dark_wood", "note": "why the two correspond"}
  ],
  "values": {
    "colour": "#0b0b0b",
    "colour_name": "black",
    "texture": "dense, granular, opaque",
    "rhythm": "slow, irregular",
    "sound": "low drone",
    "clarity": "low"
  },
  "bindings": [
    {"dimension": "jyotish.sade_sati_phase", "condition": "peak (1st)", "status": "proposed",
     "basis": "Saturn is the planet of lead and of the nigredo in alchemical tradition."}
  ]
}
```

Fields:

- `id`: lower-case snake case, unique across the whole lexicon. Prefix ids that belong to one
  work with that work: `cw_` Chymical Wedding, `dante_`, `descartes_`, `fmab_`, `castlevania_`.
  Symbols of the general alchemical tradition have no prefix.
- `tradition`: one of `alchemy.classical`, `alchemy.jungian`, `rosicrucian.chymical_wedding`,
  `dante.commedia`, `descartes.aczel_2005`, `media.fmab`, `media.castlevania`.
- `kind`: one of `stage`, `operation`, `substance`, `figure`, `principle`, `place`, `number`,
  `colour`, `event`, `emblem`, `vessel`, `body`.
- `sources[].access`: `full text` (read in this project), `quotation` (read as quoted
  elsewhere), `search result`, or `recall` (stated from knowledge of the work, not re-read).
  `locator` is a chapter, canto, paragraph, episode or page; leave it out when not known.
- `relations[].type`: `precedes`, `follows`, `equivalent_to`, `contains`, `part_of`, `opposes`,
  `transforms_into`, `instance_of`, `echoes` (a correspondence across traditions).
  `target` is another entry's id, in any lexicon file.
- `values`: the visualizer channel values the symbol carries. Any of `colour` (hex),
  `colour_name`, `texture`, `rhythm`, `sound`, `clarity`. Leave out a channel the symbol does
  not carry.
- `bindings`: links from profile dimensions to this symbol. `status` is `sourced` (the link is
  stated in a cited source; name it in `basis`) or `proposed` (this project's own mapping).
