"""Вентиляция по схеме «СамВент»: приток через стеновые клапаны, вытяжка вентиляторами.

Порядок движения воздуха (каждая половина дома, вторая — зеркально):
  1. ЧИСТАЯ зона: уличный воздух входит в спальни и зал через клапаны в наружных стенах.
  2. ПЕРЕХОД: из комнаты под дверью (щель 2 см) в коридор / холл.
  3. ГРЯЗНАЯ зона: вытягивается из санузлов, кладовой-постирочной и кухни и выбрасывается
     трубой по задней стене выше кровли (кровлю не сверлим).
Приток комнаты задаётся её клапанами и щелью под дверью, а не тем, из какого санузла тянет труба.
Сопротивления веток и настройка дросселей — функция aero().

Координаты — мм в системе осей чертежа (ось 1 = X 0, ось А = Y 0), Z — от пола 1-го этажа.
Правая половина: крыло и лестница — зеркало по X = 14850, центр — по оси 5 (X = 14600).
Используется в export_model.py (3D-приложение), make_samvent.py (чертёж) и make_elektrika.py.
"""
import math

import make_plan as mp

FL2 = 3300
C2 = FL2 + 3050                # потолок 2-го этажа
ROOF = C2 + 250
Z_DUCT = C2 - 100              # гибкие трубы под потолком (короб ~10 см)
Z_FALSE = FL2 + 2450           # подшивной потолок санузлов и кладовой — там стоят вытяжные решётки
Z_VALVE = FL2 + 2100           # приточный клапан: 2,1 м от пола
Z_VALVE_HIGH = FL2 + 2650      # над окном
C1 = 3050                      # потолок 1-го этажа
Z_DUCT1 = C1 - 100
Z_FALSE1 = 2450
Z_VALVE1, Z_VALVE_HIGH1 = 2100, 2650
PIPE = 90                      # гибкая антибактериальная труба Ø90
PIPE_INNER = 0.075             # внутренний диаметр гофрированной трубы Ø90, м
PIPE_FLOW = 45                 # м³/ч на одну трубу Ø90 (тихо, ~2,8 м/с)
VALVE_FLOW = 45                # м³/ч на клапан Ø125: требование к клапану — не меньше при 20 Па с фильтром
VALVE_DP = 20                  # разрежение в доме, на которое рассчитаны клапаны, Па
ROOF_OUT = 7600                # верх выброса: на ~1 м выше кровли
RHO = 1.2

WING_AXIS, CENTER_AXIS, PART_X = 29700, 29200, 8620

ROOMS = [
    # id, название, людей, площадь, расход м³/ч (= число клапанов × 45), этаж
    ("R", "Родители", 2, 18.6, 90, 2),
    ("D1", "Детская (крыло)", 1, 20.0, 90, 2),
    ("D2", "Детская (центр)", 2, 15.4, 90, 2),
    ("G1", "Зал (воздух дальше идёт на кухню)", 4, 26.7, 135, 1),
    ("K1", "Комната (центр)", 2, 17.9, 90, 1),
]


def offset_path(pts, o):
    """Сдвиг ортогональной ломаной на o мм влево по ходу (для пучка параллельных труб)."""
    def nrm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        return -dy / L, dx / L
    out = []
    for i, p in enumerate(pts):
        n1 = nrm(pts[i - 1], p) if i > 0 else None
        n2 = nrm(p, pts[i + 1]) if i < len(pts) - 1 else None
        if n1 and n2:
            nx, ny = n1[0] + n2[0], n1[1] + n2[1]
            if abs(n1[0] - n2[0]) < 1e-6 and abs(n1[1] - n2[1]) < 1e-6:
                nx, ny = n1
        else:
            nx, ny = n1 or n2
        out.append([round(p[0] + nx * o), round(p[1] + ny * o)] + list(p[2:]))
    return out


