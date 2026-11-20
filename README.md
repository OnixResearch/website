# website

Source for [onixresearch.com](https://onixresearch.com), the Onix Research landing page.

- `index.html`: the page. One file, inline CSS and SVG plus one small inline script that renders the hero visual. No libraries, no external requests apart from Google Fonts (Oswald, Mona Sans).
- `_worker.js`: generated. It embeds `index.html`, serves it, and redirects `www` to the apex. It also serves the motion studies at `/motions` (seven alternative hero animations, each at `/motions/<name>` and `/motions/<name>/tile`), all sent with `x-robots-tag: noindex, nofollow`. Deployed as a Cloudflare Pages advanced-mode worker (project `onixresearch-site`).
- `logo/`: the Onix Research logo as an exact-pixel SVG traced from the GitHub avatar (`onix-logo-black.svg`, `onix-logo-white.svg`). The page inlines it, filled with the text colour.
- `shots/`: reference screenshots (desktop, 1280, light, mobile), `home-intro.gif` (the load intro and the first seconds of the push), `hero-loop.gif` (one exact 24 s loop, every second frame) and `hero-labeled.png` (a frame with each layer labelled as fixed or moving). `render2.py <url>` and `hero_shots.py <url>` regenerate them with Playwright; `hero_shots.py` also checks that the loop is pixel-exact.

The page is grayscale, with a pixel Gaussian-splat doorway as its centrepiece: a few thousand procedurally generated splats, projected and alpha-blended back to front on a canvas 2D in a 160×200 buffer, ordered-dithered to five grays and upscaled with nearest-neighbour.

On load the splats drift in from a loose cloud and settle into the door (about 3 s). That hands off, without a jump, into an endless push toward the doorway: the door stays fixed while everything around it flows toward the viewer. The six arch rings slide outward one slot every 4 s, each born just inside the door edge and fading past the outer ring; halo glows swell out from behind the door, part of the door light pours out of the doorway, the floor glow rushes along the floor, and dust, motes and floor glints stream past. Every moving element wraps in depth with a fade at both ends and completes a whole number of laps, so the 24 s loop (192 frames at 8 fps) is pixel-exact with no reset. The animation pauses when hidden or off-screen, `prefers-reduced-motion` shows the formed door as a single still frame, and without JavaScript the page falls back to the original dithered SVG doorway. Light and dark variants follow `prefers-color-scheme`. Project copy comes from the READMEs of the featured repositories.

## Deploy

`_worker.js` is regenerated from `index.html` (the HTML is embedded as one JSON string). Deploy a preview to a non-production Pages branch first; promoting to `main` is a separate step.
