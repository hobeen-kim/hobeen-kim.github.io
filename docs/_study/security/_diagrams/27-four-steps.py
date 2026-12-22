"""알아채기까지의 네 걸음과, 티빙에서 걸음마다 끊긴 자리 (light/dark PNG)."""
from _common import diagram

STEPS = (
    ("기록이 남는다", "VPN의 접속 기록이\n엿새 치뿐이었다"),
    ("알림이 울린다", "이튿날에는 문턱 아래로\n써서 울리지 않았다"),
    ("맡은 사람에게 닿는다", "보안팀에는 이튿날\n오전에야 전해졌다"),
    ("뜻을 바로 읽는다", "과부하로 보고\n그 작업만 멈췄다"),
)


def draw(d):
    P, ax = d.P, d.ax
    bw, gap = 22.0, 3.0
    for i, (step, broke) in enumerate(STEPS):
        x = 1.5 + i * (bw + gap)
        cx = x + bw / 2
        ax.plot([cx, cx], [8.4, 14.2], color=P["orange"], lw=1.6, ls=(0, (3, 2.4)), zorder=1)
        d.box(x, 14.2, bw, 5.4, P["bg"], ec=P["accent"], lw=1.8)
        d.text(cx, 16.9, step, size=11.4, weight="bold")
        d.box(x, 1.6, bw, 6.8, P["brown"])
        d.text(cx, 5.0, broke, size=10.4)
        if i < len(STEPS) - 1:
            d.arrow(x + bw + 0.3, 16.9, x + bw + gap - 0.3, 16.9)
    d.text(1.5, 21.8, "알아채기까지의 걸음", size=10, color=P["dim"], ha="left")
    d.text(1.5, 11.3, "티빙에서 끊긴 자리", size=10, color=P["dim"], ha="left")


diagram("27-four-steps", draw, w=11, h=2.55, ymax=23.5)
