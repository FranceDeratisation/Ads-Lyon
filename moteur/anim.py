import cairocffi as cairo, math, random, sys, subprocess, os

W, H, FPS = 1080, 1920, 30
BG = (0.07, 0.07, 0.075)
BG2 = (0.11, 0.11, 0.12)
Y = (1.0, 0.682, 0.0)        # #ffae00
Y2 = (0.91, 0.627, 0.125)    # #E8A020
WH = (1, 1, 1)
GR = (0.62, 0.62, 0.66)
BUG = (0.47, 0.22, 0.11)
BUGD = (0.30, 0.13, 0.06)
RED = (0.62, 0.12, 0.10)

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, d): return cl((t - t0) / d)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.9):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, x): return a + (b - a) * x

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def font(c, name, size):
    c.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def tw(c, s):
    return c.text_extents(s)[4]

def text(c, s, x, y, size, col=WH, f="MontBlack", align="c", alpha=1.0):
    font(c, f, size)
    w = tw(c, s)
    if align == "c": x -= w / 2
    elif align == "r": x -= w
    c.set_source_rgba(*col, alpha)
    c.move_to(x, y)
    c.show_text(s)
    return w

def pop_words(c, lines, cx, y0, size, t, t0, stagger=0.07, f="MontBlack", hl=(), lh=1.12, col=WH, hlcol=Y, hltext=BG):
    """lines: list of strings. hl: set of words to highlight (yellow block). word pop-up animation."""
    font(c, f, size)
    sp = tw(c, " ")
    k = 0
    y = y0
    for line in lines:
        words = line.split(" ")
        widths = [tw(c, w) for w in words]
        total = sum(widths) + sp * (len(words) - 1)
        x = cx - total / 2
        flags = [(w.strip("?.,!:") in hl or w in hl) for w in words]
        for wi, (w, ww) in enumerate(zip(words, widths)):
            p = prog(t, t0 + k * stagger, 0.42)
            if p > 0:
                e = eback(p)
                c.save()
                c.translate(x + ww / 2, y - size * 0.35)
                sc = lerp(0.6, 1.0, e)
                c.scale(sc, sc)
                c.translate(0, (1 - e) * size * 0.5)
                a = cl(p * 2.5)
                if flags[wi]:
                    pad = size * 0.14
                    pl = sp / 2 + 1 if wi > 0 and flags[wi - 1] else pad
                    pr = sp / 2 + 1 if wi < len(words) - 1 and flags[wi + 1] else pad
                    hp = eo(prog(t, t0 + k * stagger + 0.12, 0.3))
                    c.set_source_rgba(*hlcol, a)
                    rrect(c, -ww / 2 - pl, -size * 0.52, (ww + pl + pr) * hp, size * 1.02, 10 if pl == pad and pr == pad else 0)
                    c.fill()
                    font(c, f, size)
                    c.set_source_rgba(*hltext, a)
                else:
                    c.set_source_rgba(*col, a)
                c.move_to(-ww / 2, size * 0.35)
                c.show_text(w)
                c.restore()
            x += ww + sp
            k += 1
        y += size * lh

