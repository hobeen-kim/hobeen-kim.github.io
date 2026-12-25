"""34장 2절: 작업 지시가 장부에서 밭으로 가고, 실제로 뿌린 양이 다시 장부로 돌아오는 한 바퀴."""
from _common import diagram, plt


def draw(d):
    P, ax = d.P, d.ax

    def node(x, w, label, color):
        d.box(x, 11.4, w, 13.2, P[color])
        d.text(x + w / 2, 18, label, size=12)

    node(1, 14, "농장 장부", "purple")
    node(42.5, 15, "작업 관리자\n(운전석 화면)", "purple")
    node(72, 11, "비료\n살포기", "brown")
    for x0, x1, go, back in ((15.4, 42.2, "지시 파일\n위 300, 아래 150 kg/ha", "기록 파일\n위 184, 아래 134 kg"),
                             (57.9, 71.7, "지금 자리에\n뿌릴 양", "실제로\n뿌린 양")):
        d.arrow(x0, 20.8, x1, 20.8)
        d.arrow(x1, 15.2, x0, 15.2, color=P["violet"])
        d.text((x0 + x1) / 2, 25.4, go, size=11)
        d.text((x0 + x1) / 2, 10.6, back, size=11, color=P["violet"])

    # 언덕 밭: 위쪽 0.6 ha와 아래쪽 0.9 ha. 높이를 넓이에 맞췄다
    x, w, bottom, tall = 86.6, 12.4, 4, 27
    low = tall * 0.6
    ax.add_patch(plt.Rectangle((x, bottom), w, low, facecolor=P["green"], edgecolor=P["edge"], lw=1.3, zorder=2))
    ax.add_patch(plt.Rectangle((x, bottom + low), w, tall - low, facecolor=P["chip"], edgecolor=P["edge"], lw=1.3, zorder=2))
    d.text(x + w / 2, bottom + low + (tall - low) / 2, "위쪽\n0.6 ha", size=11.5)
    d.text(x + w / 2, bottom + low / 2, "아래쪽\n0.9 ha", size=11.5)
    d.text(x + w / 2, 33.2, "언덕 밭", size=12)
    d.arrow(83.3, 18, 86.4, 18)


diagram("34-round-trip", draw, w=11, h=3.9, ymax=35.4)
