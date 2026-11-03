"""11장 3절 ERD 예시: 학교 수강 시스템의 네 엔터티와 관계를 IE(까마귀 발) 표기로 그린다 (light/dark PNG)."""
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
            color = P["violet"] if tag == "FK" else (
                P["accent"] if "PK" in tag else P["dim"])
            d.text(x + width - 1.0, y + rh / 2, tag, size=size - 1.5,
                   color=color, ha="right", weight="bold")
        ys[i] = y + rh / 2
    return x, x + width, y, ys


ENTITIES = {
    "PROFESSOR": [("int", "professor_id", "PK"), ("varchar", "name", ""),
                  ("varchar", "department", "")],
    "COURSE": [("int", "course_id", "PK"), ("varchar", "course_name", ""),
               ("int", "credits", ""), ("int", "professor_id", "FK")],
    "STUDENT": [("int", "student_id", "PK"), ("varchar", "name", ""),
                ("varchar", "major", ""), ("date", "birth_date", "")],
    "ENROLLMENT": [("int", "student_id", "PK, FK"), ("int", "course_id", "PK, FK"),
                   ("char", "grade", ""), ("date", "enrolled_at", "")],
}


def entity(d, x, top, name, rows, w=(7.5, 14.5, 7.5), rh=3.2, hh=4.0):
    P = d.P
    W = sum(w)
    rect(d, x, top - hh, W, hh, P["blue"], lw=1.3)
    d.text(x + W / 2, top - hh / 2, name, size=10.5, weight="bold")
    y = top - hh
    for t, n, k in rows:
        y -= rh
        rect(d, x, y, W, rh, P["bg"], lw=1.0)
        d.text(x + 1.0, y + rh / 2, t, size=9, color=P["dim"], ha="left")
        d.text(x + w[0] + 0.5, y + rh / 2, n, size=9.5, ha="left")
        if k:
            color = P["accent"] if "PK" in k else P["violet"]
            d.text(x + W - 0.8, y + rh / 2, k, size=8.5, color=color,
                   ha="right", weight="bold")
    return x, x + W, y


def draw(d):
    P = d.P
    t1, t2 = 46.0, 18.5
    px0, px1, pyb = entity(d, 5, t1, "PROFESSOR", ENTITIES["PROFESSOR"])
    cx0, cx1, cyb = entity(d, 64, t1, "COURSE", ENTITIES["COURSE"])
    sx0, sx1, syb = entity(d, 5, t2, "STUDENT", ENTITIES["STUDENT"])
    ex0, ex1, eyb = entity(d, 64, t2, "ENROLLMENT", ENTITIES["ENROLLMENT"])
    ya = t1 - 5.6
    rel_line(d, (px1, ya), (cx0, ya), "one", "zero_many", (1, 0), (-1, 0),
             ls="--")
    d.text((px1 + cx0) / 2, ya + 1.6, "담당", size=10, color=P["dim"])
    xm = (cx0 + cx1) / 2
    rel_line(d, (xm, cyb), (xm, t2), "one", "zero_many", (0, -1), (0, 1))
    d.text(xm + 2.0, (cyb + t2) / 2, "포함", size=10, color=P["dim"], ha="left")
    yb = t2 - 5.6
    rel_line(d, (sx1, yb), (ex0, yb), "one", "zero_many", (1, 0), (-1, 0))
    d.text((sx1 + ex0) / 2, yb + 1.6, "수강신청", size=10, color=P["dim"])


diagram("11-erd-school", draw, w=9.6, h=4.66, xmax=98, ymax=47.5)
