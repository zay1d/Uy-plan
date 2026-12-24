"""План электрики для мастеров: 2 листа A3 (1-й и 2-й этаж), левая половина дома крупно.

Правая половина дома — зеркально. На плане: розетки (с высотой), выключатели и светильники
(пунктир — какой выключатель что включает), интернет, кондиционеры, щит, мебель и кухня.
Запуск: python3 tools/make_elektrika.py && node tools/render_elektrika.js -> plan/elektrika.pdf, plan/elektrika-*.png
"""
import os

import make_plan as mp
import samvent

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plan")

S = 0.0172                    # мм бумаги на мм натуры (≈ 1:58)
XMIN, XMAX = -600, 14800
YMAX = 14250
PX0, PY0 = 14, 22             # верх-лево плана на листе, мм

C = {"wall": "#2b2f33", "part": "#6f767c", "win": "#3d8fd1", "ink": "#1c2228", "muted": "#5b646b",
     "sock": "#1c2228", "ded": "#d0342c", "wet": "#0f8a7e", "light": "#c27c0e", "lan": "#2d6cdf",
     "ac": "#3d8fd1", "vent": "#6c3fc4", "furn": "#a3abb2", "furnf": "#f3f3f0", "kit": "#ebe4d6",
     "app": "#e3edf6", "yard": "#eef4e8", "room": "#fdfcf8", "flabel": "#7b8389"}

NRM = {"E": (1, 0), "W": (-1, 0), "N": (0, 1), "S": (0, -1)}   # куда смотрит розетка (в комнату)


def X(x):
    return PX0 + (x - XMIN) * S


def Y(y):
    return PY0 + (YMAX - y) * S


def txt(x, y, t, size=2.4, color=None, anchor="start", weight=400, halo=False, rot=None):
    h = ' paint-order="stroke" stroke="#fff" stroke-width="0.8" stroke-linejoin="round"' if halo else ""
    r = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color or C["ink"]}" text-anchor="{anchor}" '
            f'font-weight="{weight}"{h}{r}>{t}</text>')


def rect(r, fill, stroke="none", sw=0, extra=""):
    x0, x1, y0, y1 = r
    return (f'<rect x="{X(x0):.2f}" y="{Y(y1):.2f}" width="{(x1 - x0) * S:.2f}" height="{(y1 - y0) * S:.2f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')


