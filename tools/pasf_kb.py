"""Builds knowledgebase/pasf/ (text only) from a local mirror of www.pasf.org.

Usage: python3 tools/pasf_kb.py /path/to/mirror/www.pasf.org knowledgebase/pasf
Needs: beautifulsoup4, pandoc, pdftotext; pdftoppm and tesseract for scanned PDFs.
Every file of the mirror that is not written out is listed, with the reason, on stderr and in SKIPPED.md.
"""
import codecs, hashlib, os, re, subprocess, sys, tempfile
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup

SRC, OUT = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
BASE = "https://www.pasf.org/"
SKIP = re.compile(r"forgotpassword|^logfunc|\.(css|js|gif|jpg|jpeg|png|ico|mp3|txt)$", re.I)
# The site's navigation: the menu bar and sidebar of the .php pages, the 123px sidebar column of the .htm pages.
NAV = "ul.mu, div.w3-sidebar"
skipped, problems = [], []


def note_skip(rel, reason):
    reason = " ".join(reason.split())
    skipped.append((rel, reason))
    print(f"skipped {rel}: {reason}", file=sys.stderr)


def note_problem(rel, msg):
    msg = " ".join(msg.split())
    problems.append((rel, msg))
    print(f"problem {rel}: {msg}", file=sys.stderr)


