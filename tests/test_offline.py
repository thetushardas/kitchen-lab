import json, os, shutil, subprocess, sys
from pathlib import Path
import tempfile
REAL = Path(__file__).resolve().parent.parent
# Run everything in a throw-away copy so real articles/config are never touched.
_tmp = tempfile.mkdtemp()
ROOT = Path(_tmp) / "proj"
shutil.copytree(REAL, ROOT, ignore=shutil.ignore_patterns(".git", "public", "__pycache__"))
sys.path.insert(0, str(ROOT))
from pipeline import quality

# unit: quality gate catches the things it should
conf = json.loads((ROOT / "config.json").read_text())
conf["auto_publish"] = True
(ROOT / "config.json").write_text(json.dumps(conf, indent=2))
bad = {"title": "A reasonable article title here", "slug": "x", "html": "<h2>a</h2><p>We tested it and it costs \u20b9500, 40% better.</p>"}
probs = quality.check(bad, conf, [])
assert any("Too short" in p for p in probs) and any("currency" in p for p in probs) and any("percentage" in p for p in probs) and any("first-hand" in p for p in probs), probs
assert quality.sanitize('<h1>x</h1><script>alert(1)</script><p onclick="y">ok</p>') == "<h2>x</h2><p>ok</p>"

# integration: full run with mock provider, twice (second run must not duplicate)
env = dict(os.environ, NP_PROVIDER="mock", SITE_URL="https://demo.github.io/shop")
env["PYTHONPATH"] = str(ROOT)
for f in (ROOT / "content/articles").glob("*.json"): f.unlink()
(ROOT / "content/state.json").unlink(missing_ok=True)
r = subprocess.run([sys.executable, "pipeline/run.py"], cwd=ROOT, env=env, capture_output=True, text=True)
print(r.stdout, r.stderr)
assert "PUBLISHED" in r.stdout, "expected a publish after the revise loop"
pub = ROOT / "public"
for f in ["index.html", "sitemap.xml", "robots.txt", "feed.xml", "about.html", "privacy.html", "disclosure.html", "editorial-policy.html", "contact.html", "philosophy.html", "journal.html", "process.html", "palette.html", "collection.html", "food-cooking.html", "cleaning-care.html", "home-management.html", "interiors-decor.html", "smart-kitchen.html", "everyday-help.html", "style.css", "404.html"]:
    assert (pub / f).exists(), f
arts = list((pub / "articles").glob("*.html"))
assert len(arts) == 1
page = arts[0].read_text()
assert "\u20b92,500" not in page and "40%" not in page and "sponsored" not in page
assert 'href="/shop/style.css"' in page and "https://demo.github.io/shop/articles/" in page
home = (pub / "index.html").read_text()
assert 'id="guide-search"' in home and 'data-search="' in home
assert (pub / "assets/kitchen.webp").is_file() and (pub / "assets/site.js").is_file()
assert 'href="/shop/#guides"' in (pub / "journal.html").read_text()
assert 'href="/shop/tools/recipe-serving-scaler.html"' in (pub / "food-cooking.html").read_text()
assert 'href="/shop/tools/wall-paint-estimator.html"' in (pub / "interiors-decor.html").read_text()
assert 'href="/shop/tools/weekly-cleaning-checklist.html"' in (pub / "cleaning-care.html").read_text()
assert 'href="/shop/tools/air-fryer-electricity-cost.html"' in (pub / "air-fryer-guide.html").read_text()
assert 'href="/shop/tools/true-cost-of-ownership.html"' in (pub / "buying-guides.html").read_text()
assert "editorial-policy.html" in (pub / "sitemap.xml").read_text()
for hub in ["food-cooking.html", "cleaning-care.html", "home-management.html", "interiors-decor.html", "smart-kitchen.html", "everyday-help.html"]:
    assert hub in (pub / "sitemap.xml").read_text(), hub
for label in ["Food &amp; Cooking", "Cleaning", "Home Management", "Interiors", "Appliances", "Everyday Help"]:
    assert label in home or label in (pub / "food-cooking.html").read_text(), label
