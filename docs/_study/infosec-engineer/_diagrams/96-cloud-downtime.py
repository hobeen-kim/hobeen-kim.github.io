"""CH96 1절 예고 없이 멈춘 하루 셋과 알릴 의무. 멈춘 칸은 넓혀 그렸고 저희끼리만 분에 비례한다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

SIZE = 11
YMAX = 33
START, END = 8.0, 76.0
PER_MIN = 1.3
# (이름, [(칸이 시작하는 곳, 분)], 셈, 판단, 알려야 하나)
DAYS = [
    ("첫째", [(34.0, 12)], "이어서 12분", "알린다", True),
    ("둘째", [(22.0, 6), (52.0, 9)], "6분 + 9분 = 15분", "알린다", True),
    ("셋째", [(22.0, 6), (52.0, 7)], "6분 + 7분 = 13분", "의무가 없다", False),
]


def draw(d):
    P, ax = d.P, d.ax
    d.text((START + END) / 2, 31.0, "하루(24시간)", size=SIZE - 0.5, color=P["dim"])
    for i, (name, stops, total, verdict, must) in enumerate(DAYS):
        y = 20.6 - i * 9.6
        d.text(1, y + 2.8, name, size=SIZE + 0.5, weight="bold", ha="left")
        d.box(START, y, END - START, 5.6, P["blue"], r=0.02)
        for x, minutes in stops:
            w = minutes * PER_MIN
            ax.add_patch(Rectangle((x, y), w, 5.6, facecolor=P["brown"], edgecolor=P["orange"], lw=1.8, zorder=3))
            d.text(x + w / 2, y + 2.8, f"{minutes}분", size=SIZE)
        d.text(79, y + 4.2, total, size=SIZE, ha="left")
        d.text(79, y + 1.1, verdict, size=SIZE + 0.5, weight="bold", ha="left",
               color=P["accent"] if must else P["dim"])


diagram("96-cloud-downtime", draw, w=9.6, h=YMAX * 0.1, ymax=YMAX)
