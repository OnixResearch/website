# Live checks and captures for the homepage intro + infinite dolly (redesign preview).
import io, base64, hashlib, sys, time, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
U = sys.argv[1] if len(sys.argv) > 1 else 'https://onixresearch.com'
GET = "() => document.querySelector('.door canvas').toDataURL()"
def grab(pg): return np.array(Image.open(io.BytesIO(base64.b64decode(pg.evaluate(GET).split(',')[1]))).convert('RGBA'))
def h(a): return hashlib.sha1(a.tobytes()).hexdigest()[:10]
def diff(a, b): return int((a != b).any(2).sum())
def gif(frames, path, bg, limit=1_000_000, ms=125):
    import os
    for size, stride in [((320, 400), 1), ((240, 300), 1), ((240, 300), 2), ((160, 200), 2)]:
        ims = []
        for a in frames[::stride]:
            im = Image.fromarray(a); base = Image.new('RGBA', im.size, bg); base.alpha_composite(im)
            ims.append(base.convert('RGB').resize(size, Image.NEAREST).quantize(6, dither=Image.Dither.NONE))
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=round(ms * stride / 10) * 10, loop=0, optimize=False, disposal=1)
        if os.path.getsize(path) <= limit: break
    print('gif', path, size, 'every', stride, 'frame(s)', os.path.getsize(path), 'bytes', len(ims), 'frames', round(ms * stride / 10) * 10, 'ms each')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900}, color_scheme='dark', reduced_motion='reduce'); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(U + '/', wait_until='networkidle'); pg.wait_for_function('window.__door')
    still = grab(pg)
    D = pg.evaluate('({NI: __door.intro, R: __door.ramp, NF: __door.loop, fps: __door.fps})'); NI, R, NF = D['NI'], D['R'], D['NF']
    print('timing', D, 'intro %.3f s, ramp %.1f s, loop %.1f s' % (NI / D['fps'], R / D['fps'], NF / D['fps']))
    loop = []
    for k in range(NF + 1): pg.evaluate(f'__door.phase({k}/{NF})'); loop.append(grab(pg))
    pg.evaluate('__door.phase(1)'); unwrapped = grab(pg)
    steps = [diff(loop[k], loop[k + 1]) for k in range(NF)]
    print('phase 0 hash', h(loop[0]), '| phase NF/NF hash', h(loop[NF]), '| equal', h(loop[0]) == h(loop[NF]))
    print('unwrapped phase(1.0) == phase 0 (no mod):', h(unwrapped) == h(loop[0]))
    print('wrap step (N-1 -> N)', steps[-1], 'px | median step', int(np.median(steps)), '| max step', max(steps), '| min', min(steps))
    # played frames: global frame NI+R+k must equal phase ((R/2+k) mod NF)/NF, and NF frames later must be identical
    g0 = NI + R; played = {}
    for g in [g0, g0 + NF, g0 + 2 * NF, g0 + NF - 1, g0 + 2 * NF - 1]: pg.evaluate(f'__door.draw({g})'); played[g] = grab(pg)
    print('played frame g and g+NF equal:', h(played[g0]) == h(played[g0 + NF]) == h(played[g0 + 2 * NF]), h(played[g0 + NF - 1]) == h(played[g0 + 2 * NF - 1]))
    intro = []
    for g in range(0, NI + R + 40): pg.evaluate(f'__door.draw({g})'); intro.append(grab(pg))
    print('intro end (g=NI) == formed door (phase 0):', h(intro[NI]) == h(loop[0]), '| reduced-motion still == formed door:', h(still) == h(loop[0]))
    isteps = [diff(intro[g], intro[g + 1]) for g in range(len(intro) - 1)]
    print('intro->dolly handoff steps', isteps[NI - 3:NI + 4], 'ramp steps', isteps[NI + 4:NI + R + 2:3])
    gif(loop[:NF], 'shots/hero-loop.gif', (11, 11, 11, 255)); gif(intro, 'shots/home-intro.gif', (11, 11, 11, 255))
    pg.close()
    # live clock: pause on hidden, resume continues the intro
    pg = b.new_page(viewport={'width': 1440, 'height': 900}, color_scheme='dark'); pg.goto(U + '/', wait_until='networkidle')
    pg.wait_for_timeout(1200); a1 = grab(pg)
    pg.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_timeout(300); a2 = grab(pg); pg.wait_for_timeout(2500); a3 = grab(pg)
    pg.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => false}); document.dispatchEvent(new Event('visibilitychange'))")
    pg.wait_for_timeout(400); a4 = grab(pg)
    print('hidden: frozen', h(a2) == h(a3), '| resumed and changed', h(a4) != h(a3), '| resumed frame is still intro (not formed door):', h(a4) != h(loop[0]) and diff(a4, loop[0]) > 3000, diff(a4, loop[0]))
    pg.wait_for_timeout(6000); pg.screenshot(path='shots/desktop.png')
    cdp = pg.context.new_cdp_session(pg); cdp.send('Performance.enable')
    m = lambda: {x['name']: x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    x = m(); time.sleep(12); y = m()
    print('CPU main thread during dolly: %.1f%% of one core' % (100 * (y['TaskDuration'] - x['TaskDuration']) / (y['Timestamp'] - x['Timestamp'])))
    for vw, vh in [(1440, 900), (1280, 800), (390, 844)]:
        pg.set_viewport_size({'width': vw, 'height': vh}); pg.wait_for_timeout(300)
        print('viewport', vw, vh, 'scrollW/H', pg.evaluate('[document.documentElement.scrollWidth, document.documentElement.scrollHeight]'))
    pg.close()
    pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, color_scheme='dark', is_mobile=True, has_touch=True)
    pg.goto(U + '/', wait_until='networkidle'); pg.wait_for_timeout(7000); pg.screenshot(path='shots/mobile.png')
    # scrolled off-screen pauses too
    pg.evaluate('scrollTo(0, 2000)'); pg.wait_for_timeout(400); s1 = grab(pg); pg.wait_for_timeout(1500); s2 = grab(pg)
    pg.evaluate('scrollTo(0, 0)'); pg.wait_for_timeout(500); s3 = grab(pg)
    print('mobile: off-screen frozen', h(s1) == h(s2), '| resumes on scroll back', h(s3) != h(s2))
    pg.close(); b.close()
    print('page errors', errs)
