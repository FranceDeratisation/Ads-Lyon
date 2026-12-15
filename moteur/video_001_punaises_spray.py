import sys, os, math, random, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairocffi as cairo
from anim import W, H, FPS, cl, prog, eo, eio, lerp, rrect, font, tw, bug, Ctx

# ---------------- palette (light, modern, sanipure.fr) ----------------
BRAND = (243/255, 178/255, 62/255)   # sanipure.fr yellow
TINT = (248/255, 200/255, 112/255)   # watermark tint
INK = (0.06, 0.06, 0.06)
GREY = (0.22, 0.17, 0.08)
Y = (1.0, 0.682, 0.0)
YL = (1.0, 0.86, 0.50)
WHITE = (1, 1, 1)
NBSP = " "

def wordmark(c, x, y, size, col, alpha=1.0, align="l"):
    font(c, "MontBlack", size)
    w = tw(c, "SANIPURE")
    cap = size * 0.70; rr = size * 0.09
    total = w + size * 0.04 + 2 * rr
    if align == "c": x -= total / 2
    c.set_source_rgba(*col, alpha); c.move_to(x, y); c.show_text("SANIPURE")
    cx, cy = x + w + size * 0.04 + rr, y - cap + rr * 0.9
    c.new_path(); c.set_line_width(size * 0.018); c.arc(cx, cy, rr, 0, 2 * math.pi); c.stroke()
    font(c, "MontXBold", rr * 1.2); rw = tw(c, "R")
    c.move_to(cx - rw / 2, cy + rr * 0.43); c.show_text("R")

def wrap(c, s, maxw, size, f):
    font(c, f, size)
    out, cur = [], ""
    for wd in s.split(" "):
        cand = (cur + " " + wd).strip()
        if tw(c, cand) <= maxw or not cur: cur = cand
        else: out.append(cur); cur = wd
    out.append(cur)
    return out

LM = 80  # left margin

def para(c, s, x, y, size, t, t0, col=INK, f="MontBlack", maxw=920, lh=1.12, stagger=0.16, dur=0.7, hl=None, align="l"):
    lines = [l for part in s.split("\n") for l in wrap(c, part, maxw, size, f)]
    for i, ln in enumerate(lines):
        p = eo(prog(t, t0 + i * stagger, dur))
        if p <= 0: continue
        font(c, f, size)
        w = tw(c, ln)
        x0 = x - w / 2 if align == "c" else x
        yy = y + i * size * lh + (1 - p) * 30
        if hl and hl in ln:
            a, b = ln.split(hl, 1)
            x2 = x0 + tw(c, a); hw = tw(c, hl)
            mp = eo(prog(t, t0 + i * stagger + 0.35, 0.55))
            c.set_source_rgba(*INK, p); c.move_to(x0, yy); c.show_text(a)
            c.set_source_rgba(*INK, p); rrect(c, x2 - 14, yy - size * 0.80, (hw + 28) * mp, size * 1.02, 14); c.fill()
            # text inside block: yellow where covered
            c.save(); c.rectangle(x2 - 14, yy - size, (hw + 28) * mp, size * 1.4); c.clip()
            c.set_source_rgba(*BRAND, p); c.move_to(x2, yy); c.show_text(hl); c.restore()
            c.save(); c.rectangle(x2 - 14 + (hw + 28) * mp, yy - size, W, size * 1.4); c.clip()
            c.set_source_rgba(*INK, p); c.move_to(x2, yy); c.show_text(hl); c.restore()
            c.set_source_rgba(*INK, p); c.move_to(x2 + hw, yy); c.show_text(b)
        else:
            c.set_source_rgba(*col, p); c.move_to(x0, yy); c.show_text(ln)
    return y + len(lines) * size * lh

def chip(c, s, cx, y, t, t0):
    p = eo(prog(t, t0, 0.6))
    if p <= 0: return
    font(c, "MontBlack", 30); w = tw(c, s)
    x = LM
    c.set_source_rgba(*INK, p); rrect(c, x, y - 41 + (1 - p) * 20, w + 56, 58, 29); c.fill()
    c.set_source_rgba(1, 1, 1, p); c.move_to(x + 28, y + (1 - p) * 20); c.show_text(s)

