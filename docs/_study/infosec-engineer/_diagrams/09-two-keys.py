"""CH9 1절 두 키의 쓰임: 내용을 감출 때와 보낸 사람을 보일 때 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 44
XS = [10, 31, 52.5, 74, 92]
BW, BH = 13.5, 6.2
# 이름, 높이, 차례로 놓을 상자, 두 키, 개인키가 놓인 쪽. 초록은 읽을 수 있는 글이다
ROWS = [
    ("내용\n감추기", 26.5, [("평문", "green"), ("암호화", "purple"), ("암호문", "blue"), ("복호화", "purple"), ("평문", "green")],
     ("준호의 공개키", "준호의 개인키"), 1),
    ("보낸 사람\n보이기", 5.5, [("글", "green"), ("서명", "purple"), ("글과 서명", "green"), ("확인", "purple"), ("민지의\n글이다", "green")],
     ("민지의 개인키", "민지의 공개키"), 0),
]


def draw(d):
    P, ax = d.P, d.ax
    d.text(20.5, 41.8, "민지", size=12.5)
    d.text(83, 41.8, "준호", size=12.5)
    for x in (42, 63):
        ax.plot([x, x], [1, 43], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    for name, y, nodes, keys, private in ROWS:
        d.text(XS[0], y + 8.7, name, size=12, weight="bold")
        for x, (label, color) in zip(XS, nodes):
            d.box(x - BW / 2, y - BH / 2, BW, BH, P[color])
            d.text(x, y, label, size=11.5)
        for a, b in zip(XS, XS[1:]):
            d.arrow(a + BW / 2, y, b - BW / 2, y, color=P["edge"])
        for i, (x, key) in enumerate(zip((XS[1], XS[3]), keys)):
            hot = i == private
            d.box(x - 8.2, y + 6.4, 16.4, 4.6, P["gray"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
            d.text(x, y + 8.7, key, size=11)
            d.arrow(x, y + 6.4, x, y + BH / 2, color=P["accent"] if hot else P["edge"])


diagram("09-two-keys", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
