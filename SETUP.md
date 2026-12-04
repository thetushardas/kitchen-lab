# One-time setup (about 10 minutes, then hands-off)

You need a free GitHub account. Nothing else is required to start.

1. **Create a repository.** github.com → New repository → name it e.g. `kitchen-lab` → Public (free GitHub Pages needs Public on free plans) → Create.
2. **Upload this folder's contents.** "Add file → Upload files" → drag everything in this folder (including the hidden `.github` folder) → Commit.
   *If the `.github` folder doesn't upload from your browser, use GitHub Desktop or `git push` instead.*
3. **Turn on Pages.** Repository → Settings → Pages → *Build and deployment → Source: **GitHub Actions***.
4. **Allow the bot to save articles.** Settings → Actions → General → *Workflow permissions → **Read and write permissions*** → Save.
5. **Run it.** Actions tab → "NichePilot autopilot" → Run workflow. In ~3 minutes your site is live at
   `https://<your-username>.github.io/<repo-name>/` and the first article is published.

From then on it runs **every day by itself**, on GitHub's servers, even when your computer is off.

## What each run does
research headlines → plan topics → write article → automatic quality gate → separate AI fact-check → revise up to 2 times →
publish only if it passes → rebuild site (sitemap, RSS, schema) → deploy. Rejected drafts go to `content/rejected/` and are never published.

## Free AI by default
It uses **GitHub Models** with the built-in token, no key needed. If you hit rate limits or want better writing, add a secret
(Settings → Secrets and variables → Actions → New secret) named `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`, then add a *variable*
`NP_PROVIDER` = `anthropic` or `openai`. (Optionally `NP_MODEL` to pick a model.)

## Making money (these steps need you, once)
- **Amazon affiliate:** join Amazon Associates India, then put your tag in `config.json` → `monetization.amazon_tag`. Price-comparison links appear on articles automatically, with disclosure.
- **Flipkart and other retailers:** Flipkart's own signup is reportedly paused, so join a network such as Cuelinks or EarnKaro, find its *link generator*, and copy how it wraps a destination link. In `config.json` → `monetization.retailers`, paste that pattern into `wrap`, using `{url}` where the destination link goes. Example: `https://your-network.example/go?id=YOURID&url={url}`. Until `wrap` is filled in, that retailer is hidden, so you never publish links that earn nothing. Articles then show Amazon and Flipkart side by side.
- **Ads:** after the site has real content and some traffic, apply to Google AdSense, then set `monetization.adsense_client` (e.g. `ca-pub-123...`). `ads.txt` is generated for you.
- **Custom domain (optional):** buy one, connect it in Settings → Pages, and add a repo *variable* `SITE_URL` = `https://yourdomain.com`.

## Built-in calculators
The site includes three free calculators (LPG vs induction cost, appliance electricity cost, true cost of ownership) at `/tools/`, linked from every article. They run in the visitor's browser, use only numbers the visitor enters, and give your site original value beyond AI-written text. Add more in `pipeline/tools.py`.

## Several sites at once
Copy the repository, edit `niche`, `site_name`, `rss_queries` and `seed_topics` in `config.json`. Each repo runs independently and in parallel.

## Your only ongoing job
If something stalls, GitHub emails you and opens an issue titled "NichePilot needs attention". Otherwise skim `reports/latest.md` whenever you like.

## Google Search Console (recommended, free)
Add your site at search.google.com/search-console using the *URL prefix* method and choose the **HTML tag** option. Copy only the long
`content="..."` value into `config.json` → `google_site_verification`, commit, wait for the workflow to finish, then click Verify.
Then submit `<your-site-url>/sitemap.xml` under Sitemaps.
