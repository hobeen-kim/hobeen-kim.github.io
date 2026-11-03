"""11장 1절 개념, 논리, 물리 모델: 같은 교수-강좌 관계가 단계마다 어떻게 구체화되는지 (light/dark PNG)."""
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


def panel(d, x, w, label, sub):
    P = d.P
    d.box(x, 1.5, w, 49.0, P["chip"], lw=1.0)
    d.text(x + w / 2, 54.0, label, size=11, weight="bold")
    d.text(x + w / 2, 47.6, sub, size=9, color=P["dim"])


def draw(d):
    P = d.P
    # 개념 모델
    panel(d, 1.0, 28.0, "개념 모델", "무엇이 있고 어떻게 이어지나")
    rect(d, 7.0, 35.5, 16.0, 7.0, P["blue"], lw=1.3)
    d.text(15.0, 39.0, "교수", size=11, weight="bold")
    rect(d, 7.0, 7.0, 16.0, 7.0, P["blue"], lw=1.3)
    d.text(15.0, 10.5, "강좌", size=11, weight="bold")
    rel_line(d, (15.0, 35.5), (15.0, 14.0), "one", "zero_many", (0, -1), (0, 1))
    d.text(17.0, 25.0, "담당", size=10, color=P["dim"], ha="left")
    # 논리 모델
    panel(d, 31.0, 31.0, "논리 모델", "테이블, 컬럼, 키")
    x0, x1, yb, _ = tbox(d, 34.0, 44.0, "PROFESSOR",
                         [("professor_id", "PK"), ("name", ""), ("department", "")],
                         25.0)
    tbox(d, 34.0, 22.0, "COURSE",
         [("course_id", "PK"), ("course_name", ""), ("credits", ""),
          ("professor_id", "FK")], 25.0)
    rel_line(d, (46.5, yb), (46.5, 22.0), "one", "zero_many", (0, -1), (0, 1),
             ls="--")
    # 물리 모델
    panel(d, 64.0, 35.0, "물리 모델", "MySQL 타입, 제약, 인덱스")
    x0, x1, yb, _ = tbox(d, 66.0, 44.0, "professor",
                         [("professor_id INT", "PK"), ("name VARCHAR(50)", ""),
                          ("department VARCHAR(50)", "")], 31.0, size=8.8)
    tbox(d, 66.0, 22.0, "course",
         [("course_id INT", "PK"), ("course_name VARCHAR(100)", ""),
          ("credits TINYINT", ""), ("professor_id INT NOT NULL", "FK"),
          ("INDEX (professor_id)", "")], 31.0, size=8.8,
         hl={4: P["green"]})
    rel_line(d, (81.5, yb), (81.5, 22.0), "one", "zero_many", (0, -1), (0, 1),
             ls="--")


diagram("11-model-levels", draw, w=12, h=6.96, xmax=100, ymax=58)
