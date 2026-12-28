"""Journal entries and blog posts written by the subject (records of kind "entry").
All fixtures are synthetic (invented names, example.org domains)."""
import glob
import json
import os
import re
import shutil
import time
import unittest
from datetime import datetime

from intake import adapters
from intake.adapters import entries as E
from intake.tests.helpers import fresh, fx, jload, log, readjsonl, readtext, rows, run, run_json, standard_store

J = lambda *p: fx("journal", *p)


def entries(store, source=None):
    q = "SELECT * FROM messages WHERE kind='entry'" + (" AND source=?" if source else "") + " ORDER BY epoch, src_order"
    out = rows(store, q, (source,) if source else ())
    for r in out:
        r["meta"] = json.loads(r["meta"])
        r["attachments"] = json.loads(r["attachments"])
    return out


class DateParsing(unittest.TestCase):
    def test_date_lines(self):
        cases = {
            "2023-11-04": (datetime(2023, 11, 4), True),
            "## 2023-11-04": (datetime(2023, 11, 4), True),
            "**Date:** 2023/11/04 21:40": (datetime(2023, 11, 4, 21, 40), False),
            "November 6, 2023 at 8:15 PM": (datetime(2023, 11, 6, 20, 15), False),
            "Saturday, 4 November 2023": (datetime(2023, 11, 4), True),
            "Sat 4th of Nov, 2023": (datetime(2023, 11, 4), True),
            "Nov 4 2023, 9:05 am": (datetime(2023, 11, 4, 9, 5), False),
            "13/10/2023": (datetime(2023, 10, 13), True),            # first field > 12: day first
        }
        for s, want in cases.items():
            r = E.parse_date_line(s)
            self.assertIsNotNone(r, s)
            self.assertEqual((r[0], r[1]), want, s)
        r = E.parse_date_line("## 2023-11-03 - Quiet Friday")
        self.assertEqual(r[2], "Quiet Friday")
        self.assertEqual(E.parse_date_line("2023-11-04T21:40:00+01:00")[0].utcoffset().total_seconds(), 3600)
        for s in ("November 4, 2023 was a strange day", "Dear diary", "2023-02-30", "4 o'clock"):
            self.assertIsNone(E.parse_date_line(s), s)
        self.assertEqual(E.parse_date_line("04/11/2023", "dmy")[0], datetime(2023, 11, 4))
        self.assertEqual(E.parse_date_line("04/11/2023", "mdy")[0], datetime(2023, 4, 11))

    def test_filename_dates(self):
        self.assertEqual(E.filename_date("2023-11-04-a-walk.md"), (datetime(2023, 11, 4), True))
        self.assertEqual(E.filename_date("/x/20231104.txt"), (datetime(2023, 11, 4), True))
        self.assertEqual(E.filename_date("2023_11_04 2140.md"), (datetime(2023, 11, 4, 21, 40), False))
        self.assertEqual(E.filename_date("journal-2023-11-04.txt"), (datetime(2023, 11, 4), True))
        self.assertIsNone(E.filename_date("notes.md"))
        self.assertIsNone(E.filename_date("2023-13-45.md"))

    def test_any_date(self):
        self.assertEqual(E.parse_any_date("Sun, 05 Nov 2023 15:00:00 +0000")[0].isoformat(), "2023-11-05T15:00:00+00:00")
        self.assertEqual(E.parse_any_date("2023-11-04 18:40:00 -0400")[0].isoformat(), "2023-11-04T18:40:00-04:00")
        self.assertEqual(E.parse_any_date("2023-11-04"), (datetime(2023, 11, 4), True))

    def test_word_counts_split_quotes(self):
        own, quoted = E.word_counts("My own words here.\n\n> Someone else's three\n> more words\n\nAnd mine again.")
        self.assertEqual((own, quoted), (7, 5))


