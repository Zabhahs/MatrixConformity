"""Builds knowledgebase/pasf/ (text only) from a local mirror of www.pasf.org.

Usage: python3 tools/pasf_kb.py /path/to/mirror/www.pasf.org knowledgebase/pasf
Needs: beautifulsoup4, pandoc, pdftotext; pdftoppm and tesseract for scanned PDFs.
"""
import hashlib, os, re, subprocess, sys, tempfile
from bs4 import BeautifulSoup

SRC, OUT = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
BASE = "https://www.pasf.org/"
SKIP = re.compile(r"forgotpassword|^logfunc|\.(css|js|gif|jpg|jpeg|png|ico|mp3|txt)$", re.I)


def run(cmd, data=None):
    return subprocess.run(cmd, input=data, capture_output=True, text=True).stdout


def url_for(rel):
    rel = re.sub(r"\.php\.html$", ".php", rel)
    rel = re.sub(r"\.html?\.html$", lambda m: m.group(0)[:-5], rel)
    return BASE + rel


def clean_html(raw):
    soup = BeautifulSoup(raw, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    for t in soup(["script", "style", "noscript", "form", "iframe"]):
        t.decompose()
    for t in soup.select("ul.mu, div.w3-sidebar"):
        t.decompose()
    # Drop navigation blocks: many links and almost no other text.
    for t in soup.find_all(["td", "div", "ul", "table", "p"]):
        if t.decomposed if hasattr(t, "decomposed") else False:
            continue
        links = t.find_all("a")
        if len(links) >= 5:
            text = len(t.get_text(" ", strip=True))
            link_text = sum(len(a.get_text(" ", strip=True)) for a in links)
            if text and link_text / text > 0.75:
                t.decompose()
    # Unwrap layout tables (a table that holds the page's prose in a cell).
    for table in soup.find_all("table"):
        cells = table.find_all(["td", "th"])
        if any(len(c.get_text(" ", strip=True)) > 600 for c in cells) or len(cells) <= 3:
            for t in table.find_all(["tr", "td", "th", "tbody", "thead"]):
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
        href = a.get("href", "")
        if not a.get_text(strip=True):
            a.decompose()
        elif href and not re.match(r"(?i)(https?:|mailto:|#)", href):
            href = re.sub(r"\.php\.html", ".php", href)
            href = re.sub(r"(\.html?)\.html", r"\1", href)
            a["href"] = BASE + href.lstrip("./")
    return title, str(soup)


def to_markdown(html):
    md = run(["pandoc", "-f", "html", "-t", "gfm-raw_html", "--wrap=none"], html)
    md = re.sub(r"<!-- -->\n?", "", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def pdf_text(path):
    txt = run(["pdftotext", "-layout", path, "-"])
    if len(txt.strip()) > 200:
        return txt.strip(), "text layer"
    pages = []
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png", path, d + "/p"], capture_output=True)
        for f in sorted(os.listdir(d)):
            pages.append(run(["tesseract", os.path.join(d, f), "-"]).strip())
    return "\n\n".join(pages), "OCR of a scanned document"


def pasq_js(path):
    src = open(path, errors="ignore").read()
    arr = lambda n: {int(i): v.replace('\\"', '"') for i, v in re.findall(n + r'\[(\d+)\]\s*=\s*"((?:[^"\\]|\\.)*)"', src)}
    q, a, b = arr("ques"), arr("opta"), arr("optb")
    out = []
    for i in sorted(q):
        out.append(f"{i}. {q[i].strip()}\n   - (a) {a.get(i, '').strip()}\n   - (b) {b.get(i, '').strip()}")
    return "\n".join(out)


index, seen = [], set()
for d, _, files in os.walk(SRC):
    for f in sorted(files):
        path = os.path.join(d, f)
        rel = os.path.relpath(path, SRC)
        if rel == "pasq/pasq.js":
            body = pasq_js(path)
            title, note, src_url = "PAS Indirect Assessment Inventory: questions", "", BASE + rel
        elif SKIP.search(rel):
            continue
        elif re.search(r"\.html?$", rel, re.I):
            title, html = clean_html(open(path, errors="ignore").read())
            body, note, src_url = to_markdown(html), "", url_for(rel)
        elif rel.lower().endswith(".pdf"):
            body, note = pdf_text(path)
            title, src_url = os.path.basename(rel), BASE + rel
            body = "```\n" + body + "\n```" if note == "text layer" else body
        else:
            continue
        if len(body.strip()) < 40:
            continue
        h = hashlib.sha1(body.encode()).hexdigest()
        if h in seen:
            continue
        seen.add(h)
        if not title:
            m = re.search(r"^#+\s*(.+)$", body, re.M)
            title = m.group(1).strip() if m else rel
        name = re.sub(r"\.php\.html$", ".php", rel)
        name = re.sub(r"(\.html?)\.html$", r"\1", name) + ".md"
        dest = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        head = f"# {title}\n\nSource: {src_url}" + (f" ({note})" if note and note != "text layer" else "") + "\n\n---\n\n"
        open(dest, "w").write(head + body + "\n")
        index.append((name, title, src_url, len(body)))

index.sort()
rows = "\n".join(f"| [{n}]({n.replace(' ', '%20')}) | {t.replace('|', '/')} | {u} |" for n, t, u, _ in index)
open(os.path.join(OUT, "README.md"), "w").write(
    "# PASF Knowledgebase\n\nText content of www.pasf.org (Personality Assessment System Foundation), one file per page "
    "or document.\n\n| File | Title | Source |\n|---|---|---|\n" + rows + "\n")
print(len(index), "files,", sum(i[3] for i in index) // 1000, "KB of text")
