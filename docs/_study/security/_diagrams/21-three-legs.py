"""농사 비서가 하는 일마다 셋 가운데 무엇을 떼는지 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    cols = (34.5, 51.0, 67.5)          # 세 칸의 왼쪽 자리
    w, h = 15, 8.4
    for x, t in zip(cols, ("비공개 자료", "믿을 수 없는 입력", "내보내는 길")):
        d.text(x + w / 2, 41.4, t, size=11.4, weight="bold")

    def removed(x, y, text):
        d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                      edgecolor=P["accent"], facecolor=P["bg"], linestyle=(0, (4, 3))))
        d.text(x + w / 2, y + h / 2, text, size=10.4, color=P["accent"])

    # (y, 민지의 부탁, 세 칸, 그래서). 뗀 칸은 "-"로 시작한다
    rows = (
        (28.6, "\"지난주에 무슨 일\n있었어?\"", ("작업 기록", "작업자의 메모", "-그림과 바깥\n링크를 뗀다"), "바로 답한다"),
        (15.6, "\"모레 비닐 걷는 날\n준호를 불러 줘\"", ("밭과 일정", "-메모를\n붙이지 않는다", "준호에게\n가는 알림"), "바로 등록한다"),
        (2.6, "\"메모 보고 급한 일에\n사람을 불러 줘\"", ("작업 기록", "작업자의 메모", "부른 사람에게\n가는 알림"), "민지가 보고\n누른다"),
    )
    colors = ("green", "brown", "purple")
    for y, ask, cells, result in rows:
        full = not any(c.startswith("-") for c in cells)
        d.box(1.5, y, 27.5, h, P["gray"])
        d.text(15.2, y + h / 2, ask, size=10.6)
        d.arrow(29.6, y + h / 2, 33.9, y + h / 2, color=P["dim"])
        for x, cell, color in zip(cols, cells, colors):
            if cell.startswith("-"):
                removed(x, y, cell[1:])
            else:
                d.box(x, y, w, h, P[color], ec=P["orange"] if full else None, lw=2.0 if full else 1.4)
                d.text(x + w / 2, y + h / 2, cell, size=10.4)
        d.arrow(83.1, y + h / 2, 86.4, y + h / 2, color=P["dim"])
        d.text(92.8, y + h / 2, result, size=11)


diagram("21-three-legs", draw, w=11.4, h=4.9, ymax=44)
