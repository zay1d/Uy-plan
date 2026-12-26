"""Чистый план: стены, окна, проёмы, лестница, названия комнат и размеры (без мебели и инженерки).

Запуск: python3 tools/make_clean.py && node tools/render_clean.js  ->  plan/plan-chistyj.pdf, chistyj-1.png, chistyj-2.png
"""
import os

import make_plan as mp

STAIRS = [(4600, 8495, 8150, 12000), (21195, 25100, 8150, 12000)]

# ("h", x0, x1, y) — ширина, ("v", x, y0, y1) — глубина; мм
DIMS = {
    1: [("h", 200, 4200, 750), ("v", 750, 200, 6880), ("h", 25500, 29500, 750), ("v", 28950, 200, 6880),
        ("h", 200, 4200, 7700), ("v", 750, 7000, 13400), ("h", 25500, 29500, 7700), ("v", 28950, 7000, 13400),
        ("h", 4430, 7020, 4900), ("v", 5000, 4430, 6600), ("h", 22680, 25270, 4900), ("v", 24700, 4430, 6600),
        ("h", 4600, 10645, 7350), ("v", 5100, 7000, 8150), ("v", 9350, 7000, 8800),
        ("h", 18550, 25100, 7350), ("v", 24600, 7000, 8150), ("v", 19850, 7000, 8800),
        ("h", 4600, 8495, 10900), ("v", 6550, 8150, 12000), ("h", 21195, 25100, 10900), ("v", 23150, 8150, 12000),
        ("h", 8750, 10645, 10650), ("v", 10300, 10195, 12000), ("h", 8750, 10645, 9350), ("v", 10300, 9050, 10080),
        ("h", 18550, 20950, 10650), ("v", 20500, 10195, 12000), ("h", 18550, 20950, 9350), ("v", 20500, 9050, 10080),
        ("h", 10900, 14475, 7700), ("v", 11500, 7000, 12000), ("h", 14725, 18300, 7700), ("v", 17700, 7000, 12000)],
    2: [("h", 200, 4200, 750), ("v", 750, 200, 4855), ("h", 25500, 29500, 750), ("v", 28950, 200, 4855),
        ("h", 200, 2880, 5350), ("v", 750, 4975, 6880), ("h", 26820, 29500, 5350), ("v", 28950, 4975, 6880),
        ("h", 200, 2880, 7400), ("v", 750, 7000, 8400), ("h", 26820, 29500, 7400), ("v", 28950, 7000, 8400),
        ("h", 200, 4345, 9100), ("h", 200, 4200, 12700), ("v", 750, 8520, 13400),
        ("h", 25355, 29500, 9100), ("h", 25500, 29500, 12700), ("v", 28950, 8520, 13400),
        ("h", 3000, 4200, 5900), ("h", 3000, 11150, 7450), ("v", 6300, 4450, 8150), ("v", 10500, 7000, 9180),
        ("h", 25500, 26700, 5900), ("h", 18050, 26700, 7450), ("v", 23400, 4450, 8150), ("v", 19200, 7000, 9180),
        ("h", 4600, 8495, 10900), ("v", 6550, 8150, 12000), ("h", 21195, 25100, 10900), ("v", 23150, 8150, 12000),
        ("h", 8750, 11150, 9750), ("v", 10650, 9300, 12000), ("h", 18050, 20950, 9750), ("v", 20450, 9300, 12000),
        ("h", 11400, 14475, 7700), ("v", 12000, 7000, 12000), ("h", 14725, 17800, 7700), ("v", 17200, 7000, 12000)],
}

NAMES = {
    1: [("Зал", 2500, 3700), ("Зал", 27200, 3700), ("Кухня-столовая", 2500, 10300), ("Кухня-столовая", 27200, 10300),
        ("Тамбур", 6050, 5700), ("Тамбур", 23650, 5700), ("Холл", 6600, 7800), ("Холл", 22600, 7800),
        ("Лестница", 5500, 9200), ("Лестница", 24200, 9200), ("Ванная", 9450, 11350), ("Ванная", 19500, 11350),
        ("С/у", 9350, 9720), ("С/у", 19500, 9720), ("Комната", 12900, 9700), ("Комната", 16300, 9700),
        ("Двор", 14850, 3000)],
    2: [("Родители", 2400, 2800), ("Родители", 27300, 2800), ("С/у", 1800, 6150), ("С/у", 27900, 6150),
        ("Кладовая", 1800, 7900), ("Кладовая", 27900, 7900), ("Детская", 2500, 11000), ("Детская", 27200, 11000),
        ("Холл", 5200, 5300), ("Холл", 24500, 5300), ("Лестница", 5500, 9200), ("Лестница", 24200, 9200),
        ("С/у общий", 9650, 11000), ("С/у общий", 19250, 11000), ("Детская", 13250, 10000), ("Детская", 15950, 10000),
        ("Двор", 14850, 3000)],
}