def shadow(c, x, y, rx, ry, a=0.12):
    c.save(); c.translate(x, y); c.scale(1, ry / rx)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.new_path(); c.arc(0, 0, rx, 0, 6.3); c.fill(); c.restore()

def blob(c, x, y, r, col, a, T, seed):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    c.new_path()
    N = 48
    for i in range(N + 1):
        th = i / N * 2 * math.pi
        rr = r * (1 + 0.07 * math.sin(3 * th + ph[0] + T * 0.6) + 0.05 * math.sin(5 * th + ph[1] - T * 0.4))
        px, py = x + rr * math.cos(th), y + rr * math.sin(th)
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.close_path(); c.set_source_rgba(*col, a); c.fill()

def label(c, s, x, y, p, size=30):
    if p <= 0: return
    font(c, "MontXBold", size); w = tw(c, s)
    c.set_source_rgba(*INK, p); rrect(c, x - w / 2 - 20, y - size - 10 + (1 - p) * 12, w + 40, size + 28, 18); c.fill()
    c.set_source_rgba(*WHITE, p); c.move_to(x - w / 2, y + 2 + (1 - p) * 12); c.show_text(s)

def yring(c, x, y, r, p):
    if p <= 0: return
    c.new_path(); c.set_line_width(7); c.set_source_rgba(*Y, 1)
    c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * eo(p)); c.stroke()

def pulse_dot(c, x, y, t, p):
    if p <= 0: return
    k = (t * 0.8) % 1
    c.new_path(); c.set_source_rgba(*Y, 0.35 * (1 - k) * p); c.arc(x, y, 20 + 30 * k, 0, 6.3); c.fill()
    c.new_path(); c.set_source_rgba(*Y, p); c.arc(x, y, 12, 0, 6.3); c.fill()

def group(c, p, dy, fn):
    if p <= 0: return
    c.save(); c.translate(0, dy * (1 - p)); c.push_group(); fn(); c.pop_group_to_source(); c.paint_with_alpha(p); c.restore()

def spray_bottle(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.90, 0.92, 0.95); rrect(c, -55, -60, 110, 230, 28); c.fill()
    c.set_source_rgb(*INK); rrect(c, -55, 10, 110, 90, 4); c.fill()
    font(c, "MontBlack", 22); c.set_source_rgb(1, 1, 1); w = tw(c, "SPRAY"); c.move_to(-w / 2, 64); c.show_text("SPRAY")
    c.set_source_rgb(0.20, 0.21, 0.24); rrect(c, -30, -110, 60, 55, 10); c.fill()
    c.new_path(); c.move_to(-30, -110); c.line_to(58, -110); c.line_to(62, -90); c.line_to(-30, -90); c.close_path(); c.fill()
    c.restore()

# ---------------- scenes (content only; background & logo drawn globally) ----------------
def s1(c, t):
    chip(c, "PUNAISES DE LIT", W / 2, 390, t, 0.2)
    para(c, "Pourquoi le spray\ndu commerce\nne suffit pas" + NBSP + "?", LM, 530, 88, t, 0.5, hl="ne suffit pas" + NBSP + "?")
    def art():
        shadow(c, 360, 1470, 160, 30)
        spray_bottle(c, 360, 1240, 1.45)
        rnd = random.Random(2); mp = prog(t, 1.6, 2.6)
        for i in range(46):
            d = rnd.uniform(0, 1)
            if d > mp: continue
            x = 460 + d * 380 + rnd.uniform(-25, 25); yy = 1080 + rnd.uniform(-90, 90) * d
            c.new_path(); c.set_source_rgba(1, 1, 1, 0.75 * (1 - d)); c.arc(x, yy, 8 + 26 * d, 0, 6.3); c.fill()
        e = eio(prog(t, 2.4, 3.2))
        bx = lerp(760, 960, e)
        shadow(c, bx, 1400, 110, 22, 0.10 * (1 - e))
        bug(c, bx, 1330, 170, math.pi / 2, t * 0.35, True, alpha=1 - 0.85 * e)
    group(c, eo(prog(t, 1.0, 0.8)), 60, art)

