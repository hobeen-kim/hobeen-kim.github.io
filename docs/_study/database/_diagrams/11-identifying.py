"""11장 4절 식별 관계와 비식별 관계: 자식으로 내려갈 때 기본 키가 어떻게 달라지는지 (light/dark PNG)."""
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
    blue = P["blue"]
    # 식별 관계
    t = 45.0
    d.text(2.0, t + 3.2, "식별 관계", size=11, weight="bold", ha="left")
    d.text(15.5, t + 3.2, "부모의 기본 키가 자식 기본 키의 일부 (실선)", size=9,
           color=P["dim"], ha="left")
    a0, a1, _, _ = tbox(d, 2.0, t, "student", [("student_id", "PK"), ("name", "")],
                        19.0, hl={0: blue})
    b0, b1, _, _ = tbox(d, 34.0, t, "enrollment",
                        [("student_id", "PK, FK"), ("course_id", "PK, FK"),
                         ("grade", "")], 24.0, hl={0: blue, 1: blue})
    c0, c1, cyb, _ = tbox(d, 71.0, t, "attendance",
                          [("student_id", "PK, FK"), ("course_id", "PK, FK"),
                           ("class_date", "PK"), ("status", "")], 26.0,
                          hl={0: blue, 1: blue, 2: blue})
    yl = t - 1.8
    rel_line(d, (a1, yl), (b0, yl), "one", "zero_many", (1, 0), (-1, 0))
    rel_line(d, (b1, yl), (c0, yl), "one", "zero_many", (1, 0), (-1, 0))
    d.text(50.0, cyb + 0.8, "기본 키 컬럼: 1개 → 2개 → 3개", size=9.5,
           color=P["orange"], weight="bold")
    # 비식별 관계
    t = 21.0
    d.text(2.0, t + 3.2, "비식별 관계", size=11, weight="bold", ha="left")
    d.text(17.5, t + 3.2, "부모의 기본 키가 자식의 일반 컬럼(외래 키) (점선)",
           size=9, color=P["dim"], ha="left")
    a0, a1, _, _ = tbox(d, 2.0, t, "student", [("student_id", "PK"), ("name", "")],
                        19.0, hl={0: blue})
    b0, b1, byb, _ = tbox(d, 34.0, t, "enrollment",
                          [("enrollment_id", "PK"), ("student_id", "FK"),
                           ("course_id", "FK"), ("grade", "")], 24.0,
                          hl={0: blue})
    c0, c1, cyb, _ = tbox(d, 71.0, t, "attendance",
                          [("attendance_id", "PK"), ("enrollment_id", "FK"),
                           ("class_date", ""), ("status", "")], 26.0,
                          hl={0: blue})
    d.text(46.0, byb - 1.8, "UNIQUE (student_id, course_id)", size=8.5,
           color=P["dim"])
    d.text(84.0, cyb - 1.8, "UNIQUE (enrollment_id, class_date)", size=8.5,
           color=P["dim"])
    yl = t - 1.8
    rel_line(d, (a1, yl), (b0, yl), "one", "zero_many", (1, 0), (-1, 0), ls="--")
    rel_line(d, (b1, yl), (c0, yl), "one", "zero_many", (1, 0), (-1, 0), ls="--")


diagram("11-identifying", draw, w=12, h=6.0, xmax=100, ymax=50)
