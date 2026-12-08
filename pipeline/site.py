"""Static site generator: content/articles/*.json -> public/"""
import html, shutil, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

E = html.escape

CSS = """:root{
  color-scheme:light;
  --bg:#f3f5ef;--surface:#fbfcf8;--paper:#fffefa;--ink:#263b34;
  --muted:#718078;--line:#e1e8df;--accent:#547b68;--accent-deep:#365b4a;
  --accent-soft:#e7eee6;--sage:#dce8dc;--sand:#eee9df;--shadow:0 14px 40px rgba(43,66,54,.07);
  --serif:Georgia,'Times New Roman',serif;--sans:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif
}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#18241f;--surface:#202f28;--paper:#24352d;--ink:#edf2eb;--muted:#b3c0b7;--line:#394a40;--accent:#a6c4ad;--accent-deep:#c3d9c7;--accent-soft:#2c4034;--sage:#344a3b;--sand:#393b31;--shadow:0 14px 40px rgba(0,0,0,.16)}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.72 var(--sans);letter-spacing:-.012em}
a{color:var(--accent-deep);text-underline-offset:3px}
a:hover{color:var(--accent)}
.wrap{width:min(1120px,100%);margin:0 auto;padding:0 24px}
.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--surface) 92%,transparent);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.nav{display:flex;justify-content:space-between;align-items:center;gap:20px;min-height:76px;padding-top:10px;padding-bottom:10px;font-family:var(--sans)}
.brand{display:inline-flex;align-items:center;gap:11px;font-weight:760;font-size:17px;text-decoration:none;color:var(--ink);letter-spacing:-.035em;white-space:nowrap}
.brand:before{content:"";width:13px;height:13px;border-radius:4px 10px 4px 10px;background:var(--accent);box-shadow:8px 0 0 var(--sage)}
.links{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.links a{margin:0;padding:9px 13px;border-radius:999px;text-decoration:none;color:var(--muted);font-size:13px;font-weight:650;transition:background .2s,color .2s}
.links a:hover,.links a:focus-visible{background:var(--accent-soft);color:var(--accent-deep)}
.hero{position:relative;isolation:isolate;overflow:hidden;margin:34px 0 28px;padding:clamp(30px,6vw,68px);border:1px solid var(--line);border-radius:30px;background:radial-gradient(ellipse at 90% 12%,color-mix(in srgb,var(--sage) 78%,transparent),transparent 38%),linear-gradient(135deg,var(--surface),var(--paper) 58%,var(--sand));box-shadow:var(--shadow)}
.hero:before{content:"";position:absolute;z-index:-1;width:240px;height:240px;right:-80px;bottom:-120px;border:1px solid color-mix(in srgb,var(--accent) 20%,transparent);border-radius:50%;box-shadow:0 0 0 24px color-mix(in srgb,var(--accent) 4%,transparent),0 0 0 52px color-mix(in srgb,var(--accent) 3%,transparent)}
.hero:after{content:"";display:block;width:54px;height:3px;margin-top:28px;border-radius:99px;background:var(--accent)}
.hero h1{max-width:760px;margin:0 0 16px;font:500 clamp(34px,5.4vw,58px)/1.08 var(--serif);letter-spacing:-.045em}
.hero p{max-width:650px;margin:0;color:var(--muted);font-size:16px}
.hero .search{position:relative;z-index:1}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:20px;padding:12px 0 54px}
.card{position:relative;min-width:0;padding:25px 25px 23px;border:1px solid var(--line);border-radius:22px;background:var(--paper);font-family:var(--sans);box-shadow:0 5px 20px rgba(43,66,54,.035);transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease}
.card:hover{transform:translateY(-4px);border-color:color-mix(in srgb,var(--accent) 35%,var(--line));box-shadow:var(--shadow)}
.card h2,.card h3{margin:12px 0 10px;font:500 22px/1.28 var(--serif);letter-spacing:-.025em}
.card h2 a,.card h3 a{color:var(--ink);text-decoration:none}
.card h2 a:hover,.card h3 a:hover{color:var(--accent-deep)}
.card p{margin:0;color:var(--muted);font-size:14px;line-height:1.65}
.card .meta{margin-top:15px!important;padding-top:12px;border-top:1px solid var(--line);font-size:12px}
.tag{display:inline-flex;align-items:center;gap:7px;color:var(--accent-deep);font:750 11px/1.3 var(--sans);text-transform:uppercase;letter-spacing:.09em;text-decoration:none}
.tag:before{content:"";width:6px;height:6px;border-radius:50%;background:var(--accent)}
.meta{color:var(--muted);font:13px/1.5 var(--sans)}
.search{max-width:590px;margin:27px 0 0}
.search label{display:block;margin-bottom:9px;font:700 13px var(--sans);letter-spacing:.02em}
.search input{width:100%;min-height:54px;padding:14px 18px;border:1px solid var(--line);border-radius:15px;background:var(--surface);color:var(--ink);font:15px var(--sans);box-shadow:0 4px 14px rgba(43,66,54,.035)}
.search input::placeholder{color:var(--muted)}
.search input:focus{border-color:var(--accent);outline:3px solid color-mix(in srgb,var(--accent) 18%,transparent)}
.search-status{min-height:1.5em;margin:8px 0 0;font:12px var(--sans);color:var(--muted)}
.article{max-width:780px;margin:0 auto;padding:clamp(30px,6vw,62px) 24px 72px}
.article>h1{margin:12px 0 14px;font:500 clamp(32px,5vw,48px)/1.12 var(--serif);letter-spacing:-.04em}
.article>p.meta{padding-bottom:20px;border-bottom:1px solid var(--line)}
.article p,.article li{font-size:16px;line-height:1.85}
.article h2{margin:2.1em 0 .65em;color:var(--accent-deep);font:500 29px/1.2 var(--serif);letter-spacing:-.025em}
.article h3{margin:1.7em 0 .55em;font:600 20px/1.3 var(--sans)}
.article ul,.article ol{padding-left:1.35em}
.article li{padding-left:.25em;margin:.35em 0}
.article a{font-weight:600}
.article table{display:block;max-width:100%;overflow-x:auto;border-collapse:collapse;width:100%;font:14px var(--sans)}
.article th,.article td{padding:12px 14px;border:1px solid var(--line);text-align:left}
.article th{background:var(--accent-soft);color:var(--ink)}
.article blockquote{margin:1.6em 0;padding:17px 22px;border-left:3px solid var(--accent);border-radius:0 14px 14px 0;background:var(--accent-soft);color:var(--ink)}
.box{margin:30px 0;padding:22px 24px;border:1px solid var(--line);border-radius:18px;background:var(--accent-soft);font:14px/1.65 var(--sans)}
.box strong{font-size:15px}.box ul{margin:12px 0;padding-left:20px}
.calc{padding:22px;border:1px solid var(--line);border-radius:20px;background:var(--surface)}
.calc label{display:block;margin:15px 0 6px;font:650 13px var(--sans)}
.calc input,.calc select{width:100%;min-height:48px;padding:11px 13px;border:1px solid var(--line);border-radius:12px;background:var(--paper);color:var(--ink);font:15px var(--sans)}
.calc button{min-height:46px;margin-top:18px;padding:10px 20px;border:0;border-radius:999px;background:var(--accent-deep);color:white;font:700 14px var(--sans)}
.calc .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.result{margin-top:22px;padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:var(--accent-soft);font:15px/1.65 var(--sans)}
.result b{font-size:23px;color:var(--accent-deep)}
.small{font:12px/1.6 var(--sans);color:var(--muted)}
.skip{position:absolute;left:-9999px;top:8px;padding:10px 14px;border-radius:10px;background:var(--paper);color:var(--ink);z-index:30}
.skip:focus{left:8px}
a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
footer{margin-top:44px;padding:38px 0 30px;border-top:1px solid var(--line);background:var(--surface);font:13px/1.7 var(--sans);color:var(--muted)}
footer .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:12px 22px}
footer a{color:var(--muted);text-decoration:none}footer a:hover{color:var(--accent-deep)}
footer p{flex-basis:100%;margin:8px 0 0;padding-top:16px;border-top:1px solid var(--line)}
[hidden]{display:none!important}
@media(max-width:680px){
 .wrap{padding-left:17px;padding-right:17px}
 .nav{align-items:flex-start;flex-direction:column;gap:8px;padding-top:13px;padding-bottom:11px}
 .links{width:100%;flex-wrap:nowrap;overflow-x:auto;padding:0 0 3px;scrollbar-width:none}
 .links::-webkit-scrollbar{display:none}
 .links a{flex:0 0 auto;padding:8px 11px;font-size:12px}
 .hero{margin:18px 0 20px;padding:30px 23px;border-radius:23px}
 .hero h1{font-size:clamp(34px,10vw,46px)}
 .hero p{font-size:14px}
 .grid{grid-template-columns:1fr;gap:13px;padding-top:8px}
 .card{padding:21px;border-radius:18px}
 .card h2,.card h3{font-size:21px}
 .article{padding:32px 19px 55px}
 .article p,.article li{font-size:15px}
 .article h2{font-size:26px}
 .calc .row{grid-template-columns:1fr}
 footer .wrap{gap:10px 16px}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
"""


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")


