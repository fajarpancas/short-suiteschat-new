import json, html, math, os, re, shutil

D = os.environ.get('TUTORIAL_WORK', '/tmp/suiteschat-tutorial')

# ================= BRAND / INTRO CUSTOMISATION (see README "Kustomisasi intro") =================
# Colours (hex for solid use, "r,g,b" for translucent glows). Defaults = SuitesChat red.
C_MAIN, C_LIGHT, C_DARK = '#FF0038', '#FF3A5E', '#DC002E'   # intro stage gradient (light -> main -> dark) and end flood fill
C_SOFT, C_KICK = '#FF4D6E', '#FF6B86'                         # "/" tile gradient start, card kicker text
C_RGB, C_DEEP_RGB = '255,0,56', '120,0,28'                    # glows in the dark video background (main / deep shade)
# Logo files in hf/assets (replace the PNGs, or use scripts/make_brand_assets.py):
#   mark.png = white logo symbol, mark_red.png = coloured symbol (top-right during video), word.png = white wordmark (same height as mark)
MARK_W = 245          # width of the symbol on the 1080-wide canvas during the reveal
LS = 0.8155           # artwork px -> canvas px for the wordmark (keep wordmark the same height as the symbol)
LOCK_CY = 940         # vertical centre of the logo lockup (flash/ring are centred here too)
IC_W, IC_L, IC_T = 104, 930, 52   # final top-right symbol: width, left, top
BGM_VOL = 0.16        # background music volume (0 = no music)
# ================================================================================================
tl = json.load(open(f'{D}/timeline.json'))
SEGS = tl['segments']
seg = {s['label']: s for s in SEGS}
TOTAL = tl['total']
END = round(TOTAL + 3.6, 2)
NARR_LINES = json.load(open(f'{D}/narration.json'))['lines']
VO = tl.get('vo', [])
vo_by_id = {v['id']: v for v in VO}

W, H = 1080, 1920
VL, VT, VW = 220, 430, 640
VH = round(VW * 2622 / 1206)  # 1391
TAP_LEAD = 0.28  # finger goes down this long before the screen reacts


def span(first, last=None):
    a = seg[first]['start']
    b = seg[last or first]
    return a, round(b['start'] + b['dur'], 3)


def seg_end(lbl):
    return round(seg[lbl]['start'] + seg[lbl]['dur'], 3)


def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())


_words_cache = {}


def words_of(lid):
    if lid not in _words_cache:
        _words_cache[lid] = json.load(open(f'{D}/vo/words/{lid}.json'))
    return _words_cache[lid]


def wt(lid, prefix, nth=0):
    """absolute time (s) at which the nth word starting with `prefix` begins in voice line `lid`"""
    n = 0
    for w in words_of(lid):
        if norm(w['text']).startswith(norm(prefix)):
            if n == nth:
                return round(vo_by_id[lid]['start'] + w['start'], 3)
            n += 1
    raise KeyError((lid, prefix, nth))


RED, BLUE, YEL, GRN = '#FFFFFF', '#FFFFFF', '#FFC857', '#C4FFDF'   # accents on the red background
# first, last, kicker, accent, text, fx, fy, zoom, spot(x,y,w,h[,'round']) | None
GROUPS = [
    ('home', None, 'NEW', BLUE, 'Meet the new Home widget', 0.50, 0.42, 1.0, None),
    ('guide', 'guide3', 'GUIDE', BLUE, 'Three steps, on the real screen', 0.50, 0.56, 1.04, None),
    ('hold', None, 'STEP 1', BLUE, 'Touch and hold the wallpaper', 0.50, 0.50, 1.12, None),
    ('jiggle', None, 'STEP 2', BLUE, 'Tap Edit', 0.185, 0.042, 1.30, (0.108, 0.022, 0.166, 0.032)),
    ('menu', None, 'STEP 3', BLUE, 'Tap Add Widget', 0.36, 0.090, 1.38, (0.10, 0.083, 0.60, 0.047)),
    ('search', None, 'STEP 4', BLUE, 'Search for SuitesChat', 0.48, 0.190, 1.12, (0.061, 0.174, 0.877, 0.055)),
    ('result', None, 'STEP 5', BLUE, 'Tap the SuitesChat result', 0.48, 0.250, 1.12, (0.050, 0.257, 0.90, 0.067)),
    ('small', None, 'SIZES', YEL, 'Small is a count', 0.50, 0.580, 1.16, (0.294, 0.481, 0.417, 0.199)),
    ('med', None, 'SIZES', YEL, 'Medium names who is waiting', 0.50, 0.580, 1.08, (0.106, 0.492, 0.805, 0.180)),
    ('large', None, 'SIZES', YEL, 'Large lists more', 0.50, 0.560, 1.04, (0.103, 0.380, 0.817, 0.395)),
    ('choose', None, 'MEDIUM', YEL, 'Choose medium', 0.50, 0.580, 1.10, (0.089, 0.490, 0.809, 0.177)),
    ('adding', None, 'ADD', GRN, 'Tap Add Widget', 0.50, 0.74, 1.0, (0.038, 0.875, 0.924, 0.061)),
    ('placed', None, 'PLACED', GRN, 'Unread chats, right here', 0.50, 0.192, 1.10, (0.064, 0.103, 0.870, 0.188)),
    ('push', None, 'LIVE', GRN, 'New messages, live on the widget', 0.50, 0.42, 1.0, None),
    ('open', 'opened', 'OPEN', YEL, 'Tap a chat. It opens.', 0.50, 0.192, 1.08, (0.070, 0.152, 0.860, 0.070)),
    ('home_back', None, 'HOME', GRN, 'Back on Home. Still live.', 0.50, 0.42, 1.0, None),
]

# real taps: (recording, source time the SCREEN reacts, x, y) normalised to the phone screen
TAPS = [
    ('v4e_cfr.mp4', 48.00, 0.19, 0.042),
    ('v4e_cfr.mp4', 53.31, 0.28, 0.110),
    ('v4e_cfr.mp4', 56.25, 0.46, 0.188),
    ('v4e_cfr.mp4', 60.97, 0.38, 0.290),
    ('v4e_cfr.mp4', 116.76, 0.50, 0.900),
    ('v4f_cfr.mp4', 60.15, 0.40, 0.180),
]

tap_t = []  # (time finger lands, fx, fy)
for (src, st_src, fx, fy) in TAPS:
    hit = next((s for s in SEGS if s['src'] == src and s['t0'] <= st_src < s['t1']), None)
    if not hit:
        continue
    t_on = hit['start'] + hit['pre'] + (st_src - hit['t0']) / hit['speed']
    tap_t.append((round(t_on - TAP_LEAD, 3), fx, fy))
tap_t.sort()

# press-and-hold: (recording, finger down, screen reacts (jiggle), x, y) normalised to the phone screen
HOLDS = [('v4e_cfr.mp4', 39.5, 40.45, 0.50, 0.62)]
hold_t = []
for (src, a_src, b_src, fx, fy) in HOLDS:
    hit = next((x for x in SEGS if x['src'] == src and x['t0'] <= a_src < x['t1']), None)
    if not hit:
        continue
    t_a = hit['start'] + hit['pre'] + (a_src - hit['t0']) / hit['speed']
    hold_t.append((round(t_a, 3), round(t_a + (b_src - a_src) / hit['speed'], 3), fx, fy))


# ---------- camera model ----------
def ease(name, p):
    p = max(0.0, min(1.0, p))
    if name == 'power2.inOut':
        return 2 * p * p if p < .5 else 1 - 2 * (1 - p) ** 2
    if name == 'sine.inOut':
        return -(math.cos(math.pi * p) - 1) / 2
    raise ValueError(name)


MIN_TOP = 262   # phone top edge never above this for small zooms (caption band: kicker + up to 2 lines of title)
TOP_FIT, TOP_MAX = 270, 340   # phone top is pulled up to TOP_FIT when it would sit lower than TOP_MAX (no empty red gap)
ZMIN, NO_BUMP = 1.1, {'push', 'home_back'}   # smallest zoom for normal steps; NO_BUMP = steps that must stay at their zoom
try:   # caption aligns with the VISIBLE logo: its top edge = logo's top, its left padding = logo's right padding
    from PIL import Image as _I0
    _im0 = _I0.open(f'{D}/hf/assets/mark.png').convert('RGBA')
    _bb = _im0.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    IC_PAD = round(1080 - (IC_L + IC_W * _bb[2] / _im0.size[0])) - 2
    CAP_TOP = round(IC_T + IC_W * _bb[1] / _im0.size[0]) - 5
except Exception:
    IC_PAD, CAP_TOP = 53, 50


def state_for(z, fx, fy, ay=None):
    ay = 1125 - 150 * (z - 1) if ay is None else ay
    return dict(x=round(540 - VL - z * fx * VW, 1), y=round(ay - VT - z * fy * VH, 1), s=z)


PUSH = {}
push_info = {}
push_top = {}
NEUTRAL = dict(x=0.0, y=0.0, s=1.0)
cam = []  # (t0, t1, from, to, ease)

def fit_target(g, target):
    """place the phone: top edge below the caption band, but never far below it (uses the screen)"""
    top = VT + target['y']
    ay_g = g[9] if len(g) > 9 else None
    ay_def = ay_g if ay_g is not None else 1125 - 150 * (g[7] - 1)
    zp = PUSH.get(g[0])
    if zp:   # slow push-in groups keep their anchor logic; only pull a low phone up, keeping the push end below the band when possible
        if top > TOP_MAX:
            drop = top - (VT + state_for(zp, g[5], g[6], ay_g)['y'])
            new_top = max(TOP_FIT, MIN_TOP + drop)
            ay0 = ay_def + (new_top - top)
            return state_for(g[7], g[5], g[6], ay0), ay0
        return target, ay_g
    if g[7] < 1.25 or top > TOP_MAX:
        z1 = g[7] if g[0] in NO_BUMP else max(g[7], ZMIN)   # small zooms are enlarged a little to use the screen width
        sp = g[8] if len(g) > 8 else None
        if z1 != g[7] and sp and TOP_FIT + z1 * (sp[1] + sp[3]) * VH > 1620:   # highlight must stay above the subtitles
            z1 = g[7]
        ay0 = TOP_FIT + z1 * g[6] * VH
        return state_for(z1, g[5], g[6], ay0), ay0
    return target, ay_g


