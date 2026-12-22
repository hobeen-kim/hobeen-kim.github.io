"""주소를 검사하는 두 자리: 받은 글자를 볼 때와 접속하기 직전 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 8.6, 6.4
    mid = y + h / 2
    d.box(1.5, y, 15, h, P["gray"])
    d.text(9, mid, "받은 주소\n(글자)", size=10.6)
    d.box(21, y, 13.5, h, P["bg"], lw=1.2)
    d.text(27.75, mid, "글자 검사", size=10.6)
    d.box(39, y, 17, h, P["blue"])
    d.text(47.5, mid, "이름을 풀어\n숫자로 바꾼다", size=10.6)
    d.box(60.5, y, 14, h, P["bg"], ec=P["accent"], lw=2)
    d.text(67.5, mid, "접속 직전의\n검사", size=10.6)

    d.box(81, 15.7, 17.5, 5.8, P["chip"])
    d.text(89.75, 18.6, "바깥 서버", size=10.6)
    d.box(81, 1.7, 17.5, 5.8, P["green"])
    d.text(89.75, 4.6, "안쪽 서버", size=10.6)

    d.arrow(16.9, mid, 20.6, mid)
    d.arrow(34.9, mid, 38.6, mid)
    d.arrow(56.4, mid, 60.1, mid)
    d.arrow(74.9, mid + 1.0, 80.7, 17.7)
    d.arrow(74.9, mid - 1.0, 78.4, 7.3, color=P["orange"], style="-")
    d.text(79.2, 6.1, "x", size=15, color=P["orange"], weight="bold")

    # 리다이렉트: 바깥 서버가 새 주소를 돌려준다. 글자 검사를 다시 지나지 않는다
    ax = d.ax
    ax.plot([89.75, 89.75], [21.9, 25.5], color=P["orange"], lw=1.8, ls="--", zorder=3)
    ax.plot([47.5, 89.75], [25.5, 25.5], color=P["orange"], lw=1.8, ls="--", zorder=3)
    d.arrow(47.5, 25.5, 47.5, y + h + 0.4, color=P["orange"], ls="--")
    d.text(68.6, 27.3, "\"저쪽으로 옮겼다\" (리다이렉트)", size=10.2)


diagram("15-where-to-check", draw, w=10.4, h=2.95, ymax=29.5)