def bug(c, x, y, s, ang, t, walk=True, col=BUG, alpha=1.0, ghost=False):
    """bed bug seen from above, pointing up at ang=0. s = body length px."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s / 100.0, s / 100.0)
    ph = t * 22 if walk else 0
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    legc = (col[0] * .8, col[1] * .8, col[2] * .8)
    # legs
    c.set_line_width(4.2)
    for i, (ly, base) in enumerate([(-14, -35), (2, 0), (16, 35)]):
        for side in (-1, 1):
            sw = math.sin(ph + i * 2.1 + (0 if side > 0 else math.pi)) * 9
            c.move_to(side * 18, ly)
            kx, ky = side * 40, ly + base * 0.35 + sw * 0.4
            c.line_to(kx, ky)
            c.line_to(side * 52, ky + base * 0.55 + sw)
            c.set_source_rgba(*legc, alpha)
            c.stroke()
    # antennae
    c.set_line_width(3)
    for side in (-1, 1):
        c.move_to(side * 5, -46)
        c.curve_to(side * 10, -62, side * 22, -66, side * 26, -78)
        c.set_source_rgba(*legc, alpha)
        c.stroke()
    # abdomen
    c.save(); c.translate(0, 14); c.scale(1.0, 1.05)
    c.arc(0, 0, 34, 0, 2 * math.pi); c.restore()
    if ghost:
        c.set_source_rgba(0.85, 0.72, 0.55, alpha * 0.55); c.fill_preserve()
        c.set_source_rgba(0.72, 0.55, 0.38, alpha); c.set_line_width(2.5); c.stroke()
    else:
        g = cairo.RadialGradient(-10, 4, 4, 0, 14, 40)
        g.add_color_stop_rgba(0, min(1, col[0] * 1.6), min(1, col[1] * 1.6), min(1, col[2] * 1.6), alpha)
        g.add_color_stop_rgba(1, *BUGD, alpha)
        c.set_source(g); c.fill()
        # segments
        c.set_line_width(1.8)
        c.set_source_rgba(*BUGD, alpha * 0.8)
        for sy in (0, 12, 24, 34):
            hw = math.sqrt(max(0, 34 ** 2 - ((sy - 14) / 1.05) ** 2)) * 0.92
            c.move_to(-hw, sy + 6); c.curve_to(-hw / 2, sy + 10, hw / 2, sy + 10, hw, sy + 6); c.stroke()
    # thorax
    c.save(); c.translate(0, -26); c.scale(1.0, 0.55); c.arc(0, 0, 22, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*(BUGD if not ghost else (0.75, 0.6, 0.42)), alpha); c.fill()
    # head
    c.save(); c.translate(0, -42); c.scale(0.8, 0.7); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore()
    c.fill()
    c.restore()

def bg(c, col=BG):
    c.set_source_rgb(*col); c.paint()
    # subtle diagonal yellow glow
    g = cairo.RadialGradient(W * 0.85, H * 0.1, 50, W * 0.85, H * 0.1, 1100)
    g.add_color_stop_rgba(0, *Y, 0.10); g.add_color_stop_rgba(1, *Y, 0)
    c.set_source(g); c.paint()

def wordmark(c, x, y, size, col, alpha=1.0, align="l"):
    """official SANIPURE® wordmark (Montserrat ExtraBold + circled R). x,y = left/center, baseline."""
    font(c, "MontLogo", size)
    w = tw(c, "SANIPURE")
    cap = size * 0.70
    rr = size * 0.095
    total = w + size * 0.045 + 2 * rr
    if align == "c": x -= total / 2
    c.set_source_rgba(*col, alpha); c.move_to(x, y); c.show_text("SANIPURE")
    cx, cy = x + w + size * 0.045 + rr, y - cap + rr * 0.9
    c.new_path(); c.set_line_width(size * 0.014); c.arc(cx, cy, rr, 0, 2 * math.pi); c.stroke()
    font(c, "MontSemi", rr * 1.2); rw = tw(c, "R")
    c.move_to(cx - rw / 2 - rr * 0.03, cy + rr * 0.45); c.show_text("R")
    return total

def brandbar(c, t, alpha=1.0, plate=False):
    wordmark(c, 70, 150, 66, BG if plate else Y, alpha)

def mattress(c, x, y, w, h, t, ndots, t0, stitch=True):
    # mattress body
    c.set_source_rgb(0.93, 0.91, 0.87); rrect(c, x, y, w, h, 40); c.fill()
    # piping seam
    c.set_line_width(10); c.set_source_rgb(0.82, 0.79, 0.74); rrect(c, x + 26, y + 26, w - 52, h - 52, 26); c.stroke()
    # quilting
    c.set_source_rgb(0.85, 0.83, 0.79)
    for i in range(1, 4):
        for j in range(1, 4):
            cx, cy = x + w * i / 4, y + h * j / 4
            c.arc(cx, cy, 8, 0, 2 * math.pi); c.fill()
    c.set_line_width(3); c.set_dash([14, 10])
    for i in range(1, 4):
        c.move_to(x + w * i / 4, y + 40); c.line_to(x + w * i / 4, y + h - 40)
    for j in range(1, 4):
        c.move_to(x + 40, y + h * j / 4); c.line_to(x + w - 40, y + h * j / 4)
    c.stroke(); c.set_dash([])
    # dots along seam (top-left corner)
    rnd = random.Random(7)
    pts = []
    for i in range(ndots):
        side = i % 2
        if side == 0:
            px = x + 26 + rnd.uniform(30, w * 0.38); py = y + 26 + rnd.uniform(-9, 9)
        else:
            px = x + 26 + rnd.uniform(-9, 9); py = y + 26 + rnd.uniform(30, h * 0.38)
        pts.append((px, py, rnd.uniform(4, 9)))
    for i, (px, py, r) in enumerate(pts):
        p = eback(prog(t, t0 + i * 0.06, 0.3))
        if p > 0:
            c.set_source_rgba(0.12, 0.08, 0.06, 0.95)
            c.arc(px, py, r * 1.7 * p, 0, 2 * math.pi); c.fill()
    return pts

def ring(c, x, y, r, p, col=Y, lw=8):
    if p <= 0: return
    c.set_line_width(lw); c.set_source_rgba(*col, 1)
    c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * eo(p)); c.stroke()

def flash(c, t, t0, d=0.18):
    p = prog(t, t0, d)
    if 0 < p < 1:
        c.set_source_rgba(1, 1, 1, (1 - p) * 0.85); c.paint()

# ---------------- SCENES ----------------
# timings (s)
SC = [("hook", 0.0, 3.3), ("reveal", 3.3, 3.4), ("signs", 6.7, 12.4), ("eggs", 19.1, 4.0), ("brand", 23.1, 4.0), ("cta", 27.1, 3.4)]

def s_hook(c, t):
    bg(c)
    brandbar(c, t)
    # pill
    p = eback(prog(t, 0.05, 0.4))
    c.save(); c.translate(W / 2, 330); c.scale(p, p)
    font(c, "MontBlack", 34); s = "À VÉRIFIER CE SOIR"; w = tw(c, s)
    c.set_source_rgb(*Y); rrect(c, -w / 2 - 34, -38, w + 68, 70, 35); c.fill()
    c.set_source_rgb(*BG); c.move_to(-w / 2, 12); c.show_text(s)
    c.restore()
    pop_words(c, ["Ces petits", "points noirs", "sur votre matelas\u00a0?"], W / 2, 520, 92, t, 0.25, hl={"points", "noirs"})
    # mattress slides up, slow zoom
    e = eo(prog(t, 0.2, 0.7))
    z = 0.86 + 0.07 * t / 3.3
    c.save()
    c.translate(W / 2, 1350 + (1 - e) * 700); c.scale(z, z); c.rotate(-0.06)
    mattress(c, -470, -380, 980, 760, t, 16, 1.0)
    c.restore()
    # loupe ring around dots
    pr = prog(t, 2.1, 0.5)
    if pr > 0:
        c.save(); c.translate(W / 2, 1350); c.scale(z, z); c.rotate(-0.06)
        ring(c, -300, -215, 175, pr, Y, 12)
        c.restore()

def s_reveal(c, t):
    lt = t
    if lt < 1.25:
        bg(c)
        brandbar(c, t)
        pop_words(c, ["Ce n’est pas", "de la poussière."], W / 2, 860, 104, lt, 0.0, stagger=0.06)
        # strike-through
        sp = eo(prog(lt, 0.75, 0.3))
        if sp > 0:
            c.set_source_rgb(*Y); c.set_line_width(14)
            font(c, "MontBlack", 104); w = tw(c, "de la poussière.")
            c.move_to(W / 2 - w / 2 - 20, 990 - 40); c.line_to(W / 2 - w / 2 - 20 + (w + 40) * sp, 990 - 40); c.stroke()
    else:
        u = lt - 1.25
        c.set_source_rgb(*Y); c.paint()
        # radiating stripes
        c.save(); c.translate(W / 2, 1350); c.rotate(u * 0.25)
        c.set_source_rgba(1, 1, 1, 0.18)
        for i in range(12):
            a = i * math.pi / 6
            c.move_to(0, 0); c.arc(0, 0, 2000, a, a + math.pi / 14); c.close_path()
        c.fill(); c.restore()
        brandbar(c, t, plate=True)
        pop_words(c, ["Ce sont peut-être"], W / 2, 400, 70, u, 0.0, col=BG, f="MontXBold")
        # giant words slam
        for i, (wrd, yy) in enumerate([("PUNAISES", 600), ("DE LIT", 780)]):
            p = prog(u, 0.15 + i * 0.12, 0.3)
            if p > 0:
                sc = lerp(2.4, 1.0, eo(p))
                c.save(); c.translate(W / 2, yy); c.scale(sc, sc)
                font(c, "MontBlack", 168); w = tw(c, wrd)
                c.set_source_rgba(*BG, cl(p * 3)); c.move_to(-w / 2, 65); c.show_text(wrd)
                c.restore()
        # bug walks in from bottom
        e = eo(prog(u, 0.3, 1.2))
        by = lerp(2150, 1380, e)
        c.save(); c.translate(W / 2, by)
        c.restore()
        bug(c, W / 2, by, 520, 0, u if e < 0.98 else 0, walk=True)
        # size tag
        tp = eback(prog(u, 1.45, 0.35))
        if tp > 0:
            c.save(); c.translate(W / 2, 1820); c.scale(tp, tp)
            font(c, "MontXBold", 40); s = "5 à 7 mm, la taille d’un pépin de pomme"; w = tw(c, s)
            c.set_source_rgb(*BG); rrect(c, -w / 2 - 30, -50, w + 60, 76, 38); c.fill()
            c.set_source_rgb(*WH); c.move_to(-w / 2, 2); c.show_text(s)
            c.restore()
        flash(c, u, 0.0)

SIGNS = [
    ("Points noirs", "sur les coutures du matelas"),
    ("Petites taches de sang", "sur les draps"),
    ("Piqûres groupées", "ou alignées, visibles au réveil"),
    ("Mues et insectes", "dans les fentes près du lit"),
]

def card_mattress_seam(c, t):
    c.set_source_rgb(0.93, 0.91, 0.87); rrect(c, -400, -300, 800, 600, 30); c.fill()
    c.set_line_width(26); c.set_source_rgb(0.80, 0.77, 0.72)
    c.move_to(-400, -60); c.line_to(400, -60); c.stroke()
    c.set_line_width(4); c.set_source_rgb(0.68, 0.65, 0.60); c.set_dash([18, 12])
    c.move_to(-400, -60); c.line_to(400, -60); c.stroke(); c.set_dash([])
    rnd = random.Random(3)
    for i in range(22):
        px = -360 + i * 34 + rnd.uniform(-8, 8); py = -60 + rnd.uniform(-22, 22)
        p = eback(prog(t, 0.3 + i * 0.04, 0.25))
        if p > 0:
            c.set_source_rgba(0.1, 0.07, 0.05, 0.92); c.arc(px, py, rnd.uniform(5, 10) * p, 0, 2 * math.pi); c.fill()
    bug(c, 180, 130, 150, -0.6, t, True)

def card_sheet(c, t):
    c.set_source_rgb(0.97, 0.97, 0.98); rrect(c, -400, -300, 800, 600, 30); c.fill()
    c.set_source_rgb(0.90, 0.91, 0.94)
    for i in range(5):
        c.move_to(-400, -220 + i * 120); c.curve_to(-150, -260 + i * 120, 150, -180 + i * 120, 400, -230 + i * 120)
        c.line_to(400, -200 + i * 120); c.curve_to(150, -150 + i * 120, -150, -230 + i * 120, -400, -190 + i * 120); c.fill()
    rnd = random.Random(11)
    for i in range(9):
        px, py = rnd.uniform(-300, 300), rnd.uniform(-200, 200)
        p = eo(prog(t, 0.3 + i * 0.12, 0.4))
        if p > 0:
            c.save(); c.translate(px, py); c.rotate(rnd.uniform(0, 3)); c.scale(1.0, 0.55)
            c.set_source_rgba(*RED, 0.85); c.arc(0, 0, rnd.uniform(18, 30) * p, 0, 2 * math.pi); c.fill(); c.restore()

def card_arm(c, t):
    c.set_source_rgb(0.25, 0.25, 0.27); rrect(c, -400, -300, 800, 600, 30); c.fill()
    # forearm shape
    c.save(); c.rotate(-0.18)
    c.set_source_rgb(0.93, 0.76, 0.64)
    c.move_to(-520, -110); c.curve_to(-100, -150, 200, -130, 520, -95); c.line_to(520, 120); c.curve_to(200, 150, -100, 160, -520, 130); c.close_path(); c.fill()
    c.set_source_rgba(0.85, 0.66, 0.55, 1); c.move_to(-520, 80); c.curve_to(-100, 120, 200, 110, 520, 80); c.line_to(520, 120); c.curve_to(200, 150, -100, 160, -520, 130); c.close_path(); c.fill()
    for i in range(4):
        px = -150 + i * 100; py = -10 + (i % 2) * 14
        p = eback(prog(t, 0.35 + i * 0.22, 0.3))
        if p > 0:
            g = cairo.RadialGradient(px, py, 2, px, py, 34 * p)
            g.add_color_stop_rgba(0, 0.85, 0.25, 0.22, 0.95); g.add_color_stop_rgba(1, 0.9, 0.4, 0.35, 0)
            c.set_source(g); c.arc(px, py, 34 * p, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.6, 0.1, 0.08, 1); c.arc(px, py, 5 * p, 0, 2 * math.pi); c.fill()
    lp = eo(prog(t, 1.4, 0.5))
    if lp > 0:
        c.set_line_width(5); c.set_dash([14, 10]); c.set_source_rgb(*Y)
        c.move_to(-190, 30); c.line_to(-190 + 420 * lp, 30 + 14 * lp); c.stroke(); c.set_dash([])
    c.restore()

def card_crack(c, t):
    # wooden headboard with crack
    c.set_source_rgb(0.55, 0.38, 0.24); rrect(c, -400, -300, 800, 600, 30); c.fill()
    c.set_source_rgba(0.45, 0.30, 0.18, 1); c.set_line_width(3)
    for i in range(8):
        c.move_to(-400, -260 + i * 75); c.curve_to(-100, -250 + i * 75, 100, -275 + i * 75, 400, -255 + i * 75); c.stroke()
    c.set_source_rgb(0.18, 0.11, 0.06)
    c.move_to(-400, 20); c.line_to(-100, 0); c.line_to(120, 30); c.line_to(400, 10); c.line_to(400, 34); c.line_to(120, 52); c.line_to(-100, 24); c.line_to(-400, 44); c.close_path(); c.fill()
    for i, (px, py, a) in enumerate([(-250, -110, 0.4), (-60, 150, -0.9), (230, -140, 2.2)]):
        p = eo(prog(t, 0.3 + i * 0.25, 0.4))
        if p > 0: bug(c, px, py, 110, a, 0, False, alpha=p, ghost=True)
    e = eo(prog(t, 1.1, 1.2))
    bug(c, lerp(-60, 120, e), lerp(30, -30, e) - 20, 140, 1.3, t, True, alpha=cl(e * 3))

CARDS = [card_mattress_seam, card_sheet, card_arm, card_crack]

def s_signs(c, t):
    bg(c, BG)
    brandbar(c, t)
    # header
    font(c, "MontBlack", 64)
    hp = eo(prog(t, 0.0, 0.4))
    c.set_source_rgba(*WH, hp); s1 = "4 SIGNES"; w1 = tw(c, s1)
    c.move_to(W / 2 - w1 / 2, 330); c.show_text(s1)
    font(c, "MontXBold", 46); s2 = "qui ne trompent pas"; w2 = tw(c, s2)
    c.set_source_rgba(*Y, hp); c.move_to(W / 2 - w2 / 2, 400); c.show_text(s2)
    seg = 3.1
    i = min(3, int(t // seg)); lt = t - i * seg
    # progress dots
    for k in range(4):
        x = W / 2 - 105 + k * 70
        c.set_source_rgb(*(Y if k <= i else (0.3, 0.3, 0.33)))
        rrect(c, x - 26 if k == i else x - 12, 450, 52 if k == i else 24, 14, 7); c.fill()
    # transition: slide in from right
    e = eo(prog(lt, 0.0, 0.35))
    out = eio(prog(lt, seg - 0.25, 0.25)) if i < 3 else 0
    dx = (1 - e) * W - out * W
    c.save(); c.translate(dx, 0)
    # big number
    num = f"0{i+1}"
    font(c, "MontBlack", 190); nw = tw(c, num)
    c.set_source_rgb(*Y); c.move_to(W / 2 - nw / 2, 700); c.show_text(num)
    title, sub = SIGNS[i]
    pop_words(c, [title], W / 2, 810, 68, lt, 0.15, stagger=0.05)
    pop_words(c, [sub], W / 2, 890, 44, lt, 0.3, stagger=0.04, f="MontSemi", col=GR)
    # card
    cp = eback(prog(lt, 0.15, 0.45))
    c.save(); c.translate(W / 2, 1300); c.scale(lerp(0.85, 1, cp), lerp(0.85, 1, cp))
    c.set_source_rgba(0, 0, 0, 0.35); rrect(c, -400 + 14, -300 + 24, 800, 600, 30); c.fill()
    rrect(c, -400, -300, 800, 600, 30); c.clip()
    CARDS[i](c, lt)
    c.reset_clip()
    c.set_line_width(6); c.set_source_rgb(*Y); rrect(c, -400, -300, 800, 600, 30); c.stroke()
    c.restore()
    c.restore()
    # bottom check bar
    font(c, "MontXBold", 40)
    s = "Un seul de ces signes doit vous alerter."
    if t > 9.3:
        pp = eo(prog(t, 9.3, 0.4))
        c.set_source_rgba(*WH, pp); w = tw(c, s); c.move_to(W / 2 - w / 2, 1720); c.show_text(s)

def s_eggs(c, t):
    bg(c, BG)
    # multiplying bugs
    rnd = random.Random(5)
    n = int(lerp(1, 60, eio(prog(t, 0.3, 2.6))))
    for k in range(60):
        x0, y0 = rnd.uniform(60, W - 60), rnd.uniform(1050, 1880)
        a = rnd.uniform(0, 6.28); sp = rnd.uniform(25, 60); s = rnd.uniform(70, 120)
        if k < n:
            bt = t - k * 0.04
            x = x0 + math.sin(a) * sp * bt; y = y0 - math.cos(a) * sp * bt
            bug(c, x, y, s, a, t + k, True, alpha=0.95)
    # dark gradient behind text
    g = cairo.LinearGradient(0, 300, 0, 1150)
    g.add_color_stop_rgba(0, *BG, 1); g.add_color_stop_rgba(0.75, *BG, 0.9); g.add_color_stop_rgba(1, *BG, 0)
    c.set_source(g); c.rectangle(0, 0, W, 1150); c.fill()
    brandbar(c, t)
    pop_words(c, ["Une femelle pond"], W / 2, 400, 70, t, 0.0, f="MontXBold")
    # counter
    cp = eo(prog(t, 0.3, 1.0))
    font(c, "MontBlack", 300)
    s = f"{int(round(lerp(1, 5, cp)))}"; w = tw(c, s)
    c.set_source_rgb(*Y); c.move_to(W / 2 - w / 2 - 120, 720); c.show_text(s)
    font(c, "MontBlack", 70); c.set_source_rgb(*WH)
    c.move_to(W / 2 - w / 2 - 120 + w + 30, 620); c.show_text("œufs")
    c.move_to(W / 2 - w / 2 - 120 + w + 30, 700); c.show_text("par jour")
    font(c, "MontSemi", 38); c.set_source_rgb(*GR); s = "jusqu’à"; ww = tw(c, s); c.move_to(W / 2 - ww / 2, 470); c.show_text(s)
    pop_words(c, ["Chaque jour compte."], W / 2, 900, 84, t, 1.8, hl={"compte."})

def s_brand(c, t):
    c.set_source_rgb(*BG); c.paint()
    # yellow wipe
    wp = eio(prog(t, 0.0, 0.45))
    c.set_source_rgb(*Y); c.rectangle(0, 0, W * wp, H); c.fill()
    if wp >= 1:
        c.set_source_rgb(*BG); c.rectangle(0, 0, W, H * eio(prog(t, 0.45, 0.4))); c.fill()
    if t > 0.6:
        u = t - 0.6
        # logo
        lp = eback(prog(u, 0.0, 0.5))
        c.save(); c.translate(W / 2, 500); c.scale(lp, lp)
        wordmark(c, 0, 0, 170, Y, align="c")
        c.restore()
        tp = eo(prog(u, 0.3, 0.4))
        text(c, "EXPERTS ANTI NUISIBLES", W / 2, 590, 50, WH, "MontBlack", alpha=tp)
        pop_words(c, ["Spécialistes des punaises de lit"], W / 2, 700, 46, u, 0.35, f="MontXBold", col=WH, stagger=0.05)
        steps = [("1", "Diagnostic précis"), ("2", "Traitement adapté"), ("3", "Suivi et conseils")]
        for k, (n, s) in enumerate(steps):
            p = eo(prog(u, 0.7 + k * 0.2, 0.4))
            if p <= 0: continue
            y = 820 + k * 170
            c.save(); c.translate((1 - p) * -W, 0)
            c.set_source_rgb(*BG2); rrect(c, 140, y, 800, 130, 28); c.fill()
            c.set_source_rgb(*Y); c.arc(220, y + 65, 42, 0, 2 * math.pi); c.fill()
            text(c, n, 220, y + 85, 56, BG)
            text(c, s, 300, y + 84, 50, WH, "MontXBold", "l")
            c.restore()
        # rating
        rp = eback(prog(u, 1.6, 0.4))
        if rp > 0:
            c.save(); c.translate(W / 2, 1450); c.scale(rp, rp)
            for k in range(5):
                cx = -200 + k * 100
                c.save(); c.translate(cx, -30)
                c.move_to(0, -40)
                for j in range(1, 10):
                    r = 40 if j % 2 == 0 else 17
                    a = -math.pi / 2 + j * math.pi / 5
                    c.line_to(r * math.cos(a), r * math.sin(a))
                c.close_path(); c.set_source_rgb(*Y); c.fill(); c.restore()
            text(c, "4,9/5", 0, 110, 110, WH)
            text(c, "plus de 900 avis clients", 0, 185, 46, GR, "MontSemi")
            c.restore()

def s_cta(c, t):
    c.set_source_rgb(*Y); c.paint()
    flash(c, t, 0.0)
    c.save(); c.translate(W / 2, 1100); c.rotate(t * 0.2)
    c.set_source_rgba(1, 1, 1, 0.16)
    for i in range(12):
        a = i * math.pi / 6
        c.move_to(0, 0); c.arc(0, 0, 2000, a, a + math.pi / 14); c.close_path()
    c.fill(); c.restore()
    brandbar(c, t, plate=True)
    pop_words(c, ["Un doute\u00a0?"], W / 2, 560, 130, t, 0.05, col=BG)
    pop_words(c, ["On s’en occupe."], W / 2, 760, 100, t, 0.35, col=BG, hl={"occupe."}, hlcol=BG, hltext=Y)
    bp = eback(prog(t, 0.8, 0.45))
    if bp > 0:
        pulse = 1 + 0.035 * math.sin(max(0, t - 1.3) * 7)
        c.save(); c.translate(W / 2, 1150); c.scale(bp * pulse, bp * pulse)
        c.set_source_rgba(0, 0, 0, 0.25); rrect(c, -360 + 10, -95 + 16, 720, 190, 95); c.fill()
        c.set_source_rgb(*BG); rrect(c, -360, -95, 720, 190, 95); c.fill()
        text(c, "sanipure.fr", 0, 30, 92, Y)
        c.restore()
    sp = eo(prog(t, 1.3, 0.4))
    text(c, "Devis gratuit et détaillé", W / 2, 1360, 40, BG, "MontXBold", alpha=sp)
    # small bug icon crossed
    ip = eback(prog(t, 1.6, 0.4))
    if ip > 0:
        c.save(); c.translate(W / 2, 1600); c.scale(ip, ip)
        c.set_source_rgb(*BG); c.arc(0, 0, 110, 0, 2 * math.pi); c.fill()
        bug(c, 0, 10, 150, 0, 0, False, col=(0.7, 0.35, 0.15))
        c.set_line_width(16); c.set_source_rgb(*Y)
        c.arc(0, 0, 95, 0, 2 * math.pi); c.stroke()
        c.move_to(-67, -67); c.line_to(67, 67); c.stroke()
        c.restore()

FUN = {"hook": s_hook, "reveal": s_reveal, "signs": s_signs, "eggs": s_eggs, "brand": s_brand, "cta": s_cta}

class Ctx(cairo.Context):
    def scale(self, x, y=None):
        y = x if y is None else y
        f = lambda v: v if abs(v) > 1e-3 else 1e-3
        super().scale(f(x), f(y))

def draw(name, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = Ctx(surf)
    FUN[name](c, t)
    return surf

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        name, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
        draw(name, t).write_to_png(out)
    elif mode == "scene":
        name = sys.argv[2]
        d = [s for s in SC if s[0] == name][0][2]
        n = int(round(d * FPS))
        tmp = f"scenes/{name}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for f in range(n):
            s = draw(name, f / FPS)
            p.stdin.write(bytes(s.get_data()))
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, f"scenes/{name}.mp4")