def left_side():
    rooms = {r: {"id": r, "name": n, "people": p, "area": a, "flow": q, "floor": f, "reserve": False}
             for r, n, p, a, q, f in ROOMS}
    # --- приточные клапаны: pos — грань стены со стороны комнаты, n — внутрь комнаты.
    # Правила: дальше от двери комнаты, над окном или сбоку от него (под окном радиатор — тёплый поток
    # подхватывает холодный воздух), не над кроватью и не ближе 0,5 м от кондиционера.
    def V(floor, room, x, y, z, n, hole, wall, frm, off):
        return {"floor": floor, "room": room, "pos": [x, y, z], "n": n, "hole": hole, "wall": wall, "from": frm, "off": off}
    valves = [
        V(2, "R", 700, 200, Z_VALVE, [0, 1], [700, 0], "стена с окном (фасад), слева от окна", "угол у оси 1", 500),
        V(2, "R", 2200, 200, Z_VALVE_HIGH, [0, 1], [2200, 0], "стена с окном (фасад), над окном", "над окном", 0),
        V(2, "D1", 4200, 12650, Z_VALVE_HIGH, [-1, 0], [4400, 12650], "стена с окном во дворик, над окном", "над окном", 0),
        V(2, "D1", 4200, 13150, Z_VALVE_HIGH, [-1, 0], [4400, 13150], "стена с окном во дворик, над окном", "над окном", 0),
        V(2, "D2", 12150, 12000, Z_VALVE_HIGH, [0, -1], [12150, 12200], "задняя стена с окном, над окном", "над окном", 0),
        V(2, "D2", 13150, 12000, Z_VALVE_HIGH, [0, -1], [13150, 12200], "задняя стена с окном, над окном", "над окном", 0),
        V(1, "G1", 2200, 200, Z_VALVE_HIGH1, [0, 1], [2200, 0], "стена с окном (фасад), над окном", "над окном", 0),
        V(1, "G1", 3700, 200, Z_VALVE1, [0, 1], [3700, 0], "стена с окном (фасад), справа от окна", "угол у оси 2", 500),
        V(1, "G1", 4200, 1200, Z_VALVE1, [-1, 0], [4400, 1200], "боковая стена со стороны двора", "южный угол", 1000),
        V(1, "K1", 13150, 7000, Z_VALVE_HIGH1, [0, 1], [13150, 6800], "стена с окном во двор, над окном", "над окном", 0),
        V(1, "K1", 13900, 12000, Z_VALVE1, [0, -1], [13900, 12200], "задняя стена, справа от окна", "правый угол", 575),
    ]
    # --- вытяжки и пучки труб Ø90 до коллектора; fan — номер вентилятора
    fans = [
        {"n": 1, "floor": 2, "rect": [7250, 8350, 11450, 11950], "z": [C2 - 400, C2],
         "where": "под потолком лестницы, в углу у задней стены"},
        {"n": 2, "floor": 1, "rect": [9050, 10450, 11300, 11850], "z": [C1 - 400, C1],
         "where": "в подшивном потолке ванной 1-го эт., у задней стены"},
        {"n": 3, "floor": 1, "rect": [3900, 4200, 12050, 12350], "z": [2500, 2800],
         "where": "канальный, в коробе под потолком кухни, у стены со стороны дворика"},
    ]
    exhausts = [
        {"floor": 2, "fan": 1, "id": "В1", "name": "Санузел у родителей", "pos": [1540, 5900], "flow": 90, "pipes": 2,
         "air_from": "R", "path": [[1540, 5900], [1540, 7400], [4900, 7400], [4900, 11700], [7250, 11700]], "offs": [-150, -50]},
        {"floor": 2, "fan": 1, "id": "В2", "name": "Кладовая-стирка", "pos": [2200, 7900], "flow": 60, "pipes": 2,
         "air_from": "D1", "path": [[2200, 7900], [2200, 7400], [4900, 7400], [4900, 11700], [7250, 11700]], "offs": [50, 150]},
        {"floor": 2, "fan": 1, "id": "В3", "name": "Общий санузел", "pos": [9950, 10800], "flow": 120, "pipes": 3,
         "air_from": "D2", "path": [[9950, 10800], [9950, 11700], [8350, 11700]], "offs": [-100, 0, 100]},
        {"floor": 1, "fan": 2, "id": "В4", "name": "Ванная 1-го эт.", "pos": [9300, 10600], "flow": 80, "pipes": 2,
         "air_from": "K1", "path": [[9300, 10600], [9300, 11300]], "offs": [-60, 60]},
        {"floor": 1, "fan": 2, "id": "В5", "name": "Санузел 1-го эт.", "pos": [10000, 9560], "flow": 60, "pipes": 2,
         "air_from": "G1", "path": [[10000, 9560], [10000, 11300]], "offs": [-60, 60]},
        {"floor": 1, "fan": 3, "id": "В6", "name": "Кухня (над плитой)", "pos": [700, 11800], "flow": 100, "pipes": 1, "d": 125,
         "air_from": "G1", "path": [[700, 11800], [700, 12200], [3900, 12200]], "offs": [0]},
    ]
    # --- выбросы: сквозь заднюю стену и вверх по ней в одном утеплённом коробе, выше кровли
    outlets = [
        {"floor": 2, "fan": 1, "d": 160, "pts": [[7800, 11950, C2 - 200], [7800, 12500, C2 - 200],
                                                 [10150, 12500, C2 - 200], [10150, 12500, ROOF_OUT]]},
        {"floor": 1, "fan": 2, "d": 160, "pts": [[10350, 11850, C1 - 200], [10350, 12500, C1 - 200], [10350, 12500, ROOF_OUT]]},
        {"floor": 1, "fan": 3, "d": 125, "pts": [[4200, 12200, 2650], [4750, 12200, 2650], [4750, 12500, 2650],
                                                 [9950, 12500, 2650], [9950, 12500, ROOF_OUT]]},
    ]
    # щели под дверями
    doors = [
        {"floor": 2, "pos": [2330, 4915], "dir": "h"},     # родители → их санузел
        {"floor": 2, "pos": [3650, 4915], "dir": "h"},     # родители → коридор
        {"floor": 2, "pos": [3650, 8460], "dir": "h"},     # детская (крыло) → коридор
        {"floor": 2, "pos": [2940, 7615], "dir": "v"},     # коридор → кладовая
        {"floor": 2, "pos": [11275, 7700], "dir": "v"},    # детская (центр) → холл
        {"floor": 2, "pos": [9950, 9240], "dir": "h"},     # холл → общий санузел
        {"floor": 1, "pos": [4400, 5600], "dir": "v"},     # зал → тамбур
        {"floor": 1, "pos": [10770, 7700], "dir": "v"},    # комната → холл
        {"floor": 1, "pos": [9800, 8925], "dir": "h"},     # холл → санузел
    ]
    for d in doors:
        d["label"] = "щель 2 см"
    # путь воздуха (стрелки на чертеже)
    flows = [(2, p) for p in (
        [[700, 500], [1300, 2900], [2330, 4600], [2000, 5600]],
        [[2200, 500], [2500, 2900], [2330, 4600]],
        [[3900, 12700], [2400, 11000], [3650, 8800], [3650, 7600], [2500, 7800]],
        [[12650, 11600], [12500, 9200], [11500, 7700], [10400, 7800], [9950, 9800]],
    )] + [(1, p) for p in (
        [[2200, 500], [2400, 3500], [4400, 5600], [5700, 5900], [6200, 7700]],
        [[4000, 1300], [3000, 3600]],
        [[6200, 7700], [4800, 9300], [3400, 11900]],
        [[6200, 7700], [8600, 8300], [9800, 9200]],
        [[13150, 7300], [12900, 8800], [11000, 7700], [9900, 8300], [9400, 9300]],
        [[13900, 11700], [12700, 10000], [11000, 7700]],
    )]
    flows = [{"floor": f, "pts": p} for f, p in flows]
    CAB = "ВВГнг 3×1,5 мм²"
    def fan_el(floor, n, x, y, z, num, where, h, reg):
        return {"floor": floor, "n": n, "kind": "fan_power", "pos": [x, y, z], "name": f"Питание вентилятора {num}", "fan": num,
                "where": where, "h": h, "cable": f"{CAB} через регулятор ({reg})", "route": "регулятор → вверх → под потолком"}
    def reg_el(floor, n, x, y, z, nrm, num, where):
        return {"floor": floor, "n": n, "kind": "regulator", "pos": [x, y, z], "nrm": nrm, "name": f"Регулятор вентилятора {num}",
                "where": where, "h": "1,5 м от пола", "cable": f"{CAB} от щита (автомат 10 А)", "route": "щит → регулятор"}
    elec = [
        fan_el(2, 1, 7800, 11400, C2 - 250, 1, "коробка у вентилятора, под потолком лестницы", "3,0 м", 2),
        reg_el(2, 2, 7300, 7000, FL2 + 1500, [0, 1], 1, "холл 2-го эт., на стене у окна"),
        fan_el(1, 3, 9050, 11550, C1 - 250, 2, "коробка в потолке ванной 1-го эт.", "2,8 м", 4),
        reg_el(1, 4, 9000, 8800, 1500, [0, -1], 2, "холл 1-го эт., у двери санузла"),
        fan_el(1, 5, 4200, 12100, 2650, 3, "у настенного вентилятора на кухне", "2,65 м", 6),
        reg_el(1, 6, 4200, 12100, 1500, [-1, 0], 3, "кухня, в простенке у окна"),
    ]
    def W(floor, pts):
        return {"floor": floor, "kind": "power", "pts": pts}
    wires = [
        W(2, [[7300, 7000, FL2 + 1500], [7300, 7000, C2 - 60], [7300, 11400, C2 - 60], [7800, 11400, C2 - 60], [7800, 11400, C2 - 250]]),
        W(2, [[7300, 7000, FL2 + 1500], [7300, 7000, FL2 + 150]]),
        W(1, [[9000, 8800, 1500], [9000, 8800, C1 - 60], [9000, 11550, C1 - 60], [9050, 11550, C1 - 60], [9050, 11550, C1 - 250]]),
        W(1, [[9000, 8800, 1500], [9000, 8800, 150]]),
        W(1, [[4200, 12100, 1500], [4200, 12100, 2650]]),
        W(1, [[4200, 12100, 1500], [4200, 12100, 150]]),
    ]
    return rooms, valves, fans, exhausts, outlets, doors, flows, elec, wires