class MarkdownText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = fresh("j_md")
        cls.info = run_json(cls.s, "ingest", J("md"), J("text"), "--source", "j", "--tz", "America/New_York")
        cls.e = entries(cls.s)
        cls.by_title = {r["meta"].get("title"): r for r in cls.e}

    def test_detection_and_skips(self):
        self.assertEqual(self.info["adapters"], ["journal"])
        names = [os.path.basename(f["path"]) for f in self.info["files"]]
        self.assertNotIn("README.md", names)              # undated Markdown in a walked directory: not an entry
        self.assertEqual(self.info["skipped"], {"draft": 1})
        self.assertEqual(len(self.e), 6)
        self.assertEqual({r["kind"] for r in rows(self.s, "SELECT kind FROM messages")}, {"entry"})

    def test_front_matter(self):
        r = self.by_title["A walk in the rain"]
        self.assertEqual(r["identity"], "Alex Doe")         # author from front matter
        self.assertEqual(r["ts_utc"], "2023-11-04T22:40:00Z")
        self.assertEqual(r["local"], "2023-11-04T18:40:00-04:00")
        self.assertEqual(r["meta"]["date_from"], "front_matter")
        self.assertEqual(r["meta"]["tags"], ["walks", "weather"])
        self.assertFalse(r["text"].startswith("---"))
        self.assertIn("> The best thing one can do", r["text"])
        self.assertEqual((r["meta"]["paragraphs"], r["meta"]["quoted_paragraphs"]), (4, 1))
        self.assertIn("I kept going anyway,\nbecause", r["text"])        # line breaks kept

    def test_filename_and_date_line(self):
        r = self.by_title["Notes after the trip"]
        self.assertEqual(r["identity"], "Me")
        self.assertEqual(r["local"], "2023-11-06T20:15:00-05:00")
        self.assertEqual(r["meta"]["date_from"], "filename+date_line")
        self.assertTrue(r["text"].startswith("Back home."))        # title heading and date line removed
        self.assertFalse(r["time_inferred"])

    def test_dated_log_split(self):
        log_entries = [r for r in self.e if r["meta"]["file"] == "log.txt"]
        self.assertEqual(len(log_entries), 3)
        a, b, c = log_entries
        self.assertEqual((a["local"], a["time_inferred"], a["meta"]["date_only"]), ("2023-11-01T12:00:00-04:00", 1, True))
        self.assertEqual(b["local"], "2023-11-02T21:30:00-04:00")
        self.assertEqual(b["text"], "Long day at work. Sam called about the weekend plans;\nwe will see how it goes.")
        self.assertEqual(c["meta"]["title"], "Quiet Friday")
        self.assertEqual([r["native_id"] for r in log_entries], ["log.txt#1", "log.txt#2", "log.txt#3"])
        conv = {r["conversation"] for r in self.e}
        labels = {r["label"] for r in rows(self.s, "SELECT label FROM conversations")}
        self.assertEqual(len(conv), 2)
        self.assertEqual(labels, {"md", "text"})               # the journal = the directory named on the command line

    def test_leading_date_line(self):
        r = next(r for r in self.e if r["meta"]["file"] == "handwritten.txt")
        self.assertEqual(r["meta"]["date_from"], "date_line")
        self.assertEqual(r["local"], "2023-11-04T12:00:00-04:00")
        self.assertEqual(r["text"], "I wrote this one by hand first and typed it up later.")

    def test_entry_split_file_and_drafts_and_author(self):
        s = fresh("j_md_opts")
        run(s, "ingest", J("text", "log.txt"), "--source", "one", "--entry-split", "file", "--tz", "UTC")
        e = entries(s)
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["meta"]["date_line"], "2023-11-01")
        self.assertIn("## 2023-11-03 - Quiet Friday", e[0]["text"])
        info = run_json(s, "ingest", J("md"), "--source", "dr", "--include-drafts", "--author", "Alex Doe")
        e = entries(s, "dr")
        self.assertEqual(len(e), 3)
        self.assertNotIn("skipped", info)
        self.assertEqual({r["identity"] for r in e}, {"Alex Doe"})
        d = next(r for r in e if r["meta"].get("status") == "draft")
        self.assertEqual(d["meta"]["date_from"], "front_matter")
        run(s, "ingest", J("md"), "--source", "oa", "--only-author", "alex doe")
        self.assertEqual([r["meta"]["title"] for r in entries(s, "oa")], ["A walk in the rain"])

    def test_mtime_fallback_and_date_order(self):
        s = fresh("j_mtime")
        p = os.path.join(s, "thought.md")
        shutil.copy(J("loose", "thought.md"), p)
        os.utime(p, (1700000000, 1700000000))               # 2023-11-14T22:13:20Z
        self.assertEqual(adapters.detect(p), "journal")        # named explicitly: taken without a date
        self.assertIsNone(adapters.detect(p, None, True))      # found by a directory walk: needs a date signal
        run(s, "ingest", p, "--source", "m", "--tz", "Europe/Paris")
        r = entries(s)[0]
        self.assertEqual(r["ts_utc"], "2023-11-14T22:13:20Z")
        self.assertEqual(r["local"], "2023-11-14T23:13:20+01:00")
        self.assertEqual(r["meta"]["date_from"], "mtime")
        self.assertEqual(r["time_inferred"], 1)
        q = os.path.join(s, "dated.txt")
        with open(q, "w", encoding="utf-8") as f:
            f.write("04/11/2023\n\nAmbiguous numeric date.\n")
        run(s, "ingest", q, "--source", "dmy", "--date-order", "dmy")
        run(s, "ingest", q, "--source", "mdy", "--date-order", "mdy")
        self.assertTrue(entries(s, "dmy")[0]["local"].startswith("2023-11-04"))
        self.assertTrue(entries(s, "mdy")[0]["local"].startswith("2023-04-11"))

    def test_logs_render_entries(self):
        txt = readtext(os.path.join(self.s, "sources", "j", "speakers", "Me.txt"))
        self.assertIn("(entry: Quiet Friday) Nothing much happened.", txt)
        lg = log(self.s, "j", "Me")
        self.assertTrue(all(r["kind"] == "entry" for r in lg))
        self.assertEqual([r["pos"] for r in lg], list(range(1, len(lg) + 1)))

    def test_reingest_keeps_ids(self):
        a = rows(self.s, "SELECT id FROM messages WHERE source='j' ORDER BY id")
        s2 = fresh("j_md_again")
        run(s2, "ingest", J("md"), J("text"), "--source", "j", "--tz", "America/New_York")
        self.assertEqual(a, rows(s2, "SELECT id FROM messages ORDER BY id"))


