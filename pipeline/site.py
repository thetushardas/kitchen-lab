"""Static site generator: content/articles/*.json -> public/"""
import html, shutil, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

E = html.escape

CSS = """:root{--bg:#f6f5ef;--card:#fffefa;--ink:#172b25;--muted:#66766e;--line:#dfe5dc;--accent:#245b46;--accent2:#eaf1e9}
@media(prefers-color-scheme:dark){:root{--bg:#14231d;--card:#1c3028;--ink:#f0f3ec;--muted:#b3c2b7;--line:#344a3e;--accent:#9fc6a9;--accent2:#263d31}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Georgia,'Times New Roman',serif}
a{color:var(--accent)}.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
.top{border-bottom:1px solid var(--line);background:var(--card)}
.nav{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:16px 20px;flex-wrap:wrap;font-family:system-ui,sans-serif}
.brand{font-weight:800;font-size:19px;text-decoration:none;color:var(--accent);letter-spacing:-.02em}
.links a{margin-left:18px;text-decoration:none;color:var(--muted);font-size:14px;font-weight:650}.links a:hover{color:var(--accent)}
.hero{padding:64px 0 34px}.hero h1{max-width:780px;letter-spacing:-.035em}.hero p{font-family:system-ui,sans-serif;font-size:17px}.hero:after{content:"";display:block;width:64px;height:4px;background:var(--accent);border-radius:8px;margin-top:26px}.hero h1{font-size:clamp(30px,5vw,46px);line-height:1.15;margin:0 0 12px}
.hero p{color:var(--muted);max-width:640px;margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:18px;padding:18px 0 50px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:24px;font-family:system-ui,sans-serif;box-shadow:0 8px 28px rgba(25,55,40,.045);transition:transform .18s ease,box-shadow .18s ease}.card:hover{transform:translateY(-3px);box-shadow:0 14px 34px rgba(25,55,40,.09)}
.card h2,.card h3{font-family:Georgia,serif;font-size:20px;line-height:1.3;margin:6px 0 8px}
.card h2 a,.card h3 a{color:var(--ink);text-decoration:none}.card p{color:var(--muted);font-size:15px;margin:0}
.tag{display:inline-block;font:700 12px system-ui;text-transform:uppercase;letter-spacing:.06em;color:var(--accent);text-decoration:none}
.meta{color:var(--muted);font:14px system-ui}
.article{max-width:740px;margin:0 auto;padding:42px 20px 64px}.article p,.article li{line-height:1.8}.article h2{color:var(--accent)}.article h1{font-size:clamp(28px,4.6vw,40px);line-height:1.2;margin:8px 0 10px}
.article h2{margin-top:2em;font-size:26px;line-height:1.3}.article h3{margin-top:1.6em;font-size:21px}
.article table{border-collapse:collapse;width:100%;font:15px system-ui;display:block;overflow-x:auto}
.article th,.article td{border:1px solid var(--line);padding:8px 10px;text-align:left}
.article blockquote{border-left:4px solid var(--accent);margin:1.4em 0;padding:2px 18px;background:var(--accent2)}
.box{background:var(--accent2);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin:32px 0;font-family:system-ui,sans-serif;font-size:15px}
.box ul{margin:8px 0 8px 18px;padding:0}.calc label{display:block;font:600 14px system-ui;margin:14px 0 4px}.calc input{width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:16px system-ui}.calc .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:560px){.calc .row{grid-template-columns:1fr}}.result{margin-top:22px;padding:16px 20px;border-radius:12px;background:var(--accent2);border:1px solid var(--line);font:16px/1.6 system-ui}.result b{font-size:22px}
.small{font:13px/1.5 system-ui;color:var(--muted)}
.search{max-width:560px;margin:24px 0 0}.search label{display:block;font:650 14px system-ui;margin-bottom:7px}.search input{width:100%;padding:13px 15px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);font:16px system-ui}.search-status{font:13px system-ui;color:var(--muted);min-height:1.5em;margin:8px 0 0}.skip{position:absolute;left:-9999px;top:8px;background:var(--card);color:var(--ink);padding:10px 14px;z-index:10}.skip:focus{left:8px}.links a:focus-visible,a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
footer{border-top:1px solid var(--line);margin-top:40px;padding:32px 0;font:14px/1.6 system-ui;color:var(--muted)}
footer a{color:var(--muted);margin-right:16px}"""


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