def clamp_x(st, m=46):
    """no hollow red strip beside the phone: keep it inside the margins, or covering the full width when zoomed"""
    w = st['s'] * VW
    left = VL + st['x']
    lo, hi = (m, 1080 - m - w) if w <= 1080 - 2 * m else (1080 - m - w, m)
    left = min(max(left, lo), hi)
    return dict(x=round(left - VL, 1), y=st['y'], s=st['s'])


BOT_MIN = 1740   # phone bottom edge never ends above this (no empty red strip under the phone; the subtitle sits there)


def fit_bottom(g, st):
    """zoomed steps whose phone ends too high are moved down, as far as the highlight stays above the subtitles"""
    if PUSH.get(g[0]):
        return st
    bottom = VT + st['y'] + st['s'] * VH
    if bottom >= BOT_MIN:
        return st
    room = 1500 - (VT + st['y'] + g[6] * st['s'] * VH)          # focus point stays above the subtitles
    sp = g[8] if len(g) > 8 else None
    if sp:
        room = min(room, 1620 - (VT + st['y'] + st['s'] * (sp[1] + sp[3]) * VH))   # highlight too
    d = max(0.0, min(BOT_MIN - bottom, room))
    return dict(x=st['x'], y=round(st['y'] + d, 1), s=st['s'])


g0 = GROUPS[0]
init = fit_bottom(g0, clamp_x(fit_target(g0, state_for(g0[7], g0[5], g0[6]))[0]))
cur, cur_fy = init, g0[6]

group_final = {0: init}

for i, g in enumerate(GROUPS):
    if i == 0:
        continue
    s0, s1 = span(g[0], g[1])
    target = state_for(g[7], g[5], g[6], g[9] if len(g) > 9 else None)
    target, ay_used = fit_target(g, target)
    target = fit_bottom(g, clamp_x(target))
    group_final[i] = target
    if g[0] not in ('title',) and abs(g[6] - cur_fy) > 0.22 and g[7] >= 1.3:
        cam.append((round(s0 + 0.02, 3), round(s0 + 0.16, 3), cur, NEUTRAL, 'power2.inOut'))
        cam.append((round(s0 + 0.16, 3), round(s0 + 0.38, 3), NEUTRAL, target, 'power2.inOut'))
    else:
        cam.append((round(s0 + 0.02, 3), round(s0 + 0.28, 3), cur, target, 'power2.inOut'))
    cur, cur_fy = target, g[6]
    if g[0] in PUSH:  # slow push-in while the field is being explained
        z_end = PUSH[g[0]]
        end_st = clamp_x(state_for(z_end, g[5], g[6], ay_used))
        pa = round(cam[-1][1] + 0.15, 3)
        pb = round(pa + 0.9, 3)
        cam.append((pa, pb, target, end_st, 'power2.inOut'))
        push_info[i] = (pa, pb, round(z_end / g[7], 4))
        push_top[i] = VT + end_st['y']
        cur = end_st


def cam_at(t):
    st = init
    for (a, b, f, to, e) in cam:
        if t < a:
            return st
        if t <= b:
            p = ease(e, (t - a) / (b - a))
            return {k: f[k] + (to[k] - f[k]) * p for k in ('x', 'y', 's')}
        st = to
    return st


def to_canvas(st, fx, fy):
    return VL + st['x'] + st['s'] * fx * VW, VT + st['y'] + st['s'] * fy * VH


def fmt(v):
    return f'{v:.1f}'


# ---------- captions ----------
caps, tw = [], []
for i, (a, b, kicker, accent, text, fx, fy, z, spot) in [(i, g[:9]) for i, g in enumerate(GROUPS)]:
    s0, s1 = span(a, b)
    caps.append(
        f'<div id="cap-{i}" class="clip cap" data-start="{s0}" data-duration="{round(s1 - s0, 3)}" data-track-index="2">'
        f'<div class="kick" style="color:{accent}">{html.escape(kicker)}</div>'
        f'<div class="txt">{html.escape(text)}</div></div>'
    )
    tw.append(f'tl.from("#cap-{i} .kick",{{y:20,opacity:0,duration:0.35,ease:"power3.out"}},{s0 + 0.05:.3f});')
    tw.append(f'tl.from("#cap-{i} .txt",{{y:34,opacity:0,duration:0.5,ease:"power3.out"}},{s0 + 0.12:.3f});')
    tw.append(f'tl.to("#cap-{i}",{{opacity:0,duration:0.2,ease:"power1.in"}},{s1 - 0.22:.3f});')
    _v0 = 1 if VT + group_final[i]["y"] < MIN_TOP - 1 else 0
    tw.append(f'tl.to("#scrim",{{opacity:{_v0},duration:0.45,ease:"power1.inOut"}},{s0:.3f});')
    if i in push_info and not _v0 and push_top[i] < MIN_TOP - 1:
        tw.append(f'tl.to("#scrim",{{opacity:1,duration:{round(push_info[i][1] - push_info[i][0], 3)},ease:"none"}},{push_info[i][0]:.3f});')

cam_js = ['tl.set("#master,#bezel,#cutlayer",{x:0,y:0,scale:1,transformOrigin:"0 0"},0);']
for (a, b, f, to, e) in cam:
    cam_js.append(f'tl.to("#master,#bezel,#cutlayer",{{x:{to["x"]},y:{to["y"]},scale:{round(to["s"], 3)},duration:{round(b - a, 3)},ease:"{e}"}},{a});')

# ---------- spotlights ----------
spots = []
PAD = 14
spot_n = [0]


def add_spot(rect, st, accent, t_in, t_out, round_=False, scale_from=1.12, grow=None):
    rx, ry, rw, rh = rect[:4]
    x0, y0 = to_canvas(st, rx, ry)
    w, h = st['s'] * rw * VW + 2 * PAD, st['s'] * rh * VH + 2 * PAD
    if round_:
        d = max(w, h)
        x0, y0 = x0 + (w - d) / 2, y0 + (h - d) / 2
        w = h = d
    k = spot_n[0]
    spot_n[0] += 1
    radius = '999px' if round_ else '30px'
    spots.append(
        f'<div id="spot-{k}" class="spot" style="left:{fmt(x0 - PAD)}px;top:{fmt(y0 - PAD)}px;width:{fmt(w)}px;height:{fmt(h)}px;'
        f'border-radius:{radius};border-color:{accent};box-shadow:0 0 0 3000px rgba(5,8,18,.5),0 0 60px {accent}88;"></div>'
    )
    d_in = max(0.12, min(0.45, t_out - t_in - 0.04))  # fade-in must finish before the fade-out starts
    tw.append(f'tl.from("#spot-{k}",{{opacity:0,scale:{scale_from},duration:{round(d_in, 3)},ease:"power3.out"}},{round(t_in, 3)});')
    if grow:
        t_g, rh2 = grow
        tw.append(f'tl.to("#spot-{k}",{{height:{fmt(st["s"] * rh2 * VH + 2 * PAD)},duration:0.4,ease:"power2.out"}},{round(t_g, 3)});')
    tw.append(f'tl.to("#spot-{k}",{{opacity:0,duration:0.22,ease:"power1.in"}},{round(t_out, 3)});')
    tw.append(f'tl.set("#spot-{k}",{{opacity:0}},{round(t_out + 0.23, 3)});')


for i, g in enumerate(GROUPS):
    spot = g[8]
    if not spot:
        continue
    s0, s1 = span(g[0], g[1])
    st = group_final[i]
    t_in = s0 + (0.2 if g[0] in ('title', 'desc', 'code', 'msg_start') else 0.35)
    nxt = [t for (t, _x, _y) in tap_t if t >= s0 + (0.3 if g[0] == 'open' else 0.8)]
    t_out = (nxt[0] + 0.04) if nxt else (s1 - 0.3)
    t_out = min(t_out, s1 - 0.1)
    if g[0] in ('title', 'desc', 'code', 'msg_start'):
        t_out = s1 - 0.1  # keep the field highlighted while the explanation and typing run together
    if t_out - t_in < 0.6:
        t_in = max(s0 + 0.35, t_out - 0.9)
    grow = None
    if g[0] == 'desc':  # one line at first; stretches down when the typed text wraps to a 2nd line
        sd = seg['desc2']
        t_wrap = sd['start'] + sd['pre'] + (76.5 - sd['t0']) / sd['speed']
        grow = (t_wrap - 0.05, 0.108)
    k_sp = spot_n[0]
    add_spot(spot, st, g[3], t_in, t_out, round_=len(spot) > 4, scale_from=1.04 if g[0] in ('title', 'desc', 'code', 'msg_start') else 1.12, grow=grow)
    if i in push_info:
        pa, pb, ratio = push_info[i]
        fxc, fyc = to_canvas(st, g[5], g[6])
        sx0, sy0 = to_canvas(st, spot[0], spot[1])
        tw.append(f'tl.set("#spot-{k_sp}",{{transformOrigin:"{fmt(fxc - (sx0 - PAD))}px {fmt(fyc - (sy0 - PAD))}px"}},0);')
        tw.append(f'tl.to("#spot-{k_sp}",{{scale:{ratio},duration:{round(pb - pa, 3)},ease:"power2.inOut"}},{pa});')

