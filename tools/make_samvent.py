"""Чертёж «СамВент» для мастеров: 2 листа A3.

Лист 1 — план обоих этажей: клапаны, трубы, вентиляторы, три зоны воздуха. Подписи на левой половине, правая такая же.
Лист 2 — как движется воздух (разрезы), сопротивление труб, настройка дросселей, правила.
Запуск: python3 tools/make_samvent.py && node tools/render_samvent.js  ->  plan/samvent.pdf, plan/samvent.png, plan/samvent-2.png
"""
import math
import os

import make_plan as mp
import samvent

S = 0.0086                    # мм бумаги на мм натуры (≈ 1:116)
XMIN, XMAX = -400, 30100
YMIN, YMAX = -700, 14500
PX0 = 12                      # левый край плана на листе, мм
FLOOR_Y0 = {2: 22, 1: 160}    # верх плана этажа на листе, мм

C = {"wall": "#2b2f33", "part": "#6f767c", "win": "#3d8fd1", "sup": "#1f74d1", "eta": "#e07b16",
     "eha": "#8a5a44", "door": "#2e9e55", "elec": "#6c3fc4", "flow": "#9aa3aa", "yard": "#eef4e8",
     "ink": "#1c2228", "muted": "#5b646b", "ac": "#3d8fd1"}

V = samvent.data()
L_SIDE, R_SIDE = V["sides"]
AERO = {a["fan"]: a for a in V["aero"]}
ZONE = {"clean": "#e2eefc", "pass": "#f2f1ec", "dirty": "#fde8d2"}
ROOM_ZONE = {"Комната (родители)": "clean", "Детская": "clean", "Комната": "clean", "Зал": "clean",
             "Холл": "pass", "Тамбур (витраж)": "pass", "Лестница": "pass",
             "С/у": "dirty", "С/у (ванна)": "dirty", "С/у общий": "dirty", "Кладовая": "dirty", "Кухня-столовая": "dirty"}


class Plan:
    def __init__(self, floor):
        self.f = floor
        self.y0 = FLOOR_Y0[floor]

    def X(self, x):
        return PX0 + (x - XMIN) * S

    def Y(self, y):
        return self.y0 + (YMAX - y) * S


def rect(P, r, fill, stroke="none", sw=0):
    x0, x1, y0, y1 = r
    return (f'<rect x="{P.X(x0):.2f}" y="{P.Y(y1):.2f}" width="{(x1 - x0) * S:.2f}" height="{(y1 - y0) * S:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def txt(x, y, t, size=2.4, color=None, anchor="start", weight=400, halo=False):
    h = ' paint-order="stroke" stroke="#fff" stroke-width="0.9" stroke-linejoin="round"' if halo else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color or C["ink"]}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{h}>{t}</text>')


def poly(P, pts, color, w, dash=None, cap="round", marker=None):
    p = " ".join(f"{P.X(a[0]):.2f},{P.Y(a[1]):.2f}" for a in pts)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return (f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}" '
            f'stroke-linejoin="round"{d}{m}/>')


def defs():
    out = []
    for k in ("sup", "eha", "flow"):
        out.append(f'<marker id="a-{k}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" '
                   f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{C[k]}"/></marker>')
    return "<defs>" + "".join(out) + "</defs>"


def fan_icon(cx, cy, r):
    blades = "".join(
        f'<path d="M{cx:.2f},{cy:.2f} q{r * 0.9 * math.cos(a + 0.6):.2f},{r * 0.9 * math.sin(a + 0.6):.2f} '
        f'{r * math.cos(a):.2f},{r * math.sin(a):.2f} z" fill="{C["ink"]}"/>' for a in (0, 2.094, 4.189))
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#fff" stroke="{C["ink"]}" stroke-width="0.35"/>' + blades


def valve_sym(x, y, nx, ny, r=1.55):
    return (f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x + nx * 5.5:.2f}" y2="{y - ny * 5.5:.2f}" stroke="{C["sup"]}" '
            f'stroke-width="0.7" marker-end="url(#a-sup)"/>'
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{C["sup"]}" stroke="#fff" stroke-width="0.3"/>'
            + txt(x, y + 0.75, "К", 2.0, "#fff", "middle", 700))


