# Preview the website on Android

This preview is built from the pull-request branch and is not published to GitHub Pages.

1. Open the repository's Actions tab.
2. Open the latest successful **Pull request preview build** run.
3. Under **Artifacts**, download `practical-kitchen-lab-preview`.
4. Open the ZIP in Files by Google or your phone's file manager and extract it.
5. Open the extracted `index.html` with Chrome.

The preview bundle rewrites internal links to relative paths so the extracted site can be browsed locally. Some browser features that require a hosted HTTPS origin may not work in a local-file preview.

The artifact expires after seven days. A new preview is generated automatically whenever the pull-request branch changes.

This workflow runs tests and builds the static site only. It does not merge the pull request or deploy to the public website.

## What's included in the expanded design

The preview uses an original botanical-sage and warm-ivory visual system: soft surfaces, rounded editorial cards, generous spacing, serif display typography, muted green accents, a custom kitchen illustration, and responsive navigation.

New topic rooms:
- `kitchen-planning.html`
- `appliance-guides.html`
- `care-guides.html`
- `buying-guides.html`
- `air-fryer-guide.html`
- `tools-guide.html`
- `kitchen-glossary.html`

The visual direction is inspired by broad design cues in the references. The implementation uses original CSS, layout, illustration and copy; it does not reuse the reference images, exact page composition, logo or proprietary assets.
