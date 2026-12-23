"""CH89 3절 EAL이 오를수록 평가자가 겉에서 속으로 더 들여다보는 것 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 43.6
COLS = ["제품과\n설명서", "설계 정보,\n시험 결과", "개발하는\n환경", "소스 코드\n(고른 부분)", "준정형\n설계", "정책의\n정형 모델", "정형 명세와\n증명"]
LEFT, CW, RH, TOP = 9.4, 12.9, 4.6, 36.2
GAP = 1.6      # EAL4와 EAL5 사이를 벌려 두 무리로 나눈다


def draw(d):
    P, ax = d.P, d.ax

    def row(r):
        return TOP - RH * (r + 1) - (GAP if r >= 4 else 0)

    for i, name in enumerate(COLS):
        d.text(LEFT + CW * (i + 0.5), 40.2, name, size=SIZE)
        ax.plot([LEFT + CW * (i + 1)] * 2, [row(6), TOP + 0.4], color=P["edge"], lw=0.9, ls=(0, (3, 4)), zorder=1)
    for r in range(7):
        y = row(r)
        d.text(LEFT - 1.2, y + RH / 2, f"EAL{r + 1}", size=SIZE + 0.5, ha="right", weight="bold")
        d.box(LEFT, y + 0.7, CW * (r + 1), RH - 1.4, P["blue" if r < 4 else "purple"], r=0.015)
    mid = TOP - RH * 4 - GAP / 2
    ax.plot([0.8, 99.6], [mid, mid], color=P["accent"], lw=1.6, zorder=2)
    for x, y, label in ((80.4, row(1) + RH / 2, "이미 만들어 둔 제품도\n맞춰 볼 만하다"), (86.6, row(4) + RH / 2, "처음부터 맞춰 설계한다")):
        ax.text(x, y, label, fontsize=SIZE, color=P["accent"], ha="center", va="center", zorder=6, linespacing=1.3,
                bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"))


diagram("89-eal-depth", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