# ---------- tap indicators (Android "show taps" look) ----------
taps_html = []
SZ = 84
for used, (t, fx, fy) in enumerate(tap_t):
    c = cam_at(t)
    cx, cy = to_canvas(c, fx, fy)
    k = c['s']
    taps_html.append(
        f'<div id="ring-{used}" class="ring" style="left:{fmt(cx - SZ / 2)}px;top:{fmt(cy - SZ / 2)}px;"></div>'
        f'<div id="tap-{used}" class="tap" style="left:{fmt(cx - SZ / 2)}px;top:{fmt(cy - SZ / 2)}px;"></div>'
    )
    # finger lands -> presses -> screen reacts at t+TAP_LEAD -> lifts and fades
    tw.append(f'tl.fromTo("#tap-{used}",{{scale:{round(0.4 * k, 3)},opacity:0}},{{scale:{round(1.0 * k, 3)},opacity:1,duration:0.16,ease:"power2.out",immediateRender:false}},{t});')
    tw.append(f'tl.to("#tap-{used}",{{scale:{round(0.82 * k, 3)},duration:{TAP_LEAD - 0.16:.2f},ease:"power1.inOut"}},{round(t + 0.16, 3)});')
    tw.append(f'tl.fromTo("#ring-{used}",{{scale:{round(0.7 * k, 3)},opacity:0.95}},{{scale:{round(2.8 * k, 3)},opacity:0,duration:0.65,ease:"power2.out",immediateRender:false}},{round(t + 0.02, 3)});')
    tw.append(f'tl.to("#tap-{used}",{{opacity:0,scale:{round(1.1 * k, 3)},duration:0.28,ease:"power1.in"}},{round(t + TAP_LEAD + 0.04, 3)});')
used = len(tap_t)
HR = 62  # radius of the hold progress ring
for h_, (ta, tb, fx, fy) in enumerate(hold_t):
    c = cam_at(ta)
    cx, cy = to_canvas(c, fx, fy)
    k = c['s']
    box = 2 * (HR + 8)
    taps_html.append(
        f'<div id="hold-{h_}" class="holdw" style="left:{fmt(cx - box / 2)}px;top:{fmt(cy - box / 2)}px;width:{box}px;height:{box}px;">'
        f'<div class="holddot"></div>'
        f'<svg width="{box}" height="{box}" viewBox="0 0 {box} {box}"><circle id="holdarc-{h_}" cx="{box / 2}" cy="{box / 2}" r="{HR}" fill="none" stroke="#FFC857" stroke-width="7" stroke-linecap="round" '
        f'stroke-dasharray="{round(2 * math.pi * HR, 1)}" stroke-dashoffset="{round(2 * math.pi * HR, 1)}" transform="rotate(-90 {box / 2} {box / 2})"/></svg>'
        f'</div><div id="holdburst-{h_}" class="ring" style="left:{fmt(cx - SZ / 2)}px;top:{fmt(cy - SZ / 2)}px;border-color:#FFC857;"></div>'
    )
    tw.append(f'tl.set("#hold-{h_}",{{opacity:0,scale:{round(k, 3)}}},0);')
    tw.append(f'tl.fromTo("#hold-{h_}",{{opacity:0,scale:{round(0.5 * k, 3)}}},{{opacity:1,scale:{round(k, 3)},duration:0.2,ease:"power2.out",immediateRender:false}},{ta});')
    tw.append(f'tl.to("#holdarc-{h_}",{{strokeDashoffset:0,duration:{round(tb - ta, 3)},ease:"none"}},{ta});')
    tw.append(f'tl.fromTo("#holdburst-{h_}",{{scale:{round(0.7 * k, 3)},opacity:0.95}},{{scale:{round(2.8 * k, 3)},opacity:0,duration:0.7,ease:"power2.out",immediateRender:false}},{tb});')
    tw.append(f'tl.to("#hold-{h_}",{{opacity:0,scale:{round(1.15 * k, 3)},duration:0.3,ease:"power1.in"}},{round(tb + 0.25, 3)});')

# ---------- speed badges ----------
badges = []
xcards = []

# ---------- voice-over + word-by-word subtitles ----------
audio_html, subs_html = [], []
os.makedirs(f'{D}/hf/assets/vo', exist_ok=True)
chunks_all = []
for n, v in enumerate(VO):
    shutil.copy(f"{D}/vo/{v['id']}.mp3", f"{D}/hf/assets/vo/{v['id']}.mp3")
    audio_html.append(
        f'<audio id="vo-{n}" src="assets/vo/{v["id"]}.mp3" data-start="{v["start"]}" data-duration="{v["dur"]}" data-track-index="10" data-volume="1"></audio>'
    )
    words = words_of(v['id'])
    script_toks = next(l['text'] for l in NARR_LINES if l['id'] == v['id']).split()
    if len(script_toks) == len(words):
        pairs = list(zip(script_toks, words))
    else:  # fall back: spread script words over the recognised timings
        pairs = [(tok, words[min(len(words) - 1, round(j * (len(words) - 1) / max(1, len(script_toks) - 1)))])
                 for j, tok in enumerate(script_toks)]
    ws = [dict(t=tok, a=min(w['start'], v['dur'] - 0.1), b=min(w['end'], v['dur'])) for tok, w in pairs]
    cur_ = []
    for w in ws:
        cur_.append(w)
        if re.search(r'[.,?!:;][”"]?$', w['t']) or len(cur_) >= 4:
            chunks_all.append((v, cur_)); cur_ = []
    if cur_:
        chunks_all.append((v, cur_))

chunks_all = [c for c in chunks_all if c[0]['id'] != '18_end']
for k, (v, cw) in enumerate(chunks_all):
    c0_ = round(v['start'] + max(0.0, cw[0]['a'] - 0.04), 3)
    nxt = chunks_all[k + 1] if k + 1 < len(chunks_all) else None
    end_ = v['start'] + cw[-1]['b'] + 0.28
    if nxt and nxt[0] is v:
        end_ = min(end_, v['start'] + nxt[1][0]['a'] - 0.02)
    elif nxt:
        end_ = min(end_, nxt[0]['start'] + max(0.0, nxt[1][0]['a'] - 0.04) - 0.02)
    end_ = round(end_, 3)
    dur_ = max(0.25, round(end_ - c0_, 3))
    spans = ''.join(f'<span id="w-{k}-{j}" class="w">{html.escape(w["t"])}</span> ' for j, w in enumerate(cw))
    subs_html.append(
        f'<div id="sub-{k}" class="clip sub" data-start="{c0_}" data-duration="{dur_}" data-track-index="11"><div class="pill">{spans.strip()}</div></div>'
    )
    tw.append(f'tl.from("#sub-{k} .pill",{{y:18,opacity:0,scale:0.94,duration:0.16,ease:"power3.out"}},{c0_});')
    for j, w in enumerate(cw):
        ws_ = round(v['start'] + w['a'], 3)
        we_ = round(v['start'] + (cw[j + 1]['a'] if j + 1 < len(cw) else w['b']), 3)
        if we_ - ws_ < 0.12:
            we_ = round(ws_ + 0.12, 3)
        tw.append(f'tl.to("#w-{k}-{j}",{{color:"#FFC857",scale:1.14,duration:0.1,ease:"power2.out"}},{ws_});')
        tw.append(f'tl.to("#w-{k}-{j}",{{color:"#FFFFFF",scale:1,duration:0.18,ease:"power1.inOut"}},{we_});')
    tw.append(f'tl.to("#sub-{k} .pill",{{opacity:0,duration:0.12,ease:"power1.in"}},{round(c0_ + dur_ - 0.12, 3)});')

# ---------- input sounds: a soft tap on every finger tap + keyboard ticks while typing ----------
import sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inputsfx

TAP_VOL, KEY_VOL = 0.45, 0.30
# typing windows in SOURCE time (recording, start, end, keys/second); from the Maestro marks (xxx_start .. xxx_end).
# Same style rule: sped-up typing gets a faster tick rate.
TYPING = [
    ('v4e_cfr.mp4', 58.0, 58.8, 6),  # search "Suites"
]


def src_to_comp(src, ts):
    """recording time -> composition time (times cut out of the recording snap to the next kept moment)"""
    segs = sorted([x for x in SEGS if x['src'] == src], key=lambda x: x['t0'])
    for x in segs:
        if ts < x['t0']:
            return x['start'] + x['pre']
        if ts <= x['t1']:
            return x['start'] + x['pre'] + (ts - x['t0']) / x['speed']
    x = segs[-1]
    return x['start'] + x['dur']


def src_to_comp_kept(src, ts):
    """like src_to_comp but None when that moment of the recording was cut out of the video"""
    for x in SEGS:
        if x['src'] == src and x['t0'] <= ts <= x['t1']:
            return x['start'] + x['pre'] + (ts - x['t0']) / x['speed']
    return None