assert "Send feedback" in (pub / "contact.html").read_text()
assert "AI assistance" in (pub / "about.html").read_text()
assert "Make room for a more thoughtful home" in (pub / "about.html").read_text()
assert "Less noise. More meaning." in (pub / "philosophy.html").read_text()
assert "A palette drawn from nature" in (pub / "palette.html").read_text()
assert "Thoughtful choices for everyday" in (pub / "contact.html").read_text()

# second run: same slug must be rejected as duplicate -> no second publish of the identical article
r2 = subprocess.run([sys.executable, "pipeline/run.py"], cwd=ROOT, env=env, capture_output=True, text=True)
print(r2.stdout)
assert len(list((pub / "articles").glob("*.html"))) == 1, "duplicate got published"
assert "REJECTED" in r2.stdout

# affiliate box appears only when a tag is configured
cfg = json.loads((ROOT / "config.json").read_text()); cfg["monetization"]["amazon_tag"] = "demo-21"
(ROOT / "config.json").write_text(json.dumps(cfg))
try:
    subprocess.run([sys.executable, "pipeline/run.py", "--build-only"], cwd=ROOT, env=env, check=True, capture_output=True)
    assert "tag=demo-21" in list((pub / "articles").glob("*.html"))[0].read_text()
    assert "As an Amazon Associate I earn from qualifying purchases" in list((pub / "articles").glob("*.html"))[0].read_text()
finally:
    cfg["monetization"]["amazon_tag"] = ""; (ROOT / "config.json").write_text(json.dumps(cfg, indent=2))

# calculators: pages exist and the JS maths is right (run in node)
for t in ["lpg-vs-induction-cost", "appliance-electricity-cost", "true-cost-of-ownership", "air-fryer-electricity-cost", "air-fryer-capacity-planner"]:
    assert (pub / "tools" / f"{t}.html").exists(), t
assert (pub / "tools/index.html").exists()
assert "Free calculators" in page and "/shop/tools/" in page
import re, shutil as _sh
if _sh.which("node"):
    def fn(name, js_extra):
        h = (pub / "tools" / f"{name}.html").read_text()
        js = re.search(r"<script>(.*)</script>", h, re.S).group(1)
        fdefs = js.split("function run()")[0]
        return fdefs
    code = fn("lpg-vs-induction-cost", "") + "\nconst r=calcLpg({price:1000,kg:10,burn:0.5,h:2,watts:2000,tariff:5,ih:1});console.log(JSON.stringify(r));"
    code = code.replace("document.getElementById","(()=>null)||0&&document.getElementById")
    out = subprocess.run(["node", "-e", code.replace("function num(id){var v=parseFloat((()=>null)||0&&document.getElementById(id).value);return isFinite(v)&&v>=0?v:NaN;}", "").replace("function show(html){(()=>null)||0&&document.getElementById('out').innerHTML=html;}", "")], capture_output=True, text=True)
    r = json.loads(out.stdout)
    assert abs(r["lpg"] - 3000) < 1e-6 and abs(r["ind"] - 300) < 1e-6, r   # 2h*30*0.5kg*100/kg = 3000 ; 1h*30*2kW*5 = 300
    code = fn("true-cost-of-ownership", "") + "\nconsole.log(JSON.stringify(calcTco({price:7000,years:7,service:500,run:1500})));"
    out = subprocess.run(["node", "-e", code.replace("function num(id){var v=parseFloat(document.getElementById(id).value);return isFinite(v)&&v>=0?v:NaN;}", "").replace("function show(html){document.getElementById('out').innerHTML=html;}", "")], capture_output=True, text=True)
    assert abs(json.loads(out.stdout)["perYear"] - 3000) < 1e-6, out.stdout + out.stderr

# retailer-agnostic links: only retailers that can earn money are shown
cfg = json.loads((ROOT / "config.json").read_text())
cfg["monetization"]["amazon_tag"] = "demo-21"
cfg["monetization"]["retailers"] = [{"name": "Flipkart", "search_url": "https://www.flipkart.com/search?q={q}", "wrap": "https://net.example/go?id=9&url={url}"},
                                    {"name": "Nope", "search_url": "https://x.com/?q={q}", "wrap": ""}]
