"""Sanitising and automatic quality gate. Nothing publishes unless this passes."""
import difflib, html, re
from html.parser import HTMLParser

ALLOWED = {"h2", "h3", "p", "ul", "ol", "li", "strong", "em", "table", "thead",
           "tbody", "tr", "th", "td", "blockquote"}
REMAP = {"h1": "h2", "h4": "h3", "h5": "h3", "h6": "h3", "b": "strong", "i": "em"}
DROP = {"script", "style", "iframe", "object", "embed", "form"}


class _Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, t, a):
        t = REMAP.get(t, t)
        if t in DROP:
            self.skip += 1
        elif not self.skip and t in ALLOWED:
            self.out.append(f"<{t}>")

    def handle_endtag(self, t):
        t = REMAP.get(t, t)
        if t in DROP:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and t in ALLOWED:
            self.out.append(f"</{t}>")

    def handle_data(self, d):
        if not self.skip:
            self.out.append(html.escape(d, quote=False))


def sanitize(raw):
    p = _Clean()
    p.feed(raw or "")
    p.close()
    return "".join(p.out)


def text_of(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def word_count(h):
    return len(re.findall(r"\b[\w'’-]+\b", text_of(h)))


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70] or "guide"


CURRENCY = re.compile(r"(₹|\bRs\.?|\bINR|\$|€|£)\s?\d|\b\d[\d,\.]*\s?(rupees|dollars|lakh|crore)\b", re.I)
PERCENT = re.compile(r"\d+(\.\d+)?\s?(%|per ?cent)", re.I)
STATS = re.compile(r"\b(studies|research|surveys?|experts?|scientists|reports?)\s+(show|shows|say|says|suggest|suggests|found|indicate|indicates)\b"
                   r"|according to (a|an|the|one|recent)\s+(study|report|survey|research)", re.I)
FAKE_EXPERIENCE = re.compile(r"\b(we|i)\s+(tested|tried|used|reviewed|measured|ran|bought|cooked)\b"
                             r"|\bour (testing|tests|lab|experience|team)\b|\bin my experience\b|\bhands-on\b|\bpersonally\b", re.I)
FILLER = re.compile(r"in today'?s fast-paced|\bdelve\b|game[- ]changer|as an ai\b|language model|lorem ipsum|\[insert|\[link", re.I)


def check(a, conf, existing):
    """Return a list of problems (empty list == passes)."""
    p = []
    h = a["html"]
    wc = word_count(h)
    if wc < conf["minimum_words"]:
        p.append(f"Too short: {wc} words, need at least {conf['minimum_words']}. Expand with practical detail, not filler.")
    if wc > conf["maximum_words"] * 1.25:
        p.append(f"Too long: {wc} words; keep under {conf['maximum_words']}.")
    if h.count("<h2>") < 4:
        p.append("Needs at least 4 <h2> sections.")
    if not (20 <= len(a["title"]) <= 95):
        p.append("Title must be 20-95 characters.")
    if CURRENCY.search(text_of(h)):
        p.append("Contains specific prices/currency amounts. Remove them; say 'check current prices' instead.")
    if PERCENT.search(text_of(h)):
        p.append("Contains percentage statistics. Remove them or rephrase qualitatively.")
    if STATS.search(text_of(h)):
        p.append("Cites unnamed studies/experts/reports. Remove such claims.")
    if FAKE_EXPERIENCE.search(text_of(h)):
        p.append("Implies first-hand testing or personal experience. Rewrite in neutral, advisory voice.")
    if FILLER.search(text_of(h)):
        p.append("Contains filler/AI-ish phrases or placeholders. Rewrite plainly.")
    sents = [s.strip().lower() for s in re.split(r"(?<=[.!?])\s+", text_of(h)) if len(s.split()) > 4]
    if sents and len(set(sents)) / len(sents) < 0.92:
        p.append("Repetitive sentences detected.")
    for e in existing:
        if e["slug"] == a["slug"] or difflib.SequenceMatcher(None, e["title"].lower(), a["title"].lower()).ratio() > 0.8:
            p.append(f"Too similar to existing article '{e['title']}'. Choose a clearly different angle.")
            break
    return p
