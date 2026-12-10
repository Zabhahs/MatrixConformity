**Auditing fictitious narratives against benchmark.**
This module is prefaced this way because synthetic narratives will be generated, specific
factors in them changed, and the analysis tool's output measured to gauge its effectiveness.

# intake: chat intake module

Streams large text files and chat exports in, separates every speaker into an independent
timestamped log, indexes every message for flag / context / mine, merges the same actors
across sources into one de-duplicated sequence, and exports it in the analysis reader format.

The authoritative description (pipeline, schemas, CLI reference, adapter formats) is
[docs/modules/intake.md](../../docs/modules/intake.md).

```sh
cd modules
python3 -m intake --store ../work/store ingest ~/exports/+15550100.txt --source imsg --tz America/New_York
python3 -m intake --store ../work/store ingest ~/exports/sms.xml --source sms --tz America/New_York
python3 -m intake --store ../work/store resolve -o ../work/actors.yaml     # edit, then:
python3 -m intake --store ../work/store actors apply ../work/actors.yaml
python3 -m intake --store ../work/store synthesize --actors alex,sam
python3 -m intake --store ../work/store export-analysis --synth alex-sam -o ../work/export
```

Journal entries and blog posts written by the subject go through the same `ingest`: Markdown or
plain-text files and dated logs, saved HTML articles, WordPress exports (WXR), RSS and Atom feeds,
Day One JSON, and generic JSON/JSONL of `{date, title, text}`. Each entry is a record of kind
`entry` (the writer as speaker, the journal or blog as conversation, paragraphs kept, quoted
material marked with `> `, comments left out), so actors, flags, context, synthesis with chats and
the export work on it. `stats --journal` reports the `journal.*` profile.

```sh
python3 -m intake --store ../work/store ingest ~/writing/journal --source journal --author "Alex Doe" --tz America/New_York
python3 -m intake --store ../work/store ingest ~/exports/blog.WordPress.xml --source blog --author "Alex Doe"
python3 -m intake --store ../work/store synthesize --actors alex --name alex-all          # chats + entries
python3 -m intake --store ../work/store synthesize --actors alex --name alex-entries --entries only
python3 -m intake --store ../work/store stats --journal
```

Section 9 of [docs/modules/intake.md](../../docs/modules/intake.md) describes the formats, the
record, the export of entries and the profile; [docs/index/intake-journal.md](../../docs/index/intake-journal.md)
is the code index.

`python3 modules/intake/intake.py ...` is the same CLI. Python 3 standard library only.

Tests (from `modules/`): `python3 -m unittest discover -s intake/tests -t .`
Scratch output goes to `intake/tests/tmp/` (git-ignored).