sx, sy, cm = mp.sx, mp.sy, mp.cm


def text(x, y, s, rot=False):
    t = f' transform="rotate(-90 {sx(x):.0f} {sy(y):.0f})"' if rot else ""
    return f'<text class="w" x="{sx(x):.0f}" y="{sy(y):.0f}" text-anchor="middle"{t}>{s}</text>'


def build(floor):
    for lst in (mp.EXT, mp.PART, mp.COL, mp.WIN, mp.OPEN, mp.ROOMS, mp.EXTRA, mp.GAPS):
        lst.clear()
    (mp.floor1 if floor == 1 else mp.floor2)()
    W, H = mp.VB[2] - mp.VB[0], mp.VB[3] - mp.VB[1]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W / 100}mm" height="{H / 100}mm" '
         'font-family="DejaVu Sans, Arial, sans-serif">',
         '<style>.wall{fill:#333}.win{fill:#fff;stroke:#333;stroke-width:14}.winl{stroke:#333;stroke-width:14}'
         '.stair{fill:none;stroke:#aaa;stroke-width:10}.dim line{stroke:#c0392b;stroke-width:14}'
         '.dim text{font-size:230px;font-weight:700;fill:#c0392b;paint-order:stroke;stroke:#fff;stroke-width:60px}'
         '.w{font-size:190px;fill:#333;paint-order:stroke;stroke:#fff;stroke-width:50px}'
         '.name{font-size:290px;font-weight:700;fill:#1c2228;paint-order:stroke;stroke:#fff;stroke-width:70px}'
         '.title{font-size:520px;font-weight:700;fill:#111}.note{font-size:250px;fill:#555}</style>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for _, pts in mp.pdf_symbols(floor, STAIRS, []):
        p = " ".join(f"{sx(x):.0f},{sy(y):.0f}" for x, y in pts)
        o.append(f'<polyline class="stair" points="{p}"/>')
    for r in mp.EXT + mp.PART + mp.COL:
        o.append(mp.rect_svg(r, "wall"))
    for x0, x1, y0, y1 in mp.WIN:
        o.append(mp.rect_svg((x0, x1, y0, y1), "win"))
        horiz = (x1 - x0) >= (y1 - y0)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        a, b = ((x0, ym), (x1, ym)) if horiz else ((xm, y0), (xm, y1))
        o.append(f'<line class="winl" x1="{sx(a[0])}" y1="{sy(a[1])}" x2="{sx(b[0])}" y2="{sy(b[1])}"/>')
        # ширина окна
        if horiz and x1 - x0 > 600:
            yy = y1 + 110 if 12000 <= y0 < 12500 else y0 - 280
            if 4000 < y0 < 4700:
                yy = y0 - 260
            o.append(text(xm, yy, cm(x1 - x0)))
        elif not horiz and y1 - y0 > 600 and x1 - x0 >= 90:
            o.append(text(x1 + 260, ym, cm(y1 - y0), rot=True))
    for x, y, w, d in mp.OPEN:
        o.append(text(x, y - 70, cm(w)) if d == "h" else text(x + 70, y, cm(w), rot=True))
    for d in DIMS[floor]:
        o.append(mp.dim_h(d[1], d[2], d[3]) if d[0] == "h" else mp.dim_v(d[1], d[2], d[3]))
    for name, x, y in NAMES[floor]:
        o.append(f'<text class="name" x="{sx(x)}" y="{sy(y)}" text-anchor="middle">{name}</text>')
    o.append(mp.dim_h(-205, 29905, -1000))
    o.append(mp.dim_v(-750, -200, 13800))
    o.append(f'<text class="title" x="{sx(-205)}" y="900">{floor}-й этаж</text>')
    o.append(f'<text class="note" x="{sx(4200)}" y="880">размеры в сантиметрах</text>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    for f in (1, 2):
        with open(os.path.join(mp.OUT, f"chistyj-{f}.svg"), "w", encoding="utf-8") as fh:
            fh.write(build(f))
    print("ok")