def bed_art(c, t):
    # floating bed object, no box
    ox, oy = 540, 1250
    c.save(); c.translate(ox, oy)
    shadow(c, -10, 175, 430, 34, 0.13)
    c.set_source_rgb(*INK); c.new_path(); c.rectangle(-480, 175, 960, 8); c.fill()           # floor line
    c.set_source_rgb(1, 1, 1); c.rectangle(-480, 140, 960, 35); c.fill()                       # plinth
    c.set_source_rgba(0, 0, 0, 0.12); c.rectangle(-480, 140, 960, 3); c.fill()
    c.set_source_rgb(0.47, 0.33, 0.22); rrect(c, -400, -200, 46, 375, 10); c.fill()            # headboard
    c.set_source_rgb(0.62, 0.46, 0.32); rrect(c, -360, 30, 600, 95, 10); c.fill()              # base
    c.set_source_rgb(0.47, 0.33, 0.22); c.rectangle(-350, 120, 26, 55); c.fill(); c.rectangle(205, 120, 26, 55); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -360, -55, 600, 92, 30); c.fill()                      # mattress
    c.set_source_rgba(0, 0, 0, 0.08); rrect(c, -360, 20, 600, 17, 8); c.fill()
    c.set_source_rgb(0.86, 0.84, 0.80); c.set_line_width(6); c.move_to(-340, -46); c.line_to(220, -46); c.stroke()
    c.set_source_rgb(1, 1, 1); rrect(c, 320, 20, 82, 82, 14); c.fill()                         # outlet
    c.set_source_rgba(0, 0, 0, 0.12); c.set_line_width(2); rrect(c, 320, 20, 82, 82, 14); c.stroke()
    c.set_source_rgb(0.3, 0.3, 0.3); c.new_path(); c.arc(346, 61, 7, 0, 6.3); c.fill(); c.new_path(); c.arc(376, 61, 7, 0, 6.3); c.fill()
    spots = [(-210, -46, "Coutures", -210, -110), (40, 78, "Sommier", -150, 92), (300, 157, "Plinthes", 300, 250), (361, 61, "Prises", 361, -20)]
    for i, (x, yy, lb, lx, ly) in enumerate(spots):
        p = prog(t, 2.4 + i * 0.9, 0.8)
        pulse_dot(c, x, yy, t, eo(p))
        label(c, lb, lx, ly, eo(prog(t, 2.6 + i * 0.9, 0.6)))
    c.restore()

def s2(c, t):
    chip(c, "RAISON 1", W / 2, 370, t, 0.2)
    ye = para(c, "Elles se cachent là où\nle produit n’arrive pas.", LM, 500, 72, t, 0.4)
    para(c, "Coutures du matelas, sommier,\nplinthes, prises électriques…", LM, ye + 40, 42, t, 1.2, col=GREY, f="MontSemi", maxw=900)
    group(c, eo(prog(t, 1.0, 0.8)), 60, lambda: bed_art(c, t))

