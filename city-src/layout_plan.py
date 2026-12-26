# City layout plan: the one coordinate table (metres, x east, y north, origin = centre of Studio Square's south edge line)
# plus a top-down diagram. Run: python layout_plan.py  -> layout_plan.png + spacing self-check. See LAYOUT.md.
import math, random
from PIL import Image, ImageDraw, ImageFont

# ---- streets: (name, axis, at, from, to, carriageway, pavement each side)
STREETS = [
    ('Main Street',   'x', 0,    -150, 150, 7.0, 3.0),
    ('Market Lane',   'x', -40,  -150, 150, 5.5, 2.5),
    ('Harbour Road',  'x', 46,   -150, 150, 5.5, 2.5),
    ('Centre Avenue', 'y', 0,    -70,  -6.5, 5.5, 2.5),   # ends at Main Street; north of it the square takes over
    ('West Street',   'y', -40,  -70,  46,  5.5, 2.5),
    ('East Street',   'y', 40,   -70,  46,  5.5, 2.5),
    ('Pier Street',   'y', -104, -70,  46,  5.5, 2.5),
]
SQUARE = (-15, 6.5, 15, 24)            # Studio Square, brick (x0, y0, x1, y1)
PARK = (20, 6.5, 34.75, 40.75)         # Square Gardens: grass, trees, benches
COAST_Y, BEACH_Y, SEA_Y = 66, 70, 76   # coast plots end / promenade end / beach end, sea beyond
PIER = (-83.5, 70, -80.5, 100)         # deck 3 m wide, 30 m long; lighthouse on its head
LIGHTHOUSE = (-82, 102)
ARRIVAL = (0, -47.5)                   # bus stop, south pavement of Market Lane

PLOT = 10.4                            # the audit plate (2.2 units / MU) becomes the plot
# name, plot centre, building footprint (m), kind (user | brand | queued), script
PLACES = [
    ('Home',          (-20, -29.55), (6.0, 5.0), 'queued', 'to build (cottage)'),
    ('Starbucks',     (20, -29.55),  (7.6, 5.2), 'brand',  'diorama_shop.py'),
    ('My Studio',     (0, 29.2),     (7.0, 5.5), 'user',   'diorama_studio.py'),
    ('Nike',          (-27, 11.7),   (6.1, 5.9), 'brand',  'diorama_nike.py'),
    ('My Work',       (-58, 11.7),   (6.0, 4.4), 'user',   'diorama_work.py'),
    ('How I Work',    (-88, 11.7),   (6.5, 5.0), 'queued', 'to build (workshop)'),
    ('Arcade',        (-82, 56.45),  (7.0, 5.0), 'queued', 'to build'),
    ("Mimi's Poha",   (-48, 56.45),  (4.0, 3.0), 'queued', 'to build (stall)'),
    ("McDonald's",    (-12, 56.45),  (7.6, 5.4), 'brand',  'diorama_mcd.py'),
    ('Travel',        (24, 56.45),   (6.0, 4.4), 'user',   'diorama_travel.py'),
    ('Say Hello',     (60, 56.45),   (6.0, 4.6), 'user',   'diorama_hello.py'),
]
ROUTE = [ARRIVAL, (3.9, -43), (3.9, 5), (0, 22), (0, 5), (-100.1, 5), (-100.1, 50), (60, 50)]  # walking line on pavements
STOPS = ['Home', 'Starbucks', 'My Studio', 'Nike', 'My Work', 'How I Work', 'Arcade', "Mimi's Poha", "McDonald's", 'Travel', 'Say Hello']

# overview camera: ortho, azimuth -45 (from the south-east), elevation 35; screen u = (x+y)/sqrt2, v_ground = (y-x)/sqrt2
EL = math.radians(35)
OV_U, OV_V = (-70, 98), (-32, 92)      # screen window in metres (v in screen metres = ground v * sin(EL) + z cos(EL))
OV_PX = 1600

def uv(p, z=0.0):
    x, y = p
    return (x + y) / math.sqrt(2), (y - x) / math.sqrt(2) * math.sin(EL) + z * math.cos(EL)

