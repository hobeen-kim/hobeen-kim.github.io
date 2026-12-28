"""39장 2절: 상담 여섯 건을 숫자 두 개로 적어 평면에 놓고, 물음에서 가까운 셋을 고른다. 좌표는 본문의 값 그대로다."""
from matplotlib.patches import Circle

from _common import diagram

POINTS = [(9, 1, "이파리가 누렇게 떠요", (0.35, 0.0), "left"),
          (8, 1, "토마토 아래쪽 잎이 노래져요", (-0.3, 0.0), "right"),
          (7, 7, "진딧물이 꼬이더니 잎이 누레졌어요", (0.35, 0.0), "left"),
          (2, 9, "잎 뒤에 진딧물이 붙었어요", (0.35, 0.0), "left"),
          (1, 8, "새순에 벌레가 바글바글해요", (0.35, 0.0), "left"),
          (1, 1, "모종은 언제 옮겨 심나요", (0.35, 0.0), "left")]
ASK = (9, 2)
NEAR = {(9, 1), (8, 1), (7, 7)}


def draw(d):
    P = d.P
    ax = d.chart("잎이 누렇게 변한 이야기인 정도", "벌레 이야기인 정도", rect=(0.075, 0.115, 0.90, 0.86),
                 xlim=(0, 14.6), ylim=(0, 10.4), xticks=range(0, 11, 2), yticks=range(0, 11, 2))
    ax.set_aspect("equal", adjustable="box")
    ax.add_patch(Circle(ASK, 29 ** 0.5, facecolor=P["accent"], alpha=0.10, edgecolor="none", zorder=1))
    for x, y, label, (dx, dy), ha in POINTS:
        hot = (x, y) in NEAR
        if hot:
            ax.plot([ASK[0], x], [ASK[1], y], color=P["accent"], lw=1.6, zorder=2)
        ax.plot([x], [y], "o", ms=9, color=P["accent"] if hot else P["edge"], zorder=4)
        ax.text(x + dx, y + dy, label, fontsize=10.5, color=P["text"], ha=ha, va="center", zorder=5)
    ax.plot([ASK[0]], [ASK[1]], "*", ms=19, color=P["orange"], zorder=6)
    ax.text(ASK[0] + 0.42, ASK[1] + 0.12, "잎이 노래져요 (찾는 글)", fontsize=11, color=P["orange"], ha="left", va="center", zorder=6)
    ax.text(14.5, 10.1, "예시 자료: 손으로 매긴 숫자", fontsize=9.5, color=P["dim"], ha="right", va="center")


diagram("39-plane", draw, w=8.6, h=6.2, xmax=100, ymax=72)
