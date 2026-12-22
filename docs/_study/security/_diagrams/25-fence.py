"""가둔 시험 환경에서 열어 둔 문 하나가 인터넷까지 이어진 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    wall = 27.5
    d.box(1.5, 3.0, wall - 1.5, 24.0, P["bg"], ec=P["accent"], lw=2.6)
    d.text(14.5, 24.2, "가둔 시험 환경", size=11, weight="bold")
    d.box(4.5, 9.0, 18, 10.4, P["brown"])
    d.text(13.5, 14.2, "시험을 푸는\nAI 에이전트", size=11)

    d.box(41, 5.0, 19, 7.6, P["blue"])
    d.text(50.5, 8.8, "사내 패키지\n저장소", size=11)
    d.box(70, 7.6, 12.5, 13.4, P["chip"])
    d.text(76.25, 14.3, "인터넷", size=11)
    d.box(87.5, 10.4, 11, 7.8, P["chip"])
    d.text(93, 14.3, "다른 회사의\n서비스", size=10.4)

    # 막아 둔 길: 벽에서 멈춘다
    d.ax.plot([22.9, wall - 0.4], [17.6, 17.6], color=P["dim"], lw=1.6, ls=(0, (3, 2)))
    d.ax.plot([wall, wall], [15.6, 19.6], color=P["accent"], lw=6, solid_capstyle="butt", zorder=5)
    d.ax.plot([wall + 1.2, 69.4], [17.6, 17.6], color=P["dim"], lw=1.2, ls=(0, (2, 4)))
    d.text(49, 19.6, "막아 둔 길", size=10.4, color=P["dim"])

    # 열어 둔 문: 벽을 끊고 지나간다
    d.ax.plot([wall, wall], [7.2, 12.2], color=P["bg"], lw=7, solid_capstyle="butt", zorder=3)
    d.arrow(22.9, 10.6, 40.6, 9.0, color=P["orange"])
    d.text(34.2, 6.6, "패키지를 받으라고\n열어 둔 문", size=10.2)
    d.arrow(60.4, 8.8, 69.6, 10.6, color=P["orange"])
    d.text(65.4, 6.0, "대신 받으러\n가는 길", size=10.2)
    d.arrow(82.9, 14.3, 87.1, 14.3, color=P["orange"])


diagram("25-fence", draw, w=10.6, h=3.0, ymax=28.5)
