"""8장 4절: 숫자와 글자 타입 일곱 가지를 물음을 따라 고르는 갈림길 (light/dark PNG)."""
from _common import diagram

LEAF_W, LEAF_H = 11.6, 5.0
LEAVES = ["INT", "BIGINT", "DECIMAL", "DOUBLE", "CHAR", "VARCHAR", "TEXT"]
GAP = (98 - LEAF_W * 7) / 6


def cx(i):
    return 1 + i * (LEAF_W + GAP) + LEAF_W / 2


def ask(d, x, y, s, w):
    d.box(x - w / 2, y - 2.7, w, 5.4, d.P["gray"])
    d.text(x, y, s, size=10)


def fork(d, x, y, xl, yl, xr, yr, left, right):
    """물음 하나에서 두 길로 갈라진다. 대답은 길의 가로 토막 위에 적는다."""
    P = d.P
    mid = y - 2.7 - 2.6
    for tx, ty, s in ((xl, yl, left), (xr, yr, right)):
        d.path([(x, y - 2.7), (x, mid), (tx, mid), (tx, ty)], lw=1.5)
        d.ax.text((x + tx) / 2, mid, s, fontsize=9.5, color=P["dim"], ha="center", va="center", zorder=6,
                  bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))


def draw(d):
    P = d.P
    y0, y1, y2, leaf = 43.0, 31.6, 20.2, 6.0
    up = leaf + LEAF_H / 2 + 0.3
    a, b = (cx(0) + cx(1)) / 2, (cx(2) + cx(3)) / 2
    num, long_ = (a + b) / 2, (cx(5) + cx(6)) / 2
    txt = (cx(4) + long_) / 2
    root = (num + txt) / 2

    fork(d, root, y0, num, y1 + 2.9, txt, y1 + 2.9, "예", "아니요")
    fork(d, num, y1, a, y2 + 2.9, b, y2 + 2.9, "아니요", "예")
    fork(d, a, y2, cx(0), up, cx(1), up, "아니요", "예")
    fork(d, b, y2, cx(2), up, cx(3), up, "예", "아니요")
    fork(d, txt, y1, cx(4), up, long_, y2 + 2.9, "예", "아니요")
    fork(d, long_, y2, cx(5), up, cx(6), up, "아니요", "예")

    ask(d, root, y0, "셈하는 값이거나 저절로 매겨지는 번호인가", 38)
    ask(d, num, y1, "소수점 아래가 있나", 20)
    ask(d, txt, y1, "길이가 늘 같은가", 18)
    ask(d, a, y2, "21억을 넘을 수 있나", 20)
    ask(d, b, y2, "꼭 맞아떨어져야 하나", 21)
    ask(d, long_, y2, "끝을 정하기 어려운 긴 글인가", 26)
    for i, s in enumerate(LEAVES):
        d.box(cx(i) - LEAF_W / 2, leaf - LEAF_H / 2, LEAF_W, LEAF_H, P["blue"])
        d.text(cx(i), leaf, s, size=10.5)


diagram("08-choose-type", draw, w=10, h=4.7, xmax=100, ymax=47)