def screen_activity(src, a, b, thr=15):
    """source times (30 fps grid) at which the screen changes a little (text appearing). Needs ffmpeg; [] on failure."""
    fw, fh = 108, 234
    path = f'{D}/{src}'
    if not os.path.exists(path):
        return []
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, a)), '-t', str(b - a), '-i', path, '-vf',
                        f'fps=30,scale={fw}:{fh},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    d, sz = r.stdout, fw * fh
    out = []
    for i in range(1, len(d) // sz):
        p_, q_ = d[(i - 1) * sz:i * sz], d[i * sz:(i + 1) * sz]
        if sum(1 for x_, y_ in zip(p_, q_) if abs(x_ - y_) > 18) > thr:
            out.append(round(max(0, a) + i / 30, 3))
    return out


os.makedirs(f'{D}/hf/assets', exist_ok=True)
if not os.path.exists(f'{D}/hf/assets/sfx_tap.mp3'):
    inputsfx.make_tap(f'{D}/hf/assets/sfx_tap.mp3')
for n_, (t_on, _fx, _fy) in enumerate(tap_t):
    audio_html.append(f'<audio id="tapsfx-{n_}" src="assets/sfx_tap.mp3" data-start="{t_on + 0.15:.3f}" data-duration="0.12" data-track-index="{30 + n_}" data-volume="{TAP_VOL}"></audio>')
# Keys tick only while text really appears on screen: the typing window from the marks is only a search range,
# the real runs come from frame differences of the recording (so silence while the screen is still / cut out / frozen).
for n_, (src_, a_, b_, rate_) in enumerate(TYPING):
    act_ = [t for t in screen_activity(src_, a_ - 0.3, b_ + 0.3) if a_ - 0.3 <= t <= b_ + 0.3]
    cs_ = [c for c in (src_to_comp_kept(src_, t) for t in act_) if c is not None]
    f_ = f'typing_{n_}.mp3'
    if cs_:
        runs_ = []                          # merge activity into runs (comp time)
        for c in cs_:
            if runs_ and c - runs_[-1][1] <= 0.18:
                runs_[-1][1] = c
            else:
                runs_.append([c, c])
        runs_ = [[a, b + 0.05] for a, b in runs_]
        c_a = round(runs_[0][0] - 0.02, 3)
        c_b = runs_[-1][1] + 0.05
        dur_ = round(c_b - c_a, 3)
        rel_ = [(a - c_a, b - c_a) for a, b in runs_]
        inputsfx.make_typing_runs(f'{D}/hf/assets/{f_}', dur_, rel_, rate=rate_, seed=n_ + 1)
    else:                                   # no recording to analyse: fall back to the whole window
        c_a, c_b = src_to_comp(src_, a_), src_to_comp(src_, b_)
        dur_ = round(max(0.12, c_b - c_a), 3)
        inputsfx.make_typing(f'{D}/hf/assets/{f_}', dur_, rate=rate_, seed=n_ + 1)
    audio_html.append(f'<audio id="typesfx-{n_}" src="assets/{f_}" data-start="{c_a:.3f}" data-duration="{dur_ + 0.06:.3f}" data-track-index="{60 + n_}" data-volume="{KEY_VOL}"></audio>')
    print(f'typing {n_}: comp {c_a:.2f}-{c_a + dur_:.2f} runs', [(round(a + c_a, 2), round(b + c_a, 2)) for a, b in (rel_ if cs_ else [])])

# ---- ending: red floods the background, then the app's real splash animation plays ----
# The widget card (dark) opens as the line starts; the brand flood + splash sign-off follow after it.
t_w0 = round(vo_by_id['18_end']['start'] - 0.1, 3)
e0 = round(t_w0, 2)
t_fill0 = round(e0 + 3.3, 3)
t_fill1 = round(t_fill0 + 0.95, 3)
SPLASH_S = 126 / 60
LG_FLY0, LG_FLY_D = round(t_fill0 + 0.15, 3), 1.0      # logo flies from the top-right to the centre
LG_WRD0, LG_WRD_D = round(LG_FLY0 + LG_FLY_D - 0.1, 3), 0.9   # wordmark opens, symbol slides left
END = round(max(LG_WRD0 + LG_WRD_D + 1.6, e0 + 3.5, TOTAL + 0.05), 2)
off = round(t_fill1 * 60)
HAS_SPLASH = os.path.exists(f'{D}/splash.json')   # no splash.json (custom brand) -> simple outro: flood + logo lockup
if HAS_SPLASH:
    sp = json.load(open(f'{D}/splash.json'))
    sp['op'] = off + 126
    for ly in sp['layers']:
        ly['ip'] += off
        ly['op'] = off + 126 + 900
        ly['st'] = ly.get('st', 0) + off
    splash_json = json.dumps(sp, separators=(',', ':'))

# ---------- opening logo reveal ----------
import math, random
OPEN_D = seg['logo_open']['dur']      # list segment starts here
OPEN_END = 3.9                         # intro layer fully gone
FL = 0.55                      # flash / impact moment
rv = random.Random(11)
rays_html, rays_js = [], []
NR = 18
for k in range(NR):
    ang = k * 360 / NR + (6 if k % 2 else 0)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ln = 90 if k % 2 == 0 else 54
    d0, d1 = 110, 330 if k % 2 == 0 else 260
    rays_html.append(f'<div class="oray" id="oray{k}" style="width:{ln}px"></div>')
    rays_js.append(f'tl.set("#oray{k}",{{rotation:{ang:.1f},transformOrigin:"0 50%"}},0);')
    rays_js.append(f'tl.fromTo("#oray{k}",{{x:{ca*d0:.1f},y:{sa*d0:.1f},opacity:1,scaleX:0.25}},{{x:{ca*d1:.1f},y:{sa*d1:.1f},opacity:0,scaleX:1,duration:0.55,ease:"power2.out",immediateRender:false}},{FL});')
emb_html, emb_js = [], []
for k in range(22):
    x0 = rv.randint(150, 930); y0 = rv.randint(1050, 1500); sz = rv.choice([6, 8, 10, 12])
    rise = rv.randint(260, 560); dly = round(FL + 0.15 + rv.random() * 0.5, 2); du = round(0.5 + rv.random() * 0.6, 2)
    emb_html.append(f'<div class="oemb" id="oemb{k}" style="left:{x0}px;top:{y0}px;width:{sz}px;height:{sz}px"></div>')
    emb_js.append(f'tl.fromTo("#oemb{k}",{{y:0,opacity:0,scale:0.6}},{{y:-{rise},x:{rv.randint(-60, 60)},opacity:0.95,scale:1,duration:{du:.2f},ease:"power1.out"}},{dly:.2f});')
    emb_js.append(f'tl.to("#oemb{k}",{{opacity:0,duration:0.3,ease:"power1.in"}},{round(dly + du + 0.01, 2)});')
open_html = f'''<section id="open" class="clip" data-start="0" data-duration="{OPEN_END}" data-track-index="5">
        <div id="o-stage">
          <div id="o-bg"></div><div id="o-glow"></div>
          {chr(10).join(emb_html)}
          <div id="o-comet"></div>
          <div id="o-ring"></div>
          {chr(10).join(rays_html)}
          <div id="o-word"><img src="assets/word.png" alt="" /></div>
          <div id="o-flash"></div>
        </div>
      </section>
      <img id="o-icon" src="assets/mark.png" alt="" />'''
# The red intro plays "inside the phone": wordmark closes (WR0), the red stage shrinks into the phone screen (SH0..FLY0),
# then the logo flies up to the top-right while the stage dissolves into the app and the camera zooms in.
WR0 = 1.8                       # wordmark retracts, symbol returns to the centre
SH0, SH_D = 2.2, 0.9            # stage -> phone screen
FLY0, FLY1 = SH0 + SH_D, SH0 + SH_D + 0.75   # logo flies to top-right
CV0, CV1 = FLY0, FLY0 + 0.6                   # stage dissolves
PH_CY = VT + VH / 2
K_SH = round(max(VW / W, VH / H) * 1.005, 4)  # stage scale so it covers the phone screen
ST_DY = round(PH_CY - H / 2, 1)
CLIP_END = f'inset({VT}px {W - VL - VW}px {H - VT - VH}px {VL}px round 64px)'
from PIL import Image as _Im
MKW0, MKH0 = _Im.open(f'{D}/hf/assets/mark.png').size
WDW0, WDH0 = _Im.open(f'{D}/hf/assets/word.png').size
WORD_W, WORD_H = round(WDW0 * LS), round(WDH0 * LS)
MARK_L = round((W - MARK_W) / 2)
LOCK_L = round((W - (MARK_W + WORD_W)) / 2)
LOCK_SHIFT = LOCK_L - MARK_L          # symbol slides left by this much while the wordmark opens
WORD_L = LOCK_L + MARK_W
MARK_T = round(LOCK_CY - MARK_W * MKH0 / MKW0 / 2)
fx = round(IC_L + IC_W / 2 - (MARK_L + MARK_W / 2), 1)
fy = round(IC_T + IC_W * MKH0 / MKW0 / 2 - (MARK_T + MARK_W * MKH0 / MKW0 / 2), 1)
fs = round(IC_W / MARK_W, 4)
CY_NAT = MARK_T + MARK_W * MKH0 / MKW0 / 2
IC_DY = round(PH_CY + (CY_NAT - H / 2) * K_SH - CY_NAT, 1)   # symbol centre -> where it sits inside the shrunk stage
audio_html.append(f'<audio id="sfx-whoosh" src="assets/sfx_whoosh.mp3" data-start="{round(FL - 0.5, 2)}" data-duration="0.5" data-track-index="13" data-volume="0.7"></audio>')
audio_html.append(f'<audio id="sfx-logo" src="assets/sfx_logo.mp3" data-start="{round(FL - 0.45, 2)}" data-duration="2.48" data-track-index="11" data-volume="0.55"></audio>')
if BGM_VOL > 0 and os.path.exists(f'{D}/hf/assets/bgm.mp3'):
    # fit the music to any video length: loop the bundled track if the video is longer, trim if shorter, fade in and out
    BGM_START = round(FL - 0.05, 2)
    BGM_LEN = round(END - BGM_START - 0.1, 2)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-i', f'{D}/hf/assets/bgm.mp3', '-t', str(BGM_LEN),
                    '-af', f'afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.0, BGM_LEN - 2.7):.2f}:d=2.7',
                    '-c:a', 'libmp3lame', '-b:a', '160k', f'{D}/hf/assets/bgm_fit.mp3'], check=True)
    audio_html.append(f'<audio id="bgm" src="assets/bgm_fit.mp3" data-start="{BGM_START}" data-duration="{BGM_LEN}" data-track-index="12" data-volume="{BGM_VOL}"></audio>')
