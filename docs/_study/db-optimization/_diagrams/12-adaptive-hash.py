"""12장: B+Tree 탐색(루트→브랜치→리프)과 Adaptive Hash Index(해시로 바로 리프 위치)."""
from _common import diagram


def node(d, x, y, w, h, fc, label, size=8.6):
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h / 2, label, size=size)


def draw(d):
    P = d.P
    ax = d.ax
    d.text(60, 49, "WHERE id = 1234 인 행을 찾는다", size=10, color=P["dim"])
    ax.plot([68, 68], [3, 45], color=P["edge"], lw=1, ls=":")

    # 왼쪽: B+Tree
    d.text(34, 43.4, "B+Tree 탐색", size=11.5, weight="bold")
    node(d, 27, 33, 14, 6, P["blue"], "루트")
    bx = [5, 27, 49]
    for x in bx:
        node(d, x, 21, 14, 6, P["blue"] if x == 27 else P["gray"], "브랜치")
    lx = [2, 12, 23, 34, 45, 56]
    for x in lx:
        node(d, x, 8, 9, 6, P["green"] if x == 34 else P["gray"], "리프", size=8.2)
    # 간선
    for x in bx:
        col = P["accent"] if x == 27 else P["edge"]
        d.arrow(34, 32.7, x + 7, 27.3, color=col, lw=2.0 if x == 27 else 1.0, style="-")
    pairs = [(5, 2), (5, 12), (27, 23), (27, 34), (49, 45), (49, 56)]
    for b, l in pairs:
        on = (b, l) == (27, 34)
        d.arrow(b + 7, 20.7, l + 4.5, 14.3, color=P["accent"] if on else P["edge"],
                lw=2.0 if on else 1.0, style="-")
    d.text(34, 3.4, "루트에서 리프까지 페이지를 여러 번 거쳐 내려간다", size=9)

    # 오른쪽: AHI
    d.text(94, 43.4, "Adaptive Hash Index", size=11.5, weight="bold")
    d.box(78, 28, 32, 10, P["purple"])
    d.text(94, 34.6, "해시(검색 키 앞부분)", size=9.6, weight="bold")
    d.text(94, 30.6, "→ 리프 안 행의 위치", size=8.6, color=P["dim"])
    node(d, 87, 8, 14, 6, P["green"], "리프")
    d.arrow(94, 27.7, 94, 14.3, color=P["accent"], lw=2.0)
    d.text(95.6, 21.0, "한 번에", size=9, color=P["accent"], ha="left")
    d.text(94, 3.4, "자주 찾는 페이지에만 InnoDB가 알아서 만든다", size=9)


diagram("12-adaptive-hash", draw, w=12, h=5.1, xmax=120, ymax=51)
