"""02장 4절: 컨테이너의 한살이. 상자 안의 영어는 docker ps -a의 STATUS에 나오는 글자다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def draw(d):
    P = d.P
    y, h = 15, 9
    for x, label in ((21, "만들어짐\nCreated"), (48, "도는 중\nUp"), (75, "끝남\nExited")):
        d.box(x, y, 14, h, P["blue"] if "Up" in label else P["chip"],
              ec=P["accent"] if "Up" in label else None, lw=2.4 if "Up" in label else 1.4)
        d.text(x + 7, y + h / 2, label, size=11)
    d.box(1.5, y + 1, 11, h - 2, P["brown"])
    d.text(7, y + h / 2, "이미지", size=11)

    d.arrow(12.8, 19.5, 20.6, 19.5)
    d.text(16.7, 22, "create", size=9.5)
    d.arrow(35.4, 19.5, 47.6, 19.5)
    d.text(41.5, 21.4, "start", size=9.5)

    # run은 만들기와 시작하기를 묶은 것
    d.path([(7, 24.4), (7, 31), (52, 31), (52, 24.4)])
    d.text(29.5, 33, "docker run (이미지가 없으면 받기부터)", size=10, color=P["accent"])

    # 도는 중과 끝남 사이
    d.arrow(62.4, 22, 74.6, 22)
    d.text(68.5, 24, "stop", size=9.5)
    d.arrow(74.6, 17, 62.4, 17)
    d.text(68.5, 14.8, "start", size=9.5)
    d.path([(58, 24.4), (58, 31), (82, 31), (82, 24.4)], color=P["orange"], ls="--")
    d.text(74, 33, "주 프로세스가 스스로 끝남", size=10, color=P["orange"])

    # 지우기
    d.ax.add_patch(FancyBboxPatch((75, 1.5), 14, 6, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.4,
                                  edgecolor=P["dim"], facecolor=P["bg"], linestyle=(0, (4, 3))))
    d.text(82, 4.5, "사라짐", size=11, color=P["dim"])
    d.arrow(82, 14.7, 82, 7.8)
    d.text(85, 11.2, "rm", size=9.5)
    d.path([(55, 14.7), (55, 4.5), (74.6, 4.5)])
    d.text(64.5, 6.4, "rm -f", size=9.5)


diagram("02-lifecycle", draw, w=10, h=4, xmax=90.5, ymax=36)
