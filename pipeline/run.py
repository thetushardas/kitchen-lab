#!/usr/bin/env python3
"""NichePilot orchestrator: plan -> write -> auto-check -> review -> publish -> build site."""
import json, os, sys, re, html
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from pipeline import llm, quality, research, site  # noqa: E402

ART, REJ, REVIEW, STATE = (ROOT / "content/articles", ROOT / "content/rejected", ROOT / "content/review", ROOT / "content/state.json")
CATEGORIES = ("Food & Cooking", "Cleaning & Care", "Home Management", "Interiors & Decor", "Smart Kitchen", "Everyday Help")
SYSTEM = ("You are a careful senior editor for a practical home and everyday-living publication. You write plain, useful, "
          "honest guidance for Indian households. You NEVER invent prices, specifications, test results, statistics, quotes, studies "
          "or personal experience. You never claim to have tested or used a product. Never recommend mixing cleaning chemicals; "
          "include label-following and ventilation cautions where relevant. Avoid medical, legal, electrical or structural instructions "
          "beyond safe general guidance. Reply with one JSON object only.")


def load_config():
    conf = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    url = os.environ.get("SITE_URL") or conf.get("site_url") or ""
    if not url:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        if repo:
            owner, name = repo.split("/", 1)
            url = f"https://{owner}.github.io" + ("" if name.lower() == f"{owner}.github.io".lower() else f"/{name}")
        else:
            url = "http://localhost:8000"
    conf["site_url"] = url.rstrip("/")
    return conf


def load_articles():
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ART.glob("*.json"))]


def load_pending_articles():
    pending = []
    for p in sorted(REVIEW.glob("*.json")):
        try:
            draft = json.loads(p.read_text(encoding="utf-8"))
            if draft.get("article"):
                pending.append(draft["article"])
        except (OSError, ValueError):
            continue
    return pending


def build_review_pages():
    """Create unlisted, noindex browser previews for drafts awaiting human review."""
    review_dir = ROOT / "content/review"
    out_dir = ROOT / "public/review"
    out_dir.mkdir(parents=True, exist_ok=True)
    css = """
    :root{color-scheme:light;--bg:#f4f3ed;--paper:#fffefa;--ink:#29372f;--muted:#737c72;--line:#e2e4d9;--green:#405c47;--soft:#e8eee5}
    *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 system-ui,-apple-system,Segoe UI,sans-serif}
    .wrap{width:min(900px,100% - 36px);margin:auto}.top{padding:18px 0;border-bottom:1px solid var(--line);font-weight:700}
    .hero{margin:34px 0 22px;padding:clamp(24px,5vw,48px);background:var(--paper);border:1px solid var(--line);border-radius:22px}
    .eyebrow{font-size:11px;font-weight:800;letter-spacing:.15em;color:var(--green);text-transform:uppercase}
    h1{font:500 clamp(34px,6vw,52px)/1.1 Georgia,serif;letter-spacing:-.04em;margin:12px 0}
    .muted{color:var(--muted)}.status{display:inline-block;padding:6px 11px;border-radius:30px;background:#fff1d6;color:#79551b;font-size:12px;font-weight:750}
    .panel{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:22px;margin:18px 0}
    .article{max-width:760px;margin:26px auto 60px;padding:clamp(22px,5vw,46px);background:var(--paper);border:1px solid var(--line);border-radius:20px}
    .article h2{font:500 28px/1.2 Georgia,serif;color:var(--green);margin:2em 0 .6em}
    .article p,.article li{line-height:1.85}.article li{margin:7px 0}.article a{color:var(--green);overflow-wrap:anywhere}
    .checks{padding-left:22px}.checks li{margin:10px 0}.actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}
    .btn{display:inline-block;padding:12px 17px;border-radius:30px;background:var(--green);color:white;text-decoration:none;font-weight:700;font-size:13px}
    .btn.alt{background:var(--soft);color:var(--green)}footer{padding:25px 0 45px;color:var(--muted);font-size:12px}
    @media(max-width:600px){.wrap{width:min(100% - 24px,900px)}.hero,.panel,.article{border-radius:14px}.article{padding:21px}}
    """
    if not review_dir.exists():
        return
    for path in sorted(review_dir.glob("*.json")):
        try:
            draft = json.loads(path.read_text(encoding="utf-8"))
            a = draft.get("article") or {}
            if draft.get("status") != "pending_human_review" or not a.get("title"):
                continue
            title = html.escape(str(a.get("title", "Draft article")))
            meta = html.escape(str(a.get("meta", "")))
            slug = re.sub(r"[^a-z0-9-]+", "-", str(a.get("slug", path.stem)).lower()).strip("-")
            body = a.get("html", "")
            checks = "".join("<li>" + html.escape(str(item)) + "</li>" for item in draft.get("editor_checklist", []))
            created = html.escape(str(draft.get("created_at", a.get("date", "Date not recorded")))[:10])
            page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="description" content="{meta}">
