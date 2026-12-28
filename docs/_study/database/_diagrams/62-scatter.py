"""62장 4절: 샤드 키가 있는 물음은 한 서버에, 없는 물음은 모든 서버에 간다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    xs = [41 + i * 15 for i in range(4)]
    rows = [(20.4, "민지네 농장의 주문", "1042를 4로 나눈\n나머지는 2", {2}),
            (3.4, "가장 많이 팔린 상품", "모두 묻고\n합친다", {0, 1, 2, 3})]
    for y, ask, note, hit in rows:
        d.box(1, y, 21, 8.4, P["gray"], lw=1.2)
        d.text(11.5, y + 4.2, ask, size=10.5)
        d.text(31.4, y + 6.9, note, size=9, color=P["dim"])
        bus = y + 11.4
        d.ax.plot([22.4, 38.0, 38.0], [y + 4.2 - 0.6, y + 4.2 - 0.6, bus], color=P["accent"], lw=1.8, zorder=4,
                  solid_joinstyle="miter")
        last = max(hit)
        d.ax.plot([38.0, xs[last] + 6.4], [bus, bus], color=P["accent"], lw=1.8, zorder=4, solid_capstyle="projecting")
        for i, x in enumerate(xs):
            hot = i in hit
            d.box(x, y, 12.8, 8.4, P["purple"] if hot else P["bg"], ec=P["accent"] if hot else P["edge"],
                  lw=2.4 if hot else 1.0)
            d.text(x + 6.4, y + 4.2, f"{i}번 서버", size=10, color=None if hot else P["dim"])
            if hot:
                d.arrow(x + 6.4, bus + 0.2, x + 6.4, y + 8.1)


diagram("62-scatter", draw, w=10, h=3.3, xmax=100, ymax=33)