def run(cmd, data=None):
    p = subprocess.run(cmd, input=data, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{cmd[0]} exited {p.returncode}: {p.stderr.strip()[:300]}")
    return p.stdout


def _cp1252_bytes(err):  # bytes that are not UTF-8 are read as Windows-1252 (Latin-1 where 1252 has no character)
    bad = err.object[err.start:err.end]
    return "".join(bytes([b]).decode("cp1252", errors="ignore") or chr(b) for b in bad), err.end


codecs.register_error("pasf_cp1252", _cp1252_bytes)


def read_text(path):
    return open(path, "rb").read().decode("utf-8", errors="pasf_cp1252")


def url_for(rel):
    rel = re.sub(r"\.php\.html$", ".php", rel)
    rel = re.sub(r"\.html?\.html$", lambda m: m.group(0)[:-5], rel)
    return BASE + rel


def is_nav(t):
    if t.name == "td" and t.get("width") == "123" and (t.get("bgcolor") or "").upper() == "#CCCCFF":
        text = len(t.get_text("", strip=True))
        link_text = sum(len(a.get_text("", strip=True)) for a in t.find_all("a"))
        return not text or link_text / text > 0.75
    return False


def own(table, names):
    """Elements of `table` itself (not of tables nested in it)."""
    return [t for t in table.find_all(names) if t.find_parent("table") is table]


def clean_html(raw, page_url):
    soup = BeautifulSoup(raw, "html.parser")
    title = " ".join(soup.title.get_text(" ").split()) if soup.title else ""
    for t in soup(["script", "style", "noscript", "form", "iframe"]):
        t.decompose()
    for t in soup.select(NAV):
        t.decompose()
    for t in soup.find_all(is_nav):
        t.decompose()
    # Unwrap layout tables (a table that holds the page's prose in a cell, or one made mostly of empty spacer
    # cells); data tables, nested in them or not, keep their structure.
    for table in soup.find_all("table"):
        cells = own(table, ["td", "th"])
        filled = [c for c in cells if c.get_text(strip=True)]
        if (any(len(c.get_text(" ", strip=True)) > 600 for c in cells) or len(cells) <= 3 or len(filled) < len(cells) / 2
                # A table GitHub markdown cannot hold (blocks or tables in its cells) would become "[TABLE]", its text lost.
                or "[TABLE]" in run(["pandoc", "-f", "html", "-t", "gfm-raw_html"], str(table))):
            for t in own(table, ["tr", "td", "th", "tbody", "thead", "tfoot", "caption"]):
                t.name = "div"
            table.name = "div"
    for t in soup.find_all(True):
        for a in ("style", "class", "width", "height", "align", "bgcolor", "border", "cellpadding", "cellspacing", "valign", "face", "size", "color"):
            t.attrs.pop(a, None)
    for img in soup.find_all("img"):
        img.decompose()
    for bq in soup.find_all("blockquote"):  # the site uses blockquote for indentation
        bq.name = "div"
    for a in soup.find_all("a"):
        href = a.get("href", "").strip()
        if not a.get_text(strip=True):
            a.decompose()
        elif href.lower().startswith("javascript:"):
            a.unwrap()
        elif href and not href.startswith("#") and not urlsplit(href).scheme:
            href = re.sub(r"\.php\.html", ".php", href)
            href = re.sub(r"(\.html?)\.html", r"\1", href)
            a["href"] = urljoin(page_url, href)
    return title, str(soup)


def to_markdown(html):
    md = run(["pandoc", "-f", "html", "-t", "gfm-raw_html", "--wrap=none"], html)
    md = re.sub(r"<!-- -->\n?", "", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def pdf_text(path, rel):
    try:
        txt = run(["pdftotext", "-layout", path, "-"])
    except RuntimeError as e:
        note_problem(rel, f"{e}; trying OCR")
        txt = ""
    if len(txt.strip()) > 200:
        return txt.strip(), "text layer"
    pages = []
    with tempfile.TemporaryDirectory() as d:
        run(["pdftoppm", "-r", "300", "-gray", "-png", path, d + "/p"])
        for f in sorted(os.listdir(d)):
            try:
                pages.append(run(["tesseract", os.path.join(d, f), "-"]).strip())
            except RuntimeError as e:
                note_problem(rel, f"OCR of page image {f} failed, page left out: {e}")
    return "\n\n".join(pages), "OCR of a scanned document"


def pasq_js(path):
    src = read_text(path)
    arr = lambda n: {int(i): v.replace('\\"', '"') for i, v in re.findall(n + r'\[(\d+)\]\s*=\s*"((?:[^"\\]|\\.)*)"', src)}
    q, a, b = arr("ques"), arr("opta"), arr("optb")
    out = []
    for i in sorted(q):
        out.append(f"{i}. {q[i].strip()}\n   - (a) {a.get(i, '').strip()}\n   - (b) {b.get(i, '').strip()}")
    return "\n".join(out)


index, seen = [], {}
for d, _, files in os.walk(SRC):
    for f in sorted(files):
        path = os.path.join(d, f)
        rel = os.path.relpath(path, SRC)
        try:
            if rel == "pasq/pasq.js":
                body = pasq_js(path)
                title, note, src_url = "PAS Indirect Assessment Inventory: questions", "", BASE + rel
            elif SKIP.search(rel):
                note_skip(rel, "excluded type (media, image, style, script, robots or login page)")
                continue
            elif re.search(r"\.html?$", rel, re.I):
                src_url = url_for(rel)
                title, html = clean_html(read_text(path), src_url)
                body, note = to_markdown(html), ""
            elif rel.lower().endswith(".pdf"):
                body, note = pdf_text(path, rel)
                title, src_url = os.path.basename(rel), BASE + rel
                body = "```\n" + body + "\n```" if note == "text layer" else body
            else:
                note_skip(rel, "unhandled file type")
                continue
        except (RuntimeError, OSError) as e:
            note_skip(rel, f"conversion failed: {e}")
            continue
        if len(body.strip()) < 40:
            note_skip(rel, f"no text after conversion ({len(body.strip())} characters)")
            continue
        h = hashlib.sha1(body.encode()).hexdigest()
        name = re.sub(r"\.php\.html$", ".php", rel)
        name = re.sub(r"(\.html?)\.html$", r"\1", name) + ".md"
        if h in seen:
            note_skip(rel, f"same text as {seen[h]}")
            continue
        seen[h] = name
        if not title:
            m = re.search(r"^#+\s*(.+)$", body, re.M)
            title = m.group(1).strip() if m else rel
        dest = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        head = f"# {title}\n\nSource: {src_url}" + (f" ({note})" if note and note != "text layer" else "") + "\n\n---\n\n"
        open(dest, "w", encoding="utf-8").write(head + body + "\n")
        index.append((name, title, src_url, len(body)))

index.sort()
os.makedirs(OUT, exist_ok=True)
rows = "\n".join(f"| [{n}]({n.replace(' ', '%20')}) | {t.replace('|', '/')} | {u} |" for n, t, u, _ in index)
open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write(
    "# PASF Knowledgebase\n\nText content of www.pasf.org (Personality Assessment System Foundation), one file per page "
    "or document. Files of the mirror not included here are listed in [SKIPPED.md](SKIPPED.md).\n\n"
    "| File | Title | Source |\n|---|---|---|\n" + rows + "\n")
open(os.path.join(OUT, "SKIPPED.md"), "w", encoding="utf-8").write(
    "# Files not included\n\n| File | Reason |\n|---|---|\n"
    + "".join(f"| {r} | {why.replace('|', '/')} |\n" for r, why in sorted(skipped))
    + ("\n## Conversion problems\n\n| File | Problem |\n|---|---|\n"
       + "".join(f"| {r} | {m.replace('|', '/')} |\n" for r, m in problems) if problems else ""))
print(len(index), "files,", sum(i[3] for i in index) // 1000, "KB of text;", len(skipped), "skipped,", len(problems), "problems")
