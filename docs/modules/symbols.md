# Symbol Lexicon (Alchemical Dictionary)

Authoritative document for the symbol lexicon. The lexicon is the place in MatrixConformity
where symbols are kept as **semantic stores of value**: each symbol holds a meaning, its place
in a sequence or family of other symbols, and the colour, texture, rhythm and sound it carries.
Modules point to symbols; the visualizer and the write-up read them.

The readable dictionary is generated from the lexicon: [../symbols/dictionary.md](../symbols/dictionary.md).

## 1. What a symbol stores

| Stored value | Field | Example (`nigredo`) |
|---|---|---|
| Meaning | `definition` | The blackening: dissolution of the starting matter, the first stage of the work. |
| Lineage | `tradition`, `sources` | Classical alchemy; where each statement comes from and how it was read. |
| Position | `relations` | Follows `prima_materia`, precedes `albedo`. |
| Correspondence | `relations` of type `echoes` | The same idea in another tradition (Dante's dark wood, a scene in a series). |
| Sensory value | `values` | Colour, texture, rhythm, sound, clarity: the visualizer channels of OBJECTIVE section 4. |
| Link to a person's profile | `bindings` | Which profile dimension, in which condition, calls the symbol up. |

The entry format is defined in [`modules/symbols/SCHEMA.md`](../../modules/symbols/SCHEMA.md).

## 2. Traditions held

| Tradition id | Contents | Lexicon file |
|---|---|---|
| `alchemy.classical` | Prima materia, the colour stages (nigredo, albedo, citrinitas, rubedo), the operations, the three principles, the four elements, the seven metals and their planets, vessels, the stone, the rebis | `lexicon/alchemy.json` |
| `alchemy.jungian` | Jung's reading of the work: coniunctio, syzygy, anima and animus as figures, shadow, Self, individuation | `lexicon/alchemy.json` |
| `rosicrucian.chymical_wedding` | *The Chymical Wedding of Christian Rosenkreutz* (1616): the seven days, the weighing, the beheading of the royal persons, the Tower of Olympus, the bird, the resurrection | `lexicon/rosenkreutz_dante_descartes.json` |
| `dante.commedia` | Dante's *Commedia*: the dark wood, the three beasts, the guides, contrapasso, the nine circles, the seven terraces, the spheres, the rose | `lexicon/rosenkreutz_dante_descartes.json` |
| `descartes.aczel_2005` | Amir Aczel, *Descartes' Secret Notebook* (2005): the notebook, the Leibniz copy, the cipher, the solids and the hidden formula, the Rosicrucian thread, the three dreams | `lexicon/rosenkreutz_dante_descartes.json` |
| `media.fmab` | *Fullmetal Alchemist: Brotherhood*: equivalent exchange, the Gate and Truth, human transmutation, the stone and its price, the seven homunculi, "one is all, all is one" | `lexicon/media.json` |
| `media.castlevania` | Netflix *Castlevania*: forgemasters and night creatures, the Infinite Corridor, the Rebis of season 4, Saint Germain, the distance mirror | `lexicon/media.json` |

More traditions are added by adding a tradition id to the schema and a file to `lexicon/`.

## 3. How symbols connect

- **Within a tradition:** `precedes` / `follows` give sequences (the colour stages, the seven
  days of the Wedding, the ascent through the *Commedia*). `contains` / `part_of`,
  `instance_of`, `opposes`, `transforms_into` and `equivalent_to` give families.
- **Across traditions:** `echoes` links one tradition's symbol to another's, with a note saying
  why. This is how the rebis of the alchemists, the royal pair of the Wedding and the Rebis of
  Castlevania are held as one family, and how equivalent exchange is tied to contrapasso.
- **To the modules:** a `binding` names a profile dimension (for example
  `anima_animus.stage`, `jyotish.sade_sati_phase`, `borderline.coordinate`, `pas.*`) and the
  condition under which the symbol applies. Each binding is marked `sourced` (the link is
  stated in a cited source, named in `basis`) or `proposed` (this project's own mapping).

Gullì's description of the gender-variant psyche as a *mixtum compositum*, and Jung's use of
the coniunctio and the rebis for the union of opposites, are held here as entries
(`mixtum_compositum`, `coniunctio`, `rebis`) that the Anima / Animus module binds to.

## 4. Profile namespace

Symbols called up for a person are written to the universal profile under `symbol.*`, as
observations like every other module's:

| Key | Content |
|---|---|
| `symbol.active` | List of symbol ids whose bindings match the current profile |
| `symbol.active[].via` | The dimension and condition that called the symbol up |
| `symbol.active[].status` | `sourced` or `proposed`, copied from the binding |

Binding conditions are written in words. Evaluating them against a profile automatically is
not built yet; `symbols.py bound <dimension>` lists the candidates for a dimension.

## 5. Use by the visualizer and the write-up

- **Visualizer:** an active symbol contributes its `values` to the channels of OBJECTIVE
  section 4. A sequence gives a path: a move from `nigredo` to `albedo` is a move from its
  colour, texture and sound to the next one's.
- **Write-up:** the definition, sources and correspondences of each active symbol give the
  narrative its vocabulary.

## 6. Tools

Run from `modules/symbols/`:

| Command | Does |
|---|---|
| `python3 symbols.py validate` | Checks every entry against the schema and every relation target against the whole lexicon |
| `python3 symbols.py show <id or name>` | Prints one entry |
| `python3 symbols.py bound <dimension prefix>` | Lists the symbols bound to a profile dimension |
| `python3 symbols.py render ../../docs/symbols/dictionary.md` | Regenerates the readable dictionary |

## 7. Sources and how they were read

Every source line in an entry carries an `access` value: `full text` (read in this project),
`quotation`, `search result`, or `recall` (stated from knowledge of the work, not re-read
here). The dictionary prints it beside each source.