def s3(c, t):
    chip(c, "RAISON 2", W / 2, 370, t, 0.2)
    ye = para(c, "Leurs œufs résistent\nà de nombreux insecticides.", LM, 500, 64, t, 0.4)
    para(c, "Une dizaine de jours plus tard,\nde jeunes punaises éclosent.", LM, ye + 40, 42, t, 1.2, col=GREY, f="MontSemi", maxw=900)
    def art():
        cx, cy = 540, 1260
        c.new_path(); c.set_source_rgb(1, 1, 1); c.arc(cx, cy, 300, 0, 6.3); c.fill()
        rnd = random.Random(4)
        eggs = [(cx - 125 + (i % 5) * 62 + rnd.uniform(-8, 8), cy - 40 + (i // 5) * 74 + rnd.uniform(-8, 8), rnd.uniform(-0.5, 0.5)) for i in range(10)]
        hatch = prog(t, 5.0, 2.0)
        for i, (x, yy, a) in enumerate(eggs):
            c.save(); c.translate(x, yy); c.rotate(a); c.scale(0.62, 1)
            opened = hatch > (i / 10)
            c.new_path(); c.arc(0, 0, 32, 0, 6.3)
            c.set_source_rgba(1, 0.99, 0.95, 0.65 if opened else 1); c.fill_preserve()
            c.set_source_rgba(0.78, 0.70, 0.52, 1); c.set_line_width(3); c.stroke()
            c.restore()
            if opened:
                e = eo(cl((hatch - i / 10) * 3))
                ang = -2.4 + i * 0.55; d = 100 + 140 * e + (i % 3) * 25
                bug(c, cx - 2 + math.sin(ang) * d * 1.45, cy - math.cos(ang) * d * 0.95, 52, ang, t * 0.4 + i, True, col=(0.78, 0.58, 0.40), alpha=0.95 * cl(e * 3))
        mp = prog(t, 2.5, 2.2)
        if 0 < mp < 1:
            for i in range(34):
                r2 = random.Random(i)
                x = -200 + mp * (W + 400) - r2.uniform(0, 380); yy = cy + r2.uniform(-220, 220)
                c.new_path(); c.set_source_rgba(0.70, 0.82, 0.95, 0.45); c.arc(x, yy, r2.uniform(14, 34), 0, 6.3); c.fill()
        label(c, "Œufs" + NBSP + ": environ 1" + NBSP + "mm", cx, cy + 300, eo(prog(t, 1.6, 0.6)))
    group(c, eo(prog(t, 1.0, 0.8)), 60, art)

def s4(c, t):
    chip(c, "RAISON 3", W / 2, 370, t, 0.2)
    ye = para(c, "Elles survivent\ndes mois sans se nourrir.", LM, 500, 64, t, 0.4)
    para(c, "Laisser le logement vide\nne suffit donc pas à s’en débarrasser.", LM, ye + 40, 42, t, 1.2, col=GREY, f="MontSemi", maxw=900)
    def art():
        # calendar floating
        x0, y0 = 170, 1060
        shadow(c, x0 + 170, y0 + 410, 190, 28)
        c.set_source_rgb(1, 1, 1); rrect(c, x0, y0, 340, 370, 30); c.fill()
        c.set_source_rgb(*INK); rrect(c, x0, y0, 340, 100, 30); c.fill(); c.rectangle(x0, y0 + 70, 340, 30); c.fill()
        for k in range(2):
            c.set_source_rgb(*BRAND); rrect(c, x0 + 80 + k * 160, y0 - 26, 22, 56, 10); c.fill()
        m = min(4, int(prog(t, 2.4, 4.0) * 4.999))
        txt = "+" + str(m) + NBSP + "mois" if m else "Jour 1"
        font(c, "MontBlack", 70 if m else 62); ww = tw(c, txt)
        c.set_source_rgb(*INK); c.move_to(x0 + 170 - ww / 2, y0 + 250); c.show_text(txt)
        font(c, "MontSemi", 32); s = "sans repas"; ww = tw(c, s)
        c.set_source_rgb(*GREY); c.move_to(x0 + 170 - ww / 2, y0 + 310); c.show_text(s)
        shadow(c, 770, 1480, 200, 26)
        c.new_path(); c.set_source_rgb(1, 1, 1); c.arc(770, 1250, 215, 0, 6.3); c.fill()
        bug(c, 770, 1250, 250, 0.2, 0, False)
    group(c, eo(prog(t, 1.0, 0.8)), 60, art)

def s5(c, t):
    chip(c, "LA SOLUTION", W / 2, 370, t, 0.2)
    para(c, "Un traitement\nprofessionnel\nSANIPURE.", LM, 500, 72, t, 0.4, hl="SANIPURE.")
    steps = [("1", "Diagnostic précis", "Nous localisons les foyers."),
             ("2", "Traitement adapté", "Méthode choisie selon votre logement."),
             ("3", "Suivi et conseils", "Rapport d’intervention personnalisé.")]
    for k, (n, ti, sub) in enumerate(steps):
        p = eo(prog(t, 1.6 + k * 1.1, 0.8))
        y = 850 + k * 215
        def drawc(y=y, n=n, ti=ti, sub=sub):
            shadow(c, 540, y + 175, 430, 22, 0.10)
            c.set_source_rgb(1, 1, 1); rrect(c, LM, y, W - 2 * LM, 175, 34); c.fill()
            c.set_source_rgb(*INK); c.new_path(); c.arc(175, y + 88, 48, 0, 6.3); c.fill()
            font(c, "MontBlack", 54); ww = tw(c, n); c.set_source_rgb(*BRAND); c.move_to(175 - ww / 2, y + 107); c.show_text(n)
            font(c, "MontBlack", 48); c.set_source_rgb(*INK); c.move_to(260, y + 80); c.show_text(ti)
            font(c, "MontSemi", 34); c.set_source_rgb(*GREY); c.move_to(260, y + 128); c.show_text(sub)
        group(c, p, 40, drawc)
    bp = eo(prog(t, 5.4, 0.8))
    if bp > 0:
        s = "Agréé Certibiocide · Traitements raisonnés"
        font(c, "MontXBold", 36); w = tw(c, s)
        c.new_path(); c.set_source_rgba(0.20, 0.50, 0.15, bp); c.arc(LM + 13, 1528, 13, 0, 6.3); c.fill()
        c.set_source_rgba(*INK, bp); c.move_to(LM + 40, 1540); c.show_text(s)

def arrow(c, cx, cy, r, col, nudge=0.0):
    c.save(); c.translate(cx + nudge, cy)
    c.set_source_rgb(*col); c.set_line_width(r * 0.16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.new_path(); c.move_to(-r * 0.38, 0); c.line_to(r * 0.36, 0); c.stroke()
    c.new_path(); c.move_to(r * 0.06, -r * 0.30); c.line_to(r * 0.38, 0); c.line_to(r * 0.06, r * 0.30); c.stroke()
    c.restore()

def s6(c, t):
    lp = eo(prog(t, 0.2, 0.9))
    if lp > 0: wordmark(c, W / 2, 520 + (1 - lp) * 30, 150, INK, alpha=lp, align="c")
    tp = eo(prog(t, 0.6, 0.7))
    font(c, "MontBlack", 46); s = "EXPERTS ANTI NUISIBLES"; w = tw(c, s)
    c.set_source_rgba(*INK, tp); c.move_to(W / 2 - w / 2, 610 + (1 - tp) * 20); c.show_text(s)
    para(c, "Un doute" + NBSP + "?\nFaites appel à un expert.", W / 2, 820, 60, t, 1.2, align="c")
    # rating line
    rp = eo(prog(t, 2.4, 0.8))
    if rp > 0:
        font(c, "MontBlack", 44); s1 = "4,9/5"; w1 = tw(c, s1)
        font(c, "MontSemi", 40); s2 = "  ·  Avis Google"; w2 = tw(c, s2)
        sw = 5 * 46
        total = sw + 20 + w1 + w2
        x = W / 2 - total / 2; yb = 1085
        for k in range(5):
            cx, cy = x + 23 + k * 46, yb - 15
            c.save(); c.translate(cx, cy); c.new_path(); c.move_to(0, -20)
            for j in range(1, 10):
                r = 20 if j % 2 == 0 else 8.5; a = -math.pi / 2 + j * math.pi / 5
                c.line_to(r * math.cos(a), r * math.sin(a))
            c.close_path(); c.set_source_rgba(*INK, rp); c.fill(); c.restore()
        font(c, "MontBlack", 44); c.set_source_rgba(*INK, rp); c.move_to(x + sw + 20, yb); c.show_text(s1)
        font(c, "MontSemi", 40); c.move_to(x + sw + 20 + w1, yb); c.show_text(s2)
    # CTA button (site style: pill + arrow disc)
    bp = eo(prog(t, 3.2, 0.8))
    if bp > 0:
        font(c, "MontBlack", 54); tw0 = tw(c, "Demander un devis")
        bh = 150; dr = 54
        bw = 70 + tw0 + 40 + 2 * dr + 20
        bx, by = W / 2 - bw / 2, 1240 + (1 - bp) * 30
        c.save(); c.push_group()
        shadow(c, W / 2, by + bh + 8, 360, 22, 0.18)
        c.set_source_rgb(*INK); rrect(c, bx, by, bw, bh, bh / 2); c.fill()
        font(c, "MontBlack", 54); s = "Demander un devis"; w = tw(c, s)
        c.set_source_rgb(1, 1, 1); c.move_to(bx + 70, by + bh / 2 + 19); c.show_text(s)
        dcx = bx + bw - 20 - dr; dcy = by + bh / 2
        c.set_source_rgb(*BRAND); c.new_path(); c.arc(dcx, dcy, dr, 0, 6.3); c.fill()
        nud = 6 * math.sin(max(0, t - 4.0) * 4.0) if t > 4.0 else 0
        arrow(c, dcx, dcy, dr * 1.1, INK, nud)
        # shine sweep
        sp = prog(t, 4.2, 0.9)
        if 0 < sp < 1:
            c.save(); rrect(c, bx, by, bw, bh, bh / 2); c.clip()
            sx = bx - 200 + (bw + 400) * eio(sp)
            g = cairo.LinearGradient(sx - 120, 0, sx + 120, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.22); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(g); c.paint(); c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(bp); c.restore()
        up = eo(prog(t, 3.6, 0.7))
        font(c, "MontBlack", 46); s = "sanipure.fr"; w = tw(c, s)
        c.set_source_rgba(*INK, up); c.move_to(W / 2 - w / 2, 1490); c.show_text(s)
        font(c, "MontSemi", 34); s = "Devis gratuit et détaillé"; w = tw(c, s)
        c.set_source_rgba(*GREY, up); c.move_to(W / 2 - w / 2, 1545); c.show_text(s)

SC = [("s1", s1, 7.0), ("s2", s2, 8.5), ("s3", s3, 8.5), ("s4", s4, 8.0), ("s5", s5, 9.0), ("s6", s6, 7.5)]
TR = 1.0
starts = []; acc = 0.0
for i, (_, _, d) in enumerate(SC):
    starts.append(acc); acc += d - (TR if i < len(SC) - 1 else 0)
TOTAL = acc

def background(c, T):
    c.set_source_rgb(*BRAND); c.paint()
    # giant brand watermark, slow horizontal drift (as on sanipure.fr)
    font(c, "MontBlack", 360)
    w = tw(c, "SANIPURE")
    gap = 140
    off = -((T * 22) % (w + gap))
    c.set_source_rgb(*TINT)
    x = off
    while x < W:
        c.move_to(x, 1830); c.show_text("SANIPURE"); x += w + gap

def frame(T):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = Ctx(surf)
    background(c, T)
    for i, (name, fn, d) in enumerate(SC):
        st = starts[i]; en = st + d
        if not (st <= T < en or (i == len(SC) - 1 and T >= st)): continue
        lt = T - st
        # outgoing: fade + drift up during the last TR seconds
        a_out = 1.0; dy = 0.0
        if i < len(SC) - 1 and T > en - TR:
            p = cl((T - (en - TR)) / (TR * 0.6))
            a_out = 1 - eo(p); dy = -50 * eio(p)
        if a_out <= 0: continue
        c.save(); c.translate(0, dy); c.push_group(); fn(c, lt - (0.3 if i > 0 else 0)); c.pop_group_to_source(); c.paint_with_alpha(a_out); c.restore()
    # fixed logo (fades before the final brand screen)
    la = 1 - cl((T - starts[-1]) / 0.6)
    if la > 0: wordmark(c, 80, 175, 72, INK, alpha=la)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "still":
        frame(float(sys.argv[2])).write_to_png(sys.argv[3])
    elif sys.argv[1] == "total":
        print(TOTAL, starts)
    else:
        k, nk = int(sys.argv[2]), int(sys.argv[3])
        N = int(round(TOTAL * FPS)); a, b = N * k // nk, N * (k + 1) // nk
        os.makedirs("chunks", exist_ok=True)
        tmp = f"chunks/c{k}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for f in range(a, b):
            p.stdin.write(bytes(frame(f / FPS).get_data()))
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f"chunks/c{k}.mp4")
