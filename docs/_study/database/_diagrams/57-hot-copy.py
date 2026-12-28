"""57장 3절: 도는 서버의 파일을 서로 다른 때에 복사하고, 그동안의 리두 로그로 한 시점에 맞춘다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import badge, diagram

W, H = 14.5, 4.4
FILES = (("member.ibd", "4:00", 3), ("order_item.ibd", "4:02", 18.5), ("orders.ibd", "4:05", 34))


def file(d, x, y, name, at, done=False):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), W, H, facecolor=P["blue"], edgecolor=P["accent"] if done else P["edge"], lw=1.8 if done else 1.1, zorder=3))
    d.text(x + W / 2, y + H / 2 + 0.95, name, size=9.5)
    d.text(x + W / 2, y + H / 2 - 1.05, f"{at}의 모습", size=9, color=P["accent"] if done else P["dim"])


def draw(d):
    P = d.P
    d.text(3, 29.0, "뜨는 동안", size=11, ha="left")
    for i, (name, at, x) in enumerate(FILES):
        file(d, x, 21.4 - i * 5.4, name, at)
    d.ax.add_patch(Rectangle((3, 3.4), 45.5, H, facecolor=P["brown"], edgecolor=P["edge"], lw=1.1, zorder=3))
    d.text(25.75, 5.6, "4:00부터 4:05까지 쌓인 리두 로그", size=10)

    d.text(77, 29.0, "되살릴 때", size=11, ha="left")
    for i, (name, _, _) in enumerate(FILES):
        file(d, 80, 21.4 - i * 5.4, name, "4:05", done=True)
    d.arrow(52, 18.2, 78, 18.2, color=P["edge"], lw=1.6)
    badge(d, 55, 18.2, 1)
    d.text(66, 20.0, "파일을 제자리에 놓고", size=10)
    d.path([(49.5, 5.6), (87.25, 5.6), (87.25, 10.0)], color=P["accent"])
    badge(d, 55, 5.6, 2)
    d.text(69, 7.4, "로그에 적힌 것을 마저 한다", size=10)


diagram("57-hot-copy", draw, w=10, h=3.1, xmax=100, ymax=31)