def check():
    k = OV_PX / (OV_U[1] - OV_U[0])
    pins = {n: uv(c, 9.0) for n, c, f, kind, s in PLACES if kind != 'brand'}  # pin tips ~9 m up
    names, worst = list(pins), (1e9, '')
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = pins[names[i]], pins[names[j]]
            d = math.hypot(a[0] - b[0], a[1] - b[1]) * k
            worst = min(worst, (d, names[i] + ' / ' + names[j]))
    for n, (u, v) in pins.items():
        assert OV_U[0] + 8 < u < OV_U[1] - 8 and OV_V[0] + 6 < v < OV_V[1] - 6, ('pin off the overview frame', n)
    cen = [(n, c) for n, c, f, kind, s in PLACES]
    near = min((math.dist(a[1], b[1]), a[0] + ' / ' + b[0]) for i, a in enumerate(cen) for b in cen[i + 1:])
    assert near[0] >= 28, near
    assert worst[0] >= 60, worst
    # every plot clear of every street corridor
    for n, (cx, cy), f, kind, s in PLACES:
        for sn, ax, at, a0, a1, cw, pw in STREETS:
            half = cw / 2 + pw
            if ax == 'x':
                hit = abs(cy - at) < half + PLOT / 2 - 1e-6 and a0 < cx < a1
            else:
                hit = abs(cx - at) < half + PLOT / 2 - 1e-6 and a0 < cy < a1
            assert not hit, (n, sn)
    print('overview %.1f px/m | closest places %.1f m (%s) | closest pins %.0f px (%s)' % (k, near[0], near[1], worst[0], worst[1]))

# ---------------------------------------------------------------- drawing
W, H = 1600, 1200
X0, X1, Y0, Y1 = -125, 115, -62, 108
S = min((W - 120) / (X1 - X0), (H - 200) / (Y1 - Y0))
OX, OY = (W - (X1 - X0) * S) / 2, 120
def P(x, y): return (OX + (x - X0) * S, OY + (Y1 - y) * S)
def R(x0, y0, x1, y1): a, b = P(x0, y1), P(x1, y0); return [a, b]

C = dict(bg=(246, 241, 233), block=(236, 226, 210), pave=(228, 215, 203), road=(184, 186, 186), line=(246, 244, 238),
         grass=(190, 201, 160), brick=(198, 176, 152), brick_edge=(236, 226, 214), sea=(184, 205, 208), sand=(238, 226, 198),
         prom=(232, 222, 208), house=(214, 201, 186), ink=(58, 52, 50), sub=(120, 110, 104), coral=(216, 146, 130),
         brand=(112, 120, 118), queued=(170, 160, 152), route=(96, 84, 78), wood=(176, 150, 120), frame=(140, 150, 170))
F = r'C:/Windows/Fonts/'
f_t, f_h, f_b, f_s = (ImageFont.truetype(F + n, z) for n, z in (('seguisb.ttf', 30), ('seguisb.ttf', 17), ('segoeui.ttf', 15), ('segoeui.ttf', 13)))

