"""Markdown and HTML renderings of a write-up document (engine.build)."""
import mclog
import html

from insights.engine import date_words


def _title(doc):
    return "Write-up, %s" % date_words(doc["as_of"])


@mclog.traced("writeup.render.md")
def markdown(doc, show_basis=False):
    out = ["# " + _title(doc), ""]
    for s in doc["sections"]:
        out += ["## " + s["title"], ""]
        prev = None
        for b in s["blocks"]:
            if b["kind"] == "li":
                out.append("- " + b["text"])
            else:
                if prev == "li":
                    out.append("")
                out += [b["text"], ""]
            prev = b["kind"]
            if show_basis:
                out += ["", "<sub>%s · %s · %s</sub>" % (b["id"], b["status"], b["basis"]), ""]
        if prev == "li":
            out.append("")
    if doc.get("vocabulary"):
        out += ["## Vocabulary", ""]
        out += ["- **%s**: %s" % (v["name"], v["means"]) for v in doc["vocabulary"]]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


CSS = ("body{font:16px/1.55 system-ui,sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem;color:#14303a}"
       "h1{font-weight:600}h2{margin-top:2rem;border-bottom:1px solid #cde3ea;padding-bottom:.2rem}"
       "li{margin:.3rem 0}.basis{color:#6a8790;font-size:.8em}")


def html_fragment(doc, show_basis=False):
    e = html.escape
    parts = []
    for s in doc["sections"]:
        parts.append('<section id="wu-%s"><h2>%s</h2>' % (e(s["id"]), e(s["title"])))
        items = []

        def flush():
            if items:
                parts.append("<ul>" + "".join(items) + "</ul>")
                items.clear()
        for b in s["blocks"]:
            basis = ' <span class="basis">%s · %s</span>' % (e(b["status"]), e(b["basis"])) if show_basis else ""
            if b["kind"] == "li":
                items.append("<li>%s%s</li>" % (e(b["text"]), basis))
            else:
                flush()
                parts.append("<p>%s%s</p>" % (e(b["text"]), basis))
        flush()
        parts.append("</section>")
    if doc.get("vocabulary"):
        parts.append('<section id="wu-vocabulary"><h2>Vocabulary</h2><dl>' + "".join(
            "<dt>%s</dt><dd>%s</dd>" % (e(v["name"]), e(v["means"])) for v in doc["vocabulary"]) + "</dl></section>")
    return "\n".join(parts)


@mclog.traced("writeup.render.html")
def html_document(doc, show_basis=False):
    t = html.escape(_title(doc))
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>%s</title><style>%s</style>"
            "</head><body><h1>%s</h1>\n%s\n</body></html>\n" % (t, CSS, t, html_fragment(doc, show_basis)))
