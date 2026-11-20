# website

Source for [onixresearch.com](https://onixresearch.com), the Onix Research landing page.

- `index.html`: the page. One file, inline CSS and SVG, no JavaScript, no external requests apart from Google Fonts (Oswald, Mona Sans).
- `_worker.js`: generated. It embeds `index.html`, serves it, and redirects `www` to the apex. Deployed as a Cloudflare Pages advanced-mode worker (project `onixresearch-site`).
- `logo/`: the Onix Research logo as an exact-pixel SVG traced from the GitHub avatar (`onix-logo-black.svg`, `onix-logo-white.svg`). The page inlines it, filled with the text colour.
- `shots/`: reference screenshots of the page. `render2.py <url>` regenerates desktop and mobile shots with Playwright.

The page is grayscale, with a dithered doorway as its centrepiece and light/dark variants through `prefers-color-scheme`. Project copy comes from the READMEs of the featured repositories.

## Deploy

`_worker.js` is regenerated from `index.html` (the HTML is embedded as one JSON string). Deploy a preview to a non-production Pages branch first; promoting to `main` is a separate step.
