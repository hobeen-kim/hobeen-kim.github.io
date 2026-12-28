"""2장 1절: 앱 서버와 송장 프로그램과 소라의 대화창이 모두 클라이언트로 MySQL 서버에 말을 거는 모습 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

CLIENTS = ["모종 가게 앱 서버", "송장 프로그램", "소라의 대화창 (mysql)"]


def draw(d):
    P = d.P
    h, gap, top = 5.6, 2.6, 28.4
    ys = [top - h - (h + gap) * i for i in range(3)]
    mid = ys[1] + h / 2

    # 클라이언트 묶음
    d.ax.add_patch(FancyBboxPatch((27, ys[2] - 2), 27, top - ys[2] + 4, boxstyle="round,pad=0.02,rounding_size=0.6",
                                  facecolor="none", edgecolor=P["edge"], lw=1.1, linestyle="--", zorder=0.5))
    d.text(40.5, top + 3.7, "클라이언트", size=10, color=P["dim"])
    for y, name in zip(ys, CLIENTS):
        d.box(29, y, 23, h, P["gray"])
        d.text(40.5, y + h / 2, name, size=10.5)

    # 손님은 앱 서버까지만 온다
    d.box(1, ys[0], 16, h, P["gray"])
    d.text(9, ys[0] + h / 2, "민지의 브라우저", size=10.5)
    d.arrow(17.5, ys[0] + h / 2, 28.5, ys[0] + h / 2, style="<|-|>", lw=1.5)

    # 서버
    d.box(68, mid - 8, 17, 16, P["purple"])
    d.text(76.5, mid + 2.2, "MySQL 서버", size=11)
    d.text(76.5, mid - 2.0, "(mysqld)", size=9.5)
    d.text(76.5, top + 3.7, "3306번에서 기다린다", size=10, color=P["dim"])
    for i, y in enumerate(ys):
        d.arrow(52.5, y + h / 2, 67.5, mid + (1 - i) * 4.6, style="<|-|>", lw=1.5)

    # 데이터 파일
    d.box(91, mid - 4.4, 8, 8.8, P["blue"])
    d.text(95, mid, "데이터\n파일", size=9.5)
    d.arrow(85.5, mid, 90.6, mid, style="<|-|>", lw=1.5)


diagram("02-who-connects", draw, w=10, h=3.4, xmax=100, ymax=34)
