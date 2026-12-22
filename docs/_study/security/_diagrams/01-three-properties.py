"""세 장면에서 깨진 것: 가용성, 기밀성, 무결성 (light/dark PNG)."""
from _common import diagram

SIZE = 11.4


def draw(d):
    P = d.P

    def node(x, y, w, label, color, hot=False):
        d.box(x, y, w, 6.6, P[color], ec=P["orange"] if hot else None, lw=2 if hot else 1.4)
        d.text(x + w / 2, y + 3.3, label, size=SIZE)

    for x in (33.6, 66.4):
        d.ax.plot([x, x], [1.5, 31.5], color=P["edge"], lw=1, ls=(0, (4, 4)))
    for x, title in ((17, "가용성이 깨졌다"), (50, "기밀성이 깨졌다"), (83, "무결성이 깨졌다")):
        d.text(x, 30.2, title, size=SIZE + 1.2, weight="bold")

    # 가용성: 쓰려는 사람이 닿지 못한다
    node(8, 18.4, 18, "책을 사려는 사람", "gray")
    node(8, 3.4, 18, "멈춘 서점", "blue", hot=True)
    d.arrow(17, 18.0, 17, 14.8, color=P["dim"])
    d.ax.plot([11, 23], [13.6, 13.6], color=P["orange"], lw=4, solid_capstyle="round", zorder=5)
    d.text(24.2, 13.6, "막혔다", size=SIZE - 1, ha="left", color=P["orange"])

    # 기밀성: 볼 사람이 아닌데 함께 본다
    node(36, 18.4, 13, "회원", "gray")
    node(51, 18.4, 13, "공격자", "brown", hot=True)
    node(41, 3.4, 18, "회원의 배송지", "green")
    d.arrow(43.4, 18.0, 47.6, 10.6, color=P["dim"])
    d.arrow(56.6, 18.0, 52.4, 10.6, color=P["orange"])

    # 무결성: 허락 없이 바뀐다
    node(73, 18.4, 20, "받는 사람: 단골 가게", "gray")
    node(73, 3.4, 20, "받는 사람: 공격자", "brown", hot=True)
    d.arrow(83, 18.0, 83, 10.6, color=P["orange"])
    d.text(84.6, 14.4, "바뀐 부품", size=SIZE - 1, ha="left", color=P["orange"])


diagram("01-three-properties", draw, w=11, h=3.6, ymax=32.7)
