"""시험 안내: 2023년 1회부터 2026년 2회까지 실기 198문항을 이 스터디의 부로 나눠 센 막대그래프 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch, Rectangle

from _common import diagram

# past-practical.md 2절의 부별 합계("2023년부터" 칸)
ROWS = [("1부 정보보호 개요", 1), ("2부 암호학", 3), ("3부 접근통제", 5), ("4부 시스템 보안", 44),
        ("5부 네트워크 보안", 50), ("6부 애플리케이션 보안", 56), ("7부 관리 및 법규", 39)]
assert sum(n for _, n in ROWS) == 198

X0, XMAX, PITCH, BAR = 33, 92, 5.4, 2.9
SCALE = (XMAX - X0) / max(n for _, n in ROWS)
H = len(ROWS) * PITCH + 1.2


def draw(d):
    P = d.P
    for i, (name, n) in enumerate(ROWS):
        y = H - 0.6 - PITCH * (i + 0.5)
        w = n * SCALE
        d.text(X0 - 1.6, y, name, size=11.5, ha="right")
        # 끝만 둥근 막대: 둥근 상자에 네모를 덧대어 시작 쪽을 각지게 만든다
        r = min(0.7, w / 2)
        d.ax.add_patch(FancyBboxPatch((X0 + r, y - BAR / 2 + r), w - 2 * r, BAR - 2 * r, boxstyle=f"round,pad={r},rounding_size={r}",
                                      linewidth=0, facecolor=P["accent"], zorder=3))
        d.ax.add_patch(Rectangle((X0, y - BAR / 2), w / 2, BAR, linewidth=0, facecolor=P["accent"], zorder=3))
        d.text(X0 + w + 1.3, y, str(n), size=11.5, ha="left")
    d.ax.plot([X0, X0], [0.6, H - 0.6], color=P["dim"], lw=1, zorder=4)


diagram("exam-guide-weight", draw, w=8.6, h=H * 0.105, ymax=H)
