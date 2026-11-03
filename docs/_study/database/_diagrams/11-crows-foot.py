"""11장 3절 IE(까마귀 발) 표기 읽는 법: 교수와 강좌 관계의 양 끝 기호와 기호 네 가지 (light/dark PNG)."""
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


LEGEND = [
    ("one", "정확히 하나", "최소 1, 최대 1"),
    ("zero_one", "0 또는 하나", "최소 0, 최대 1"),
    ("one_many", "하나 이상", "최소 1, 최대 N"),
    ("zero_many", "0 이상", "최소 0, 최대 N"),
]


def draw(d):
    P = d.P
    # 위: 교수 ||----o< 강좌
    yb = 33.0
    rect(d, 6, yb - 3.5, 16, 7, P["blue"], lw=1.3)
    d.text(14, yb, "교수", size=11, weight="bold")
    rect(d, 78, yb - 3.5, 16, 7, P["blue"], lw=1.3)
    d.text(86, yb, "강좌", size=11, weight="bold")
    rel_line(d, (22, yb), (78, yb), "one", "zero_many", (1, 0), (-1, 0))
    d.text(50, yb + 1.8, "담당", size=10, color=P["dim"])
    d.text(23.0, yb - 5.0, "교수 쪽 기호 ||", size=9.5, color=P["accent"],
           weight="bold", ha="left")
    d.text(23.0, yb - 7.6, "강좌 하나의 담당 교수: 정확히 1명", size=9.5,
           ha="left")
    d.text(77.0, yb - 5.0, "강좌 쪽 기호 o<", size=9.5, color=P["accent"],
           weight="bold", ha="right")
    d.text(77.0, yb - 7.6, "교수 한 명의 강좌: 0개 이상", size=9.5, ha="right")
    # 아래: 기호 네 가지
    d.ax.plot([2, 98], [20.5, 20.5], color=P["edge"], lw=0.8, ls=":", zorder=2)
    for i, (kind, name, rng) in enumerate(LEGEND):
        x = 4 + i * 24.5
        rect(d, x + 15.5, 11.5, 3.0, 6.0, P["gray"], lw=1.0)
        d.ax.plot([x + 1.0, x + 15.5], [14.5, 14.5], color=P["text"], lw=1.6,
                  zorder=4)
        crow_end(d, x + 15.5, 14.5, -1, 0, kind)
        d.text(x + 9.5, 7.0, name, size=10, weight="bold")
        d.text(x + 9.5, 3.8, rng, size=9, color=P["dim"])


diagram("11-crows-foot", draw, w=11, h=4.3, xmax=100, ymax=39)
