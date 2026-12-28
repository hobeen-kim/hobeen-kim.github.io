"""26장 2절: 직접 지운 행은 트리거를 거쳐 기록되고, 연쇄로 지워진 행은 기록이 남지 않는 두 길 (light/dark PNG)."""
from _common import ROW_H, cell, diagram


def draw(d):
    P = d.P
    y1, y2 = 19.6, 6.4                       # 두 길의 가운데 높이
    sx, cx, ix, tx, lx = 1, 32, 53, 71.5, 88  # 문장, cart, cart_item, 트리거, cart_log

    d.text(cx, 26.2, "cart", size=10.5, ha="left")
    d.text(ix, 26.2, "cart_item", size=10.5, ha="left")
    d.text(lx, 26.2, "cart_log", size=10.5, ha="left")

    # 위: cart_item을 직접 지운다
    d.box(sx, y1 - 2.6, 22, 5.2, P["gray"])
    d.text(sx + 11, y1, "DELETE FROM cart_item", size=10)
    cell(d, ix, y1 - ROW_H / 2, 10, "(1, 7)", P["blue"])
    d.box(tx, y1 - 2.6, 9, 5.2, P["purple"])
    d.text(tx + 4.5, y1, "트리거", size=10)
    cell(d, lx, y1 - ROW_H / 2, 10, "(1, 7)", P["blue"])
    d.arrow(sx + 22.4, y1, ix - 0.3, y1)
    d.arrow(ix + 10.3, y1, tx - 0.3, y1)
    d.arrow(tx + 9.4, y1, lx - 0.3, y1)

    # 아래: cart를 지우면 담긴 상품이 연쇄로 지워진다
    d.box(sx, y2 - 2.6, 22, 5.2, P["gray"])
    d.text(sx + 11, y2, "DELETE FROM cart", size=10)
    cell(d, cx, y2 - ROW_H / 2, 7, "1", P["blue"])
    cell(d, ix, y2 + 0.25, 10, "(1, 2)", P["blue"])
    cell(d, ix, y2 - ROW_H - 0.25, 10, "(1, 5)", P["blue"])
    d.arrow(sx + 22.4, y2, cx - 0.3, y2)
    for dy in (0.25 + ROW_H / 2, -0.25 - ROW_H / 2):
        d.arrow(cx + 7.3, y2, ix - 0.3, y2 + dy, color=P["orange"])
    d.text(cx + 14, y2 + 5.0, "CASCADE", size=9.5, color=P["orange"])
    d.ax.plot([ix + 10.6, lx - 0.6], [y2, y2], color=P["edge"], lw=1.2, ls=(0, (3, 3)), zorder=1)
    cell(d, lx, y2 - ROW_H / 2, 10, "기록 없음", P["bg"], color=P["dim"], ls=(0, (3, 3)))


diagram("26-cascade-gap", draw, w=10, h=2.8, xmax=100, ymax=28)
