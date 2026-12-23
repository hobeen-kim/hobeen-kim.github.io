"""CH40 2절 만들 때 출처를 남기는 길과, 받은 뒤 가려내는 길 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 44


def draw(d):
    P = d.P
    d.text(17, 41.4, "만들 때", size=SIZE, color=P["dim"])
    d.text(50, 41.4, "퍼지는 동안", size=SIZE, color=P["dim"])
    d.text(83.5, 41.4, "받은 뒤", size=SIZE, color=P["dim"])
    for x in (35, 65):
        d.ax.plot([x, x], [2, 43], color=P["edge"], lw=1.2, ls=(0, (4, 4)), zorder=1)

    d.box(3, 27.6, 28, 9.4, P["blue"])
    d.text(17, 32.3, "카메라나 생성형 AI가\n영상을 만든다", size=SIZE)
    d.box(3, 8.4, 28, 12.4, P["bg"], ec=P["accent"], lw=2.4)
    d.text(17, 14.6, "출처 정보를 붙인다\n워터마크\n서명한 매니페스트", size=SIZE)
    d.arrow(17, 27.2, 17, 21.2)

    d.box(39, 20.4, 22, 9.4, P["chip"])
    d.text(50, 25.1, "누리집과 메신저", size=SIZE)
    d.arrow(31.4, 14.6, 38.6, 22.4)

    d.box(69, 27.6, 29, 9.4, P["bg"], ec=P["accent"], lw=2.4)
    d.text(83.5, 32.3, "남은 출처 정보를 읽고\n서명을 확인한다", size=SIZE)
    d.box(69, 6.4, 29, 12.4, P["bg"], ec=P["accent"], lw=2.4)
    d.text(83.5, 12.6, "내용에서 흔적을 찾고\n사람이 함께 본다", size=SIZE)
    d.arrow(61.4, 26.6, 68.6, 32.0)
    d.arrow(61.4, 23.0, 68.6, 13.6, color=P["orange"], ls="--")
    d.text(51.6, 14.2, "출처 정보가\n지워졌다", size=SIZE - 1, color=P["orange"])


diagram("40-provenance", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
