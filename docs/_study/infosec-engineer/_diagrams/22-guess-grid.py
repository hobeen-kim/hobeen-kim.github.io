"""CH22 1절 계정과 비밀번호의 표에서 세 공격이 넣어 보는 칸 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

ROWS, COLS, CELL_W, CELL_H = 6, 6, 4.0, 3.6
PANELS = [
    ("무차별 대입, 사전 공격", "계정 하나에 여러 비밀번호", {(2, c) for c in range(COLS)}),
    ("비밀번호 스프레이", "비밀번호 하나를 여러 계정에", {(r, 1) for r in range(ROWS)}),
    ("크리덴셜 스터핑", "샌 짝을 그대로", {(0, 3), (1, 0), (2, 5), (3, 2), (4, 4), (5, 1)}),
]


def draw(d):
    P = d.P
    top = 22.6
    for n, (title, sub, hits) in enumerate(PANELS):
        x0 = 8.0 + n * 32.0
        mid = x0 + COLS * CELL_W / 2
        d.text(mid, 32.4, title, size=12, weight="bold")
        d.text(mid, 29.4, sub, size=10.5, color=P["dim"])
        d.text(mid, 25.3, "비밀번호", size=10.5)
        d.text(x0 - 3.2, top - ROWS * CELL_H / 2 + 0.9, "계정", size=10.5)
        for r in range(ROWS):
            for c in range(COLS):
                hit = (r, c) in hits
                d.ax.add_patch(Rectangle(
                    (x0 + c * CELL_W, top - r * CELL_H + 0.8 - CELL_H), CELL_W, CELL_H,
                    facecolor=P["orange"] if hit else P["chip"], edgecolor=P["edge"], lw=1.0, zorder=3))


diagram("22-guess-grid", draw, w=11, h=3.8, ymax=34.5)
