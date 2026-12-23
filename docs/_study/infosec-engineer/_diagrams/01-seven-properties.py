"""CH01 3절 주문 한 건이 지나는 자리마다 묻는 일곱 성질 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 33
W = 20.5
COLS = [
    (1.5, "민지", "gray", [("인증성", "정말 민지인가"), ("부인방지", "잡아뗄 수 없나")]),
    (27.0, "주문", "chip", [("기밀성", "남이 보지 않았나"), ("무결성", "바뀌지 않았나")]),
    (52.5, "주문 사이트", "blue", [("가용성", "지금 열려 있나"), ("신뢰성", "늘 뜻한 대로 움직이나")]),
    (78.0, "기록", "green", [("책임추적성", "누가 했나")]),
]


def draw(d):
    P = d.P
    for i, (x, name, color, asks) in enumerate(COLS):
        cx = x + W / 2
        d.box(x, 25.4, W, 6.0, P[color])
        d.text(cx, 28.4, name, size=SIZE + 1, weight="bold")
        if i < len(COLS) - 1:
            d.arrow(x + W + 0.4, 28.4, COLS[i + 1][0] - 0.4, 28.4)
        d.ax.plot([cx, cx], [22.9, 25.2], color=P["edge"], lw=1.2, zorder=1)
        for k, (prop, ask) in enumerate(asks):
            y = 13.4 - k * 11.4
            d.box(x, y, W, 9.4, P["bg"], ec=P["accent"])
            d.text(cx, y + 6.4, prop, size=SIZE, color=P["accent"], weight="bold")
            d.text(cx, y + 2.9, ask, size=SIZE - 1)


diagram("01-seven-properties", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