audio_html.append(f'<audio id="sfx-fly2" src="assets/sfx_fly.mp3" data-start="{LG_FLY0:.2f}" data-duration="0.6" data-track-index="15" data-volume="0.5"></audio>')
audio_html.append(f'<audio id="sfx-logo2" src="assets/sfx_logo.mp3" data-start="{LG_WRD0:.2f}" data-duration="2.48" data-track-index="16" data-volume="0.35"></audio>')
audio_html.append(f'<audio id="sfx-fly" src="assets/sfx_fly.mp3" data-start="{FLY0:.2f}" data-duration="0.6" data-track-index="14" data-volume="0.4"></audio>')
open_js = chr(10).join([
    'tl.set("#brand",{opacity:0},0);',
    'tl.set("#o-comet",{rotation:125.6,transformOrigin:"50% 50%"},0);',
    f'tl.fromTo("#o-comet",{{x:0,y:0,opacity:0}},{{x:-330,y:460,opacity:1,duration:{FL - 0.08:.2f},ease:"power2.in"}},0.08);',
    f'tl.to("#o-comet",{{opacity:0,duration:0.06}},{FL:.2f});',
    f'tl.fromTo("#o-glow",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.9,ease:"power2.out"}},{FL});',
    f'tl.to("#o-glow",{{opacity:0.55,scale:1.08,duration:0.9,ease:"sine.inOut"}},{FL + 0.9});',
    f'tl.fromTo("#o-flash",{{opacity:0}},{{opacity:0.75,duration:0.06,ease:"power1.out"}},{FL});',
    f'tl.to("#o-flash",{{opacity:0,duration:0.45,ease:"power2.out"}},{FL + 0.06});',
    f'tl.fromTo("#o-ring",{{opacity:0.9,scale:0.5}},{{opacity:0,scale:2.8,duration:0.7,ease:"power2.out",immediateRender:false}},{FL});',
    f'tl.fromTo("#o-icon",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:0.4,ease:"power3.out"}},{FL});',
    f'tl.to("#o-icon",{{x:{LOCK_SHIFT},duration:0.8,ease:"power3.inOut"}},{FL + 0.35});',
    f'tl.fromTo("#o-word",{{width:0}},{{width:{WORD_W},duration:0.8,ease:"power3.inOut"}},{FL + 0.35});',
    f'tl.to("#o-word",{{width:0,duration:0.5,ease:"power3.inOut"}},{WR0});',
    f'tl.to("#o-icon",{{x:0,duration:0.5,ease:"power3.inOut"}},{WR0});',
    'tl.set("#open",{clipPath:"inset(0px 0px 0px 0px round 0px)"},0);',
    f'tl.to("#open",{{clipPath:"{CLIP_END}",duration:{SH_D},ease:"power3.inOut"}},{SH0});',
    f'tl.to("#o-stage",{{scale:{K_SH},y:{ST_DY},duration:{SH_D},ease:"power3.inOut"}},{SH0});',
    f'tl.to("#o-icon",{{y:{IC_DY},scale:{K_SH},duration:{SH_D},ease:"power3.inOut"}},{SH0});',
    f'tl.to("#o-icon",{{x:{fx},y:{fy},scale:{fs},duration:{FLY1 - FLY0:.2f},ease:"power3.inOut"}},{FLY0});',
    f'tl.to("#o-stage",{{opacity:0,duration:{CV1 - CV0:.2f},ease:"sine.inOut"}},{CV0});',
    f'tl.to("#o-icon",{{opacity:0,duration:0.4,ease:"power1.inOut"}},{FLY1 - 0.35});',
    f'tl.to("#brand",{{opacity:1,duration:0.4,ease:"power1.inOut"}},{FLY1 - 0.35});',
    f'tl.to("#master,#bezel,#cutlayer",{{x:{init["x"]},y:{init["y"]},scale:{init["s"]},duration:0.95,ease:"power2.inOut"}},{FLY0});',
] + rays_js + emb_js)

# Problem fly-in is optional. This video opens on the signed-in guide instead.
cut_html, cut_js = [], []
if 'list' in seg and '01_problem' in vo_by_id:
    KS = VW / 1206.0
    cutj = json.load(open(f'{D}/hf/assets/cut/cut.json'))
    cut_html.append('<div id="cl-lclip" class="clip-c"><img id="cl-lb" class="cb" src="assets/cut/list_back.png" /><img id="cl-lf" class="cb" src="assets/cut/list_full.png" style="display:none" /></div>')
    for k, (x0, y0, x1, y1) in cutj['rows'].items():
        cut_html.append(f'<img id="cl-r{k}" class="cp" src="assets/cut/row{k}.png" style="left:{x0 * KS:.1f}px;top:{y0 * KS:.1f}px;width:{(x1 - x0) * KS:.1f}px;height:{(y1 - y0) * KS:.1f}px;" />')
    t_l0 = seg['list']['start']
    t_e0 = round(wt('01_problem', 'until') - 0.15, 3)
    STEP, FLY = 0.2, 0.85
    audio_n = 20
    for j, k in enumerate(cutj['rows']):
        d_ = 1 if j % 2 == 0 else -1
        up = -30 if j % 2 == 0 else 30
        rot = d_ * (10 + 2 * j)
        t = round(t_e0 + STEP * j, 3)
        cut_js.append(f'tl.set("#cl-r{k}",{{display:"block",x:{d_ * 1150},y:{up},rotation:{rot},scale:1.38,boxShadow:"0 14px 44px rgba(0,0,0,.42)",borderRadius:22}},0);')
        cut_js.append(f'tl.to("#cl-r{k}",{{x:0,y:0,rotation:0,scale:1,boxShadow:"0 0px 0px rgba(0,0,0,0)",borderRadius:0,duration:{FLY},ease:"power3.out"}},{t});')
        audio_html.append(f'<audio id="cutsfx-{audio_n}" src="assets/sfx_notif.mp3" data-start="{t + 0.35:.2f}" data-duration="0.45" data-track-index="{audio_n}" data-volume="0.16"></audio>')
        audio_n += 1
    t_ready = round(t_e0 + STEP * (len(cutj['rows']) - 1) + FLY + 0.05, 3)
    cut_js.append(f'tl.set("#cl-lclip",{{display:"block"}},{t_l0:.3f});')
    cut_js.append(f'tl.set("#cl-lf",{{display:"block"}},{t_ready});')
    cut_js.append('tl.set("' + ','.join(f'#cl-r{k}' for k in cutj['rows']) + f'",{{display:"none"}},{t_ready});')
    t_tap = seg['tap']['start']
    t_land = round(t_tap + 0.40, 3)
    cut_js.append(f'tl.to("#cl-lb,#cl-lf",{{x:-{VW + 20},duration:0.45,ease:"power3.inOut"}},{t_land});')
    cut_js.append(f'tl.set("#cl-lclip",{{display:"none"}},{t_land + 0.5:.3f});')


# ---------- push demo: phone stays put, only the widget is magnified out of it + banners with sound ----------
PUSH_I = next(i for i, g in enumerate(GROUPS) if g[0] == 'push')
_st = group_final[PUSH_I]
PX0, PY0 = VL + _st['x'], VT + _st['y']            # phone screen top-left in the canvas (camera at rest, scale 1)
WZ_RECT = (0.064, 0.103, 0.870, 0.188)             # widget bounds on the phone screen (audited)
SRC_W, SRC_H = 1206, 2622
cx_, cy_, cw_, ch_ = [round(WZ_RECT[0] * SRC_W + 3), round(WZ_RECT[1] * SRC_H + 3), round(WZ_RECT[2] * SRC_W - 6) // 2 * 2, round(WZ_RECT[3] * SRC_H - 6) // 2 * 2]
t_p0, d_p = seg['push']['start'], seg['push']['dur']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t_p0), '-t', str(d_p), '-i', f'{D}/hf/assets/master.mp4',
                '-vf', f'crop={cw_}:{ch_}:{cx_}:{cy_},scale={cw_}:{ch_}', '-r', '60', '-an', '-c:v', 'libx264', '-crf', '14',
                '-preset', 'fast', '-g', '30', '-pix_fmt', 'yuv420p', f'{D}/hf/assets/push_widget.mp4'], check=True)
WZ_SC = 1.7
WZW = round(WZ_RECT[2] * VW * WZ_SC)
WZH = round(WZW * ch_ / cw_)
WZL = round(540 - WZW / 2)
WZT = round(975 - WZH / 2)
UPD = [round(t_p0 + 0.734, 3), round(t_p0 + 2.564, 3), round(t_p0 + 4.464, 3)]                        # source: frame-diff of the widget region in master.mp4
PUSH_MSGS = [('Emma Wilson', 'Any update? I still cannot see the payment.'),
             ('Sarah Mitchell', 'I just emailed the bank receipt as well.'),
             ('Emma Wilson', 'It has been two days. Please help.')]
BAN_LEAD, BAN_HOLD = 0.30, 0.85
t_in_ = round(t_p0 + 0.22, 3)
t_out_ = round(t_p0 + d_p - 0.40, 3)
wz_html = (
    f'<div id="wzdim" style="position:absolute;z-index:4;left:{PX0:.1f}px;top:{PY0:.1f}px;width:{VW}px;height:{VH}px;border-radius:64px;background:rgba(5,6,10,.62);opacity:0"></div>\n      '
    f'<video id="wzv" class="clip" src="assets/push_widget.mp4" data-start="{t_p0}" data-duration="{d_p}" data-track-index="40" muted playsinline '
    f'style="position:absolute;z-index:6;left:{WZL}px;top:{WZT}px;width:{WZW}px;height:{WZH}px;border-radius:68px;object-fit:cover;opacity:0;'
    f'box-shadow:0 50px 140px rgba(0,0,0,.7),0 0 0 3px rgba(255,255,255,.7)"></video>\n      ')
wz_js = [
    f'tl.fromTo("#wzdim",{{opacity:0}},{{opacity:1,duration:0.4,ease:"power1.out",immediateRender:false}},{t_in_});',
    f'tl.fromTo("#wzv",{{opacity:0,scale:{round(1 / WZ_SC, 3)},y:-160,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,y:0,duration:0.5,ease:"power3.out",immediateRender:false}},{t_in_});',
    f'tl.to("#wzv",{{opacity:0,scale:0.9,duration:0.35,ease:"power2.in"}},{t_out_});',
    f'tl.to("#wzdim",{{opacity:0,duration:0.35,ease:"power1.in"}},{t_out_});',
]
for k, (nm_, msg_) in enumerate(PUSH_MSGS):
    tb = round(UPD[k] - BAN_LEAD, 3)
    wz_html += (
        f'<div id="wzb-{k}" style="position:absolute;z-index:7;left:{PX0 + 20:.1f}px;top:{PY0 + 92:.1f}px;width:{VW - 40}px;padding:18px 22px;border-radius:40px;'
        f'background:rgba(244,244,247,.95);box-shadow:0 18px 50px rgba(0,0,0,.5);display:flex;gap:18px;align-items:center;opacity:0">'
        f'<div style="flex:none;width:68px;height:68px;border-radius:16px;background:#FF0038;display:flex;align-items:center;justify-content:center"><img src="assets/mark.png" style="width:42px;height:auto" alt="" /></div>'
        f'<div style="flex:1;min-width:0;color:#111;text-align:left"><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700"><span>{html.escape(nm_)}</span><span style="font-weight:500;color:#8A8A93;font-size:23px">now</span></div>'
        f'<div style="margin-top:2px;font-size:25px;line-height:1.2;font-weight:500;color:#333">{html.escape(msg_)}</div></div></div>\n      ')
    wz_js.append(f'tl.fromTo("#wzb-{k}",{{y:-150,opacity:0,scale:0.96}},{{y:0,opacity:1,scale:1,duration:0.45,ease:"back.out(1.5)",immediateRender:false}},{tb});')
    wz_js.append(f'tl.to("#wzb-{k}",{{y:-150,opacity:0,duration:0.35,ease:"power2.in"}},{round(tb + 0.45 + BAN_HOLD, 3)});')
    wz_js.append(f'tl.to("#wzv",{{scale:1.04,duration:0.16,yoyo:true,repeat:1,ease:"power2.out"}},{UPD[k]});')
    audio_html.append(f'<audio id="sfx-push-{k}" src="assets/sfx_notif.mp3" data-start="{tb}" data-duration="0.45" data-track-index="{70 + k}" data-volume="0.7"></audio>')