<title>Review: {title} | Practical Kitchen Lab</title><style>{css}</style></head>
<body><header class="top"><div class="wrap">Practical Kitchen Lab <span class="muted">/ Editorial review</span></div></header>
<main class="wrap"><section class="hero"><span class="eyebrow">Editorial preview · not published</span>
<h1>{title}</h1><p class="muted">{meta}</p><p><span class="status">Awaiting human approval</span></p>
<p class="muted">Draft date: {created} · Approx. {int(a.get("words", 0))} words · Category: {html.escape(str(a.get("category", "Uncategorised")))}</p>
<div class="actions"><a class="btn" href="https://github.com/thetushardas/kitchen-lab/issues/4">Open review &amp; approval issue</a>
<a class="btn alt" href="https://github.com/thetushardas/kitchen-lab/blob/main/content/review/{html.escape(path.name)}">View source JSON</a></div>
</section><section class="panel"><h2>Editor’s checks before approval</h2><ul class="checks">{checks}</ul>
<p class="muted">Automated checks are not a substitute for human fact-checking.</p></section>
<article class="article"><span class="eyebrow">Article preview</span><h2>{title}</h2>{body}</article>
</main><footer><div class="wrap">Unlisted review preview. Anyone with this URL may view it; it is not password-protected. It is excluded from the public article index and sitemap.</div></footer></body></html>"""
            (out_dir / f"{slug}.html").write_text(page, encoding="utf-8")
        except (OSError, ValueError, TypeError):
            continue


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"queue": [], "consecutive_empty_runs": 0}


def save_state(s):
    STATE.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")


def plan_topics(conf, existing, leads, n=6):
    titles = "\n".join("- " + a["title"] for a in existing) or "(none yet)"
    prompt = f"""Plan {n} new article topics for a site about: {conf['niche']}. Audience: {conf['audience']}.
Already published (do NOT repeat or closely overlap):\n{titles}
Inspiration, recent public headlines (ideas only, do not copy):\n{chr(10).join('- ' + l for l in leads) or '(none)'}
Seed ideas you may draw on: {', '.join(conf.get('seed_topics', []))}
Pick evergreen topics across the full site, not just appliances. Rotate fairly across these six exact categories:
Food & Cooking; Cleaning & Care; Home Management; Interiors & Decor; Smart Kitchen; Everyday Help.
Topics must answer a specific real question an Indian household would search. Use practical, safe, actionable guidance.
Avoid medical/legal advice, unsupported product claims, dangerous chemical-mixing instructions, and 'best X under <price>' lists.
Return JSON: {{"topics":[{{"question":"the reader question","category":"one of the six exact category names above"}}]}}"""
    d = llm.json_call(conf, SYSTEM, prompt, max_tokens=1500, temperature=0.8)
    return [t for t in d.get("topics", []) if t.get("question")][:n]


def writer_prompt(conf, topic, existing):
    others = "; ".join(a["title"] for a in existing[-25:]) or "none"
    return f"""Write one original, genuinely useful article for {conf['site_name']} ({conf['niche']}). Audience: {conf['audience']}. Language: {conf['language']}.
Reader question: {topic['question']}
Category: {topic['category']}
Existing articles (do not duplicate): {others}

