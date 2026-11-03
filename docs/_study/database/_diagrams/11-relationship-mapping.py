"""11장 4절 관계를 테이블로 바꾸는 규칙: 1:N, 1:1, N:M 각각의 외래 키 위치 (light/dark PNG)."""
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


def mini_erd(d, top, a, b, kind_a, kind_b, label, sub, rule):
    P = d.P
    ym = top - 8.0
    d.box(1.0, ym - 4.5, 11.0, 9.0, P["gray"])
    d.text(6.5, ym + 1.6, label, size=11.5, weight="bold")
    d.text(6.5, ym - 2.0, sub, size=8.5, color=P["dim"])
    rect(d, 14.5, ym - 2.5, 8.5, 5.0, P["blue"], lw=1.2)
    d.text(18.75, ym, a, size=9.5, weight="bold")
    rect(d, 33.5, ym - 2.5, 8.5, 5.0, P["blue"], lw=1.2)
    d.text(37.75, ym, b, size=9.5, weight="bold")
    rel_line(d, (23.0, ym), (33.5, ym), kind_a, kind_b, (1, 0), (-1, 0))
    d.text(28.25, ym - 6.2, rule, size=9.2, color=P["accent"], weight="bold")
    d.arrow(43.5, ym, 47.5, ym, color=P["accent"], lw=2.0)


def fk(d, x1, y1, x2, y2, rad=0.0):
    d.arrow(x1, y1, x2, y2, color=d.P["violet"], lw=1.5, rad=rad)


def draw(d):
    P = d.P
    # 1:N 교수 - 강좌
    t = 63.0
    mini_erd(d, t, "교수", "강좌", "one", "zero_many", "1 : N", "교수 - 강좌",
             "N 쪽에 외래 키")
    _, px1, _, pys = tbox(d, 49.5, t - 1.5, "professor",
                          [("professor_id", "PK"), ("name", "")], 18.0)
    cx0, _, _, cys = tbox(d, 74.0, t - 1.5, "course",
                          [("course_id", "PK"), ("course_name", ""),
                           ("professor_id", "FK")], 22.0)
    fk(d, cx0, cys[2], px1, pys[0], rad=-0.25)
    # 1:1 학생 - 학생증
    t = 42.0
    mini_erd(d, t, "학생", "학생증", "one", "zero_one", "1 : 1", "학생 - 학생증",
             "외래 키 + UNIQUE")
    _, sx1, _, sys_ = tbox(d, 49.5, t - 1.5, "student",
                           [("student_id", "PK"), ("name", "")], 18.0)
    kx0, _, _, kys = tbox(d, 74.0, t - 1.5, "student_card",
                          [("card_id", "PK"), ("student_id", "FK, UQ"),
                           ("issued_at", "")], 22.0)
    fk(d, kx0, kys[1], sx1, sys_[0], rad=-0.25)
    # N:M 학생 - 강좌
    t = 21.0
    mini_erd(d, t, "학생", "강좌", "zero_many", "zero_many", "N : M",
             "학생 - 강좌", "교차 테이블")
    _, s1, _, s_ys = tbox(d, 49.5, t - 1.5, "student", [("student_id", "PK")],
                          14.5)
    e0, e1, _, e_ys = tbox(d, 67.0, t - 1.5, "enrollment",
                           [("student_id", "PK, FK"), ("course_id", "PK, FK"),
                            ("grade", "")], 19.5)
    c0, _, _, c_ys = tbox(d, 90.5, t - 1.5, "course", [("course_id", "PK")],
                          10.5, size=9)
    fk(d, e0, e_ys[0], s1, s_ys[0])
    fk(d, e1, e_ys[1], c0, c_ys[0], rad=0.3)


diagram("11-relationship-mapping", draw, w=12.4, h=7.7, xmax=103, ymax=64)