# ----------------------------------------------------------------- данные
# Розетка: (x, y, сторона, высота см, тип, кол-во, подпись)  тип: n обычная, d отдельная линия, w IP44/IP65
# Выключатель: (x, y, сторона, клавиш, проходной, [светильники])
# Свет: id -> (x, y, вид)  вид: c потолок, w на стене (нормаль), o улица
FLOORS = {
    1: {
        "title": "1-й ЭТАЖ",
        "rooms": [("Зал", 2200, 5500, "400 × 668 см"), ("Кухня · столовая", 2200, 7700, "400 × 640 см"),
                  ("Холл", 7600, 7580, None), ("Тамбур", 5725, 5000, None),
                  ("Ванная", 9700, 10900, None), ("С/у", 9700, 9300, None),
                  ("Комната", 12690, 11050, "358 × 500 см"), ("Лестница", 6550, 10300, None),
                  ("ДВОР", 10500, 3000, None), ("внутр. дворик", 7550, 13250, None),
                  ("задний дворик", 12600, 13250, None)],
        "furn": [
            # кухня — западный ряд
            ("холодильник", [200, 900, 10300, 11000], "app"),
            ("", [200, 800, 11000, 11600], "kit"),
            ("варка+духовка", [200, 800, 11600, 12200], "kit"),
            ("", [200, 800, 12200, 12800], "kit"),
            ("", [200, 800, 12800, 13400], "kit"),
            # кухня — северный ряд
            ("ПММ", [800, 1400, 12800, 13400], "app"),
            ("мойка", [1400, 2200, 12800, 13400], "kit"),
            ("", [2200, 3500, 12800, 13400], "kit"),
            # столовая
            ("стол", [1700, 2700, 8400, 10000], "furn"),
            # гостиная
            ("ТВ", [200, 600, 1700, 3300], "furn"),
            # комната
            ("кровать 160", [12475, 14475, 8700, 10300], "furn"),
            ("", [14025, 14475, 8200, 8650], "furn"), ("", [14025, 14475, 10350, 10800], "furn"),
            ("ТВ", [10900, 11300, 8900, 10100], "furn"),
            ("шкаф", [10900, 11500, 10400, 11900], "furn"),
        ],
        "flabels": {"стол": (2200, 8700, "middle"), "холодильник": (1000, 10650, "start"), "варка+духовка": (900, 11900, "start"),
                    "ПММ": (1100, 12300, "middle"), "мойка": (1800, 12300, "middle")},
        "sockets": [
            # кухня
            (200, 10450, "E", 60, "d", 1, "холодильник"),
            (200, 11300, "E", 110, "n", 2, None),
            (200, 11680, "E", 30, "d", 1, "духовка"),
            (200, 11930, "E", 220, "n", 1, "вытяжка"),
            (200, 12150, "E", 60, "d", 1, "варочная 32 А"),
            (200, 12550, "E", 110, "n", 2, None),
            (500, 13400, "S", 30, "d", 1, "ПММ"),
            (2900, 13400, "S", 110, "n", 2, None),
            # столовая / гостиная
            (200, 9200, "E", 30, "n", 2, None),
            (2200, 6880, "S", 30, "n", 2, None),
            (200, 2150, "E", 30, "n", 2, None),
            (200, 2500, "E", 110, "n", 1, None),
            (4200, 1150, "W", 30, "n", 2, None),
            (4200, 3500, "W", 30, "n", 2, None),
            (200, 5300, "E", 30, "n", 2, None),
            (3700, 200, "N", 30, "n", 2, None),
            # холл
            (7400, 7000, "N", 30, "n", 1, None),
            # ванная
            (10645, 11700, "W", 110, "w", 1, None),
            # комната
            (14475, 8450, "W", 70, "n", 2, None),
            (14475, 10550, "W", 70, "n", 2, None),
            (10900, 9300, "E", 110, "n", 2, None),
            (11200, 7000, "N", 30, "n", 1, None),
            # улица (котёл — в подвале)
            (8200, 6600, "S", 50, "w", 1, "улица IP65"),
            (6300, 12400, "N", 50, "w", 1, "улица IP65"),
        ],
        "lan": [(200, 2850, "E", 110), (10900, 9700, "E", 110)],
        "lights": {"гост": (2200, 3300, "c"), "стол": (2200, 9200, "c"), "кух": (2200, 11700, "c"),
                   "холл1": (6600, 7600, "c"), "холл2": (9700, 8150, "c"), "лест": (6550, 12000, "w"),
                   "тамб": (5725, 5600, "c"), "улица": (7600, 6600, "o"), "двор": (5450, 12400, "o"),
                   "су": (9300, 9560, "c"), "ванн": (9900, 11200, "c"), "комн": (12690, 9600, "c")},
        "spots": {"зал_с": [(900, 1100), (3500, 1100), (3500, 3400), (3500, 5700), (900, 5700), (900, 3400)],
                  "комн_с": [(11600, 7700), (13800, 7700), (13800, 11300), (11600, 11300)]},
        "strips": {"зал_л": [(450, 450), (3950, 450), (3950, 6630), (450, 6630), (450, 450)]},
        "switches": [
            (4200, 4400, "W", 3, False, ["гост", "зал_с", "зал_л"]),
            (3950, 7000, "N", 1, False, ["стол"]),
            (4200, 12200, "W", 1, False, ["кух"]),
            (6500, 7000, "N", 2, True, ["холл1", "холл2", "лест"]),
            (4700, 6600, "S", 2, False, ["тамб", "улица"]),
            (9250, 8800, "S", 2, False, ["су", "ванн"]),
            (10900, 8350, "E", 2, False, ["комн", "комн_с"]),
            (5950, 12000, "S", 1, False, ["двор"]),
        ],
        "ac": [((650, 200), "N", [250, 1050, -700, -400], "на фасад"),
               ((12645, 12000), "S", [10850, 11650, 12450, 12750], "в дворик")],
        "panels": [((10050, 7000), "N", 400, "ЩР", C["ink"]), ((10470, 7000), "N", 260, "СЩ", C["lan"])],
        "extra": [((7000, 7000), "N", "домофон", 150), ((10645, 8500), "W", "термостат", 150)],
    },
    2: {
        "title": "2-й ЭТАЖ",
        "rooms": [("Родители", 2200, 4100, "400 × 466 см"), ("С/у", 1300, 6500, None),
                  ("Кладовая · стирка", 1750, 7300, None), ("Детская", 2200, 9600, "400 × 488 см"),
                  ("Холл", 5700, 5600, None), ("С/у общий", 10300, 9550, None),
                  ("Детская", 12940, 9500, "308 × 500 см"), ("Лестница", 6550, 10300, None),
                  ("внутр. дворик", 7550, 13250, None), ("кровля 1-го эт.", 12600, 13250, None)],
        "furn": [
            ("кровать 160", [200, 2200, 1700, 3300], "furn"),
            ("", [200, 650, 1200, 1650], "furn"), ("", [200, 650, 3350, 3800], "furn"),
            ("шкаф", [200, 1880, 4255, 4855], "furn"),
            ("ТВ", [3900, 4200, 1900, 3100], "furn"),
            ("стирка + сушка", [200, 850, 7650, 8350], "app"),
            ("кровать 90", [200, 1100, 10200, 12200], "furn"),
            ("", [200, 650, 12250, 12700], "furn"),
            ("стол", [2600, 3800, 12800, 13400], "furn"),
            ("шкаф", [200, 2900, 8520, 9120], "furn"),
            ("кровать 90", [13575, 14475, 7300, 9300], "furn"),
            ("кровать 90", [13575, 14475, 9700, 11700], "furn"),
            ("", [14025, 14475, 9300, 9700], "furn"),
            ("стол ", [11400, 12000, 10300, 11700], "furn"),
            ("шкаф", [11400, 12000, 8500, 10100], "furn"),
        ],
        "flabels": {"стирка + сушка": (950, 8080, "start"), "стол": (3200, 12620, "middle"),
                    "стол ": (11700, 10480, "middle")},
        "sockets": [
            (200, 1430, "E", 70, "n", 2, None),
            (200, 3570, "E", 70, "n", 2, None),
            (4200, 2300, "W", 110, "n", 2, None),
            (4200, 4300, "W", 30, "n", 1, None),
            (2150, 6880, "S", 110, "w", 1, None),
            (200, 7500, "E", 100, "w", 2, "100 и 180"),
            (3000, 5300, "E", 30, "n", 1, None),
            (4600, 4700, "E", 30, "n", 1, None),
            (200, 12450, "E", 70, "n", 2, None),
            (2900, 13400, "S", 90, "n", 2, None),
            (4345, 9800, "W", 30, "n", 1, None),
            (8750, 10300, "E", 110, "w", 1, None),
            (14475, 9500, "W", 70, "n", 2, None),
            (11400, 10700, "E", 90, "n", 2, None),
            (13300, 12000, "S", 30, "n", 1, None),
        ],
        "lan": [(4200, 2700, "W", 110), (3350, 13400, "S", 90), (11400, 11100, "E", 90),
                (3000, 5800, "E", 220)],
        "lights": {"род": (2200, 2500, "c"), "су": (1900, 5700, "c"), "клад": (2450, 8030, "c"),
                   "кор": (3600, 6400, "c"), "холл": (5600, 6200, "c"), "холл2": (9900, 8100, "c"),
                   "лест": (6550, 12000, "w"), "дет1": (2200, 10900, "c"), "суо": (10400, 10200, "c"),
                   "дет2": (12940, 9800, "c")},
        "spots": {"род_с": [(800, 800), (3600, 800), (3600, 3900), (800, 3900)],
                  "дет1_с": [(800, 9500), (3600, 9500), (3600, 12800), (800, 12800)],
                  "дет2_с": [(12000, 7700), (13900, 7700), (13900, 11300), (12000, 11300)]},
        "strips": {},
        "switches": [
            (3050, 4855, "S", 2, False, ["род", "род_с"]),
            (1750, 4855, "S", 1, False, ["су"]),
            (3000, 8150, "E", 1, False, ["клад"]),
            (7000, 7000, "N", 3, True, ["кор", "холл", "холл2", "лест"]),
            (3050, 8520, "N", 2, False, ["дет1", "дет1_с"]),
            (9300, 9180, "S", 1, False, ["суо"]),
            (11400, 8350, "E", 2, False, ["дет2", "дет2_с"]),
        ],
        "ac": [((3700, 200), "N", [3300, 4100, -700, -400], "на фасад"),
               ((2100, 13400), "S", [4650, 5050, 12450, 13250], "во дворик"),
               ((12645, 7000), "N", [12245, 13045, 6250, 6550], "на фасад")],
        "panels": [],
        "extra": [],
    },
}

