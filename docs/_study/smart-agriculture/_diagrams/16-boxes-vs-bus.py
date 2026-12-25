"""16장 2절: 작업기마다 상자를 따로 단 운전석과, 두 가닥 선 하나에 모두 매단 운전석."""
from _common import diagram

CAB = 27                                         # 운전석 상자들의 아랫변 높이
IMPL = ["콩 파종기", "비료 살포기", "방제기"]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, label, color, ls="-"):
        d.box(x, y, w, h, P[color])
        ax.patches[-1].set_linestyle(ls)
        d.text(x + w / 2, y + h / 2, label, size=11)

    # 왼쪽: 작업기마다 상자 하나, 선 하나
    d.text(23, 41.2, "작업기마다 상자 하나", size=12.5)
    d.box(1, 24.5, 44, 13.6, P["gray"])
    d.text(3, 36.2, "운전석", size=10.5, color=P["dim"], ha="left")
    for i, name in enumerate(["파종기\n상자", "살포기\n상자", "방제기\n상자", "자동조향\n화면"]):
        x = 2.6 + i * 10.4
        node(x, 26, 9.4, 8, name, "blue")
        cx = x + 4.7
        ax.plot([cx, cx], [26, 13.4], color=P["accent"], lw=2.2, zorder=1)
    for i, name in enumerate(["콩\n파종기", "비료\n살포기", "방제기", "지붕의\n안테나"]):
        node(2.6 + i * 10.4, 5.4, 9.4, 8, name, "brown")

    # 오른쪽: 두 가닥 선 하나
    d.text(76.5, 41.2, "두 가닥 선에 모두", size=12.5)
    d.box(54, 24.5, 45, 13.6, P["gray"])
    d.text(56, 36.2, "운전석", size=10.5, color=P["dim"], ha="left")
    node(61, 26, 14, 8, "화면 하나", "blue")
    node(81, 26, 14, 8, "트랙터의\n제어 장치", "brown")
    for y in (18.6, 19.8):
        ax.plot([55, 98], [y, y], color=P["accent"], lw=2.2, zorder=1)
    for x in (68, 88):
        ax.plot([x, x], [26, 19.8], color=P["accent"], lw=2.2, zorder=1)
    for i, name in enumerate(["콩\n파종기", "비료\n살포기", "방제기"]):
        x = 57 + i * 14.4
        on = i == 0
        node(x, 5.4, 10.4, 8, name, "brown", "-" if on else (0, (4, 3)))
        ax.plot([x + 5.2] * 2, [18.6, 13.4], color=P["accent" if on else "edge"], lw=2.2 if on else 1.6,
                ls="-" if on else (0, (3, 2.5)), zorder=1)
    d.text(62.2, 2.6, "오늘 단 것", size=10.5, color=P["dim"])
    d.text(83.8, 2.6, "바꿔 달 것", size=10.5, color=P["dim"])


diagram("16-boxes-vs-bus", draw, w=11, h=4.8, ymax=43.6)