class Site:
    def __init__(self, conf, out):
        self.c, self.out = conf, Path(out)
        u = urllib.parse.urlparse(conf["site_url"])
        self.origin = f"{u.scheme}://{u.netloc}"
        self.base = u.path.rstrip("/")

    def u(self, path=""):
        return f"{self.base}/{path}"

    def abs(self, path=""):
        return f"{self.origin}{self.base}/{path}"

    def write(self, path, text):
        p = self.out / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def shell(self, title, body, desc, path, ld=""):
        c, m = self.c, self.c["monetization"]
        ads = ""
        if m.get("adsense_client"):
            ads = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='
                   + E(m["adsense_client"]) + '" crossorigin="anonymous"></script>')
        ver = (f'<meta name="google-site-verification" content="{E(c["google_site_verification"])}">'
               if c.get("google_site_verification") else "")
        full_title = f"{title} | {c['site_name']}" if title != c["site_name"] else title
        return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full_title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(self.abs(path))}"><link rel="stylesheet" href="{self.u('style.css')}">
<link rel="alternate" type="application/rss+xml" title="{E(c['site_name'])}" href="{self.u('feed.xml')}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website">
{ver}{ld}{ads}</head><body>
<a class="skip" href="#main">Skip to content</a><header class="top"><div class="wrap nav"><a class="brand" href="{self.u()}">{E(c['site_name'])}</a>
<nav class="links" aria-label="Main navigation"><a href="{self.u()}">Guides</a><a href="{self.u('tools/')}">Tools</a><a href="{self.u('about.html')}">About</a><a href="{self.u('editorial-policy.html')}">Editorial policy</a></nav></div></header>
{body}
<footer><div class="wrap"><a href="{self.u('about.html')}">About</a><a href="{self.u('editorial-policy.html')}">Editorial policy</a><a href="{self.u('privacy.html')}">Privacy</a>
<a href="{self.u('disclosure.html')}">Disclosure</a><a href="{self.u('contact.html')}">Contact</a><a href="{self.u('feed.xml')}">RSS</a>
<p>&copy; {datetime.now().year} {E(c['site_name'])}. Guides are general information, not professional advice.</p></div></footer>
</body></html>"""

    def card(self, a):
        d = datetime.fromisoformat(a["date"]).strftime("%d %b %Y")
        return (f'<article class="card" data-search="{E((a["title"] + " " + a["category"] + " " + a["meta"]).lower())}"><a class="tag" href="{self.u("category/" + _slug(a["category"]) + ".html")}">{E(a["category"])}</a>'
                f'<h3><a href="{self.u("articles/" + a["slug"] + ".html")}">{E(a["title"])}</a></h3>'
                f'<p>{E(a["meta"])}</p><p class="meta" style="margin-top:10px">{d}</p></article>')

    def retailers(self):
        """Active retailers as (name, builder(query)->url). A retailer is active only if it earns you money."""
        m, out = self.c["monetization"], []
        if m.get("amazon_tag"):
            dom, tag = m.get("amazon_domain", "amazon.in"), m["amazon_tag"]
            out.append(("Amazon", lambda q: f"https://www.{dom}/s?k={urllib.parse.quote_plus(q)}&tag={urllib.parse.quote(tag)}"))
        for r in m.get("retailers", []):
            if r.get("name") and r.get("search_url") and r.get("wrap"):
                def mk(r=r):
                    def f(q):
                        dest = r["search_url"].replace("{q}", urllib.parse.quote_plus(q))
                        return r["wrap"].replace("{url}", urllib.parse.quote(dest, safe="")).replace("{raw_url}", dest)
                    return f
                out.append((r["name"], mk()))
        return out

    def affiliate_box(self, a):
        rets = self.retailers()
        if not (rets and a.get("products")):
            return ""
        items = ""
        for pr in a["products"][:5]:
            links = " &middot; ".join(
                f'<a href="{E(fn(pr["query"]))}" rel="sponsored nofollow noopener" target="_blank">{E(n)}</a>' for n, fn in rets)
            items += f'<li>{E(pr["label"])}: {links}</li>'
        amazon_note = (" As an Amazon Associate I earn from qualifying purchases." if self.c["monetization"].get("amazon_tag") else "")
        return ('<div class="box"><strong>Compare current prices and reviews</strong>'
                f'<ul>{items}</ul><span class="small">Affiliate links: we may earn a commission '
                f'from qualifying purchases, at no extra cost to you.{amazon_note} See our '
                f'<a href="{self.u("disclosure.html")}">disclosure</a>.</span></div>')

    def tools_box(self):
        from pipeline import tools
        items = "".join(f'<li><a href="{self.u("tools/" + t["slug"] + ".html")}">{E(t["title"])}</a></li>' for t in tools.TOOLS)
        return f'<div class="box"><strong>Free calculators</strong><ul>{items}</ul></div>'

    def build(self, articles):
        c = self.c
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        arts = sorted(articles, key=lambda x: x["date"], reverse=True)
        self.write("style.css", CSS)
        self.write(".nojekyll", "")

        # home
        cats = sorted({a["category"] for a in arts})
        chips = " ".join(f'<a class="tag" style="margin-right:14px" href="{self.u("category/" + _slug(k) + ".html")}">{E(k)}</a>' for k in cats)
        grid = "".join(self.card(a) for a in arts) or '<p class="meta">First guides are on the way.</p>'
        search_script = """<script>(function(){var q=document.getElementById("guide-search"),cards=Array.from(document.querySelectorAll("#guide-grid .card")),s=document.getElementById("search-status");if(!q)return;q.addEventListener("input",function(){var term=q.value.trim().toLowerCase(),shown=0;cards.forEach(function(card){var match=!term||(card.getAttribute("data-search")||card.textContent.toLowerCase()).indexOf(term)!==-1;card.hidden=!match;if(match)shown++;});s.textContent=term?(shown+" guide"+(shown===1?"":"s")+" found"):"";});})();</script>"""
        self.write("index.html", self.shell(c["site_name"],
            f'<main id="main" class="wrap"><section class="hero"><h1>{E(c["tagline"])}</h1><p>Independent, practical explainers. No hype, no invented test results.</p>'
            f'<div class="search"><label for="guide-search">Find a guide</label><input id="guide-search" type="search" placeholder="Search appliances, kitchen planning, cleaning..." autocomplete="off"><p class="search-status" id="search-status" aria-live="polite"></p></div><p style="margin-top:14px">{chips}</p></section><div class="grid" id="guide-grid">{grid}</div></main>' + search_script,
            c["tagline"], ""))

        # categories
        for k in cats:
            g = "".join(self.card(a) for a in arts if a["category"] == k)
            self.write(f"category/{_slug(k)}.html", self.shell(k,
                f'<main id="main" class="wrap"><section class="hero"><h1>{E(k)}</h1></section><div class="grid">{g}</div></main>',
                f"{k} guides from {c['site_name']}", f"category/{_slug(k)}.html"))

        # articles
        for i, a in enumerate(arts):
            related = [x for x in arts if x["slug"] != a["slug"]]
            related.sort(key=lambda x: (x["category"] != a["category"], x["date"]), reverse=False)
            rel = "".join(self.card(x) for x in related[:3])
            d = datetime.fromisoformat(a["date"])
            ld = ('<script type="application/ld+json">' + __import__("json").dumps({
                "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
                "description": a["meta"], "datePublished": a["date"],
                "mainEntityOfPage": self.abs(f"articles/{a['slug']}.html"),
                "publisher": {"@type": "Organization", "name": c["site_name"]}}) + "</script>")
            body = (f'<main id="main" class="article"><a class="tag" href="{self.u("category/" + _slug(a["category"]) + ".html")}">{E(a["category"])}</a>'
                    f'<h1>{E(a["title"])}</h1><p class="meta">Published {d.strftime("%d %B %Y")} &middot; {a["words"]} words &middot; '
                    f'<a href="{self.u("about.html")}">How we write</a></p>{a["html"]}{self.affiliate_box(a)}{self.tools_box()}'
                    f'<p class="small">This guide is general information compiled with AI assistance and automated editorial checks. '
                    f'Verify specifications, safety guidance and prices with manufacturers before you buy or act.</p></main>'
                    f'<div class="wrap"><h2 style="font-family:system-ui;font-size:20px">More guides</h2><div class="grid">{rel}</div></div>')
            self.write(f"articles/{a['slug']}.html", self.shell(a["title"], body, a["meta"], f"articles/{a['slug']}.html", ld))

        # calculators (original, interactive value)
        from pipeline import tools
        hub = "".join(f'<article class="card"><h3><a href="{self.u("tools/" + t["slug"] + ".html")}">{E(t["title"])}</a></h3><p>{E(t["desc"])}</p></article>' for t in tools.TOOLS)
        self.write("tools/index.html", self.shell("Kitchen calculators",
            f'<main id="main" class="wrap"><section class="hero"><h1>Free kitchen calculators</h1><p>Enter your own prices and usage. Nothing is stored or sent anywhere.</p></section><div class="grid">{hub}</div></div>',
            "Free kitchen cost calculators", "tools/index.html"))
        for t in tools.TOOLS:
            self.write(f"tools/{t['slug']}.html", self.shell(t["title"], '<main class="article"><h1>' + E(t["title"]) + "</h1><p>" + E(t["desc"]) + "</p>" + t["html"] +
                '<p class="small">Results are estimates from the numbers you enter. Example values are placeholders, so replace them with your own bills, prices and appliance ratings.</p></main>',
                t["desc"], f"tools/{t['slug']}.html"))

        # trust pages (required by ad / affiliate programmes)
        mail = c.get("contact_email", "")
        contact = (f'<p>Email: <a href="mailto:{E(mail)}">{E(mail)}</a></p>' if mail
                   else "<p>For corrections or feedback, use the <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public feedback and issue page</a>.</p>")
        affiliate_active = bool(self.retailers())
        ads_active = bool(self.c["monetization"].get("adsense_client"))
        pages = {
            "about": ("About", f"<h1>About {E(c['site_name'])}</h1><p>{E(c['tagline'])}</p>"
                "<h2>How our guides are made</h2><p>Our guides may be drafted with AI assistance. Automated checks help review structure, length, duplication and common unsupported-claim patterns, but they cannot guarantee that every statement is correct. We do not conduct laboratory tests or claim hands-on testing unless a page explicitly documents it.</p>"
                "<h2>What to expect</h2><p>We aim to explain practical trade-offs and identify what readers should verify before buying or installing an appliance. Product specifications, availability, prices, warranty terms and safety requirements can change; confirm them with the manufacturer, seller or a qualified professional.</p>"
                "<h2>Corrections</h2><p>Report suspected errors through our <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public feedback and issue page</a>. Include the page URL and the claim you want us to review.</p>"),
            "privacy": ("Privacy Policy", "<h1>Privacy Policy</h1><p>This is a static information website and does not offer visitor accounts. The built-in calculators perform calculations in your browser using the values you enter; their code does not send those values to this site.</p>"
                "<h2>Hosting and technical data</h2><p>The hosting provider may process technical request data to deliver and secure the website. Review the hosting provider's privacy information for details about its handling and retention.</p>"
                "<h2>Advertising and affiliate links</h2><p>Advertising is " + ("enabled through a third-party advertising provider on pages where its code is served. That provider may use cookies or similar technologies under its own policies." if ads_active else "not currently configured by this site.") + " Affiliate links are " + ("configured; when you follow one, the retailer or affiliate network may use tracking technologies under its own privacy policy." if affiliate_active else "not currently active on this build.") + "</p>"
                "<h2>External websites</h2><p>When you follow a link to a retailer or another website, its privacy policy and terms apply. We do not control those sites.</p>"),
            "disclosure": ("Affiliate Disclosure", "<h1>Affiliate &amp; Advertising Disclosure</h1><p>" + ("Some links on this site are affiliate links. If you click and buy, we may earn a commission at no additional cost to you. Affiliate links are marked as sponsored and do not determine our editorial conclusions." if affiliate_active else "Affiliate links are not currently active in this build. If introduced, this page and relevant articles will identify them and explain how the site may earn a commission.") + (" As an Amazon Associate I earn from qualifying purchases." if self.c["monetization"].get("amazon_tag") else "") + (" Pages may also show third-party advertising." if ads_active else "") + "</p>"),
            "contact": ("Contact", f"<h1>Contact</h1>{contact}<p>For a correction, include the page URL and supporting details so it can be reviewed.</p>"),
            "editorial-policy": ("Editorial Policy", "<h1>Editorial Policy</h1><h2>Purpose</h2><p>We publish practical explainers for Indian households comparing kitchen layouts, appliances, ownership costs and everyday use.</p>"
                "<h2>Evidence and product claims</h2><p>We aim to distinguish manufacturer specifications, general guidance and estimates. We do not invent test results, prices, ratings or product experiences. Where a claim depends on a specific model or current rule, verify it with the responsible manufacturer or authority.</p>"
                "<h2>AI assistance and human responsibility</h2><p>AI tools may assist with drafting and editing. Automated checks are fallible and are not proof of factual accuracy. Drafts held for review are not public articles. Published information remains subject to correction.</p>"
                "<h2>Affiliate independence</h2><p>Affiliate availability does not determine which products or options a guide recommends. We aim to explain decision criteria before presenting retailer links.</p>"
                "<h2>Corrections</h2><p>Report suspected errors through our <a href=\"https://github.com/thetushardas/kitchen-lab/issues\">public issue page</a> with the page URL and supporting details.</p>"),
        }
        for slug, (t, b) in pages.items():
            self.write(f"{slug}.html", self.shell(t, f'<main id="main" class="article">{b}</main>', t, f"{slug}.html"))
        self.write("404.html", self.shell("Page not found", '<main class="article"><h1>Page not found</h1><p><a href="' + self.u() + '">Back to all guides</a></p></main>', "Not found", "404.html"))

        # crawl files
        urls = [self.abs()] + [self.abs(f"articles/{a['slug']}.html") for a in arts] + \
               [self.abs(f"category/{_slug(k)}.html") for k in cats] + \
               [self.abs(f"{p}.html") for p in ("about", "privacy", "disclosure", "contact", "editorial-policy")] + \
               [self.abs("tools/")] + [self.abs(f"tools/{t['slug']}.html") for t in tools.TOOLS]
        self.write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                   + "".join(f"<url><loc>{E(x)}</loc></url>" for x in urls) + "</urlset>")
        self.write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {self.abs('sitemap.xml')}\n")
        items = "".join(
            f"<item><title>{E(a['title'])}</title><link>{E(self.abs('articles/' + a['slug'] + '.html'))}</link>"
            f"<guid>{E(self.abs('articles/' + a['slug'] + '.html'))}</guid><description>{E(a['meta'])}</description>"
            f"<pubDate>{datetime.fromisoformat(a['date']).strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate></item>" for a in arts[:30])
        self.write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{E(c["site_name"])}</title>'
                   f'<link>{E(self.abs())}</link><description>{E(c["tagline"])}</description>{items}</channel></rss>')
        cid = c["monetization"].get("adsense_client", "")
        if cid.startswith("ca-pub-"):
            self.write("ads.txt", f"google.com, {cid.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
        return len(arts)
