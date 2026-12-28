"""54장 3절: 풀의 크기를 바꿔 가며 잰 처리량. 연결 하나일 때를 1로 놓았다 (light/dark PNG).
MySQL 8.4, 코어 넷. 저마다 다섯 번 재어 가운데 값을 썼다.
이름 찾기: 1초에 25, 50, 87, 93, 91, 95, 94건. 주문: 427, 991, 1329, 1979, 2365, 2794, 3479건."""
from _common import diagram

SIZES = [1, 2, 4, 8, 16, 32, 64]
SCAN = [25, 50, 87, 93, 91, 95, 94]
ORDER = [427, 991, 1329, 1979, 2365, 2794, 3479]


def draw(d):
    P = d.P
    ax = d.chart("풀의 크기(연결의 수)", "처리한 요청(연결 하나일 때의 몇 배)", rect=(0.085, 0.165, 0.76, 0.79),
                 xlim=(-0.2, 6.25), ylim=(0, 9), yticks=[0, 2, 4, 6, 8], grid=True)
    ax.set_xticks(range(7), [str(s) for s in SIZES])
    xs = range(7)
    a = [v / SCAN[0] for v in SCAN]
    b = [v / ORDER[0] for v in ORDER]
    ax.axvline(2, color=P["violet"], lw=1.6, ls=(0, (4, 3)), zorder=1)
    ax.text(1.94, 8.45, "코어의 수", color=P["violet"], fontsize=10.5, ha="right", va="center")
    ax.plot(xs, b, color=P["orange"], lw=2.4, marker="o", ms=6, zorder=3)
    ax.plot(xs, a, color=P["accent"], lw=2.4, marker="o", ms=6, zorder=4)
    ax.text(6.18, b[-1], "주문\n(커밋을 기다린다)", color=P["orange"], fontsize=10.5, va="center", clip_on=False)
    ax.text(6.18, a[-1], "이름으로 찾기\n(CPU만 쓴다)", color=P["accent"], fontsize=10.5, va="center", clip_on=False)


diagram("54-pool-size", draw, w=9.5, h=4.0)
