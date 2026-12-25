"""5장 2절: 과수원 세 곳의 흙에서 17퍼센트가 놓이는 자리(이기람 등 2022, 표 1의 값)."""
from _common import diagram, plt

# 이름, 토성, 위조점, 포장용수량, 물로 가득 찼을 때 [%], 17퍼센트의 뜻
SOILS = [
    ("안동 사과밭", "양질사토", 8.7, 17.0, 40.5, "17 %면 가득"),
    ("옥천 포도밭", "사양토", 17.0, 33.2, 47.7, "17 %면 바닥"),
    ("예산 배밭", "사질식양토", 22.1, 30.4, 44.0, "17 %면 바닥 아래"),
]
Y0, W = 7.5, 17                      # 기둥의 밑바닥과 폭. 세로 한 칸이 1퍼센트다


def draw(d):
    P = d.P

    def part(x, lo, hi, color):
        d.ax.add_patch(plt.Rectangle((x, Y0 + lo), W, hi - lo, facecolor=P[color], edgecolor=P["edge"], lw=1.2, zorder=2))

    for i, (name, kind, wp, fc, sat, mean) in enumerate(SOILS):
        x = 15 + i * 24
        part(x, 0, wp, "gray")
        part(x, wp, fc, "green")
        part(x, fc, sat, "chip")
        for v in (wp, fc):
            if v != 17.0:                                # 17은 가로지르는 점선이 말해 준다
                d.text(x - 0.8, Y0 + v, f"{v:.1f}", size=10, color=P["dim"], ha="right")
        d.text(x + W / 2, Y0 + sat + 2.6, mean, size=12, weight="bold")
        d.text(x + W / 2, 4.6, name, size=11.5)
        d.text(x + W / 2, 1.7, kind, size=9.5, color=P["dim"])

    d.ax.plot([9, 15 + 48 + W], [Y0 + 17] * 2, color=P["accent"], lw=2.4, ls=(0, (5, 2.5)), zorder=5)
    d.text(8.2, Y0 + 17, "17 %", size=13, color=P["accent"], weight="bold", ha="right")

    right = 15 + 48 + W + 2.2
    d.text(right, Y0 + 37.2, "저절로\n빠지는 물", size=10.5, ha="left")
    d.text(right, Y0 + 26.6, "뿌리가\n쓰는 물", size=10.5, ha="left")
    d.text(right, Y0 + 9.2, "뿌리가 못\n빼내는 물", size=10.5, ha="left")


diagram("05-same-17", draw, w=10.2, h=5.6, xmax=96, ymax=60.5)