# ---------- outro: back on Home, the widget is pulled out of the phone and becomes the end card ----------
HB_I = next(i for i, g in enumerate(GROUPS) if g[0] == 'home_back')
_hs = group_final[HB_I]
HX0, HY0 = VL + _hs['x'], VT + _hs['y']            # phone screen top-left (camera at rest, scale 1)
t_h0, d_h = seg['home_back']['start'], seg['home_back']['dur']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(round(t_h0 + 0.5, 3)), '-i', f'{D}/hf/assets/master.mp4', '-frames:v', '1',
                '-vf', f'crop={cw_}:{ch_}:{cx_}:{cy_}', f'{D}/hf/assets/widget_out.png'], check=True)
OW = round(WZ_RECT[2] * VW)                        # widget width on the phone (canvas px)
OH = round(OW * ch_ / cw_)
OL, OT = HX0 + WZ_RECT[0] * VW, HY0 + WZ_RECT[1] * VH
EW_W, EW_TOP = 900, 740                            # end-card widget (#ew)
EW_SC = EW_W / OW
t_land = round(e0 + 0.05, 3)
t_lift = round(max(t_h0 + 0.3, t_land - 1.0), 3)
FLY_D = round(t_land - t_lift, 3)
tx_ = 540 - (OL + OW / 2)
ty_ = (EW_TOP + OH * EW_SC / 2 + 8) - (OT + OH / 2)
wo_html = (
    f'<div id="wodim" style="position:absolute;z-index:4;left:{HX0:.1f}px;top:{HY0:.1f}px;width:{VW}px;height:{VH}px;border-radius:64px;background:rgba(5,6,10,.62);opacity:0"></div>\n      '
    f'<img id="wout" src="assets/widget_out.png" alt="" style="position:absolute;z-index:12;left:{OL:.1f}px;top:{OT:.1f}px;width:{OW}px;height:{OH}px;border-radius:46px;opacity:0;'
    f'box-shadow:0 20px 60px rgba(0,0,0,.35)" />\n      ')
wo_js = [
    f'tl.fromTo("#wodim",{{opacity:0}},{{opacity:1,duration:0.45,ease:"power1.out",immediateRender:false}},{t_lift});',
    f'tl.set("#wout",{{opacity:1}},{t_lift});',
    f'tl.to("#wout",{{x:{tx_:.1f},y:{ty_:.1f},scale:{EW_SC:.4f},rotation:-1.6,transformOrigin:"50% 50%",boxShadow:"0 50px 140px rgba(0,0,0,.55)",duration:{FLY_D},ease:"power3.inOut"}},{t_lift});',
    f'tl.to("#wout",{{opacity:0,duration:0.3,ease:"power1.in"}},{round(t_land - 0.05, 3)});',
    'tl.set("#ew",{opacity:0},0);',
    f'tl.to("#ew",{{opacity:1,duration:0.3,ease:"power1.out"}},{round(t_land - 0.05, 3)});',
]

e1 = END
nl = '\n      '

if False:
    splash_init = (
        'window.__hfLottie = window.__hfLottie || [];\n'
        '      window.__hfLottie.push(lottie.loadAnimation({ container: document.getElementById("splash"), renderer: "svg", loop: false, autoplay: false,\n'
        '        rendererSettings: { preserveAspectRatio: "xMidYMid slice" }, animationData: ' + splash_json + ' }));')
else:
    splash_init = ''
if HAS_SPLASH:
    EW_ROWS = [
        ('e', 'EW', 'Emma Wilson', '#9005', 'It has been two days. Please help.', '16:40', '#E4ECFF', '#4A6BD6', [3, 4, 5]),
        ('s', 'SM', 'Sarah Mitchell', '#9001', 'I emailed the bank receipt as well.', '16:40', '#E9E9EC', '#6B6B73', [2, 3]),
        ('d', 'DC', 'Daniel Cooper', '#9002', 'Is it still pending on your side?', '15:58', '#FFE2BD', '#B8691A', [1]),
    ]
    def _stk(prefix, vals):
        return '<span class="stk">' + ''.join(f'<i id="{prefix}{v}" style="opacity:{1 if k == 0 else 0}">{v}</i>' for k, v in enumerate(vals)) + '</span>'
    rows_html = ''
    for k, (key, ini, nm, idn, prev, tm, bgc, fgc, vals) in enumerate(EW_ROWS):
        rows_html += (f'<div class="ewrow" id="ewrow-{k}"><div class="ewav" style="background:{bgc};color:{fgc}">{ini}</div>'
                      f'<div class="ewmid"><div class="ewnm">{nm} <span>{idn}</span></div><div class="ewpv">{prev}</div></div>'
                      f'<div class="ewrt"><div class="ewtm">{tm}</div><div class="ewbd" id="ewbd-{key}">{_stk("eb" + key + "-", vals)}</div></div></div>')
    end_card_inner = (
        '<div id="end-content">'
        '<div id="et-k">HOME WIDGET</div>'
        '<div id="et-h"><div id="et1">Every unread chat.</div><div id="et2">One glance.</div></div>'
        '<div id="ew"><div id="ewi">'
        '<div class="ewhead"><div class="ewtt">SuitesChat</div><div class="ewst"><span class="stk">'
        + ''.join(f'<i id="eh{v}" style="opacity:{1 if v == 6 else 0}">{v}</i>' for v in (6, 7, 8, 9))
        + ' </span> unread messages</div></div>' + rows_html + '</div></div>'
        '<div id="et-cta"><div class="pill" id="et-pill">Add it to your Home Screen</div></div>'
        '</div>')
    W0 = round(e0 + 0.25, 3)
    pulse = lambda sel, t: f'tl.fromTo("{sel}",{{scale:1}},{{scale:1.32,duration:0.14,ease:"power2.out",yoyo:true,repeat:1,immediateRender:false}},{t});'
    def _swap(a, b, t):
        return f'tl.set("{a}",{{opacity:0}},{t});\n      tl.set("{b}",{{opacity:1}},{t});'
    pt = [round(W0 + 1.25, 3), round(W0 + 1.65, 3), round(W0 + 2.05, 3)]   # Emma 3->4, Sarah 2->3, Emma 4->5
    end_card_js = '\n      '.join([
        f'tl.from("#et-k",{{y:20,opacity:0,duration:0.4,ease:"power3.out"}},{W0});',
        f'tl.from("#et1",{{y:36,opacity:0,duration:0.5,ease:"power3.out"}},{round(W0 + 0.05, 3)});',
        f'tl.from("#et2",{{y:36,opacity:0,duration:0.5,ease:"power3.out"}},{round(W0 + 0.2, 3)});',
        f'tl.to("#et2",{{color:"#FFC857",duration:0.25,ease:"power1.out"}},{round(W0 + 0.3, 3)});',
        f'tl.to("#ew",{{y:-18,rotate:0.8,duration:{round(t_fill0 - W0 - 1.0, 3)},ease:"none"}},{round(W0 + 0.95, 3)});',
        _swap('#eh6', '#eh7', pt[0]), _swap('#eb' + 'e-3', '#ebe-4', pt[0]), pulse('#ewbd-e', pt[0]),
        _swap('#eh7', '#eh8', pt[1]), _swap('#ebs-2', '#ebs-3', pt[1]), pulse('#ewbd-s', pt[1]),
        _swap('#eh8', '#eh9', pt[2]), _swap('#ebe-4', '#ebe-5', pt[2]), pulse('#ewbd-e', pt[2]),
        f'tl.from("#et-pill",{{y:30,opacity:0,scale:0.92,duration:0.5,ease:"back.out(1.6)"}},{round(W0 + 1.6, 3)});',
        f'tl.to("#end-content",{{opacity:0,y:-30,scale:0.97,duration:0.4,ease:"power2.in"}},{t_fill0});',
    ])
else:  # simple outro for a custom brand: the flood is followed by the logo lockup (white symbol + wordmark)
    end_card_inner = (f'<div id="end-logo" style="position:absolute;z-index:2;left:{LOCK_L}px;top:{MARK_T}px;display:flex;align-items:center;opacity:0;">'
                      f'<img src="assets/mark.png" style="width:{MARK_W}px;height:auto" alt="" />'
                      f'<img src="assets/word.png" style="width:{WORD_W}px;height:{WORD_H}px;max-width:none" alt="" /></div>')
    end_card_js = (f'tl.fromTo("#end-logo",{{opacity:0,scale:0.86,y:30,transformOrigin:"50% 50%"}},'
                   f'{{opacity:1,scale:1,y:0,duration:0.7,ease:"power3.out",immediateRender:false}},{round(t_fill1 - 0.05, 3)});')