Requirements:
- {conf['minimum_words']}-{conf['maximum_words']} words. Start with a 2-3 sentence direct answer, then 4-6 <h2> sections with practical, specific, actionable guidance.
- Match the subject to its category: food/cooking, cleaning/laundry, household routines/budgets, interior decoration, kitchen appliances, or everyday how-to.
- Include a useful checklist or decision framework, common mistakes, and a final <h2> 'What to verify before you decide' covering limitations.
- For recipes, clearly label quantities and timings as practical starting points, include safe handling/storage reminders where relevant, and never make health or nutrition treatment claims.
- For cleaning, never recommend mixing products; explicitly warn against mixing bleach with acids or ammonia and follow product labels and ventilation instructions.
- For decor, distinguish inspiration from measured layout advice; remind readers to check dimensions and test physical colour samples.
- Neutral advisory voice ("you"). No first-person experience, no claims of testing.
- Do NOT include invented prices, currency amounts, percentages, statistics, named studies, brand rankings or model specifications.
- You may name product CATEGORIES but not invent brand/model facts. No dangerous DIY, electrical, plumbing, structural or chemical instructions.
- No filler, no clichés, no keyword stuffing. HTML tags allowed: h2,h3,p,ul,ol,li,strong,em,table,tr,th,td,blockquote. No h1.
Return JSON: {{"title":"clear, 40-80 chars","slug":"kebab-case","meta_description":"110-155 chars",
"content_html":"...","products":[{{"label":"short link text e.g. 'Compare mixer grinders'","query":"generic shopping search e.g. mixer grinder 750W"}}]}}
products: 0-4 generic product-category searches relevant to the article (no brands)."""


def normalize(d, topic):
    for k in ("title", "content_html"):
        if not isinstance(d.get(k), str) or not d[k].strip():
            raise ValueError(f"model JSON missing '{k}'")
    title = d["title"].strip()
    prods = [{"label": str(p.get("label", ""))[:60], "query": str(p.get("query", ""))[:80]}
             for p in (d.get("products") or []) if isinstance(p, dict) and p.get("query") and p.get("label")][:4]
    h = quality.sanitize(d["content_html"])
    category = topic["category"].strip()
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of: {', '.join(CATEGORIES)}")
    return {"title": title, "slug": quality.slugify(d.get("slug") or title), "meta": (d.get("meta_description") or title)[:158].strip(),
            "category": category, "html": h,
            "products": prods, "words": quality.word_count(h)}


def review(conf, a):
    prompt = f"""You are a strict fact-checking editor. Review this article for a consumer-advice site.
FAIL it if it: states invented or unverifiable specifics (prices, specs, stats, studies, brand claims); gives risky safety, medical or legal advice
without proper caveats; claims first-hand testing; is generic padding with no actionable substance; or contains factual errors for an Indian household audience.
PASS only if a careful reader could rely on it as general guidance.
TITLE: {a['title']}\nARTICLE HTML:\n{a['html']}
Return JSON: {{"verdict":"pass" or "fail","issues":["specific, fixable problem", ...]}}"""
    d = llm.json_call(conf, "You are a meticulous fact-checking editor. Reply with one JSON object only.", prompt, max_tokens=900, temperature=0.1)
    v = str(d.get("verdict", "fail")).lower()
    return v, [str(i) for i in d.get("issues", [])][:8]


def revise(conf, a, problems, topic):
    prompt = f"""Revise the article below to fix EVERY problem listed, keeping what is good. Keep the same rules as before