VENT = [e for e in samvent.data()["sides"][0]["elec"]]


# ----------------------------------------------------------------- символы
def socket_sym(x, y, side, h, kind, n, label):
    nx, ny = NRM[side]
    px, py = X(x), Y(y)
    col = {"n": C["sock"], "d": C["ded"], "w": C["wet"]}[kind]
    r = 1.5
    tx, ty = -ny, nx                        # вдоль стены (в координатах плана)
    offs = [0] if n == 1 else [-1.6, 1.6]
    o = []
    for k in offs:
        cx, cy = px + tx * k, py - ty * k
        # полукруг, выпуклостью в комнату
        ax, ay = cx + tx * r, cy - ty * r
        bx, by = cx - tx * r, cy + ty * r
        sweep = 1
        o.append(f'<path d="M{ax:.2f},{ay:.2f} A{r},{r} 0 0 {sweep} {bx:.2f},{by:.2f} Z" fill="{col}" '
                 f'stroke="#fff" stroke-width="0.25"/>')
    # высота (если не 30 см)
    lab = "" if h == 30 else str(h)
    if label and kind != "n":
        lab = (lab + " " if lab else "") + label if "и 180" not in label else label
    if lab:
        d = 3.6
        lx, ly = px + nx * d, py - ny * d
        anchor = "middle"
        if side == "E":
            anchor, lx = "start", px + 2.3
        elif side == "W":
            anchor, lx = "end", px - 2.3
        o.append(txt(lx, ly + 0.7, lab, 2.0, col, anchor, 700, halo=True))
    return o


def sym_dir(side):
    nx, ny = NRM[side]
    return nx, -ny       # в координатах листа