class DeepQuotes(unittest.TestCase):
    def ingest(self, name, fname, content):
        d = fresh(name)
        path = os.path.join(d, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        store = os.path.join(d, "store")
        start = time.perf_counter()
        run(store, "ingest", path, "--source", "j")
        took = time.perf_counter() - start
        return entries(store)[0]["text"], took

    @staticmethod
    def note(body):
        return ('<?xml version="1.0"?><en-export><note><title>q</title><content><![CDATA[<en-note>%s</en-note>]]>'
                '</content><created>20231104T214000Z</created></note></en-export>' % body)

    def check(self, text, words):
        self.assertEqual(E.WORD_RE.findall(text), words)
        self.assertLessEqual(max(re.match(r"[> ]*", l).group().count(">") for l in text.split("\n")), 20)

    def test_25_levels_keep_words(self):
        words = ["w%d" % i for i in range(1, 26)]
        md = "".join("%s %s\n" % (">" * i, w) for i, w in enumerate(words, 1))
        html = "".join("<blockquote>" + w for w in words) + "</blockquote>" * 25
        for name, fname, content in (("deep_md", "n.md", md), ("deep_enex", "n.enex", self.note(html))):
            text, _ = self.ingest(name, fname, content)
            self.check(text, words)
            last = text.split("\n")[-1]
            self.assertEqual((last.count(">"), last.lstrip("> ")), (20, "w25"), name)

    def test_huge_quotes_are_quick(self):
        cases = (
            ("huge_line", "n.md", ">" * 100000 + " word\n", 1),
            ("huge_nest", "n.md", "".join(">" * i + " word\n" for i in range(1, 5001)), 5000),
            ("huge_enex", "n.enex", self.note("<blockquote>word " * 5000 + "</blockquote>" * 5000), 5000),
        )
        for name, fname, content, n in cases:
            text, took = self.ingest(name, fname, content)
            self.check(text, ["word"] * n)
            self.assertLess(took, 1.0, name)


class Html(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = fresh("j_html")
        cls.info = run_json(cls.s, "ingest", J("html", "rainy-day.html"), "--source", "h")
        cls.r = entries(cls.s)[0]

    def test_article_extraction(self):
        r = self.r
        self.assertEqual(self.info["adapters"], ["html"])
        self.assertEqual(r["meta"]["title"], "Rainy day reading")
        self.assertEqual(r["meta"]["url"], "https://fieldnotes.example.org/2023/11/05/rainy-day-reading/")
        self.assertEqual(r["meta"]["html_scope"], "article")
        self.assertEqual(r["identity"], "Alex Doe")
        self.assertEqual((r["ts_utc"], r["tz"]), ("2023-11-05T15:00:00Z", "-05:00"))
        self.assertEqual(r["text"],
                         "I spent the morning with a book and a pot of tea. It was the right kind of quiet.\n\n"
                         "> We read to know we are not alone.\n\n"
                         "Someone else said that first, but it was true today.\nEven the cat agreed.\n\n"
                         "- tea\n- book")
        self.assertEqual(r["attachments"], ["/images/tea.jpg"])

    def test_comments_and_page_furniture_excluded(self):
        for s in ("Lovely post", "Same here", "2 comments", "Related posts", "Copyright", "Home", "tracking",
                  "Posted by", "Tags: reading"):
            self.assertNotIn(s, self.r["text"], s)

    def test_directory_walk_needs_article_signal(self):
        s = fresh("j_html_dir")
        d = os.path.join(s, "site")
        os.makedirs(d)
        shutil.copy(J("html", "rainy-day.html"), d)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write("<html><body><p>Just a listing page.</p></body></html>")
        info = run_json(s, "ingest", d, "--source", "site")
        self.assertEqual([os.path.basename(f["path"]) for f in info["files"]], ["rainy-day.html"])


class WordPress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = fresh("j_wp")
        cls.info = run_json(cls.s, "ingest", J("wordpress.xml"), "--source", "wp", "--tz", "America/New_York")
        cls.e = entries(cls.s)

    def test_published_posts_only_comments_out(self):
        self.assertEqual(self.info["adapters"], ["wordpress"])
        self.assertEqual([r["meta"]["title"] for r in self.e], ["On maps", "Block editor post"])
        self.assertEqual(self.info["skipped"], {"comments": 1, "post_type:attachment": 1, "post_type:page": 1,
                                                "status:draft": 1})
        for r in self.e:
            self.assertNotIn("Great post", r["text"])
        self.assertEqual({r["conversation"] for r in self.e}, {rows(self.s, "SELECT conv_id FROM conversations")[0]["conv_id"]})
        self.assertEqual(rows(self.s, "SELECT label FROM conversations")[0]["label"], "Field Notes")

    def test_classic_content_and_time(self):
        r = self.e[0]
        self.assertEqual(r["text"], "I have always liked paper maps.\n\nThey fold wrong and tear at the creases, but they "
                                    "show you where you are.\n\n> A map is not the territory.\n\n"
                                    "That line keeps coming back to me.")
        self.assertEqual((r["ts_utc"], r["local"], r["tz"]), ("2023-11-05T15:00:00Z", "2023-11-05T10:00:00-05:00", "-05:00"))
        self.assertEqual((r["identity"], r["display"]), ("alexd", "Alex Doe"))
        self.assertEqual(r["meta"]["tags"], ["Notes"])
        self.assertEqual(r["native_id"], "11")

    def test_block_editor_quote(self):
        r = self.e[1]
        self.assertTrue(r["text"].startswith("Written in the block editor.\n\n> Quoted from a friend's letter."))
        self.assertTrue(r["text"].endswith("And my answer to it."))

    def test_drafts_pages_and_author(self):
        s = fresh("j_wp_opts")
        run(s, "ingest", J("wordpress.xml"), "--source", "wp", "--include-drafts", "--post-types", "post,page",
            "--author", "Alex Doe", "--tz", "America/New_York")
        e = entries(s)
        self.assertEqual([r["meta"]["title"] for r in e], ["About", "On maps", "Block editor post", "Unfinished thoughts"])
        d = e[-1]
        self.assertEqual((d["meta"]["status"], d["meta"]["date_from"], d["local"]), ("draft", "post_date", "2023-11-07T09:00:00-05:00"))
        self.assertEqual({r["identity"] for r in e}, {"Alex Doe"})


class Feeds(unittest.TestCase):
    def test_rss(self):
        s = fresh("j_rss")
        info = run_json(s, "ingest", J("feed.rss"), "--source", "rss")
        self.assertEqual(info["adapters"], ["rss"])
        self.assertEqual(info["skipped"], {"comments": 1})
        e = entries(s)
        self.assertEqual([r["meta"]["title"] for r in e], ["On maps", "Excerpt only"])
        self.assertEqual(e[0]["meta"]["content_from"], "content:encoded")
        self.assertEqual(e[1]["meta"]["content_from"], "description")
        self.assertEqual(e[1]["text"], "Only the excerpt is in the feed.")
        self.assertEqual(e[1]["local"], "2023-11-08T12:00:00-05:00")
        wp = fresh("j_rss_wp")
        run(wp, "ingest", J("wordpress.xml"), "--source", "wp")
        self.assertEqual(e[0]["text"], entries(wp)[0]["text"])      # same post, same text from both formats

    def test_atom(self):
        s = fresh("j_atom")
        info = run_json(s, "ingest", J("feed.atom"), "--source", "atom")
        self.assertEqual(info["adapters"], ["atom"])
        self.assertEqual(info["skipped"], {"comments": 1, "draft": 1})
        e = entries(s)
        self.assertEqual([r["meta"]["title"] for r in e], ["Coffee & clouds", "Inline markup", "Summary only"])
        self.assertEqual(e[0]["text"], "The clouds came in low this morning.\n\nI drank my coffee slowly.")
        self.assertEqual((e[0]["local"], e[0]["tz"]), ("2023-11-08T09:30:00+01:00", "+01:00"))
        self.assertEqual(e[1]["text"], "My own paragraph.\n\n> Reblogged from a friend.")
        self.assertEqual(e[1]["meta"]["date_from"], "updated")
        self.assertEqual(e[2]["meta"]["content_from"], "summary")
        self.assertEqual(rows(s, "SELECT label FROM conversations")[0]["label"], "Alex writes")
        run(s, "ingest", J("feed.atom"), "--source", "atom2", "--include-drafts")
        self.assertEqual(len(entries(s, "atom2")), 4)


class DayOne(unittest.TestCase):
    def test_dayone(self):
        s = fresh("j_dayone")
        info = run_json(s, "ingest", J("dayone"), "--source", "d1", "--author", "Alex Doe")
        self.assertEqual(info["adapters"], ["dayone"])
        a, b = entries(s)
        self.assertEqual((a["ts_utc"], a["local"], a["tz"]), ("2023-11-05T02:10:00Z", "2023-11-04T22:10:00-04:00", "America/New_York"))
        self.assertEqual(a["meta"]["title"], "Late night")
        self.assertEqual(a["text"], "Couldn't sleep. Wrote this instead.\n\n> Sleep is the best meditation.\n\nTomorrow: call Sam.")
        self.assertEqual(a["attachments"], ["dayone-moment:ABC123"])
        self.assertEqual((a["meta"]["tags"], a["meta"]["place"], a["native_id"]), (["sleep"], "Home", "0F1E2D3C4B5A69788796A5B4C3D2E1F0"))
        self.assertEqual((b["local"], b["tz"]), ("2023-11-06T13:00:00+00:00", "Europe/London"))
        self.assertEqual({a["identity"], b["identity"]}, {"Alex Doe"})


class JournalJson(unittest.TestCase):
    def test_json(self):
        s = fresh("j_json")
        info = run_json(s, "ingest", J("entries.json"), "--source", "ej", "--tz", "America/New_York")
        self.assertEqual(info["adapters"], ["journal-json"])
        self.assertEqual(info["skipped"], {"draft": 1})
        a, b = entries(s)
        self.assertEqual((a["meta"]["title"], a["local"], a["meta"]["date_only"]), ("Ten days in", "2023-11-10T12:00:00-05:00", True))
        self.assertEqual(a["text"], "Plain text body.\n\nSecond paragraph.")
        self.assertEqual((b["meta"]["title"], b["ts_utc"], b["meta"]["date_from"]), ("From the REST API", "2023-11-11T18:00:00Z", "date_gmt"))
        self.assertEqual(b["text"], "First.\n\n> Someone else\u2019s words.")
        self.assertEqual((b["meta"]["url"], b["native_id"], b["identity"]), ("https://example.org/rest", "21", "Me"))

    def test_jsonl(self):
        s = fresh("j_jsonl")
        info = run_json(s, "ingest", J("entries.jsonl"), "--source", "ejl", "--tz", "America/New_York")
        self.assertEqual(info["adapters"], ["journal-json"])
        a, b = entries(s)
        self.assertEqual((a["meta"]["title"], a["local"]), ("Morning pages", "2023-11-13T07:45:00-05:00"))
        self.assertEqual((b["ts_utc"], b["meta"]["date_from"]), ("2023-11-14T16:00:00Z", "created_at"))

    def test_detection_table(self):
        expect = {J("wordpress.xml"): "wordpress", J("feed.rss"): "rss", J("feed.atom"): "atom",
                  J("dayone", "Journal.json"): "dayone", J("entries.json"): "journal-json",
                  J("entries.jsonl"): "journal-json", J("html", "rainy-day.html"): "html",
                  J("md", "2023-11-06-notes.md"): "journal", J("text", "log.txt"): "journal",
                  J("text", "handwritten.txt"): "journal", fx("generic.jsonl"): "jsonl", fx("sms.xml"): "sms-xml",
                  fx("plain.txt"): "text"}
        for p, a in expect.items():
            self.assertEqual(adapters.detect(p), a, p)
        self.assertIsNone(adapters.detect(J("md", "README.md"), None, True))
        # a chat JSONL whose speaker column is named by flag stays with the chat reader
        class O:
            col_speaker = "who"
        self.assertFalse(adapters.journal.sniff_jsonl(J("entries.jsonl"), O()))


class LongEntry(unittest.TestCase):
    def test_split_across_chunks_at_words(self):
        s = fresh("j_long")
        words = ["word%03d" % i for i in range(400)]
        long_par = " ".join(words)                                  # one paragraph of ~3200 characters
        pars = ["Paragraph %d. " % i + " ".join(words[:40]) for i in range(12)]
        text = "\n\n".join(pars[:6] + [long_par] + ["> " + pars[6]] + pars[7:])
        seq = os.path.join(s, "seq.jsonl")
        with open(seq, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "m_e1", "actor": "alex", "kind": "entry", "ts_utc": "2023-11-04T22:40:00Z",
                                "local": "2023-11-04T18:40:00-04:00", "text": text,
                                "entry": {"title": "A very long entry"}}) + "\n")
            f.write(json.dumps({"id": "m_e2", "actor": "alex", "kind": "entry", "ts_utc": "2023-11-05T22:40:00Z",
                                "local": "2023-11-05T18:40:00-04:00", "text": "Short one.",
                                "entry": {"title": "Next day", "date_only": True}}) + "\n")
        out = os.path.join(s, "exp")
        res = run_json(s, "export-analysis", "--synth", seq, "-o", out, "--budget", "1500")
        man = jload(os.path.join(out, "manifest.json"))
        files = sorted(glob.glob(os.path.join(out, "chunk_*.txt")))
        self.assertGreater(len(files), 3)
        self.assertEqual((res["entries"], man["entries"], man["entries_split_across_chunks"]), (2, 2, 1))
        lines = []
        for p in files:
            t = readtext(p)
            self.assertLessEqual(len(t), 1500, p)
            ls = t.splitlines()
            self.assertRegex(ls[0], r"^# Entries, complete for \d{4}-\d\d-\d\d to \d{4}-\d\d-\d\d\. Writers: A\. Times are local\.$")
            self.assertTrue(ls[1].startswith("## "), p)
            for l in ls[1:]:
                self.assertRegex(l, r"^(## \d{4}-\d\d-\d\d \w{3}|\d\d:\d\d A: .+)$")
            lines += [l.split(": ", 1)[1] for l in ls if re.match(r"^\d\d:\d\d A: ", l)]
        self.assertEqual(lines[0], "[entry] A very long entry")
        self.assertEqual(lines.count("[entry] A very long entry"), 1)
        self.assertIn("[entry] Next day (time not given)", lines)
        body = lines[1:lines.index("[entry] Next day (time not given)")]
        self.assertEqual(body[:6], pars[:6])
        # the long paragraph comes back exactly when its pieces are joined with the dropped spaces
        k = next(i for i, l in enumerate(body) if l.startswith("> "))
        self.assertEqual(" ".join(body[6:k]), long_par)
        for piece in body[6:k]:
            self.assertTrue(re.fullmatch(r"(word\d{3} ?)+", piece), piece)      # cut at word boundaries
        self.assertEqual(body[k], "> " + pars[6])
        self.assertEqual(body[k + 1:], pars[7:])
        self.assertEqual(sum(c["entries"] for c in man["chunks"]), 2)
        self.assertEqual(man["messages"], 0)

    def test_entry_breaks(self):
        s = fresh("j_breaks")
        seq = os.path.join(s, "seq.jsonl")
        with open(seq, "w", encoding="utf-8") as f:
            f.write(json.dumps({"id": "m_e1", "actor": "alex", "kind": "entry", "ts_utc": "2023-11-04T22:40:00Z",
                                "local": "2023-11-04T18:40:00-04:00", "text": "one\ntwo\n\n> q1\n> q2\n\n- a\n- b",
                                "attachments": ["/x/tea.jpg"]}) + "\n")
        for mode, want in (("space", "one two"), ("slash", "one / two"), ("pipe", "one | two")):
            out = os.path.join(s, mode)
            run(s, "export-analysis", "--synth", seq, "-o", out, "--entry-breaks", mode)
            ls = readtext(os.path.join(out, "chunk_001.txt")).splitlines()
            j = {"space": " ", "slash": " / ", "pipe": " | "}[mode]
            self.assertEqual(ls[2:], ["18:40 A: [entry]", "18:40 A: " + want, "18:40 A: > q1" + j + "q2",
                                      "18:40 A: - a", "18:40 A: - b [attachment: tea.jpg]"])