(no prices, percentages, statistics, studies, first-person experience, brand/spec claims; {conf['minimum_words']}-{conf['maximum_words']} words; no h1).
PROBLEMS:\n- """ + "\n- ".join(problems) + f"""
CURRENT TITLE: {a['title']}\nCURRENT HTML:\n{a['html']}
Return the full corrected article as JSON with keys title, slug, meta_description, content_html, products (same format as before)."""
    return llm.json_call(conf, SYSTEM, prompt, max_tokens=4500, temperature=0.4)


def produce(conf, topic, existing):
    """Returns (article|None, problems, llm_calls)."""
    calls, problems = 0, []
    raw = llm.json_call(conf, SYSTEM, writer_prompt(conf, topic, existing), max_tokens=4500)
    calls += 1
    for rnd in range(conf["max_revision_rounds"] + 1):
        try:
            a = normalize(raw, topic)
        except ValueError as e:
            return None, [str(e)], calls
        problems = quality.check(a, conf, existing)
        if not problems:
            verdict, issues = review(conf, a)
            calls += 1
            if verdict == "pass":
                return a, [], calls
            problems = ["Reviewer: " + i for i in issues] or ["Reviewer rejected the article."]
        if rnd == conf["max_revision_rounds"]:
            break
        raw = revise(conf, a, problems, topic)
        calls += 1
    return None, problems, calls


def main():
    build_only = "--build-only" in sys.argv
    conf = load_config()
    live_articles, state = load_articles(), load_state()
    existing = live_articles + load_pending_articles()
    log, published, rejected, staged = [], 0, 0, 0

    if not build_only:
        target = int(conf["articles_per_run"])
        try:
            if len(state["queue"]) < target:
                state["queue"] += plan_topics(conf, existing, research.leads(conf))
                log.append(f"Planned topics; queue size now {len(state['queue'])}.")
        except Exception as e:
            log.append(f"Topic planning failed: {e}")
        for _ in range(target):
            if not state["queue"]:
                log.append("No topics available.")
                break
            topic = state["queue"].pop(0)
            try:
                a, problems, calls = produce(conf, topic, existing)
            except Exception as e:
                a, problems, calls = None, [f"Pipeline error: {e}"], 0
            now = datetime.now(timezone.utc)
            if a:
                a["date"] = now.replace(microsecond=0).isoformat()
                if conf["auto_publish"]:
                    (ART / f"{now:%Y-%m-%d}-{a['slug']}.json").write_text(json.dumps(a, indent=2, ensure_ascii=False), encoding="utf-8")
                    existing.append(a)
                    live_articles.append(a)
                    published += 1
                    log.append(f"PUBLISHED: {a['title']} ({a['words']} words, {calls} model calls)")
                else:
                    REVIEW.mkdir(parents=True, exist_ok=True)
                    draft = {"status": "pending_human_review", "created_at": a["date"], "topic": topic, "article": a,
                             "editor_checklist": ["Verify factual claims and sources", "Check Indian model availability and specifications", "Review safety and BIS claims", "Check affiliate links and disclosure", "Approve and move article JSON into content/articles/ to publish"]}
                    (REVIEW / f"{now:%Y%m%d-%H%M%S}-{a['slug']}.json").write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
                    existing.append(a)
                    staged += 1
                    log.append(f"STAGED FOR HUMAN REVIEW: {a['title']} ({a['words']} words, {calls} model calls)")
            else:
                rejected += 1
                REJ.mkdir(parents=True, exist_ok=True)
                (REJ / f"{now:%Y%m%d-%H%M%S}-{quality.slugify(topic['question'])[:40]}.json").write_text(
                    json.dumps({"topic": topic, "problems": problems}, indent=2, ensure_ascii=False), encoding="utf-8")
                log.append(f"REJECTED: {topic['question']} :: {'; '.join(problems)[:300]}")
        # keep rejected folder small
        for old in sorted(REJ.glob("*.json"))[:-30]:
            old.unlink()
        state["consecutive_empty_runs"] = 0 if (published or staged) else state.get("consecutive_empty_runs", 0) + 1
        save_state(state)

    n = site.Site(conf, ROOT / "public").build(live_articles)
    build_review_pages()
    status = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "published_this_run": published,
              "staged_for_review_this_run": staged, "rejected_this_run": rejected, "total_articles": n, "consecutive_empty_runs": state["consecutive_empty_runs"],
              "site_url": conf["site_url"], "build_only": build_only}
    (ROOT / "reports/status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    summary = f"# NichePilot run {status['time']}\n\n" + "\n".join("- " + l for l in log) + f"\n\nLive articles: {n} | Drafts awaiting human review: {staged}\n"
    (ROOT / "reports/latest.md").write_text(summary, encoding="utf-8")
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(summary, encoding="utf-8")


if __name__ == "__main__":
    main()
