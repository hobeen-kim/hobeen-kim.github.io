"""CH16 3절 우리나라의 양자내성암호 전환 계획: 지난 일과 남은 일 (light/dark PNG)."""
from _common import diagram

W, YMAX = 12, 36.5
AXIS = 17.4
# (자리, 때, 일, 위쪽인가, 색)
EVENTS = [
    (9, "2024년 8월", "미국 NIST\n표준 셋", True, "chip"),
    (19.3, "2025년 1월", "국내 공모전\n넷 선정", False, "green"),
    (29.6, "2025년 9월", "전환 추진계획\n목표 2035년", True, "green"),
    (39.9, "2026년 11월", "중요 시스템은\n2031년으로 당김", False, "green"),
    (60.6, "2027년 1월", "키 나누기\n검증대상 선정", True, "gray"),
    (70.9, "2028년 1월", "키 나누기 검증 시행\n서명 선정", False, "gray"),
    (81, "2031년", "국가 중요 시스템\n전환 목표", True, "gray"),
    (91.1, "2035년", "나라 전체\n전환 목표", False, "gray"),
]
NOW = 50.2


def draw(d):
    P, ax = d.P, d.ax
    d.arrow(1, AXIS, 99.5, AXIS, color=P["edge"], lw=2)
    for x, when, what, up, color in EVENTS:
        w, h = 16.6, 7.2
        left = min(max(x - w / 2, 0.6), 99.4 - w)
        y = AXIS + 7.4 if up else AXIS - 7.4 - h
        ax.plot([x, x], [AXIS, y if up else y + h], color=P["edge"], lw=1.2, zorder=1)
        ax.plot([x], [AXIS], "o", color=P["accent"] if color != "gray" else P["dim"], ms=7, zorder=5)
        d.box(left, y, w, h, P[color], lw=1.3)
        d.text(left + w / 2, y + h / 2, what, size=10.5)
        d.text(x, AXIS + (3.6 if not up else -3.6), when, size=10.5, color=P["dim"])
    ax.plot([NOW, NOW], [AXIS - 15, AXIS + 15.5], color=P["accent"], lw=1.6, ls="--", zorder=1)
    d.text(NOW, AXIS + 17.4, "2026년 12월", size=10.5, color=P["accent"])


diagram("16-transition", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
