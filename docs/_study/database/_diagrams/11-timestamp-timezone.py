"""11장 5절 MySQL DATETIME과 TIMESTAMP: 세션 시간대가 바뀔 때 저장값과 읽은 값 (light/dark PNG)."""
from matplotlib.patches import Circle, Rectangle

from _common import diagram


def crow_end(d, x, y, dx, dy, kind, color=None, lw=1.6, w=1.3):
    """관계선이 엔터티 테두리와 만나는 점 (x, y)에 까마귀 발(Crow's Foot) 기호를 그린다.

    (dx, dy): 엔터티에서 바깥(관계선이 뻗는 쪽)을 향하는 단위 벡터
    kind    : 'one'       정확히 하나 (||)
              'zero_one'  0 또는 하나 (o|)
              'one_many'  하나 이상 (|<)
              'zero_many' 0 이상 (o<)
    엔터티에 가까운 기호가 최대(| = 1, 까마귀 발 = N), 먼 기호가 최소(| = 1, o = 0)다.
    """
    P = d.P
    c = color or P["text"]
    px, py = -dy, dx

    def bar(t):
        cx, cy = x + dx * t, y + dy * t
        d.ax.plot([cx - px * w, cx + px * w], [cy - py * w, cy + py * w],
                  color=c, lw=lw, zorder=6, solid_capstyle="butt")

    def ring(t, r=0.75):
        d.ax.add_patch(Circle((x + dx * t, y + dy * t), r, facecolor=P["bg"],
                              edgecolor=c, lw=lw, zorder=7))

    if kind in ("one_many", "zero_many"):
        vx, vy = x + dx * 2.4, y + dy * 2.4
        for s in (-1, 0, 1):
            d.ax.plot([vx, x + px * w * s], [vy, y + py * w * s], color=c,
                      lw=lw, zorder=6)
        outer = 3.3
    else:
        bar(1.1)
        outer = 2.2
    if kind in ("one", "one_many"):
        bar(outer)
    else:
        ring(outer + 0.55)


def rel_line(d, a, b, kind_a, kind_b, dir_a, dir_b, color=None, ls="-", lw=1.6):
    """a, b: 두 엔터티 테두리 위의 점. dir_a, dir_b: 각 엔터티에서 바깥을 향하는 단위 벡터."""
    c = color or d.P["text"]
    d.ax.plot([a[0], b[0]], [a[1], b[1]], color=c, lw=lw, ls=ls, zorder=4)
    crow_end(d, a[0], a[1], dir_a[0], dir_a[1], kind_a, color=c, lw=lw)
    crow_end(d, b[0], b[1], dir_b[0], dir_b[1], kind_b, color=c, lw=lw)


def rect(d, x, y, w, h, fc, ec=None, lw=1.2, ls="-"):
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc,
                             edgecolor=ec or d.P["edge"], linewidth=lw,
                             linestyle=ls, zorder=3))


def tbox(d, x, top, name, cols, width, rh=3.0, hh=3.6, size=9.5,
         head_fc=None, hl=None):
    """세로로 컬럼을 나열한 테이블(엔터티) 상자.

    cols: [(컬럼 표시 글자, 태그)] 태그는 'PK', 'FK', 'PK, FK', 'UQ' 같은 짧은 글자
    hl  : {컬럼 순번: 칸 배경색}
    반환: (왼쪽 x, 오른쪽 x, 아래 y, {컬럼 순번: 칸 가운데 y})
    """
    P = d.P
    hl = hl or {}
    rect(d, x, top - hh, width, hh, head_fc or P["blue"], lw=1.3)
    d.text(x + width / 2, top - hh / 2, name, size=size + 0.5, weight="bold")
    ys = {}
    y = top - hh
    for i, (label, tag) in enumerate(cols):
        y -= rh
        rect(d, x, y, width, rh, hl.get(i, P["bg"]), lw=1.0)
        d.text(x + 1.2, y + rh / 2, label, size=size, ha="left")
        if tag:
            color = P["accent"] if "PK" in tag else (
                P["violet"] if "FK" in tag else P["dim"])
            d.text(x + width - 1.0, y + rh / 2, tag, size=size - 1.5,
                   color=color, ha="right", weight="bold")
        ys[i] = y + rh / 2
    return x, x + width, y, ys


def draw(d):
    P = d.P
    cols = [(16.0, 19.0), (45.0, 23.0), (78.0, 19.0)]
    heads = ["넣는 값 (세션 +09:00)", "저장된 값", "읽은 값 (세션 +00:00)"]
    for (x, w), h in zip(cols, heads):
        d.text(x + w / 2, 27.0, h, size=9.5, color=P["dim"], weight="bold")
    rows = [
        ("DATETIME", 17.0, ["2026-11-03\n12:00:00", "2026-11-03\n12:00:00",
                            "2026-11-03\n12:00:00"], ["변환 없음", "변환 없음"],
         P["gray"]),
        ("TIMESTAMP", 5.5, ["2026-11-03\n12:00:00", "2026-11-03\n03:00:00 (UTC)",
                            "2026-11-03\n03:00:00"], ["UTC로 변환", "+00:00으로 변환"],
         P["blue"]),
    ]
    for name, yc, vals, notes, fill in rows:
        d.text(1.0, yc, name, size=10.5, weight="bold", ha="left")
        for i, ((x, w), v) in enumerate(zip(cols, vals)):
            hl = name == "TIMESTAMP" and i > 0
            d.box(x, yc - 4.0, w, 8.0, P["green"] if hl else fill,
                  ec=P["accent"] if hl else None)
            d.text(x + w / 2, yc, v, size=9.5, weight="bold" if hl else "normal")
        for j in range(2):
            xa = cols[j][0] + cols[j][1] + 0.4
            xb = cols[j + 1][0] - 0.4
            d.arrow(xa, yc, xb, yc, color=P["accent"], lw=1.8)
            d.text((xa + xb) / 2, yc + 2.0, notes[j], size=8.5, color=P["dim"])


diagram("11-timestamp-timezone", draw, w=11.2, h=3.27, xmax=99, ymax=29)
