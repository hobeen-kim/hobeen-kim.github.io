"""CH80 3절 대응의 7단계와 1월 16일에 한 일 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 31.6
W, STEP = 12.6, 14.24
STEPS = [("사고 전\n준비", "지난달", "연락망, 로그 서버,\n조사 도구"),
         ("사고\n탐지", "07:40", "IDS의 경보를\n알아챔"),
         ("초기\n대응", "08:10", "나가는 길을 막고\n사람을 모음"),
         ("대응 전략\n체계화", "08:50", "할 일을 정하고\n승인을 받음"),
         ("사고\n조사", "09:30", "자료를 모아\n시간표를 세움"),
         ("보고서\n작성", "16:00", "경영진에게\n결과를 알림"),
         ("해결", "18:00", "새 서버로 열고\n규칙을 고침")]


def draw(d):
    P = d.P
    y, h = 18.0, 8.6
    for i, (name, clock, what) in enumerate(STEPS):
        x = 0.9 + i * STEP
        cx = x + W / 2
        d.box(x, y, W, h, P["blue"])
        d.text(cx, y + h / 2, name, size=SIZE + 0.5, weight="bold")
        d.ax.text(cx, y + h + 2.6, str(i + 1), fontsize=SIZE - 0.5, color=P["bg"], ha="center", va="center", fontweight="bold",
                  zorder=6, bbox=dict(boxstyle="circle,pad=0.3", fc=P["accent"], ec="none"))
        d.text(cx, y - 2.4, clock, size=SIZE, color=P["accent"], weight="bold")
        d.text(cx, y - 6.4, what, size=SIZE - 1, color=P["dim"])
        if i:
            d.arrow(x - STEP + W + 0.1, y + h / 2, x - 0.1, y + h / 2)
    left, right = 0.9 + W / 2, 0.9 + 6 * STEP + W / 2
    d.path([(right, 8.0), (right, 4.4), (left, 4.4)], ls="--", head=False)
    d.arrow(left, 4.4, left, 8.2)
    d.text(50, 2.0, "사고에서 배운 것을 다음 준비에 더한다", size=SIZE)


diagram("80-seven-steps", draw, w=12, h=YMAX * 0.12, ymax=YMAX)
