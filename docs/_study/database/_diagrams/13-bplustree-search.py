"""13장: B+Tree에서 id = 50 찾기와 id BETWEEN 40 AND 90 범위 읽기."""
from _common import diagram
from matplotlib.lines import Line2D

CW, CH = 6.0, 5.0


def keys_node(d, cx, y, keys, fc, ec=None, lw=1.2):
    x = cx - len(keys) * CW / 2
    for i, k in enumerate(keys):
        d.box(x + i * CW, y, CW, CH, fc, ec=ec, lw=lw, r=0.01)
        d.text(x + i * CW + CW / 2, y + CH / 2, str(k), size=10, weight="bold")
    return x, x + len(keys) * CW


def line(d, x1, y1, x2, y2, color=None, lw=1.1):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=color or d.P["edge"], lw=lw, zorder=2))


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    yr, yb, yl = 47, 31, 13
    # 레벨 이름
    d.text(2, yr + CH / 2, "루트", size=10.5, weight="bold", ha="left")
    d.text(2, yb + CH / 2, "브랜치", size=10.5, weight="bold", ha="left")
    d.text(2, yl + CH / 2, "리프", size=10.5, weight="bold", ha="left")

    # 루트
    rl, rr = keys_node(d, 62, yr, [30, 70], P["blue"], ec=A, lw=2.2)
    # 브랜치
    branches = [(24, [10, 20]), (62, [40, 50]), (100, [80, 90])]
    leaves = [[10, 20, 29], [40, 50, 69], [80, 90, 99]]
    leaf_x = [[12, 24, 36], [50, 62, 74], [88, 100, 112]]
    root_ptr = [rl, rl + CW, rr]
    in_range = {40, 50, 69, 80, 90}
    for bi, ((bc, bk), lk, lx) in enumerate(zip(branches, leaves, leaf_x)):
        hl_branch = bi == 1
        bl, br = keys_node(d, bc, yb, bk, P["blue"], ec=A if hl_branch else None,
                           lw=2.2 if hl_branch else 1.2)
        line(d, root_ptr[bi], yr, bc, yb + CH, color=A if hl_branch else None,
             lw=2.6 if hl_branch else 1.1)
        ptr = [bl, bl + CW, br]
        for li, (k, x) in enumerate(zip(lk, lx)):
            target = k == 50
            fc = P["brown"] if k in in_range else P["chip"]
            d.box(x - 3.5, yl, 7, CH, fc, ec=A if target else None, lw=2.4 if target else 1.0,
                  r=0.01)
            d.text(x, yl + CH / 2, str(k), size=10, weight="bold")
            line(d, ptr[li], yb, x, yl + CH, color=A if target else None,
                 lw=2.6 if target else 1.1)
    # 리프 연결
    xs = [x for row in leaf_x for x in row]
    for a, b in zip(xs, xs[1:]):
        d.arrow(a + 3.8, yl + CH / 2, b - 3.8, yl + CH / 2, color=P["edge"], style="<->",
                lw=1.2)
    # 찾기 라벨
    d.text(rr + 3, yr + CH / 2 + 0.3, "id = 50 찾기: 루트 → 브랜치 → 리프 (페이지 3개)",
           size=9.5, color=A, weight="bold", ha="left")
    # 범위 읽기
    d.arrow(50, 7.6, 100, 7.6, color=O, lw=2.4)
    d.text(75, 3.6, "id BETWEEN 40 AND 90: 40을 찾은 뒤 리프 연결을 따라 오른쪽으로",
           size=9.5, color=O, weight="bold")


diagram("13-bplustree-search", draw, w=12, h=5.6, xmax=120, ymax=56)