def switch_sym(x, y, side, keys, two_way):
    dx, dy = sym_dir(side)
    cx, cy = X(x) + dx * 1.8, Y(y) + dy * 1.8
    o = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.2" fill="#fff" stroke="{C["ink"]}" stroke-width="0.35"/>']
    # чёрточки-клавиши: от кружка в комнату, под 45°
    import math
    base = math.atan2(dy, dx) + math.radians(40)
    for k in range(keys):
        a = base + math.radians(18) * k
        x1, y1 = cx + math.cos(a) * 1.2, cy + math.sin(a) * 1.2
        x2, y2 = cx + math.cos(a) * 3.1, cy + math.sin(a) * 3.1
        o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{C["ink"]}" stroke-width="0.35"/>')
    if two_way:
        a = math.atan2(dy, dx) - math.radians(40) + math.pi
        x1, y1 = cx + math.cos(a) * 1.2, cy + math.sin(a) * 1.2
        x2, y2 = cx + math.cos(a) * 3.1, cy + math.sin(a) * 3.1
        o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{C["ink"]}" stroke-width="0.35"/>')
        o.append(f'<path d="M{cx:.2f},{cy - 1.2:.2f} A1.2,1.2 0 0 1 {cx:.2f},{cy + 1.2:.2f} Z" fill="{C["ink"]}"/>')
    return o, (cx, cy)


def light_pos(L):
    x, y, kind = L
    return X(x), Y(y), kind


def spot_sym(px, py):
    return [f'<circle cx="{px:.2f}" cy="{py:.2f}" r="0.95" fill="#fff" stroke="{C["light"]}" stroke-width="0.4"/>',
            f'<circle cx="{px:.2f}" cy="{py:.2f}" r="0.35" fill="{C["light"]}"/>']


def strip_line(pp):
    return (f'<polyline points="{" ".join(f"{a:.2f},{b:.2f}" for a, b in pp)}" fill="none" stroke="#e0a100" '
            f'stroke-width="0.55" stroke-dasharray="2.2 0.8" stroke-linejoin="round"/>')


def light_sym(px, py, kind, r=2.0):
    col = C["light"]
    k = r * 0.7071
    o = [f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{r}" fill="#fff" stroke="{col}" stroke-width="0.45"/>',
         f'<path d="M{px - k:.2f},{py - k:.2f} L{px + k:.2f},{py + k:.2f} M{px + k:.2f},{py - k:.2f} L{px - k:.2f},{py + k:.2f}" '
         f'stroke="{col}" stroke-width="0.4"/>']
    return o


def lan_sym(x, y, side, h):
    dx, dy = sym_dir(side)
    px, py = X(x) + dx * 0.3, Y(y) + dy * 0.3
    tx, ty = -dy, dx
    s = 1.35
    pts = [(px + tx * s, py + ty * s), (px - tx * s, py - ty * s), (px + dx * 2.3, py + dy * 2.3)]
    o = [f'<polygon points="{" ".join(f"{a:.2f},{b:.2f}" for a, b in pts)}" fill="{C["lan"]}" stroke="#fff" stroke-width="0.2"/>']
    if h != 30:
        d = 3.4
        lx, ly = X(x) + dx * d, Y(y) + dy * d
        anchor = "middle"
        if side == "E":
            anchor, lx = "start", X(x) + 3.0
        elif side == "W":
            anchor, lx = "end", X(x) - 3.0
        o.append(txt(lx, ly + 0.7, str(h), 1.9, C["lan"], anchor, 700, halo=True))
    return o


def ac_sym(pos, side, outdoor, out_label):
    x, y = pos
    nx, ny = NRM[side]
    L, D = 800, 230
    if nx == 0:
        r = [x - L / 2, x + L / 2, y, y + D] if ny > 0 else [x - L / 2, x + L / 2, y - D, y]
    else:
        r = [x, x + D, y - L / 2, y + L / 2] if nx > 0 else [x - D, x, y - L / 2, y + L / 2]
    o = [rect(r, "#dceefa", C["ac"], 0.35)]
    cx, cy = X((r[0] + r[1]) / 2), Y((r[2] + r[3]) / 2)
    o.append(txt(cx, cy + 0.65, "конд. 240", 1.7, C["ac"], "middle", 700))
    # красная розетка у кондиционера
    sx = r[1] + 60 if nx == 0 else x
    sy = y if nx == 0 else r[3] + 60
    o += socket_sym(sx, sy, side, 30, "d", 1, None)
    if outdoor:
        o.append(rect(outdoor, "#fff", C["ac"], 0.3, ' stroke-dasharray="0.8 0.5"'))
        ox, oy = X((outdoor[0] + outdoor[1]) / 2), Y((outdoor[2] + outdoor[3]) / 2)
        if outdoor[1] - outdoor[0] < 500:
            o.append(txt(ox + 3.6, oy - 0.5, "нар. блок", 1.7, C["ac"], "start", 600, halo=True))
            o.append(txt(ox + 3.6, oy + 1.6, out_label, 1.7, C["ac"], "start", 400, halo=True))
        else:
            o.append(txt(ox, oy + 0.6, "нар. блок", 1.6, C["ac"], "middle", 600))
    return o


