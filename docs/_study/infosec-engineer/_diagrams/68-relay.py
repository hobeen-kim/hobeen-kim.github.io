"""CH68 4절 메일 서버가 받아도 되는 세 방향과 거절할 한 방향 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("바깥의 누구나", "gray", "새싹농장 직원", "gray", "받는다", True),
    ("사무실 192.168.30.0/24", "gray", "바깥의 누구나", "gray", "내보낸다", True),
    ("바깥의 누구나", "brown", "바깥의 누구나", "gray", "거절한다", False),
]


def draw(d):
    P = d.P
    d.text(14, 33.6, "보내는 쪽", size=11, color=P["dim"])
    d.text(77, 33.6, "받는 사람", size=11, color=P["dim"])
    d.box(41, 1.5, 11, 30, P["blue"])
    d.text(46.5, 16.5, "mail", size=12)
    for i, (src, sc, dst, dc, verdict, ok) in enumerate(ROWS):
        y = 24.4 - i * 10.6
        color = None if ok else P["orange"]
        d.box(1, y, 26, 7, P[sc])
        d.text(14, y + 3.5, src, size=11)
        d.box(66, y, 22, 7, P[dc])
        d.text(77, y + 3.5, dst, size=11)
        d.arrow(27.3, y + 3.5, 40.7, y + 3.5, color=color)
        if ok:
            d.arrow(52.3, y + 3.5, 65.7, y + 3.5)
        else:
            # 몸통만 점선으로 그린다. 화살표째 점선이면 화살촉까지 끊겨 보인다
            d.ax.plot([52.5, 64.1], [y + 3.5, y + 3.5], color=P["orange"], lw=1.8, ls="--", zorder=4)
            d.arrow(64, y + 3.5, 65.7, y + 3.5, color=P["orange"])
        d.text(94, y + 3.5, verdict, size=11, color=P["accent"] if ok else P["orange"], weight="bold")


diagram("68-relay", draw, w=11, h=3.9, ymax=36)