def draw():
    im = Image.new('RGB', (W, H), C['bg']); d = ImageDraw.Draw(im)
    d.rectangle(R(X0, Y0, X1, Y1), fill=C['block'])
    # coast: coast plots, promenade, beach, sea
    d.rectangle(R(X0, BEACH_Y - 4, X1, BEACH_Y), fill=C['prom'])
    d.rectangle(R(X0, BEACH_Y, X1, SEA_Y), fill=C['sand'])
    d.rectangle(R(X0, SEA_Y, X1, Y1), fill=C['sea'])
    d.rectangle(R(*PIER), fill=C['wood'])
    lx, ly = P(*LIGHTHOUSE); d.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=(250, 248, 244), outline=C['ink'], width=2)
    d.text((lx + 14, ly - 9), 'Lighthouse', font=f_b, fill=C['ink'])
    d.text(P(-78, 86), 'Pier', font=f_s, fill=C['ink'])
    d.text(P(5, 96), 'SEA', font=f_h, fill=(120, 150, 156))
    d.text(P(-30, 75), 'beach', font=f_s, fill=C['sub']); d.text(P(-30, 69.6), 'promenade', font=f_s, fill=C['sub'])
    # filler houses on free lots (ordinary background houses)
    rnd = random.Random(4)
    taken = [(c[0] - PLOT / 2 - 2, c[1] - PLOT / 2 - 2, c[0] + PLOT / 2 + 2, c[1] + PLOT / 2 + 2) for n, c, f, k, s in PLACES]
    taken += [(SQUARE[0] - 1, SQUARE[1], SQUARE[2] + 1, SQUARE[3] + 12), PARK, (-8, -62, 8, -44)]
    def free(x, y, w, h):
        if not (Y0 < y - h and y + h < COAST_Y): return False
        for sn, ax, at, a0, a1, cw, pw in STREETS:
            half = cw / 2 + pw + 1.5
            if ax == 'x' and abs(y - at) < half + h and a0 - 2 < x < a1 + 2: return False
            if ax == 'y' and abs(x - at) < half + w and a0 - 2 < y < a1 + 2: return False
        return all(not (t[0] < x + w and x - w < t[2] and t[1] < y + h and y - h < t[3]) for t in taken)
    for gx in range(-122, 114, 13):
        for gy in range(-58, 64, 13):
            x, y = gx + rnd.uniform(-2, 2), gy + rnd.uniform(-2, 2); w, h = rnd.uniform(2.6, 4.2), rnd.uniform(2.4, 3.6)
            if free(x, y, w, h): d.rectangle(R(x - w, y - h, x + w, y + h), fill=C['house']); taken.append((x - w, y - h, x + w, y + h))
    # park + square
    d.rectangle(R(*PARK), fill=C['grass'])
    for (tx, ty) in ((24, 12), (30, 18), (24, 26), (31, 33), (25, 37)): x, y = P(tx, ty); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(150, 170, 120))
    d.text(P(21, 23.5), 'Square\nGardens', font=f_s, fill=C['ink'])
    d.rectangle(R(*SQUARE), fill=C['brick_edge']); d.rectangle(R(SQUARE[0] + .3, SQUARE[1] + .3, SQUARE[2] - .3, SQUARE[3] - .3), fill=C['brick'])
    d.text(P(-13.5, 12), 'Studio Square', font=f_b, fill=C['ink'])
    # streets: pavements, then carriageways, then centre dashes
    for sn, ax, at, a0, a1, cw, pw in STREETS:
        h = cw / 2 + pw
        d.rectangle(R(a0, at - h, a1, at + h) if ax == 'x' else R(at - h, a0, at + h, a1), fill=C['pave'])
    for sn, ax, at, a0, a1, cw, pw in STREETS:
        h = cw / 2
        d.rectangle(R(a0, at - h, a1, at + h) if ax == 'x' else R(at - h, a0, at + h, a1), fill=C['road'])
    for sn, ax, at, a0, a1, cw, pw in STREETS:
        t = a0
        while t < a1:
            if ax == 'x': d.line([P(t, at), P(min(t + 3, a1), at)], fill=C['line'], width=2)
            else: d.line([P(at, t), P(at, min(t + 3, a1))], fill=C['line'], width=2)
            t += 7
    for sn, ax, at, a0, a1, cw, pw in STREETS:  # street names
        if ax == 'x': d.text(P(-97 if sn != 'Main Street' else 70, at + .6), sn, font=f_s, fill=C['sub'], anchor='ls')
        else:
            x, y = P(at - 4.2, a0 + 12 if sn != 'Centre Avenue' else -24); t = Image.new('RGBA', (150, 20), (0, 0, 0, 0)); ImageDraw.Draw(t).text((0, 0), sn, font=f_s, fill=C['sub'])
            t = t.rotate(90, expand=True); im.paste(t, (int(x - 9), int(y - 150)), t)
    # zebra crossings on the route: (centre, direction the walker moves, carriageway width)
    for (cx, cy, ax, cw) in ((2, -40, 'y', 5.5), (3.9, 0, 'y', 7.0), (-40, 5, 'x', 5.5), (-100.1, 46, 'y', 5.5), (-40, 50, 'x', 5.5), (40, 50, 'x', 5.5)):
        for k in range(5):
            o = -2 + k
            d.rectangle(R(cx + o - .25, cy - cw / 2, cx + o + .25, cy + cw / 2) if ax == 'y' else R(cx - cw / 2, cy + o - .25, cx + cw / 2, cy + o + .25), fill=C['line'])
    # clip everything to the map: margins back to the page colour
    mx0, my0 = P(X0, Y1); mx1, my1 = P(X1, Y0)
    for r in ([0, 0, W, my0], [0, my1, W, H], [0, 0, mx0, H], [mx1, 0, W, H]): d.rectangle(r, fill=C['bg'])
    # plots + buildings
    for n, (cx, cy), (fw, fd), kind, s in PLACES:
        d.rectangle(R(cx - PLOT / 2, cy - PLOT / 2, cx + PLOT / 2, cy + PLOT / 2), fill=C['pave'])
        col = C['coral'] if kind == 'user' else C['brand'] if kind == 'brand' else C['queued']
        bx0, by0 = cx - fw / 2, cy + PLOT / 2 - 1.2 - fd   # building at the back of the plot, forecourt to the south
        box = R(bx0, by0, bx0 + fw, by0 + fd)
        if kind == 'queued':
            d.rectangle(box, fill=(244, 238, 230))
            x0, y0 = box[0]; x1, y1 = box[1]
            for t in range(int(x0), int(x1), 8): d.line([(t, y0), (min(t + 4, x1), y0)], fill=col, width=2); d.line([(t, y1), (min(t + 4, x1), y1)], fill=col, width=2)
            for t in range(int(y0), int(y1), 8): d.line([(x0, t), (x0, min(t + 4, y1))], fill=col, width=2); d.line([(x1, t), (x1, min(t + 4, y1))], fill=col, width=2)
        else:
            d.rectangle(box, fill=col)
    # route (dotted) with arrival
    pts = [P(*p) for p in ROUTE]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, int(L / 11))
        for k in range(n + 1):
            x = a[0] + (b[0] - a[0]) * k / n; y = a[1] + (b[1] - a[1]) * k / n; d.ellipse([x - 2.6, y - 2.6, x + 2.6, y + 2.6], fill=C['route'])
    ax_, ay_ = P(*ARRIVAL); d.rounded_rectangle([ax_ - 46, ay_ + 8, ax_ + 46, ay_ + 32], 12, fill=C['ink']); d.text((ax_, ay_ + 20), 'Arrival', font=f_b, fill=(250, 246, 240), anchor='mm')
    # numbered pins + labels
    for n, (cx, cy), f, kind, s in PLACES:
        num = STOPS.index(n) + 1; x, y = P(cx, cy + PLOT / 2 + 3.2)
        col = C['coral'] if kind == 'user' else C['brand'] if kind == 'brand' else C['queued']
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col); d.polygon([(x - 7, y + 8), (x + 7, y + 8), (x, y + 18)], fill=col)
        d.text((x, y), str(num), font=f_h, fill=(255, 255, 255), anchor='mm')
        d.text((x + 17, y - 14), n, font=f_h, fill=C['ink'])
        d.text((x + 17, y + 6), s, font=f_s, fill=C['sub'])
    # overview frame on the ground (z = 0): screen window back-projected
    vg = [v / math.sin(EL) for v in OV_V]
    corners = [((u - v) / math.sqrt(2), (u + v) / math.sqrt(2)) for u, v in ((OV_U[0], vg[0]), (OV_U[1], vg[0]), (OV_U[1], vg[1]), (OV_U[0], vg[1]))]
    cp = [P(*c) for c in corners] + [P(*corners[0])]
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rectangle(R(X0, Y0, X1, Y1), fill=255)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for a, b in zip(cp, cp[1:]):
        L = math.dist(a, b); n = int(L / 14)
        for k in range(n):
            t0, t1 = k / n, (k + .55) / n
            od.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=(*C['frame'], 255), width=2)
    im.paste(ov, (0, 0), Image.composite(ov, Image.new('RGBA', (W, H)), mask).split()[3])
    fx, fy = P(X0, Y0); d.text((fx, fy + 12), 'dashed blue = overview camera frame on the ground (looks from the south-east)', font=f_s, fill=C['frame'])
    # map border, title, legend, north arrow, scale bar
    d.rectangle(R(X0, Y0, X1, Y1), outline=(200, 190, 178), width=2)
    d.text((OX, 38), 'City layout plan', font=f_t, fill=C['ink'])
    d.text((OX, 78), 'One continuous ground, streets run past the frame. Each place sits on its own 10.4 m plot facing the street to its south.', font=f_b, fill=C['sub'])
    lgx, lgy = P(40, 104)
    d.rounded_rectangle([lgx, lgy, lgx + 360, lgy + 150], 14, fill=(250, 247, 242))
    items = [(C['coral'], 'Your place (built), coral map pin'), (C['queued'], 'Your place (still to build), dashed'), (C['brand'], 'Brand place I love (no pin)'), (C['route'], 'Visitor route (dotted), numbers = visit order')]
    for k, (c, t) in enumerate(items):
        y = lgy + 18 + k * 32; d.rounded_rectangle([lgx + 16, y, lgx + 40, y + 18], 5, fill=c); d.text((lgx + 52, y + 9), t, font=f_b, fill=C['ink'], anchor='lm')
    nx, ny = P(-118, 96)
    d.polygon([(nx, ny - 30), (nx - 12, ny + 6), (nx, ny - 2), (nx + 12, ny + 6)], fill=C['ink']); d.text((nx, ny + 20), 'N', font=f_h, fill=C['ink'], anchor='mm')
    sx, sy = P(-62, 92)
    for k in range(5):
        a, _ = P(-62 + k * 10, 92); b, _ = P(-52 + k * 10, 92); d.rectangle([a, sy, b, sy + 8], fill=C['ink'] if k % 2 == 0 else (250, 247, 242), outline=C['ink'])
    for m in (0, 10, 20, 30, 40, 50):
        x, _ = P(-62 + m, 92); d.text((x, sy + 22), str(m), font=f_s, fill=C['ink'], anchor='mm')
    x, _ = P(-62 + 50, 92); d.text((x + 14, sy + 4), 'm', font=f_s, fill=C['ink'], anchor='lm')
    im.save('layout_plan.png')

if __name__ == '__main__':
    check(); draw()