def grille_sym(x, y, a=1.9):
    return (f'<rect x="{x - a:.2f}" y="{y - a:.2f}" width="{2 * a}" height="{2 * a}" fill="#fff" stroke="{C["eta"]}" stroke-width="0.55"/>'
            f'<path d="M{x - a:.2f},{y - a:.2f} l{2 * a},{2 * a} M{x + a:.2f},{y - a:.2f} l-{2 * a},{2 * a}" stroke="{C["eta"]}" stroke-width="0.45"/>')


def elec_sym(x, y, n, r=1.7):
    return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="#fff" stroke="{C["elec"]}" stroke-width="0.55"/>'
            + txt(x, y + 0.75, str(n), 2.1, C["elec"], "middle", 700))


ROOM_NAMES = {
    2: {"Комната (родители)": "Родители", "Детская": "Детская", "С/у": "С/у", "Кладовая": "Кладовая",
        "Холл": "Холл", "С/у общий": "С/у общий", "Лестница": "Лестница"},
    1: {"Зал": "Зал", "Кухня-столовая": "Кухня", "Комната": "Комната", "Холл": "Холл",
        "Тамбур (витраж)": "Тамбур", "Лестница": "Лестница", "С/у (ванна)": "Ванная", "С/у": "С/у"},
}
BIG = {"Родители", "Детская", "Зал", "Кухня", "Комната"}


