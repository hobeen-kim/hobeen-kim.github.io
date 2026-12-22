"""CH22 1절 세 가지 길에서 같은 회원의 sub가 어떻게 되는지 견준 시간표 (light/dark PNG)."""
from _common import diagram

UUID = "sub  566829bf-…"


def draw(d):
    P, ax = d.P, d.ax
    ready, first, cut, end = 22, 40, 72, 99

    for x, label in ((ready, "준비하는 날"), (first, "첫 로그인"), (cut, "회원 DB를 떼는 날")):
        ax.plot([x, x], [2.5, 36.5], color=P["edge"], lw=1.0, ls=(0, (3, 4)), zorder=0)
        d.text(x, 38.8, label, size=10, color=P["dim"])

    def bar(x1, x2, y, label, color):
        d.box(x1 + 0.5, y - 2.9, x2 - x1 - 1, 5.8, P[color])
        d.text((x1 + x2) / 2, y, label, size=10)

    for y, name in ((30, "붙이기"), (18, "하나씩 옮기기"), (6.5, "한 번에 옮기기")):
        d.text(10, y, name, size=11)
    bar(first, cut, 30, "sub  f:63552f94-…:1004", "brown")
    bar(cut + 3.5, end, 30, UUID, "purple")
    d.arrow(cut - 0.2, 30, cut + 3.6, 30, color=P["orange"], lw=2.4)
    ax.text(cut + 1.5, 24.8, "sub가 바뀐다", fontsize=9.8, color=P["orange"], ha="center", va="center",
            zorder=6, bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))
    bar(first, end, 18, UUID, "purple")
    bar(ready, end, 6.5, UUID, "purple")


diagram("22-three-ways", draw, w=10.5, h=4.1, ymax=41)