def panel_sym(pos, side, w, label, color):
    x, y = pos
    nx, ny = NRM[side]
    D = 140
    r = [x - w / 2, x + w / 2, y, y + D] if ny > 0 else [x - w / 2, x + w / 2, y - D, y]
    return [rect(r, color), txt(X(x), Y((r[2] + r[3]) / 2) + 0.7, label, 1.9, "#fff", "middle", 700)]


def vent_sym(px, py):
    return [f'<circle cx="{px:.2f}" cy="{py:.2f}" r="1.3" fill="#fff" stroke="{C["vent"]}" stroke-width="0.45"/>',
            txt(px, py + 0.65, "В", 1.8, C["vent"], "middle", 700)]


# ----------------------------------------------------------------- план
def plan_svg(floor):
    F = FLOORS[floor]
    samvent.wall_rects(floor)
    o = [f'<clipPath id="half"><rect x="0" y="0" width="{X(14650):.2f}" height="297"/></clipPath>',
         '<g clip-path="url(#half)">']
    # дворы
    o.append(rect([4600, 14650, 200, 6600], C["yard"]))
    o.append(rect([4600, 14650, 12400, 14000], C["yard"]))
    if floor == 2:
        o.append(rect([10505, 14475, 12400, 13550], "#ececec"))
    for name, rects, dim, lab in mp.ROOMS:
        for r in rects:
            o.append(rect(r, C["room"]))
    # лестница
    o.append(rect([4600, 8495, 8150, 12000], "#f1f0ec", "#cfccc5", 0.2))
    for k in range(9):
        yy = 8150 + (k + 1) * 380
        for xa, xb in ((4650, 5250), (7845, 8445)):
            o.append(f'<line x1="{X(xa):.2f}" y1="{Y(yy):.2f}" x2="{X(xb):.2f}" y2="{Y(yy):.2f}" stroke="#d6d3cc" stroke-width="0.2"/>')
    # мебель
    for name, r, kind in F["furn"]:
        fill = {"furn": C["furnf"], "kit": C["kit"], "app": C["app"]}[kind]
        o.append(rect(r, fill, C["furn"], 0.25))
        if name and name not in F.get("flabels", {}):
            w, h = (r[1] - r[0]) * S, (r[3] - r[2]) * S
            cx, cy = X((r[0] + r[1]) / 2), Y((r[2] + r[3]) / 2)
            rot = -90 if h > w * 1.3 and len(name) * 1.05 > w else None
            o.append(txt(cx, cy + 0.7, name, 1.95, C["flabel"], "middle", 600, rot=rot))
    for name, (lx, ly, anc) in F.get("flabels", {}).items():
        o.append(txt(X(lx), Y(ly) + 0.7, name, 1.95, C["flabel"], anc, 600, halo=True))
    # вытяжка над варочной
    if floor == 1:
        o.append(rect([220, 720, 11650, 12150], "none", C["flabel"], 0.25, ' stroke-dasharray="0.7 0.5"'))
    # стены
    for r in mp.EXT + mp.COL:
        o.append(rect(r, C["wall"]))
    for r in mp.PART:
        o.append(rect(r, C["part"]))
    for r in mp.WIN:
        o.append(rect(r, "#fff", C["win"], 0.28))
    o.append("</g>")
    # ось симметрии
    o.append(f'<line x1="{X(14600):.2f}" y1="{Y(14150):.2f}" x2="{X(14600):.2f}" y2="{Y(-500):.2f}" stroke="{C["muted"]}" '
             f'stroke-width="0.3" stroke-dasharray="3 1 0.6 1"/>')
    o.append(txt(X(14600) + 1.5, Y(3600), "ось дома — дальше зеркально", 2.0, C["muted"], "middle", 600, rot=90))

    # подписи комнат
    for name, x, y, size in F["rooms"]:
        small = name[0].islower() or name in ("ДВОР",)
        if name == "ДВОР":
            o.append(txt(X(x), Y(y), name, 3.4, "#9db48f", "middle", 700))
            continue
        o.append(txt(X(x), Y(y), name, 2.3 if small else 3.0, C["muted"] if small else C["ink"], "middle",
                     600 if small else 700, halo=True))
        if size:
            o.append(txt(X(x), Y(y) + 3.3, size, 2.1, C["muted"], "middle", 400, halo=True))

    # связи выключатель → свет (пунктир)
    lights = F["lights"]
    links, syms = [], []
    spots, strips = F.get("spots", {}), F.get("strips", {})
    for x, y, side, keys, tw, ids in F["switches"]:
        s, (cx, cy) = switch_sym(x, y, side, keys, tw)
        syms += s
        for i in ids:
            if i in spots or i in strips:
                pts = [(X(a), Y(b)) for a, b in (spots.get(i) or strips[i])]
                lx, ly = min(pts, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2)
            else:
                lx, ly, kind = light_pos(lights[i])
                if kind in ("w", "o"):
                    lx, ly = wall_light_center(lights[i])
            links.append(f'<line x1="{cx:.2f}" y1="{cy:.2f}" x2="{lx:.2f}" y2="{ly:.2f}" stroke="{C["light"]}" '
                         f'stroke-width="0.25" stroke-dasharray="0.9 0.6"/>')
    o += links
    for pts in strips.values():
        o.append(strip_line([(X(a), Y(b)) for a, b in pts]))
    for pts in spots.values():
        pp = [(X(a), Y(b)) for a, b in pts]
        o.append(f'<polyline points="{" ".join(f"{a:.2f},{b:.2f}" for a, b in pp)}" fill="none" stroke="{C["light"]}" '
                 f'stroke-width="0.2" stroke-dasharray="0.5 0.6"/>')
        for a, b in pp:
            o += spot_sym(a, b)
    if floor == 1:
        for t, (a, b) in (("1 люстра", (2200, 3300)), ("2 споты", (3500, 1100)), ("3 лента", (2200, 6630))):
            dy = -3.0 if t.startswith("1") else (3.6 if t.startswith("3") else -2.4)
            o.append(txt(X(a), Y(b) + dy, t, 1.8, C["light"], "middle", 700, halo=True))
    for key, L in lights.items():
        px, py, kind = light_pos(L)
        if kind in ("w", "o"):
            px, py = wall_light_center(L)
            o += light_sym(px, py, kind, 1.6)
            if kind == "w":
                o.append(txt(px + 2.4, py + 3.4, "бра 2,2 м", 1.8, C["light"], "start", 700, halo=True))
        else:
            o += light_sym(px, py, kind)
    o += syms
    for s in F["sockets"]:
        o += socket_sym(*s)
    for l in F["lan"]:
        o += lan_sym(*l)
    for pos, side, out, lab in F["ac"]:
        o += ac_sym(pos, side, out, lab)
    for pos, side, w, lab, col in F["panels"]:
        o += panel_sym(pos, side, w, lab, col)
    for pos, side, lab, h in F["extra"]:
        dx, dy = sym_dir(side)
        px, py = X(pos[0]) + dx * 1.2, Y(pos[1]) + dy * 1.2
        o.append(f'<rect x="{px - 1.1:.2f}" y="{py - 1.1:.2f}" width="2.2" height="2.2" fill="{C["lan"]}"/>')
        o.append(txt(px, py - 2.2, f"{lab} {h}", 1.8, C["lan"], "middle", 700, halo=True))
    # вентиляция «СамВент»
    for e in VENT:
        if e["floor"] != floor:
            continue
        x, y = e["pos"][:2]
        px, py = X(x), Y(y)
        if e.get("nrm"):
            py -= e["nrm"][1] * 1.6
        o += vent_sym(px, py)
        lab = "вент. 150" if e["kind"] == "regulator" else "питание вентилятора"
        if e.get("fan") == 3:                        # кухня: вентилятор и регулятор в одном простенке
            o.append(txt(px - 2.5, py - 1.0, "вентилятор 265", 1.8, C["vent"], "end", 700, halo=True))
            continue
        if e["kind"] == "regulator" and abs(x - 4200) < 1:
            o.append(txt(px - 2.5, py + 2.6, "регулятор 150", 1.8, C["vent"], "end", 700, halo=True))
            continue
        if e["kind"] == "regulator":
            o.append(txt(px, py + (-2.4 if e["nrm"][1] > 0 else 4.0), lab, 1.8, C["vent"], "middle", 700, halo=True))
        else:
            o.append(txt(px, py + 4.0, lab, 1.8, C["vent"], "middle", 700, halo=True))

    # масштаб
    y0 = Y(-600) + 4
    for i in range(5):
        x0 = X(0) + i * 1000 * S
        o.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{1000 * S:.2f}" height="1.2" fill="{C["ink"] if i % 2 == 0 else "#fff"}" stroke="{C["ink"]}" stroke-width="0.2"/>')
        o.append(txt(x0, y0 + 4.2, str(i), 2.0, C["muted"], "middle"))
    o.append(txt(X(0) + 5000 * S, y0 + 4.2, "5 м", 2.0, C["muted"], "middle"))
    return o