def journal_store(name):
    """The standard chat store (iMessage + SMS + Facebook, actors alex and sam) plus Alex's journal."""
    s = standard_store(name)
    run(s, "ingest", J("md"), J("text"), "--source", "journal", "--tz", "America/New_York", "--author", "Alex Doe")
    run(s, "actors", "apply", fx("actors.yaml"))
    return s


class CombinedSynthesis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = journal_store("j_combined")

    def test_chats_and_entries_in_one_sequence(self):
        rep = run_json(self.s, "synthesize", "--actors", "alex", "--name", "alex-all")
        seq = readjsonl(os.path.join(self.s, "synth", "alex-all", "sequence.jsonl"))
        kinds = {m["kind"] for m in seq}
        self.assertEqual(kinds, {"message", "reaction", "entry"})
        self.assertEqual([m["ts_utc"] for m in seq], sorted(m["ts_utc"] for m in seq))
        self.assertEqual(rep["entries"], 6)
        ent = [m for m in seq if m["kind"] == "entry"]
        self.assertEqual({m["source"] for m in ent}, {"journal"})
        walk = next(m for m in ent if m["entry"].get("title") == "A walk in the rain")
        self.assertEqual(walk["entry"]["quoted_paragraphs"], 1)
        # the walk entry (18:40) comes before the evening's chat (21:15) the same day
        i_walk = seq.index(walk)
        hey = next(i for i, m in enumerate(seq) if m["text"] == "Hey, are we still on for tomorrow?")
        self.assertLess(i_walk, hey)
        self.assertEqual(sorted({p["source"] for m in seq for p in m["provenance"]}), ["fb", "imsg", "journal", "sms"])

    def test_two_actors_shared_conversations_keep_entries(self):
        rep = run_json(self.s, "synthesize", "--actors", "alex,sam", "--name", "pair")
        seq = readjsonl(os.path.join(self.s, "synth", "pair", "sequence.jsonl"))
        self.assertEqual(sum(1 for m in seq if m["kind"] == "entry"), 6)
        self.assertEqual(rep["entries"], 6)
        run(self.s, "synthesize", "--actors", "alex,sam", "--name", "pair-chat", "--entries", "exclude")
        chat = readjsonl(os.path.join(self.s, "synth", "pair-chat", "sequence.jsonl"))
        self.assertEqual([m["id"] for m in chat], [m["id"] for m in seq if m["kind"] != "entry"])
        ref = standard_store("j_combined_ref")
        run(ref, "synthesize", "--actors", "alex,sam")
        self.assertEqual([m["id"] for m in readjsonl(os.path.join(ref, "synth", "alex-sam", "sequence.jsonl"))],
                         [m["id"] for m in chat])

    def test_entries_only_and_exports(self):
        run(self.s, "synthesize", "--actors", "alex", "--name", "alex-entries", "--entries", "only")
        seq = readjsonl(os.path.join(self.s, "synth", "alex-entries", "sequence.jsonl"))
        self.assertEqual({m["kind"] for m in seq}, {"entry"})
        self.assertEqual(len(seq), 6)
        out = os.path.join(self.s, "exp_entries")
        run(self.s, "export-analysis", "--synth", "alex-entries", "-o", out)
        t = readtext(os.path.join(out, "chunk_001.txt"))
        self.assertTrue(t.startswith("# Entries, complete for 2023-11-01 to 2023-11-06. Writers: A. Times are local."))
        self.assertIn("18:40 A: [entry] A walk in the rain\n18:40 A: The rain started", t)
        self.assertIn("18:40 A: > The best thing one can do when it is raining is to let it rain. "
                      "(a line I copied from a calendar years ago)", t)
        self.assertNotIn("alex", t.lower())
        man = jload(os.path.join(out, "manifest.json"))
        self.assertEqual((man["entries"], man["messages"]), (6, 0))
        run(self.s, "synthesize", "--actors", "alex", "--name", "alex-mixed")
        out2 = os.path.join(self.s, "exp_mixed")
        run(self.s, "export-analysis", "--synth", "alex-mixed", "-o", out2)
        t2 = readtext(os.path.join(out2, "chunk_001.txt"))
        self.assertTrue(t2.startswith("# Conversation and entries, complete for"))
        self.assertLess(t2.index("[entry] A walk in the rain"), t2.index("Hey, are we still on for tomorrow?"))
        m2 = jload(os.path.join(out2, "manifest.json"))
        self.assertEqual(m2["entries"], 6)
        self.assertEqual(m2["chunks"][0]["entries_by_actor"], {"alex": 6})
        # a per-speaker log of entries exports on its own as well
        out3 = os.path.join(self.s, "exp_log")
        run(self.s, "export-analysis", "--log", os.path.join(self.s, "sources", "journal", "speakers", "Alex_Doe.jsonl"),
            "-o", out3, "--actor-name", "alex")
        self.assertEqual(jload(os.path.join(out3, "manifest.json"))["entries"], 6)

    def test_flag_and_context_on_entry(self):
        eid = rows(self.s, "SELECT id FROM messages WHERE kind='entry' AND text LIKE 'The rain started%'")[0]["id"]
        f = run_json(self.s, "flag", "--name", "mood", "--id", eid)
        ctx = [json.loads(l) for l in run(self.s, "context", "--flag", f["flag_id"], "-n", "1", "--json").splitlines()]
        me = next(c for c in ctx if c["flagged"])
        self.assertEqual((me["kind"], me["title"], me["who"]), ("entry", "A walk in the rain", "alex"))
        text = run(self.s, "context", "--id", eid, "-n", "0")
        self.assertIn("alex: [entry: A walk in the rain]\n\tThe rain started", text)

    def test_journal_stats(self):
        st = run_json(self.s, "stats", "--journal")
        self.assertEqual(st["namespace"], "journal")
        p = st["profiles"][0]
        self.assertEqual((p["subject"], p["subject_kind"]), ("alex", "actor"))
        self.assertEqual(p["journal.entries_count"], 6)
        self.assertEqual(p["journal.first"], "2023-11-01T16:00:00Z")
        self.assertEqual(p["journal.last"], "2023-11-07T01:15:00Z")
        self.assertEqual(p["journal.span_days"], 5.39)
        self.assertEqual(p["journal.active_days"], 5)
        self.assertEqual(p["journal.time_inferred"], 3)
        own = quoted = 0
        for r in entries(self.s, "journal"):
            o, q = E.word_counts(r["text"])
            own, quoted = own + o, quoted + q
        self.assertEqual((p["journal.words"], p["journal.quoted_words"]), (own, quoted))
        self.assertGreater(quoted, 0)
        self.assertEqual(run_json(self.s, "stats", "--journal", "--actor", "sam")["profiles"], [])
        plain = run_json(self.s, "stats", "--source", "journal")
        self.assertEqual(plain["sources"][0]["kinds"], {"entry": 6})

    def test_entries_are_the_journal_essence_in_the_profile(self):
        """T11 of docs/OPEN-ITEMS.md (essence.md section 1.5): `stats --journal --entries` gives each writer's
        entries; the profile store keeps them as answer rows of the journal take and no count; opening the take
        works out the counts that are read, equal to what `stats --journal` reports; the rest are not kept."""
        import sys
        import tempfile
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                        "profile"))
        from descent import as_of_view, passage
        from uprofile.store import Store
        plain = run_json(self.s, "stats", "--journal")
        doc = run_json(self.s, "stats", "--journal", "--entries")
        p = doc["profiles"][0]
        self.assertEqual({k: v for k, v in p.items() if k != "entries"}, plain["profiles"][0])  # the counts as before
        self.assertEqual(len(p["entries"]), p["journal.entries_count"])
        with tempfile.TemporaryDirectory() as d:
            st = Store(os.path.join(d, "p.sqlite"))
            try:
                st.ingest(doc, kind="journal", subject_id="alex")
                snap = st.snapshot("alex", "2026-12-10", strict=False)
            finally:
                st.close()
        j = snap["modules"]["journal"]
        self.assertEqual(j["values"], {})                       # no count is stored
        self.assertEqual(len(j["answers"]["journal"]), sum(len([f for f in e if e[f] is not None]) for e in p["entries"]))
        opened = as_of_view(snap, "2026-12-10")["blocks"]["journal"]["values"]
        held = passage.registry_passages()["held"]
        read = {k for k in p if held.get(k) == "passage"}
        self.assertEqual(read, {"journal.entries_count", "journal.words", "journal.span_days"})
        self.assertEqual(opened, {k: p[k] for k in read})
        self.assertEqual(j["observation"]["observed_at"], p["journal.last"])