def wall_rects(floor=2):
    for lst in (mp.EXT, mp.PART, mp.COL, mp.WIN, mp.OPEN, mp.ROOMS, mp.EXTRA, mp.GAPS):
        lst.clear()
    (mp.floor1 if floor == 1 else mp.floor2)()
    return [list(r) for r in mp.EXT + mp.PART + mp.COL + mp.GAPS]


def crossings(pts, walls):
    """Точки, где горизонтальный (в плане) отрезок трубы проходит сквозь стену."""
    out = []
    for a, b in zip(pts, pts[1:]):
        if a[2] != b[2]:
            continue
        for r in walls:
            if a[1] == b[1] and r[2] < a[1] < r[3]:
                lo, hi = sorted((a[0], b[0]))
                if lo < r[0] and hi > r[1] and r[1] - r[0] < 500:
                    out.append([(r[0] + r[1]) / 2, a[1], a[2]])
            if a[0] == b[0] and r[0] < a[0] < r[1]:
                lo, hi = sorted((a[1], b[1]))
                if lo < r[2] and hi > r[3] and r[3] - r[2] < 500:
                    out.append([a[0], (r[2] + r[3]) / 2, a[2]])
    return out


def side(sign):
    rooms, valves, fans, exhausts, outlets, doors, flows, elec, wires = left_side()
    walls = {1: wall_rects(1), 2: wall_rects(2)}
    tag = "Л" if sign == "L" else "П"
    zd = {1: Z_DUCT1, 2: Z_DUCT}
    zf = {1: Z_FALSE1, 2: Z_FALSE}
    ducts, grilles, holes = [], [], []
    for v in valves:
        grilles.append({"floor": v["floor"], "room": v["room"], "type": "sup", "kind": "valve", "pos": v["pos"], "n": v["n"],
                        "flow": VALVE_FLOW, "wall": v["wall"], "from": v["from"], "off": v["off"]})
        holes.append({"pos": v["hole"] + [v["pos"][2]], "d": 130, "wall": v["wall"], "what": "приточный клапан Ø125"})
    for e in exhausts:
        f = e["floor"]
        d = e.get("d", PIPE)
        z_grille = 2650 if d != PIPE else zf[f]                      # на кухне — в коробе над плитой
        grilles.append({"floor": f, "room": e["air_from"], "type": "eta", "kind": "ceiling",
                        "pos": e["pos"] + [z_grille], "n": [0, 0], "flow": e["flow"], "id": e["id"],
                        "where": e["name"], "wall": e["name"].lower(), "from": "", "off": 0})
        for o in e["offs"]:
            p = [pt + [zd[f]] for pt in offset_path(e["path"], o)]
            p = [[p[0][0], p[0][1], z_grille]] + p
            if d != PIPE:
                p = [[x, y, 2850] for x, y, z in p]
                p[0][2] = z_grille
            ducts.append({"floor": f, "type": "eta", "d": d, "zone": "flex", "room": e["air_from"], "exhaust": e["id"],
                          "flow": round(e["flow"] / e["pipes"]), "pts": p})
            for c in crossings(p, walls[f]):
                holes.append({"pos": c, "d": d + 20, "wall": "перегородка", "what": f"труба Ø{d} ({e['id']})"})
    fan_flow = {fn["n"]: sum(e["flow"] for e in exhausts if e["fan"] == fn["n"]) for fn in fans}
    for ol in outlets:
        ducts.append({"floor": ol["floor"], "type": "eha", "d": ol["d"], "zone": "stack", "flow": fan_flow[ol["fan"]],
                      "fan": ol["fan"], "pts": ol["pts"]})
        x, y, z = ol["pts"][0]
        hp = [4400, y, z] if ol["fan"] == 3 else [x, 12200, z]
        holes.append({"pos": hp, "d": ol["d"] + 20, "wall": "простенок кухни" if ol["fan"] == 3 else "задняя стена (ось Г)",
                      "what": f"выброс Ø{ol['d']} (вентилятор {ol['fan']})"})

    def mp_(p):
        if sign == "L":
            return list(p)
        ax = WING_AXIS if p[0] < PART_X else CENTER_AXIS
        return [ax - p[0]] + list(p[1:])

    def mr(r):
        if sign == "L":
            return list(r)
        ax = WING_AXIS if (r[0] + r[1]) / 2 < PART_X else CENTER_AXIS
        return [ax - r[1], ax - r[0], r[2], r[3]]

    flip = (lambda n: [-n[0], n[1]]) if sign == "R" else (lambda n: list(n))
    for d in ducts:
        d["v"] = round(d["flow"] / 3600 / (math.pi * (d["d"] / 2000) ** 2), 1)
    units = []
    for fn in fans:
        units.append({"floor": fn["floor"], "n": fn["n"], "rect": mr(fn["rect"]), "z": fn["z"], "flow": fan_flow[fn["n"]],
                      "name": f"Вентилятор {fn['n']} {tag}", "where": fn["where"]})
    total = sum(r["flow"] for r in rooms.values())
    return {
        "side": sign, "tag": tag, "rooms": list(rooms.values()), "total": total, "totalWithReserve": total,
        "unit": units[0], "units": units, "shafts": [],
        "ducts": [dict(d, pts=[mp_(p) for p in d["pts"]]) for d in ducts],
        "grilles": [dict(g, pos=mp_(g["pos"]), n=flip(g["n"])) for g in grilles],
        "holes": [dict(h, pos=mp_(h["pos"])) for h in holes],
        "exhausts": [dict(e, pos=mp_(e["pos"]), path=[mp_(p) for p in e["path"]]) for e in exhausts],
        "doors": [dict(dd, pos=mp_(dd["pos"])) for dd in doors],
        "flows": [dict(f, pts=[mp_(p) for p in f["pts"]]) for f in flows],
        "elec": [dict(e, pos=mp_(e["pos"]), nrm=flip(e["nrm"]) if e.get("nrm") else None) for e in elec],
        "wires": [dict(w, pts=[mp_(p) for p in w["pts"]]) for w in wires],
        "outlets": [dict(o, pts=[mp_(p) for p in o["pts"]]) for o in outlets],
    }


