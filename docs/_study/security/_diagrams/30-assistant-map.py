"""농사 비서 하나만 떼어 그린 그림: 오가는 것마다 번호를 붙이고 신뢰 경계를 점선으로 두른다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

FONT = 11.2
W, H, YMAX = 11.6, 5.7, 57

BOX = {
    # 이름: (왼쪽, 아래, 폭, 높이, 색, 글자)
    "minji": (1.5, 36.5, 14.5, 9, "gray", "농장주 민지"),
    "junho": (1.5, 8.5, 14.5, 9, "gray", "작업자 준호"),
    "assistant": (35, 34.5, 17, 13, "blue", "농사 비서"),
    "logs": (35, 8.5, 17, 9, "green", "작업 기록"),
    "plans": (59.5, 8.5, 14, 9, "green", "일정"),
    "model": (84, 36.5, 14.5, 9, "chip", "모델\n(바깥 회사)"),
}


def draw(d):
    P, ax = d.P, d.ax
    # 신뢰 경계
    ax.add_patch(FancyBboxPatch(
        (29, 3), 48, 50, boxstyle="round,pad=0.02,rounding_size=0.8", linewidth=2.0,
        edgecolor=P["accent"], facecolor="none", linestyle=(0, (5, 3)), zorder=1))
    d.text(75.6, 50.6, "새싹농장 안", size=FONT - 0.8, color=P["accent"], ha="right")

    for x, y, w, h, color, label in BOX.values():
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=FONT)

    def link(x1, y1, x2, y2, number, label, at, ha="center"):
        d.arrow(x1, y1, x2, y2, color=P["dim"], lw=1.7)
        lx, ly = at
        if number:
            ax.text(lx, ly, str(number), fontsize=FONT - 2, color=P["bg"], ha="center", va="center",
                    fontweight="bold", zorder=8,
                    bbox=dict(boxstyle="circle,pad=0.26", fc=P["accent"], ec="none"))
            lx += 1.9
            ha = "left"
        ax.text(lx, ly, label, fontsize=FONT - 0.8, color=P["text"], ha=ha, va="center", zorder=7,
                bbox=dict(boxstyle="square,pad=0.1", fc=P["bg"], ec="none"))

    link(16.6, 43.4, 34.4, 43.4, 1, "물음", (19.4, 46.2))
    link(34.4, 38.6, 16.6, 38.6, 7, "답", (19.4, 35.8))
    link(39.2, 34.0, 39.2, 18.1, 2, "찾기", (31.6, 26.0))
    link(46.6, 18.1, 46.6, 34.0, 3, "적힌 글", (48.8, 26.0))
    link(52.6, 43.4, 83.4, 43.4, 4, "물음과 기록", (62.6, 46.2))
    link(83.4, 38.6, 52.6, 38.6, 5, "답과 시킬 일", (62.6, 35.8))
    link(50.8, 34.0, 63.4, 18.1, 6, "등록", (59.6, 28.6))
    link(16.6, 13.0, 34.4, 13.0, None, "적는다", (22.6, 15.4))


diagram("30-assistant-map", draw, w=W, h=H, ymax=YMAX)
