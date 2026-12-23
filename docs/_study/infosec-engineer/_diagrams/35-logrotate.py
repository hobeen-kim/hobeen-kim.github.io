"""CH35 3절 weekly와 rotate 3이면 파일이 한 주에 한 칸씩 밀리고 넷째 주에 버려지는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 22
BOXES = [
    ("farm-access.log", "이번 주", "blue"),
    ("farm-access.log.1", "1주 전", "gray"),
    ("farm-access.log.2.gz", "2주 전(압축)", "gray"),
    ("farm-access.log.3.gz", "3주 전(압축)", "gray"),
]
W, GAP = 19.4, 2.6


def draw(d):
    P = d.P
    for i, (name, when, color) in enumerate(BOXES):
        x = 0.8 + i * (W + GAP)
        d.box(x, 7.6, W, 7.4, P[color], ec=P["accent"] if i == 0 else None, lw=2.2 if i == 0 else 1.4)
        d.text(x + W / 2, 11.3, name, size=SIZE - 0.5)
        d.text(x + W / 2, 4.4, when, size=SIZE, color=P["dim"])
        d.arrow(x + W + 0.2, 11.3, x + W + GAP - 0.2, 11.3, lw=1.8)
    d.text(94.4, 11.3, "버린다", size=SIZE + 0.5, color=P["orange"], weight="bold")
    x1, x2 = 0.8 + W + GAP, 0.8 + 4 * W + 3 * GAP
    d.ax.plot([x1, x1, x2, x2], [17.0, 18.2, 18.2, 17.0], color=P["accent"], lw=1.6)
    d.text((x1 + x2) / 2, 20.2, "rotate 3: 옛 파일 세 벌", size=SIZE, color=P["accent"])


diagram("35-logrotate", draw, w=11, h=2.42, ymax=YMAX)