class FeedDedup(unittest.TestCase):
    def test_same_post_in_export_and_feed_kept_once(self):
        s = fresh("j_dedup")
        run(s, "ingest", J("wordpress.xml"), "--source", "wp", "--author", "Alex Doe")
        run(s, "ingest", J("feed.rss"), "--source", "rss", "--author", "Alex Doe")
        run(s, "actors", "apply", fx("actors.yaml"))
        rep = run_json(s, "synthesize", "--actors", "alex")
        seq = readjsonl(os.path.join(s, "synth", "alex", "sequence.jsonl"))
        maps = [m for m in seq if m["entry"].get("title") == "On maps"]
        self.assertEqual(len(maps), 1)
        self.assertEqual(sorted(p["source"] for p in maps[0]["provenance"]), ["rss", "wp"])
        self.assertEqual(rep["messages"], 3)          # On maps, Block editor post, Excerpt only


class LargeStreaming(unittest.TestCase):
    """Generated dated log and WordPress export: entries are streamed, memory stays bounded."""

    def measure(self, fn, path):
        import argparse
        import tracemalloc
        from intake.core import Clock
        tracemalloc.start()
        try:
            n = sum(1 for _ in fn(path, Clock("UTC"), argparse.Namespace()))
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        return n, peak

    def test_dated_log_and_wxr(self):
        from intake.adapters import feeds, journal
        d = fresh("j_large")
        p = os.path.join(d, "log.txt")
        with open(p, "w", encoding="utf-8") as f:
            for i in range(5000):
                f.write("2023-%02d-%02d %02d:%02d\n\nEntry %d. %s\n\n> quoted %d\n\n"
                        % (1 + i % 12, 1 + i % 28, i % 24, i % 60, i, "some words here " * 40, i))
        w = os.path.join(d, "big.xml")
        with open(w, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0"?>\n<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" '
                    'xmlns:wp="http://wordpress.org/export/1.2/"><channel><title>Big</title>\n')
            for i in range(3000):
                f.write('<item><title>P%d</title><content:encoded><![CDATA[<p>%s</p>]]></content:encoded>'
                        '<wp:post_id>%d</wp:post_id><wp:post_date>2023-01-01 10:00:00</wp:post_date>'
                        '<wp:post_date_gmt>2023-01-01 15:00:00</wp:post_date_gmt><wp:status>publish</wp:status>'
                        '<wp:post_type>post</wp:post_type><wp:comment><wp:comment_content>%s</wp:comment_content>'
                        '</wp:comment></item>\n' % (i, "text " * 120, i, "a comment " * 20))
            f.write("</channel></rss>\n")
        for fn, path, want in ((journal.read_text, p, 5000), (feeds.read_wordpress, w, 3000)):
            n, peak = self.measure(fn, path)
            size = os.path.getsize(path)
            print("\n  %s: %d entries from %.1f MB, traced peak %.2f MB" % (fn.__name__, n, size / 1e6, peak / 1e6))
            self.assertEqual(n, want)
            self.assertLess(peak, size / 4)


if __name__ == "__main__":
    unittest.main()
