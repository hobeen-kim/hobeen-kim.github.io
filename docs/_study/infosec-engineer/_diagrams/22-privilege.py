"""CH22 4절 수직과 수평의 권한 상승, 자리를 옮길 때마다 쌓이는 권한 (light/dark PNG)."""
from _common import diagram

STACK = ["주문 고치기", "송금 신청", "송금 승인"]
TEAMS = ["주문 담당", "구매 담당", "회계 담당"]


def draw(d):
    P = d.P
    d.text(21, 41.4, "권한 상승", size=12.5, weight="bold")
    d.text(74, 41.4, "권한 누적", size=12.5, weight="bold")
    d.ax.plot([44.5, 44.5], [2.0, 42.0], color=P["edge"], lw=1.0, ls=":")

    d.box(2, 27.0, 17, 7.0, P["purple"])
    d.text(10.5, 30.5, "관리자", size=11.5)
    d.box(2, 7.0, 17, 7.0, P["gray"])
    d.text(10.5, 10.5, "직원 가", size=11.5)
    d.box(27, 7.0, 15, 7.0, P["gray"])
    d.text(34.5, 10.5, "직원 나", size=11.5)
    d.arrow(10.5, 14.3, 10.5, 26.6, color=P["orange"])
    d.text(12.0, 20.5, "수직 상승", size=11.5, ha="left")
    d.arrow(19.4, 10.5, 26.6, 10.5, color=P["orange"])
    d.text(23.0, 16.4, "수평\n상승", size=11.5)

    w, h = 14.5, 6.6
    for n, team in enumerate(TEAMS):
        x = 48 + n * 18
        d.text(x + w / 2, 4.0, team, size=11.5)
        for k in range(n + 1):
            y, now = 7.0 + k * (h + 0.8), k == n
            d.box(x, y, w, h, P["blue"] if now else P["brown"], ec=None if now else P["orange"], lw=1.4 if now else 1.8)
            d.text(x + w / 2, y + h / 2, STACK[k], size=11)
        if n < 2:
            d.arrow(x + w + 0.4, 4.0, x + 17.6, 4.0, color=P["dim"], lw=1.4)
    d.box(52, 34.2, 3.0, 2.6, P["blue"])
    d.text(56.2, 35.5, "지금 필요한 것", size=10.5, ha="left")
    d.box(75, 34.2, 3.0, 2.6, P["brown"], ec=P["orange"], lw=1.8)
    d.text(79.2, 35.5, "거두지 않은 것", size=10.5, ha="left")


diagram("22-privilege", draw, w=11, h=4.7, ymax=43.5)
