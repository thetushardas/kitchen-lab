# NichePilot Cloud — home and everyday-living content site

Runs entirely on GitHub (Actions + Pages). No server, no PC needed. See **SETUP.md**. Practical Kitchen Lab covers six areas: Food & Cooking, Cleaning & Care, Home Management, Interiors & Decor, Smart Kitchen, and Everyday Help.

- `config.json` — home/lifestyle editorial scope, quality limits, AI provider, monetization IDs
- `pipeline/` — research, writing, quality gate, review loop, static site generator (Python stdlib only)
- `pipeline/tools.py` — interactive calculators (original value for visitors and search engines)
- `content/articles/` — published articles (JSON). `content/review/` — accepted AI drafts awaiting human approval. `content/rejected/` — drafts that failed checks
- `.github/workflows/publish.yml` — daily schedule, tests, deploy, stall alert
- `tests/` — offline tests with a mock model (run on every workflow)

Honest limits: new sites typically take months to earn search traffic; affiliate/ad approvals need your own accounts;
revenue is not guaranteed. The quality gate reduces, but cannot eliminate, AI errors, so skim the output occasionally.