def floor_svg(floor):
    P = Plan(floor)
    samvent.wall_rects(floor)
    o = []
    # дворы
    o.append(rect(P, [4600, 25100, 200, 6600], C["yard"]))
    o.append(rect(P, [4600, 25100, 12400, 14100], C["yard"]))
    o.append(txt(P.X(14850), P.Y(3600), "ДВОР", 3.2, "#9db48f", "middle", 700))
    if floor == 1:
        o.append(txt(P.X(14850), P.Y(13450), "ЗАДНИЙ ДВОР", 2.6, "#9db48f", "middle", 700))
    for name, rects, dim, lab in mp.ROOMS:
        for r in rects:
            o.append(rect(P, r, ZONE.get(ROOM_ZONE.get(name.partition("|")[0]), "#fbfaf6")))
    for r in mp.EXTRA:
        o.append(rect(P, r[1], "#ececec"))
    # лестницы — штриховка ступеней
    for x0, x1 in ((4600, 8495), (21195, 25100)):
        o.append(rect(P, [x0, x1, 8150, 12000], ZONE["pass"], "#cfccc5", 0.2))
        for k in range(9):
            yy = 8150 + (k + 1) * 380
            o.append(f'<line x1="{P.X(x0 + 50):.2f}" y1="{P.Y(yy):.2f}" x2="{P.X(x0 + 650):.2f}" y2="{P.Y(yy):.2f}" stroke="#d6d3cc" stroke-width="0.2"/>')
            o.append(f'<line x1="{P.X(x1 - 650):.2f}" y1="{P.Y(yy):.2f}" x2="{P.X(x1 - 50):.2f}" y2="{P.Y(yy):.2f}" stroke="#d6d3cc" stroke-width="0.2"/>')
    for r in mp.EXT + mp.COL:
        o.append(rect(P, r, C["wall"]))
    for r in mp.PART:
        o.append(rect(P, r, C["part"]))
    for r in mp.WIN:
        o.append(rect(P, r, "#fff", C["win"], 0.28))
    # подписи комнат
    names = ROOM_NAMES[floor]
    for name, rects, dim, (lx, ly) in mp.ROOMS:
        n = name.partition("|")[0]
        if n not in names:
            continue
        lab = names[n]
        big = lab in BIG
        dy = 0
        if floor == 2:
            dy = {"С/у": -350, "Кладовая": 330, "Холл": -300, "С/у общий": -550, "Лестница": -1500}.get(lab, 0)
        if floor == 1:
            dy = {"Ванная": -150, "С/у": 0, "Тамбур": 0}.get(lab, 0)
        dx = 0
        if lab == "С/у" and floor == 2:
            dx = 500 if lx < 14850 else -500
        if lab == "Холл":
            dx = -1100 if lx < 14850 else 1100
        if floor == 1 and lab == "С/у":
            dx = -450 if lx < 14850 else 450
        if floor == 1 and lab == "Ванная":
            dx = 300 if lx < 14850 else -550
        o.append(txt(P.X(lx + dx), P.Y(ly + dy), lab, 3.1 if big else 2.2, C["ink"] if big else C["muted"],
                     "middle", 700 if big else 600, halo=True))

    for side in (L_SIDE, R_SIDE):
        for f in side["flows"]:
            if f["floor"] == floor:
                o.append(poly(P, f["pts"], C["flow"], 0.45, dash="1.2 0.9", marker="a-flow"))
        for d in side["ducts"]:
            if d["floor"] == floor and d["zone"] == "flex":
                o.append(poly(P, d["pts"], C["eta"], 0.72))
        for ol in side["outlets"]:
            if ol["floor"] == floor:
                o.append(poly(P, ol["pts"], C["eha"], 1.1, cap="round"))
                ex, ey = P.X(ol["pts"][-1][0]), P.Y(ol["pts"][-1][1])
                o.append(f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="1.6" fill="#fff" stroke="{C["eha"]}" stroke-width="0.7"/>'
                         f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="0.55" fill="{C["eha"]}"/>')
        for u in side["units"]:
            if u["floor"] == floor:
                r = u["rect"]
                o.append(rect(P, r, "#fff", C["ink"], 0.4))
                o.append(fan_icon(P.X((r[0] + r[1]) / 2), P.Y((r[2] + r[3]) / 2), 1.9))
        for g in side["grilles"]:
            if g["floor"] != floor:
                continue
            x, y = P.X(g["pos"][0]), P.Y(g["pos"][1])
            if g["type"] == "eta" and g["kind"] == "ceiling":
                o.append(grille_sym(x, y))
        for g in side["grilles"]:
            if g["floor"] == floor and g["type"] == "sup":
                o.append(valve_sym(P.X(g["pos"][0]), P.Y(g["pos"][1]), *g["n"]))
        for dd in side["doors"]:
            if dd["floor"] != floor:
                continue
            x, y = P.X(dd["pos"][0]), P.Y(dd["pos"][1])
            if dd["dir"] == "h":
                o.append(f'<line x1="{x - 2.2:.2f}" y1="{y:.2f}" x2="{x + 2.2:.2f}" y2="{y:.2f}" stroke="{C["door"]}" stroke-width="0.9"/>')
            else:
                o.append(f'<line x1="{x:.2f}" y1="{y - 2.2:.2f}" x2="{x:.2f}" y2="{y + 2.2:.2f}" stroke="{C["door"]}" stroke-width="0.9"/>')
        for w in side["wires"]:
            if w["floor"] == floor:
                o.append(poly(P, w["pts"], C["elec"], 0.4, dash="1 0.7"))
        for e in side["elec"]:
            if e["floor"] != floor:
                continue
            x, y = P.X(e["pos"][0]), P.Y(e["pos"][1])
            if e.get("nrm"):
                y -= e["nrm"][1] * 3.4
            if e["kind"] == "fan_power":
                u = next(u for u in side["units"] if u["n"] == e["fan"])
                r = u["rect"]
                left = side["side"] == "L"
                x, y = P.X(r[0] if left else r[1]) + (-2.6 if left else 2.6), P.Y((r[2] + r[3]) / 2)
            o.append(elec_sym(x, y, e["n"]))
    o += labels(P, floor)
    return "\n".join(o)


def labels(P, f):
    """Подписи только на левой половине (правая такая же)."""
    L = []
    t = lambda x, y, s, col, anc="start", dx=0, dy=0, size=2.0: L.append(
        txt(P.X(x) + dx, P.Y(y) + dy, s, size, C[col], anc, 700, True))
    if f == 2:
        t(2200, 900, "К·К: сбоку и над окном", "sup", "middle")
        t(3950, 12300, "К·К над окном", "sup", "end")
        t(12650, 10900, "К·К над окном", "sup", "middle")
        t(1540, 5900, "В1·90", "eta", dx=2.6, dy=-0.8)
        t(2200, 7900, "В2·60", "eta", dx=2.6, dy=0.8)
        t(9950, 10800, "В3·120", "eta", "end", dx=-2.6, dy=0.8)
        t(5150, 9900, "4 трубы Ø90", "eta")
        t(9300, 11500, "3 трубы", "eta", "middle", dy=-1.6)
        t(7800, 11450, "вентилятор 1", "ink", "middle", dy=3.0)
        t(10150, 12800, "выброс выше кровли", "eha", dx=3, dy=0)
        t(7300, 7000, "регулятор", "elec", "middle", dy=-6.2)
    else:
        t(2200, 900, "К·К: над окном и справа", "sup", "middle")
        t(3900, 1900, "К сбоку", "sup", "end")
        t(13150, 7650, "К над окном", "sup", "middle")
        t(13900, 11450, "К сзади", "sup", "middle")
        t(9300, 10600, "В4 ванная·80", "eta", "end", dx=-2.6, dy=0.8)
        t(10000, 9560, "В5 с/у·60", "eta", "start", dx=2.6, dy=0.8)
        t(700, 11800, "В6 над плитой·100", "eta", "start", dx=-1.5, dy=5.2)
        t(3900, 12200, "вентилятор 3", "ink", "end", dx=-0.5, dy=-2.6)
        t(9050, 11575, "вентилятор 2", "ink", "end", dx=-5.2, dy=0.8)
        t(10350, 12900, "выброс выше кровли", "eha", dx=3, dy=0)
        t(9000, 8800, "регулятор 2", "elec", "middle", dy=6.5)
        t(4200, 12100, "регулятор 3", "elec", "end", dx=-3.0, dy=5.5)
    return L


def floor_title(f):
    P = Plan(f)
    title = "2-й ЭТАЖ" if f == 2 else "1-й ЭТАЖ"
    return (txt(PX0, P.y0 - 4.5, title, 4.2, C["ink"], weight=700)
            + txt(PX0 + 36, P.y0 - 4.5, "подписи слева — правая половина такая же", 2.6, C["muted"]))


def writer(o, x, y0):
    state = {"y": y0}

    def h(s):
        o.append(txt(x, state["y"], s, 2.7, C["muted"], weight=700)); state["y"] += 4.5

    def line(s, color=None, size=2.75, dy=3.9, weight=400):
        o.append(txt(x, state["y"], s, size, color, weight=weight)); state["y"] += dy

    def gap(d=3.0):
        state["y"] += d
    return h, line, gap, state


def panel_svg():
    x = 288
    o = []
    o.append(txt(x, 18, "Вентиляция «СамВент»", 6.4, C["ink"], weight=700))
    o.append(txt(x, 24, "лист 1 из 2 · план, весь дом", 3.2, C["muted"], weight=600))
    h, line, gap, st = writer(o, x, 33)

    h("КУДА ИДЁТ ВОЗДУХ")
    for key, a, b in (("clean", "1. Чистые комнаты", "воздух с улицы входит через клапаны К"),
                      ("pass", "2. Коридор и холл", "сюда он выходит под дверью (щель 2 см)"),
                      ("dirty", "3. Санузлы, стирка, кухня", "отсюда вентилятор выбрасывает его наружу")):
        o.append(f'<rect x="{x}" y="{st["y"] - 2.8}" width="7" height="7" fill="{ZONE[key]}" stroke="#aab" stroke-width="0.25"/>')
        o.append(txt(x + 10, st["y"], a, 2.9, weight=700) + txt(x + 10, st["y"] + 3.8, b, 2.6, C["muted"]))
        st["y"] += 9.2
    line("Запахи и влага не попадают в спальни.", weight=600)
    gap()

    h("ОБОЗНАЧЕНИЯ")
    for mk, label in [
        (lambda yy: valve_sym(x + 2, yy - 1, 0, 0), "клапан в стене, 45 м³/ч"),
        (lambda yy: grille_sym(x + 2, yy - 1), "вытяжная решётка в потолке"),
        (lambda yy: f'<line x1="{x}" y1="{yy - 1}" x2="{x + 4.5}" y2="{yy - 1}" stroke="{C["eta"]}" stroke-width="0.8"/>',
         "гибкая труба Ø90"),
        (lambda yy: fan_icon(x + 2, yy - 1, 1.9), "вентилятор с коллектором / кухонный"),
        (lambda yy: f'<line x1="{x}" y1="{yy - 1}" x2="{x + 4.5}" y2="{yy - 1}" stroke="{C["eha"]}" stroke-width="1.2"/>',
         "выброс: по задней стене выше кровли"),
        (lambda yy: f'<line x1="{x + 0.6}" y1="{yy - 1}" x2="{x + 3.8}" y2="{yy - 1}" stroke="{C["door"]}" stroke-width="1"/>',
         "щель 2 см под дверью"),
        (lambda yy: elec_sym(x + 2, yy - 1, 1), "электрика (номера ниже)"),
    ]:
        o.append(mk(st["y"]) + txt(x + 6.5, st["y"], label, 2.75))
        st["y"] += 4.7
    gap()

    h("ПРИТОК = ВЫТЯЖКА (половина дома), м³/ч")
    for a, b, c in (("2 эт.", "3 спальни, 6 клапанов: 270", "В1+В2+В3: 270"),
                    ("1 эт.", "зал + комната, 5 клапанов: 225", "В4+В5+В6: 240")):
        o.append(txt(x, st["y"], a, 2.6, C["muted"], weight=700) + txt(x + 10, st["y"], b, 2.7, C["sup"])
                 + txt(x + 72, st["y"], c, 2.7, C["eta"]))
        st["y"] += 4.1
    gap()

    h("ВЕНТИЛЯТОРЫ (по 3 на половину)")
    for n, where in ((1, "2 эт., лестница"), (2, "1 эт., ванная"), (3, "1 эт., кухня")):
        a = AERO[n]
        line(f"№{n} · {where}: {a['flow']} м³/ч при {a['pa']} Па", weight=600)
    line("Выбирать по этой точке на графике, не по максимуму.", C["muted"], 2.55)
    gap()

    h("ЭЛЕКТРИКА")
    line("①② вентилятор 1 и регулятор (холл 2 эт.)", C["elec"])
    line("③④ вентилятор 2 и регулятор (холл 1 эт.)", C["elec"])
    line("⑤⑥ вентилятор 3 и регулятор (кухня)", C["elec"])
    line("Кабель 3×1,5: щит → регулятор → вентилятор.")
    gap()

    h("КУПИТЬ (на весь дом)")
    line("• 22 клапана Ø125: ≥45 м³/ч при 20 Па с фильтром")
    line("• вентиляторы: 2 шт. каждого из трёх типов")
    line("• кухонный: труба Ø125 от плиты (жироулавливающая сетка)")
    line("• 4 коллектора с дросселями + 6 глушителей")
    line(f"• ~{samvent.pipe_length(V)} м трубы Ø90 · 10 решёток в потолок")
    line("• утеплённые трубы Ø160 / Ø125, зонты, дренаж")
    return "\n".join(o)


# ----------------------------------------------------------------- лист 2
def ln(pts, color, w=0.7, dash=None, mark=None, fill="none"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{mark})"' if mark else ""
    return (f'<path d="{pts}" fill="{fill}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round"{d}{m}/>')


def box(x, y, w, h, fill="none", stroke="#2b2f33", sw=0.3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def room_section(x, y, summer):
    """Разрез спальни 130×62 мм: окно слева, дверь справа."""
    W, H = 122, 58
    o = [box(x, y, W, H, "#fbfaf6", "none")]
    o.append(box(x - 4, y - 4, W + 8, 4, "#2b2f33", "none"))            # потолок
    o.append(box(x - 4, y + H, W + 8, 3, "#2b2f33", "none"))            # пол
    o.append(box(x - 4, y, 4, H, "#2b2f33", "none"))                    # наружная стена
    o.append(box(x + W, y, 4, H - 3, "#6f767c", "none"))                # стена с дверью
    o.append(box(x - 4, y + 18, 4, 24, "#fff", C["win"], 0.5))          # окно
    o.append(box(x - 5, y + 6, 6, 4, C["sup"], "none"))                 # клапан над окном
    o.append(txt(x + 2.5, y + 4.6, "клапан над окном", 2.4, C["sup"], weight=700))
    o.append(box(x + 1, y + 45, 4, 11, "#e6b5ab", "#c0392b", 0.3))      # радиатор
    o.append(box(x + 60, y + 46, 46, 7, "#ddd8cc", "#999", 0.25) + box(x + 100, y + 42, 6, 6, "#fff", "#999", 0.25))
    o.append(txt(x + 80, y + 51, "кровать", 2.3, C["muted"], "middle"))
    o.append(txt(x + W - 1, y + H - 5, "щель 2 см →", 2.3, C["door"], "end", 700))
    o.append(ln(f"M{x + W - 6},{y + H - 1.5} L{x + W + 10},{y + H - 1.5}", C["door"], 0.8, mark="a-flow"))
    if not summer:
        o.append(ln(f"M{x - 12},{y + 8} L{x + 7},{y + 8}", C["sup"], 0.9, mark="a-sup"))
        o.append(ln(f"M{x + 8},{y + 43} C{x + 9},{y + 30} {x + 7},{y + 16} {x + 18},{y + 9}", "#d0533c", 0.9, mark="a-eha"))
        o.append(ln(f"M{x + 20},{y + 8} C{x + 60},{y + 5} {x + 110},{y + 6} {x + 113},{y + 24} "
                    f"C{x + 115},{y + 40} {x + 80},{y + 38} {x + 40},{y + 40} C{x + 22},{y + 41} {x + 16},{y + 45} {x + 12},{y + 52}",
                    C["flow"], 0.7, "1.6 1.1", "a-flow"))
        o.append(ln(f"M{x + 40},{y + 55} L{x + 112},{y + 55}", C["flow"], 0.7, "1.6 1.1", "a-flow"))
        o.append(txt(x + 14, y + 32, "тепло от батареи", 2.3, "#c0392b", weight=600))
        o.append(txt(x + 14, y + 35.5, "поднимает холод вверх", 2.3, "#c0392b", weight=600))
    else:
        o.append(box(x + W - 9, y + 5, 9, 9, "#dceefa", C["ac"], 0.4) + txt(x + W - 4.5, y + 18, "конд.", 2.4, C["ac"], "middle", 700))
        o.append(ln(f"M{x - 12},{y + 8} L{x + 7},{y + 8}", C["sup"], 0.9, mark="a-sup"))
        for yy in (11, 15):
            o.append(ln(f"M{x + W - 10},{y + yy} C{x + 80},{y + yy + 3} {x + 50},{y + yy} {x + 16},{y + yy + 4}", C["ac"], 0.8, mark="a-sup"))
        o.append(ln(f"M{x + 14},{y + 22} C{x + 6},{y + 36} {x + 30},{y + 42} {x + 56},{y + 40} "
                    f"C{x + 90},{y + 38} {x + 112},{y + 34} {x + 116},{y + 18}", C["flow"], 0.7, "1.6 1.1", "a-flow"))
        o.append(txt(x + 62, y + 29, "струя кондиционера идёт навстречу", 2.3, C["ac"], "middle", 600))
        o.append(txt(x + 62, y + 32.5, "свежему воздуху и перемешивает его", 2.3, C["ac"], "middle", 600))
    return "".join(o)


def house_section(x, y):
    """Разрез по задней части дома: где забираем и куда выбрасываем."""
    o = []
    k = 9.2                                    # мм на листе на 1 м высоты
    base = y + 80
    Y = lambda z: base - z / 1000 * k
    o.append(box(x - 2, base, 126, 2.5, "#2b2f33", "none"))
    for z in (0, 3300, 6350):                  # перекрытия
        o.append(box(x, Y(z) - 1.8, 70, 1.8, "#2b2f33", "none"))
    o.append(box(x, Y(6350), 2, 6.35 * k, "#2b2f33", "none") + box(x + 68, Y(6600), 4, 6.6 * k, "#2b2f33", "none"))
    o.append(txt(x + 5, Y(5200), "спальня", 2.5, C["muted"]) + txt(x + 5, Y(1900), "комнаты 1 эт.", 2.5, C["muted"]))
    o.append(txt(x + 46, Y(5200), "санузел", 2.5, "#b56a14") + txt(x + 46, Y(1900), "кухня, с/у", 2.5, "#b56a14"))
    o.append(ln(f"M{x + 22},{Y(5000)} L{x + 43},{Y(5000)}", C["flow"], 0.7, "1.6 1.1", "a-flow"))
    o.append(ln(f"M{x + 28},{Y(1700)} L{x + 43},{Y(1700)}", C["flow"], 0.7, "1.6 1.1", "a-flow"))
    for z in (6000, 2800):                     # трубы к выбросу
        o.append(ln(f"M{x + 52},{Y(z)} L{x + 76},{Y(z)}", C["eha"], 1.6))
    o.append(ln(f"M{x + 76},{Y(2800)} L{x + 76},{Y(7600)}", C["eha"], 2.2, mark="a-eha"))
    o.append(txt(x + 80, Y(7750), "выброс +7,6 м,", 2.6, C["eha"], weight=700)
             + txt(x + 80, Y(7750) + 3.6, "выше кровли", 2.6, C["eha"], weight=700))
    o.append(txt(x + 80, Y(4300), "труба по задней", 2.4, C["muted"]) + txt(x + 80, Y(4300) + 3.4, "стене, утеплить", 2.4, C["muted"]))
    o.append(ln(f"M{x + 100},{Y(5950)} L{x + 82},{Y(5950)}", C["sup"], 0.9, mark="a-sup"))
    o.append(txt(x + 102, Y(5950) - 1, "забор детской", 2.4, C["sup"], weight=700)
             + txt(x + 102, Y(5950) + 2.6, "из дворика, +6 м", 2.4, C["sup"]))
    o.append(txt(x + 102, Y(500), "внутр. дворик", 2.4, C["muted"]))
    return "".join(o)


def sheet2_svg():
    o = [txt(14, 17, "Как движется воздух — и почему клапаны стоят именно так", 5.6, weight=700),
         txt(14, 23, "лист 2 из 2 · разрезы и расчёт", 3.2, C["muted"], weight=600)]
    o.append(txt(14, 33, "ЗИМОЙ: клапан у окна, под окном батарея, дверь напротив", 3.2, weight=700))
    o.append(room_section(28, 42, False))
    o.append(txt(14, 110, "Воздух делает круг по всей комнате и уходит под дверь у пола.", 2.7))
    o.append(txt(170, 33, "ЛЕТОМ: кондиционер перемешивает", 3.2, weight=700))
    o.append(room_section(184, 42, True))
    o.append(txt(170, 110, "Кондиционер не над клапаном и не ближе 0,5 м; не дует на кровать.", 2.7))
    o.append(txt(14, 122, "ВЕСЬ ДОМ: выброс выше кровли, а не во дворик", 3.2, weight=700))
    o.append(house_section(20, 122))
    o.append(txt(14, 213, "Выброс — только выше кровли. Во дворике воздух застаивается,", 2.7))
    o.append(txt(14, 217, "и из санузлов он вернулся бы в спальни через клапаны.", 2.7))

    # таблица сопротивлений
    x, y = 170, 122
    o.append(txt(x, y, "ТРУБЫ: СОПРОТИВЛЕНИЕ И ДРОССЕЛИ", 3.2, weight=700)); y += 6
    cols = [(0, "ветка"), (44, "м³/ч"), (58, "труб"), (70, "длина"), (86, "м/с"), (98, "Па"), (110, "дроссель")]
    for dx, t in cols:
        o.append(txt(x + dx, y, t, 2.5, C["muted"], weight=700))
    y += 4.2
    for n in (1, 2, 3):
        for b in AERO[n]["branches"]:
            vals = [f"{b['id']} {b['name'].replace(' 1-го эт.', ' 1 эт.')}", b["flow"], b["pipes"], f"{b['L']:.0f} м".replace(".", ","),
                    str(b["v"]).replace(".", ","), b["dp"], f"прижать +{b['damper']} Па" if b["damper"] else "открыт"]
            for (dx, _), v in zip(cols, vals):
                o.append(txt(x + dx, y, v, 2.6, weight=700 if dx == 110 else 400))
            y += 4.1
    y += 1.5
    for s in ("Без дросселей короткие трубы забирают воздух у дальней (В1 — санузел",
              "родителей). Настраивают один раз анемометром на решётках."):
        o.append(txt(x, y, s, 2.6, C["muted"])); y += 3.7
    y += 4

    h, line, gap, st = writer(o, x, y)
    h("ГДЕ СТАВИТЬ КЛАПАН")
    for s in ("• В наружной стене, подальше от двери комнаты.",
              "• Над окном (2,65 м) или сбоку (2,1 м), рядом с батареей.",
              "• Не над кроватью: зимой из него идёт холод.",
              "• Забор — не у выброса, дымохода, мусора и машин.",
              "• Комната 1 эт.: по клапану спереди и сзади — насквозь.",
              "   Задний дворик за ней не застраивать в закрытую комнату."):
        line(s)
    gap(2)
    h("ЧТО ЭТО ДАЁТ (расчёт)")
    for s in ("CO₂ за ночь при закрытой двери: 2 человека ≈ 750, 1 — ≈ 600 ppm.",
              "Норма комфорта — до 1000 ppm.",
              "Тепло: в мороз −10° подогрев притока ≈ 5 кВт на половину дома,",
              "при 0° ≈ 3,5 кВт. Заложить в котёл и батареи.",
              "Щель 2 см почти не мешает (≈3 Па), щель 1 см — уже ≈11 Па."):
        line(s)
    gap(2)
    h("ОБЯЗАТЕЛЬНО")
    for s in ("• Котёл в подвале — только природный газ, не баллоны:",
              "   баллонный газ тяжелее воздуха и копится внизу.",
              "• Котёл с закрытой камерой, дымоход — выше кровли.",
              "   Датчик CO, датчик газа под потолком, клапан-отсекатель.",
              "• Подвал: плотная дверь и своя вентиляция, иначе",
              "   вентиляторы потянут воздух из подвала в дом.",
              "• Кухонный зонт — угольный (рециркуляция). Зонт с трубой",
              "   на улицу опрокинет тягу, если не открыть окно.",
              "• Кухня открыта к лестнице: чтобы запах не шёл наверх,",
              "   нужна дверь или перегородка.",
              "• Окна плотные, иначе воздух пойдёт мимо клапанов."):
        line(s)
    return "\n".join(o)


def svg(body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" width="420mm" height="297mm"
 font-family="DejaVu Sans, Arial, sans-serif">
<rect width="420" height="297" fill="#fff"/>
{defs()}
<rect x="6" y="6" width="408" height="285" fill="none" stroke="#c8cdd2" stroke-width="0.4"/>
{body}
</svg>"""


def page():
    return svg(f"""<line x1="283" y1="12" x2="283" y2="285" stroke="#dde1e4" stroke-width="0.4"/>
<line x1="12" y1="148.5" x2="277" y2="148.5" stroke="#dde1e4" stroke-width="0.4"/>
{floor_title(2)}
{floor_svg(2)}
{floor_title(1)}
{floor_svg(1)}
{panel_svg()}""")


if __name__ == "__main__":
    os.makedirs(mp.OUT, exist_ok=True)
    with open(os.path.join(mp.OUT, "samvent.svg"), "w", encoding="utf-8") as fh:
        fh.write(page())
    with open(os.path.join(mp.OUT, "samvent-2.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg(sheet2_svg()))
    print("ok plan/samvent.svg, samvent-2.svg")