(ROOT / "config.json").write_text(json.dumps(cfg))
subprocess.run([sys.executable, "pipeline/run.py", "--build-only"], cwd=ROOT, env=env, check=True, capture_output=True)
pg = list((pub / "articles").glob("*.html"))[0].read_text()
assert "tag=demo-21" in pg and "net.example/go?id=9&amp;url=https%3A%2F%2Fwww.flipkart.com%2Fsearch%3Fq%3Dkitchen%2Bitem%2Bone" in pg, pg[pg.find("Compare current"):][:600]
assert "Nope" not in pg
cfg = json.loads((ROOT / "config.json").read_text()); cfg["google_site_verification"] = "abc123"
(ROOT / "config.json").write_text(json.dumps(cfg))
subprocess.run([sys.executable, "pipeline/run.py", "--build-only"], cwd=ROOT, env=env, check=True, capture_output=True)
assert 'name="google-site-verification" content="abc123"' in (pub / "index.html").read_text()
assert "As an Amazon Associate I earn from qualifying purchases" in (pub / "disclosure.html").read_text()
# Human-review mode: accepted drafts are staged privately, never rendered as public articles.
for folder in [ROOT / "content/articles", ROOT / "content/review", ROOT / "content/rejected"]:
    folder.mkdir(parents=True, exist_ok=True)
    for f in folder.glob("*.json"): f.unlink()
(ROOT / "content/state.json").unlink(missing_ok=True)
cfg = json.loads((ROOT / "config.json").read_text())
cfg["auto_publish"] = False
(ROOT / "config.json").write_text(json.dumps(cfg, indent=2))
r3 = subprocess.run([sys.executable, "pipeline/run.py"], cwd=ROOT, env=env, capture_output=True, text=True)
print(r3.stdout, r3.stderr)
assert "STAGED FOR HUMAN REVIEW" in r3.stdout, "accepted article should be staged for review"
assert len(list((ROOT / "content/review").glob("*.json"))) == 1
assert len(list((ROOT / "content/articles").glob("*.json"))) == 0
assert len(list((pub / "articles").glob("*.html"))) == 0, "unapproved draft appeared on public site"
status = json.loads((ROOT / "reports/status.json").read_text())
assert status["staged_for_review_this_run"] == 1
# Pending drafts are included in duplicate detection on later runs.
r4 = subprocess.run([sys.executable, "pipeline/run.py"], cwd=ROOT, env=env, capture_output=True, text=True)
assert len(list((ROOT / "content/review").glob("*.json"))) == 1, "same pending article was staged twice"
assert "REJECTED" in r4.stdout

print("ALL TESTS PASSED")

# Everyday home tools are generated and expose their expected interactive controls.
for slug in ["recipe-serving-scaler", "weekly-cleaning-checklist"]:
    tool_page = pub / "tools" / (slug + ".html")
    assert tool_page.exists(), slug
meal = (pub / "tools" / "recipe-serving-scaler.html").read_text()
assert 'id="serves"' in meal and 'id="ingredients"' in meal and 'id="scale"' in meal
clean = (pub / "tools" / "weekly-cleaning-checklist.html").read_text()
assert 'id="clean-list"' in clean and 'localStorage' in clean and 'clean-reset' in clean

# Home-planning, paint, budget and pantry tools are part of the generated site.
for slug in ["room-furniture-footprint", "wall-paint-estimator", "monthly-household-budget", "pantry-inventory-tracker"]:
    assert (pub / "tools" / (slug + ".html")).exists(), slug
room = (pub / "tools" / "room-furniture-footprint.html").read_text()
assert 'id="room-check"' in room and 'id="room-result"' in room
paint = (pub / "tools" / "wall-paint-estimator.html").read_text()
assert 'id="paint-calc"' in paint and 'id="coverage"' in paint
budget = (pub / "tools" / "monthly-household-budget.html").read_text()
assert 'id="budget-calc"' in budget and 'id="income"' in budget
pantry = (pub / "tools" / "pantry-inventory-tracker.html").read_text()
assert 'id="pantry-add"' in pantry and 'localStorage' in pantry

assert "amount*factor" in meal and "quantity not recognised" in meal, "recipe scaler must scale numeric quantities and explain unsupported formats"
