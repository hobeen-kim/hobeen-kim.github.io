"""도구가 비서의 권한으로 움직일 때와 묻는 사람의 권한으로 움직일 때 갈라지는 자리 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    h = 7.0
    y, mid = 18.6, 22.1
    d.box(1.5, y, 12.5, h, P["gray"])
    d.text(7.75, mid, "준호", size=11)
    d.box(28, y, 15, h, P["blue"])
    d.text(35.5, mid, "농사 비서\n(모델)", size=10.8)
    d.box(57.5, y, 14.5, h, P["bg"], ec=P["accent"], lw=2.2)
    d.text(64.75, mid, "도구\n(우리 코드)", size=10.8)
    d.arrow(14.5, mid, 27.4, mid)
    d.text(21, mid + 2.0, "물음", size=10)
    d.arrow(43.5, mid, 56.9, mid)
    d.text(50.2, mid + 3.0, "도구 이름과\n채운 칸", size=9.8)

    # 누구인지는 모델을 거치지 않고 온다
    ly = 4.0
    d.box(28, ly, 15, h, P["purple"])
    d.text(35.5, ly + h / 2, "로그인\n(준호의 토큰)", size=10.4)
    ax = d.ax
    ax.plot([7.75, 7.75], [y - 0.5, ly + h / 2], color=P["accent"], lw=1.8, zorder=3)
    d.arrow(7.75, ly + h / 2, 27.4, ly + h / 2)
    ax.plot([43.5, 64.75], [ly + h / 2] * 2, color=P["accent"], lw=1.8, zorder=3)
    d.arrow(64.75, ly + h / 2, 64.75, y - 0.6)
    d.text(54.0, ly + h / 2 + 2.0, "누구의 부탁인가", size=10)

    # 새싹농장 API: 내민 토큰에 따라 내주는 것이 달라진다
    d.box(81.5, 5.4, 17.4, 33.4, P["bg"], ec=P["edge"], lw=1.6)
    d.text(90.2, 36.2, "새싹농장 API", size=11, weight="bold")
    d.box(83.4, 25.6, 13.6, h, P["green"])
    d.text(90.2, 29.1, "모든 농장의\n기록", size=10.8)
    d.box(83.4, 8.6, 13.6, h, P["green"])
    d.text(90.2, 12.1, "준호가 볼 수\n있는 기록", size=10.8)
    d.arrow(72.5, mid + 1.4, 82.8, 28.6, color=P["orange"])
    d.text(75.6, 30.0, "비서의\n토큰으로", size=10, ha="center")
    d.arrow(72.5, mid - 1.4, 82.8, 12.8)
    d.text(75.6, 13.0, "준호의\n토큰으로", size=10, ha="center")


diagram("23-whose-authority", draw, w=10.8, h=4.0, ymax=40)
