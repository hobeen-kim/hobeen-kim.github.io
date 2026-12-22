"""같은 천 번을 주소 하나에서 보낼 때와 천 개에 흩을 때, 무엇이 세는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 주소 하나
    d.text(23, 32.8, "주소 하나에서 1,000번", size=11.6, weight="bold")
    d.box(3, 20.6, 15, 5.4, P["brown"])
    d.text(10.5, 23.3, "198.51.100.7", size=10)
    d.arrow(18.5, 23.3, 27.5, 23.3, color=P["orange"], lw=3.2)
    d.text(23, 25.6, "1,000번", size=9.8)
    d.box(28, 19.6, 17.5, 7.4, P["bg"], ec=P["accent"], lw=1.8)
    d.text(36.75, 23.3, "주소마다 센다\n1,000번: 막는다", size=10.2)
    d.arrow(36.75, 19.2, 36.75, 10.2, color=P["edge"])
    d.box(28, 2.2, 17.5, 7.4, P["bg"], ec=P["accent"], lw=1.8)
    d.text(36.75, 5.9, "전체를 센다\n여기서도 보인다", size=10.2)

    d.ax.plot([50.2, 50.2], [1.5, 34], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 오른쪽: 주소 천 개
    d.text(76, 32.8, "주소 1,000개에서 한 번씩", size=11.6, weight="bold")
    for i, name in enumerate(("192.0.2.1", "192.0.2.2", "192.0.2.3", "…")):
        y = 25.4 - i * 6.4
        d.box(55, y, 14, 4.6, P["brown"])
        d.text(62, y + 2.3, name, size=10)
        d.arrow(69.4, y + 2.3, 79.6, 23.3 + (1.5 - i) * 1.3, color=P["orange"], lw=1.3)
    d.text(74.2, 29.4, "1번씩", size=9.8)
    d.box(80, 19.6, 18, 7.4, P["gray"])
    d.text(89, 23.3, "주소마다 센다\n모두 1번: 지나간다", size=10.2)
    d.arrow(89, 19.2, 89, 10.2, color=P["edge"])
    d.box(80, 2.2, 18, 7.4, P["bg"], ec=P["accent"], lw=1.8)
    d.text(89, 5.9, "전체를 센다\n1,000번: 보인다", size=10.2)


diagram("06-spread-attempts", draw, w=10.4, h=3.5, ymax=35)
