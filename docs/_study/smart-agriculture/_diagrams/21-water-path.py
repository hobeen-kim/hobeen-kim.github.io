"""21장 2절: 우물에서 점적기까지 물이 지나는 길과 제어기가 보고 시키는 것."""
from _common import diagram, plt

Y, H = 17, 9                         # 물길 상자의 밑과 높이
MID = Y + H / 2


def draw(d):
    P, ax = d.P, d.ax
    parts = [(2, 10, "우물", "chip", "하루 30~50톤"), (17, 10, "펌프", "brown", "시간당 15톤"),
             (32, 11, "거름망", "brown", "구멍 0.075 mm"), (48, 11, "유량계", "blue", "지나간 물을 센다")]
    for x, w, name, color, note in parts:
        d.box(x, Y, w, H, P[color])
        d.text(x + w / 2, MID, name, size=12.5)
        d.text(x + w / 2, Y - 3.4, note, size=10, color=P["dim"])
    for x0, x1 in ((12.4, 16.6), (27.4, 31.6), (43.4, 47.6)):
        d.arrow(x0, MID, x1, MID, lw=2.4)
    for x in (30.2, 45.4):                                         # 거름망 앞뒤의 압력계
        ax.plot([x, x], [MID, 30.2], color=P["edge"], lw=1.6, zorder=3)
        ax.add_patch(plt.matplotlib.patches.Ellipse((x, 32), 3.5, 3.6, facecolor=P["blue"], edgecolor=P["edge"], lw=1.4, zorder=5))
        ax.plot([x, x + 0.7], [32, 33.2], color=P["text"], lw=1.4, zorder=6)
    d.text(37.8, 32, "압력계 둘", size=10)

    x0, y0, w, h = 71, 6.5, 6.4, 13.0                               # 여덟 구역(두 줄에 넷씩)
    ax.plot([59.6, 66.5], [MID, MID], color=P["accent"], lw=2.4, zorder=4)
    ax.plot([66.5, 66.5], [y0 + h / 2, y0 + h * 1.5 + 2.2], color=P["accent"], lw=2.4, zorder=4)
    for k in range(8):
        cx, cy = x0 + (k % 4) * (w + 0.7), y0 + (h + 2.2) * (1 - k // 4)
        on = k == 2
        ax.add_patch(plt.Rectangle((cx, cy), w, h, facecolor=P["green"], edgecolor=P["accent" if on else "edge"], lw=2.6 if on else 1.2, zorder=4 if on else 3))
        if on:
            for r in range(5):
                ax.plot([cx + 1.0 + r * 1.1] * 2, [cy + 1.2, cy + h - 1.2], color=P["accent"], lw=1.4, ls=(0, (1.2, 1.4)), zorder=5)
        else:
            d.text(cx + w / 2, cy + h / 2, str(k + 1), size=11, color=P["dim"])
    for row in range(2):
        d.arrow(66.5, y0 + h / 2 + row * (h + 2.2), 70.6, y0 + h / 2 + row * (h + 2.2), lw=2.0)
    d.text(x0 + 2 * w + 1, 3.2, "구역마다 밸브 하나. 한 번에 한 구역만 연다", size=10, color=P["dim"])

    d.box(30, 40.5, 24, 7, P["purple"])
    d.text(42, 44, "현장 제어기", size=12.5)
    d.path([(53.5, Y + H + 0.4), (53.5, 40.2)], color=P["violet"], ls="--")
    d.path([(29.6, 44), (22, 44), (22, Y + H + 0.5)], color=P["violet"], ls="--")
    d.path([(54.4, 44), (84.5, 44), (84.5, y0 + 2 * h + 2.8)], color=P["violet"], ls="--")
    d.text(54.6, 37.4, "센 값", size=10, ha="left")
    d.text(20.8, 37.4, "켜고 끄기", size=10, ha="right")
    d.text(86, 40.6, "열고 닫기", size=10, ha="left")


diagram("21-water-path", draw, w=12, h=5.8, xmax=100, ymax=50)