def pipe_length(d):
    """Длина гибких труб Ø90 на весь дом, м (с запасом 15 %)."""
    L = 0
    for s in d["sides"]:
        for du in s["ducts"]:
            if du["zone"] == "flex" and du["d"] == PIPE:
                for a, b in zip(du["pts"], du["pts"][1:]):
                    L += abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
    return round(L / 1000 * 1.15)


def aero():
    """Сопротивление каждой вытяжной трубы при расчётном расходе, настройка дросселей и рабочая точка вентиляторов."""
    rooms, valves, fans, exhausts, outlets, doors, flows, elec, wires = left_side()
    door = RHO / 2 * (90 / 3600 / (0.9 * 0.02) / 0.65) ** 2          # щель 2 см × 90 см при 90 м³/ч
    out = []
    for fn in fans:
        br = []
        for e in (e for e in exhausts if e["fan"] == fn["n"]):
            if not e["pipes"]:
                continue
            D = e["d"] / 1000 if "d" in e else PIPE_INNER
            q = e["flow"] / e["pipes"] / 3600
            v = q / (math.pi * D ** 2 / 4)
            re = v * D / 1.5e-5
            lam = 1.15 * 0.316 / re ** 0.25
            # средняя труба пучка: длина в плане + подъём от решётки
            zf, zd = (Z_FALSE, Z_DUCT) if e["floor"] == 2 else (Z_FALSE1, Z_DUCT1)
            pts = e["path"]
            L = sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pts, pts[1:])) / 1000 + (zd - zf) / 1000
            bends = len(pts) - 2 + 1
            zeta = 2.0 + 0.4 * bends + 1.5                              # решётка, повороты, вход в коллектор
            dp = (lam * L / D + zeta) * RHO * v * v / 2
            br.append({"id": e["id"], "name": e["name"], "flow": e["flow"], "pipes": e["pipes"], "L": round(L, 1),
                       "v": round(v, 1), "dp": round(dp)})
        worst = max((b["dp"] for b in br), default=0)
        for b in br:
            b["damper"] = worst - b["dp"]                               # сколько добавить дросселем
        ol = next(o for o in outlets if o["fan"] == fn["n"])
        q = sum(e["flow"] for e in exhausts if e["fan"] == fn["n"])
        v = q / 3600 / (math.pi * (ol["d"] / 1000) ** 2 / 4)
        L = sum(math.dist(a, b) for a, b in zip(ol["pts"], ol["pts"][1:])) / 1000
        stack = (0.025 * L / (ol["d"] / 1000) + 0.4 * 3 + 1.5) * RHO * v * v / 2      # труба, 3 поворота, зонт
        silencer = 10
        total = VALVE_DP + door + worst + silencer + stack
        out.append({"fan": fn["n"], "flow": q, "branches": br, "valve": VALVE_DP, "door": round(door), "worst": worst,
                    "silencer": silencer, "stack": round(stack), "pa": int(math.ceil(total / 10) * 10),
                    "stack_len": round(L, 1)})
    return out


def data():
    return {
        "system": "samvent",
        "unitCapacity": 400, "aero": aero(),
        "levels": {"fl2": FL2, "ceiling2": C2, "roof": ROOF, "duct2": Z_DUCT, "duct1": 2900, "ground": 100},
        "sides": [side("L"), side("R")],
    }


if __name__ == "__main__":
    d = data()
    for s in d["sides"]:
        print(s["tag"], "итого", s["total"], [(u["name"], u["flow"]) for u in s["units"]],
              "труб", len([x for x in s["ducts"] if x["zone"] == "flex"]), "отверстий", len(s["holes"]))
        for h in s["holes"]:
            print("   ", h["what"], h["pos"])
    print("гибкой трубы Ø90 на дом, м:", pipe_length(d))
    for a in d["aero"]:
        print(a)
