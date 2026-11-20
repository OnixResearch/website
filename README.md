# website

Source for [onixresearch.com](https://onixresearch.com), the Onix Research landing page.

- `index.html`: the page. One file, inline CSS and SVG plus one small inline script (about 9 KB) that renders the hero visual. No libraries, no external requests apart from Google Fonts (Oswald, Mona Sans).
- `_worker.js`: generated. It embeds `index.html`, serves it, and redirects `www` to the apex. Deployed as a Cloudflare Pages advanced-mode worker (project `onixresearch-site`).
- `logo/`: the Onix Research logo as an exact-pixel SVG traced from the GitHub avatar (`onix-logo-black.svg`, `onix-logo-white.svg`). The page inlines it, filled with the text colour.
- `shots/`: reference screenshots of the page, including light mode and three frames of the splat animation (`splat-frame-*.png`). `render2.py <url>` and `splat_shots.py` regenerate them with Playwright.

The page is grayscale, with a pixel Gaussian-splat doorway as its centrepiece: about 6k procedurally generated splats, projected and alpha-blended back to front on a canvas 2D in a 160×200 buffer, ordered-dithered to five grays and upscaled with nearest-neighbour. It orbits slowly in stepped increments, pauses when hidden or off-screen, shows a single static frame under `prefers-reduced-motion`, and falls back to the original dithered SVG doorway without JavaScript and light/dark variants through `prefers-color-scheme`. Project copy comes from the READMEs of the featured repositories.

## Deploy

`_worker.js` is regenerated from `index.html` (the HTML is embedded as one JSON string). Deploy a preview to a non-production Pages branch first; promoting to `main` is a separate step.