html_doc = f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.12.2/lottie.min.js"></script>
    <style>
      @font-face {{ font-family:"AppInter"; src:url("assets/fonts/Inter-400-20.ttf") format("truetype"); font-weight:300 450; }}
      @font-face {{ font-family:"AppInter"; src:url("assets/fonts/Inter-500-24.ttf") format("truetype"); font-weight:451 550; }}
      @font-face {{ font-family:"AppInter"; src:url("assets/fonts/Inter-600-20.ttf") format("truetype"); font-weight:551 900; }}
      :root {{ --ground:{C_DARK}; --ink:#FFFFFF; --muted:#9AA6C4; --blue:#4096FF; --red:#FF0033;
        --font: "AppInter", -apple-system, sans-serif;
        --mono: "AppInter", -apple-system, sans-serif; }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ground); }}
      #root {{ position:relative; width:{W}px; height:{H}px; overflow:hidden; font-family:var(--font); color:var(--ink); }}
      .fill {{ position:absolute; inset:0; }}
      #bg {{ background:radial-gradient(1100px 1100px at 25% 22%, {C_LIGHT}, {C_MAIN} 52%, {C_DARK} 100%); }}
      #glow {{ display:none; }}
      #master {{ position:absolute; z-index:1; left:{VL}px; top:{VT}px; width:{VW}px; height:{VH}px; border-radius:64px; object-fit:cover; }}
      #bezel {{ position:absolute; z-index:2; left:{VL}px; top:{VT}px; width:{VW}px; height:{VH}px; border-radius:64px; pointer-events:none;
        box-shadow:0 0 0 15px #0A0A0C, 0 0 0 17px #4A4B52, 0 0 0 19px #1B1C20, 0 40px 120px rgba(0,0,0,.6); }}
      #bezel::before {{ content:""; position:absolute; left:-23px; top:150px; width:5px; height:56px; border-radius:3px 0 0 3px; background:#3A3B42;
        box-shadow:0 84px 0 #3A3B42, 0 160px 0 #3A3B42; }}
      #bezel::after {{ content:""; position:absolute; right:-23px; top:260px; width:5px; height:130px; border-radius:0 3px 3px 0; background:#3A3B42; }}
      #open {{ position:absolute; inset:0; z-index:8; overflow:hidden; }}
      #o-stage {{ position:absolute; inset:0; }}
      #o-bg {{ position:absolute; inset:0; background:radial-gradient(1100px 1100px at 25% 22%, {C_LIGHT}, {C_MAIN} 52%, {C_DARK} 100%); }}
      #o-feather {{ position:absolute; left:0; top:{H}px; width:{W}px; height:800px; background:linear-gradient(to bottom, {C_DARK} 0%, rgba(190,0,40,.82) 18%, rgba(130,0,30,.5) 45%, rgba(60,0,18,.2) 75%, rgba(5,6,10,0) 100%); }}
      #o-glow {{ position:absolute; left:{W//2-700}px; top:{940-700}px; width:1400px; height:1400px; border-radius:50%; background:radial-gradient(circle, rgba(255,255,255,.34), rgba(255,255,255,.08) 42%, transparent 68%); }}
      #o-comet {{ position:absolute; left:930px; top:420px; width:170px; height:6px; margin:-3px 0 0 -85px; border-radius:6px; background:linear-gradient(to right, rgba(255,255,255,0), rgba(255,255,255,.8) 70%, #fff 100%); box-shadow:0 0 28px 8px rgba(255,255,255,.55); opacity:0; }}
      #o-ring {{ position:absolute; left:{W//2-110}px; top:{940-110}px; width:220px; height:220px; border-radius:50%; border:3px solid rgba(255,255,255,.9); opacity:0; }}
      .oray {{ position:absolute; left:{W//2}px; top:938px; height:4px; border-radius:4px; background:linear-gradient(to right, rgba(255,255,255,0), #fff 60%); box-shadow:0 0 14px rgba(255,255,255,.7); opacity:0; }}
      .oemb {{ position:absolute; border-radius:50%; background:radial-gradient(circle, #fff, rgba(255,255,255,.55) 55%, rgba(255,255,255,0)); box-shadow:0 0 16px 3px rgba(255,255,255,.45); opacity:0; }}
      #o-icon {{ position:absolute; z-index:13; left:{MARK_L}px; top:{MARK_T}px; width:{MARK_W}px; height:auto; opacity:0; filter:drop-shadow(0 0 40px rgba(255,255,255,.30)); }}
      #o-word {{ position:absolute; left:{WORD_L}px; top:{MARK_T}px; width:0; height:{WORD_H}px; overflow:hidden; }}
      #o-word img {{ display:block; width:{WORD_W}px; height:{WORD_H}px; max-width:none; }}
      #o-flash {{ position:absolute; inset:0; background:radial-gradient(circle at 50% 49%, #fff 0, #FFE3E8 30%, rgba(255,150,170,.45) 62%, rgba({C_RGB},0) 82%); opacity:0; }}
      #cutlayer {{ position:absolute; z-index:2; left:{VL}px; top:{VT}px; width:{VW}px; height:{VH}px; pointer-events:none; }}
      #cutlayer .clip-c {{ position:absolute; left:0; top:0; width:{VW}px; height:{VH}px; overflow:hidden; border-radius:64px; display:none; }}
      #cutlayer .cb {{ position:absolute; left:0; top:0; width:{VW}px; height:{VH}px; }}
      #cutlayer .cp {{ position:absolute; display:none; border-radius:0; }}
      .spot {{ position:absolute; z-index:3; border:4px solid #fff; border-radius:30px; }}
      .brand {{ position:absolute; z-index:13; left:{IC_L}px; top:{IC_T}px; width:{IC_W}px; height:auto; filter:drop-shadow(0 4px 14px rgba(0,0,0,.45)); }}
      #end-fill {{ position:absolute; z-index:0; left:{W // 2 - 1600}px; top:{960 - 1600}px; width:3200px; height:3200px; border-radius:50%; background:{C_MAIN}; }}
      #e-word {{ position:absolute; z-index:13; left:{WORD_L}px; top:{MARK_T}px; width:0; height:{WORD_H}px; overflow:hidden; opacity:0; }}
      #e-word img {{ display:block; width:{WORD_W}px; height:{WORD_H}px; max-width:none; }}
      #e-glow {{ position:absolute; z-index:9; left:{W//2-600}px; top:{LOCK_CY-600}px; width:1200px; height:1200px; border-radius:50%; opacity:0; pointer-events:none;
        background:radial-gradient(circle, rgba(255,255,255,.22), rgba(255,255,255,.06) 45%, transparent 70%); }}
      #end-fill {{ display:none; }}
      #splash {{ position:absolute; z-index:9; left:0; top:0; width:{W}px; height:{H}px; pointer-events:none; }}
      .tap {{ position:absolute; z-index:4; width:{SZ}px; height:{SZ}px; border-radius:50%; opacity:0;
        background:radial-gradient(circle, rgba(255,255,255,.62), rgba(220,228,255,.34) 70%); border:3px solid rgba(255,255,255,.98);
        box-shadow:0 6px 24px rgba(0,0,0,.4); }}
      .holdw {{ position:absolute; z-index:4; opacity:0; }}
      .holdw svg {{ position:absolute; left:0; top:0; }}
      .holddot {{ position:absolute; left:50%; top:50%; width:{SZ}px; height:{SZ}px; margin:-{SZ // 2}px 0 0 -{SZ // 2}px; border-radius:50%;
        background:radial-gradient(circle, rgba(255,255,255,.62), rgba(220,228,255,.34) 70%); border:3px solid rgba(255,255,255,.98); box-shadow:0 6px 24px rgba(0,0,0,.4); }}
      .ring {{ position:absolute; z-index:4; width:{SZ}px; height:{SZ}px; border-radius:50%; opacity:0; border:4px solid rgba(255,255,255,.9); }}
      #scrim {{ position:absolute; left:0; top:0; width:{W}px; height:340px; z-index:5; opacity:0; background:linear-gradient(to bottom, rgba(196,0,42,.98) 0, rgba(196,0,42,.96) 236px, rgba(196,0,42,0) 340px); }}
      .cap {{ z-index:6; position:absolute; left:{IC_PAD}px; top:{CAP_TOP}px; width:{930 - IC_PAD - 40}px; height:200px; }}
      .kick {{ font-size:22px; font-weight:600; letter-spacing:.16em; margin-bottom:14px; }}
      .txt {{ font-size:54px; line-height:1.1; font-weight:600; letter-spacing:-.02em; }}
      .badge {{ z-index:7; position:absolute; right:84px; top:470px; padding:14px 30px; border-radius:999px; background:#FFC857; color:#1A1405;
        font-size:44px; font-weight:800; letter-spacing:-.01em; box-shadow:0 12px 40px rgba(0,0,0,.4); }}
      .sub {{ z-index:10; position:absolute; left:0; top:1660px; width:{W}px; height:150px; display:flex; align-items:center; justify-content:center; }}
      .pill {{ display:block; max-width:960px; padding:20px 40px 24px; border-radius:40px; background:rgba(8,12,26,.84); text-align:center;
        font-size:66px; line-height:1.1; font-weight:800; letter-spacing:-.01em; white-space:nowrap;
        box-shadow:0 14px 50px rgba(0,0,0,.45), 0 0 0 2px rgba(255,255,255,.08); }}
      .w {{ display:inline-block; margin:0 .13em; color:rgba(255,255,255,.5); }}
      .card {{ z-index:8; position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 90px; }}
      .card .bgf {{ position:absolute; inset:0; z-index:0; }}
      .slash {{ position:relative; z-index:1; width:260px; height:260px; border-radius:72px; display:flex; align-items:center; justify-content:center;
        background:linear-gradient(145deg,{C_SOFT},{C_MAIN}); font-size:190px; font-weight:800; line-height:1; box-shadow:0 30px 90px rgba({C_RGB},.5); }}
      .card h1 {{ position:relative; z-index:1; margin-top:70px; font-size:92px; line-height:1.04; font-weight:800; letter-spacing:-.03em; }}
      .card p {{ position:relative; z-index:1; margin-top:30px; font-size:44px; line-height:1.25; font-weight:500; color:var(--muted); }}
      .card .k {{ position:relative; z-index:1; font-size:28px; letter-spacing:.2em; font-weight:700; margin-bottom:48px; color:{C_KICK}; }}

      #end-content {{ position:absolute; inset:0; z-index:2; }}
      #et-k {{ position:absolute; left:0; width:{W}px; top:250px; text-align:center; font-size:30px; font-weight:700; letter-spacing:.2em; color:#FFFFFF; }}
      #et-h {{ position:absolute; left:0; width:{W}px; top:310px; text-align:center; font-size:92px; line-height:1.06; font-weight:800; letter-spacing:-.03em; color:#fff; }}
      #ew {{ position:absolute; left:90px; top:740px; width:900px; }}
      #ewi {{ width:900px; padding:44px 40px 34px; border-radius:64px; background:#F6F6F8; color:#111; text-align:left; transform:rotate(-1.6deg);
        box-shadow:0 50px 140px rgba(0,0,0,.65), 0 0 0 2px rgba(255,255,255,.10); }}
      .ewhead {{ padding:0 10px 22px; }}
      .ewtt {{ font-size:50px; font-weight:700; letter-spacing:-.01em; }}
      .ewst {{ margin-top:4px; font-size:34px; font-weight:500; color:#8A8A93; }}
      .stk {{ display:inline-grid; }}
      .stk i {{ grid-area:1/1; font-style:normal; text-align:center; }}
      .ewrow {{ display:flex; align-items:center; gap:26px; padding:24px 10px; border-top:2px solid rgba(0,0,0,.07); }}
      .ewav {{ flex:none; width:104px; height:104px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:40px; font-weight:600; }}
      .ewmid {{ flex:1; min-width:0; }}
      .ewnm {{ font-size:42px; font-weight:700; letter-spacing:-.01em; white-space:nowrap; }}
      .ewnm span {{ font-size:32px; font-weight:500; color:#8A8A93; margin-left:6px; }}
      .ewpv {{ margin-top:6px; font-size:31px; font-weight:500; color:#80808A; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
      .ewrt {{ flex:none; display:flex; flex-direction:column; align-items:flex-end; gap:12px; }}
      .ewtm {{ font-size:32px; font-weight:500; color:#8A8A93; }}
      .ewbd {{ min-width:52px; height:52px; padding:0 8px; border-radius:26px; background:#E5341D; color:#fff; font-size:32px; font-weight:700; display:flex; align-items:center; justify-content:center; }}
      #et-cta {{ position:absolute; left:0; top:1660px; width:{W}px; height:150px; display:flex; align-items:center; justify-content:center; }}
      .xcard {{ z-index:8; position:absolute; left:40px; top:1150px; width:1000px; height:490px; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:20px 36px; text-align:center; border-radius:44px; box-shadow:0 24px 90px rgba(0,0,0,.55); }}
      .xbg {{ position:absolute; inset:0; z-index:0; border-radius:44px; border:2px solid rgba(109,179,255,.30); background:linear-gradient(180deg, rgba(16,26,52,.98), rgba(9,14,30,.98)); }}
      .xcard > *:not(.xbg) {{ position:relative; z-index:1; }}
      .xk {{ font-size:26px; font-weight:700; letter-spacing:.2em; color:#FFFFFF; margin-bottom:20px; }}
      .tok {{ font-family:var(--mono); font-size:50px; font-weight:700; white-space:nowrap; padding:20px 30px; border-radius:28px;
        background:rgba(255,255,255,.06); border:2px solid rgba(255,255,255,.12); }}
      .p {{ display:inline-block; }}
      .br {{ color:#9AA6C4; }} .co {{ color:#6DB3FF; }} .dt {{ color:#fff; }} .fi {{ color:#FFC857; }}
      .rows {{ margin-top:20px; display:flex; flex-direction:column; gap:10px; align-items:stretch; width:880px; }}
      .row {{ display:flex; align-items:center; gap:22px; padding:10px 24px; border-radius:22px; background:rgba(255,255,255,.05); text-align:left; }}
      .tag {{ font-family:var(--mono); font-size:30px; font-weight:700; min-width:220px; }}
      .rt {{ font-size:34px; font-weight:600; color:#E6ECFF; }}
      .arrow {{ margin-top:10px; font-size:46px; line-height:1; color:#6DB3FF; font-weight:800; }}
      .bubble {{ margin-top:14px; padding:18px 32px; border-radius:32px 32px 32px 10px; background:#D6ECFD; color:#0B1A33; font-size:38px; font-weight:600; line-height:1.2; }}
      .bubble b {{ display:inline-block; color:#0B3B8C; font-weight:800; }}
      .small {{ margin-top:16px; margin-bottom:6px; font-size:26px; color:#9AA6C4; font-weight:600; letter-spacing:.04em; }}
      .vrow {{ display:flex; align-items:center; justify-content:center; gap:28px; }}
      .vtok {{ font-family:var(--mono); font-size:40px; font-weight:700; color:#FFC857; padding:18px 26px; border-radius:24px;
        background:rgba(255,255,255,.06); border:2px solid rgba(255,200,87,.45); }}
      .varrow {{ font-size:60px; line-height:1; color:#6DB3FF; font-weight:800; }}
      .vname {{ font-size:84px; line-height:1; font-weight:800; color:#5FE3A1; letter-spacing:-.02em; }}
      .xh {{ font-size:36px; font-weight:700; line-height:1.2; color:#fff; margin-bottom:18px; }}
      .grp {{ width:928px; text-align:left; margin-bottom:14px; }}
      .two {{ display:flex; gap:40px; width:928px; justify-content:flex-start; }}
      .two .grp {{ width:auto; }}
      .gl {{ font-size:22px; font-weight:700; letter-spacing:.16em; color:#9AA6C4; margin-bottom:10px; }}
      .chips {{ display:flex; flex-wrap:wrap; gap:10px; }}
      .chip {{ font-family:var(--mono); font-size:26px; font-weight:600; padding:8px 16px; border-radius:14px; color:#CFE6FF;
        background:rgba(64,150,255,.18); border:2px solid rgba(109,179,255,.45); }}
      .tipbar {{ margin-top:6px; padding:14px 34px; border-radius:999px; background:#FFC857; color:#1A1405; font-size:32px; font-weight:800; }}
      .ex {{ width:920px; margin-bottom:14px; padding:16px 28px 14px; border-radius:30px; background:rgba(255,255,255,.05); border:2px solid rgba(255,255,255,.10); }}
      .tpl {{ font-family:var(--mono); font-size:28px; font-weight:600; color:#CFE6FF; }}
      .arrow2 {{ margin:2px 0; font-size:34px; line-height:1; color:#6DB3FF; font-weight:800; }}
      .res {{ font-size:44px; font-weight:800; line-height:1.15; }}
      .okc {{ color:#5FE3A1; }}
      .gap {{ display:inline-block; min-width:80px; height:44px; vertical-align:middle; border-radius:10px; border:4px dashed rgba(255,255,255,.4); }}
      .badge2 {{ margin-top:10px; display:inline-block; padding:6px 22px; border-radius:999px; font-size:24px; font-weight:700; }}
      .okb {{ background:rgba(95,227,161,.18); color:#5FE3A1; }}
      .badb {{ background:rgba(255,77,106,.18); color:#FF8CA0; }}
      .foot {{ margin-top:2px; font-size:36px; font-weight:800; color:#FFC857; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="{W}" data-height="{H}">
      <div id="bg" class="fill"></div>
      <div id="glow"></div>

      <video id="master" class="clip" src="assets/master.mp4" data-start="0" data-duration="{TOTAL}" data-track-index="0" muted playsinline></video>

      <div id="bezel"></div>
      <div id="cutlayer">{chr(10).join(cut_html)}</div>

      {nl.join(spots)}
      {nl.join(taps_html)}
      {wz_html}
      {wo_html}
      <div id="scrim"></div>
      <img id="brand" class="brand" src="assets/mark.png" alt="SuitesChat" />
      {nl.join(caps)}
      {nl.join(badges)}
      {nl.join(xcards)}
      {nl.join(audio_html)}
      {nl.join(subs_html)}

      <div id="splash"></div>
      <div id="e-glow"></div>
      <div id="e-word"><img src="assets/word.png" alt="" /></div>
      {open_html}
      <section id="card-end" class="clip card" data-start="{e0}" data-duration="{round(e1 - e0, 3)}" data-track-index="5">
        <div class="bgf" id="card-end-bg" style="background:radial-gradient(1100px 1100px at 25% 22%, {C_LIGHT}, {C_MAIN} 52%, {C_DARK} 100%);"></div>
        <div id="end-fill"></div>
        {end_card_inner}
      </section>
    </div>
    <script>
      {splash_init}
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {nl.join(cam_js)}
      {nl.join(tw)}
      {nl.join(wz_js)}
      {nl.join(wo_js)}
      {open_js}
      {chr(10).join(cut_js)}
      tl.to("#glow",{{x:420,y:-300,duration:{END},ease:"none"}},0);
      tl.to("#brand",{{x:{-fx},y:{-fy},scale:{round(1 / fs, 4)},duration:{LG_FLY_D},ease:"power3.inOut"}},{LG_FLY0});
      tl.to("#brand",{{x:{round(-fx + LOCK_SHIFT, 1)},duration:{LG_WRD_D},ease:"power3.inOut"}},{LG_WRD0});
      tl.fromTo("#e-word",{{width:0,opacity:0}},{{width:{WORD_W},opacity:1,duration:{LG_WRD_D},ease:"power3.inOut"}},{LG_WRD0});
      tl.fromTo("#e-glow",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:1.2,ease:"power2.out"}},{LG_FLY0 + 0.3});
      tl.from("#card-end-bg",{{opacity:0,duration:0.5,ease:"power1.out"}},{e0});
      {end_card_js}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
os.makedirs(f'{D}/hf/assets', exist_ok=True)
open(f'{D}/hf/index.html', 'w').write(html_doc)
print('ok', END, TOTAL, 'taps', used, 'spots', len(spots), 'cam tweens', len(cam))

if os.environ.get('AUDIT'):
    for i, g in enumerate(GROUPS):
        t = group_final[i]
        top = VT + t['y']; left = VL + t['x']; right = left + t['s'] * VW; bot = top + t['s'] * VH
        sp = g[8]; spb = ('spot y %.0f-%.0f' % (top + t['s']*sp[1]*VH, top + t['s']*(sp[1]+sp[3])*VH)) if sp else ''; print(i, g[0], spb, 'z', g[7], 'phone top %.0f left %.0f right %.0f bottom %.0f' % (top, left, right, bot), 'len', len(g[4]), g[4])