def wall_light_center(L):
    x, y, kind = L
    # бра/уличный — чуть отступив от стены
    side = "S" if y in (12000,) else ("N" if y in (12400,) else "S")
    if kind == "o" and y == 6600:
        side = "S"
    if kind == "o" and y == 12400:
        side = "N"
    dx, dy = sym_dir(side)
    return X(x) + dx * 2.0, Y(y) + dy * 2.0


# ----------------------------------------------------------------- панель справа
def panel(floor):
    x = 292
    o = []
    y = 20
    F = FLOORS[floor]
    o.append(txt(x, y, f"Электрика · {F['title'].lower()}", 6.0, C["ink"], weight=700)); y += 5.6
    o.append(txt(x, y, "левая половина дома, правая — зеркально", 3.0, C["muted"], weight=600)); y += 9

    def h(s):
        nonlocal y
        o.append(txt(x, y, s, 2.7, C["muted"], weight=700)); y += 4.8

    def line(s, color=None, size=2.75, dy=4.0, weight=400, xx=None):
        nonlocal y
        o.append(txt(xx or x, y, s, size, color, weight=weight)); y += dy

    def item(sym, s, s2=None):
        nonlocal y
        o.extend(sym(x + 3, y - 0.9))
        o.append(txt(x + 9, y, s, 2.7))
        y += 4.2
        if s2:
            o.append(txt(x + 9, y - 0.6, s2, 2.4, C["muted"]))
            y += 3.6

    def sock(col, n=1):
        def f(cx, cy):
            out = []
            for k in ([0] if n == 1 else [-1.35, 1.35]):
                out.append(f'<path d="M{cx + k - 1.25:.2f},{cy + 1.0:.2f} A1.25,1.25 0 0 1 {cx + k + 1.25:.2f},{cy + 1.0:.2f} Z" fill="{col}"/>')
            return out
        return f

    h("ОБОЗНАЧЕНИЯ")
    item(sock(C["sock"]), "розетка (две — двойная)", "число рядом — высота от пола, см;")
    y -= 0.6
    line("без числа — 30 см", C["muted"], 2.4, 4.4, xx=x + 9)
    item(sock(C["ded"]), "отдельная линия от щита", "холодильник, духовка, ПММ, конд.")
    item(sock(C["wet"]), "влагозащищённая IP44 / улица IP65")
    item(lambda cx, cy: switch_sym_at(cx, cy, 2, False), "выключатель (чёрточки = клавиши)")
    item(lambda cx, cy: switch_sym_at(cx, cy, 2, True), "проходной (свет лестницы",
         "включается с 1-го и 2-го этажа)")
    item(lambda cx, cy: light_sym(cx, cy, "c"), "люстра / светильник; пунктир — от",
         "какого выключателя он включается")
    item(lambda cx, cy: spot_sym(cx - 1.6, cy) + spot_sym(cx + 1.6, cy), "точечные светильники (споты)")
    item(lambda cx, cy: [strip_line([(cx - 3.2, cy), (cx + 3.2, cy)])], "светодиодная лента (подсветка)")
    item(lambda cx, cy: [f'<polygon points="{cx - 1.35:.2f},{cy - 1:.2f} {cx + 1.35:.2f},{cy - 1:.2f} {cx:.2f},{cy + 1.3:.2f}" fill="{C["lan"]}"/>'],
         "интернет LAN (витая пара FTP 5e)")
    item(lambda cx, cy: [f'<rect x="{cx - 3:.2f}" y="{cy - 1.1:.2f}" width="6" height="2.2" fill="#dceefa" stroke="{C["ac"]}" stroke-width="0.3"/>'],
         "кондиционер, h 2,4 м; рядом его", "розетка, к нар. блоку — трасса")
    item(lambda cx, cy: vent_sym(cx, cy), "вентиляция «СамВент»")
    if floor == 1:
        item(lambda cx, cy: [f'<rect x="{cx - 2.5:.2f}" y="{cy - 1.1:.2f}" width="5" height="2.2" fill="{C["ink"]}"/>'],
             "ЩР — электрощит, h 1,6 м")
        item(lambda cx, cy: [f'<rect x="{cx - 2:.2f}" y="{cy - 1.1:.2f}" width="4" height="2.2" fill="{C["lan"]}"/>'],
             "СЩ — щиток интернета (роутер)")
    y += 2.5

    h("СВЕТ — СКОЛЬКО КЛАВИШ")
    if floor == 1:
        line("Зал — 3 клавиши: 1 люстра, 2 споты,")
        line("   3 лента по периметру потолка.")
    line("Спальни — 2 клавиши: 1 люстра, 2 споты.")
    line("Под споты" + (" и ленту" if floor == 1 else "") + " — потолок из гипсокартона", C["muted"], 2.45, 3.5)
    line("или натяжной (опуск 8–10 см).", C["muted"], 2.45, 4.0)
    y += 2.5

    h("ВЫСОТЫ ОТ ЧИСТОГО ПОЛА")
    line("30 — обычные розетки · 70 — у кровати")
    line("90 — над письменным столом")
    line("110 — над столешницей кухни, за ТВ, в санузле")
    line("выключатели — 90 см, 10–15 см от проёма")
    y += 2.5

    if floor == 1:
        h("КУХНЯ — ПОЧЕМУ ТАК")
        line("• Мойка и посудомойка рядом: одна вода и слив.")
        line("• Холодильник — в конце ряда, не у плиты.")
        line("• Варочная — между мойкой и холодильником.")
        line("• Розетки над столешницей — не ближе 60 см")
        line("   от мойки. Розетки ПММ и духовки — в")
        line("   соседнем шкафу, чтобы их можно было выключить.")
        line("• Варочная: если газовая — нужна только")
        line("   обычная розетка 30 см для розжига.")
        y += 2.5
        h("УЧЕСТЬ")
        line("• Наружные блоки кондиционеров — не на стены")
        line("   по границе соседей (левая и северная).")
        line("• Котёл в подвале: своя линия, стабилизатор,")
        line("   кабель к термостату, датчики газа и CO.")
        line("• Дверь в ванную на кирпичном плане не видна —")
        line("   выключатель стоит в холле, уточните по месту.")
    else:
        h("ЩИТ — ЛИНИИ (НА ОДНУ ПОЛОВИНУ ДОМА)")
        rows = [("Свет 1-го этажа", "1,5", "10 А"), ("Свет 2-го этажа", "1,5", "10 А"),
                ("Розетки кухни", "2,5", "16 А, УЗО"), ("Варочная панель*", "6", "32 А"),
                ("Духовка", "2,5", "16 А"), ("Посудомойка", "2,5", "16 А, УЗО"),
                ("Холодильник", "2,5", "16 А"), ("Стирка + сушка", "2,5", "16 А, УЗО"),
                ("Розетки 1-го этажа", "2,5", "16 А, УЗО"), ("Розетки 2-го этажа", "2,5", "16 А, УЗО"),
                ("Санузлы (IP44)", "2,5", "16 А, УЗО"), ("Кондиционеры — 3 линии", "2,5", "16 А"),
                ("Вентиляция «СамВент»", "1,5", "10 А"), ("Улица и котёл (подвал)", "2,5", "16 А, УЗО")]
        o.append(txt(x + 64, y - 0.2, "мм²", 2.3, C["muted"], weight=700))
        o.append(txt(x + 76, y - 0.2, "автомат", 2.3, C["muted"], weight=700)); y += 3.8
        for i, (a, b, c) in enumerate(rows, 1):
            o.append(txt(x, y, f"{i}.", 2.6, C["muted"]))
            o.append(txt(x + 5, y, a, 2.6))
            o.append(txt(x + 64, y, b, 2.6))
            o.append(txt(x + 76, y, c, 2.6))
            y += 3.7
        line("УЗО = дифавтомат 30 мА. * если варочная газовая —", C["muted"], 2.35, 3.4)
        line("линия 4 не нужна. Кабель — ВВГнг(А)-LS, медь.", C["muted"], 2.35, 5.5)
        h("ВАЖНО")
        line("• Штробы — только вертикально и горизонтально.")
        line("• До штукатурки сфотографируйте все стены")
        line("   с рулеткой — потом не пробьёте кабель.")
        line("• В санузлах розетки — не ближе 60 см от ванны.")
        line("• Конд.: заложить трассу (медь, дренаж, кабель)")
        line("   от внутреннего блока до наружного.")
        line("• LAN тянуть от СЩ (холл 1-го эт.) к каждому ▲.")
    return o


def switch_sym_at(cx, cy, keys, tw):
    import math
    o = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="1.0" fill="#fff" stroke="{C["ink"]}" stroke-width="0.35"/>']
    base = math.radians(-50)
    for k in range(keys):
        a = base + math.radians(18) * k
        o.append(f'<line x1="{cx + math.cos(a):.2f}" y1="{cy + math.sin(a):.2f}" x2="{cx + math.cos(a) * 2.6:.2f}" '
                 f'y2="{cy + math.sin(a) * 2.6:.2f}" stroke="{C["ink"]}" stroke-width="0.35"/>')
    if tw:
        a = math.radians(130)
        o.append(f'<line x1="{cx + math.cos(a):.2f}" y1="{cy + math.sin(a):.2f}" x2="{cx + math.cos(a) * 2.6:.2f}" '
                 f'y2="{cy + math.sin(a) * 2.6:.2f}" stroke="{C["ink"]}" stroke-width="0.35"/>')
        o.append(f'<path d="M{cx:.2f},{cy - 1:.2f} A1,1 0 0 1 {cx:.2f},{cy + 1:.2f} Z" fill="{C["ink"]}"/>')
    return o


def sheet(floor):
    F = FLOORS[floor]
    head = [txt(PX0, 13, F["title"], 5.2, C["ink"], weight=700),
            txt(PX0 + 30, 13, "розетки, выключатели, свет, техника и мебель", 3.0, C["muted"], weight=600)]
    body = head + plan_svg(floor) + panel(floor)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297" '
            'font-family="DejaVu Sans, Arial, sans-serif">'
            '<rect width="420" height="297" fill="#fff"/>'
            f'<line x1="287" y1="8" x2="287" y2="289" stroke="#e3e5e7" stroke-width="0.3"/>'
            + "\n".join(body) + "</svg>")


if __name__ == "__main__":
    for f in (1, 2):
        with open(os.path.join(OUT, f"elektrika-{f}.svg"), "w", encoding="utf-8") as fh:
            fh.write(sheet(f))
    print("ok")
