"""61장 2절: 이메일 하나가 지나는 자리와, 네 가지 잠금이 저마다 덮는 구간 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

APP, WIRE, DB, DISK, DUMP = (18, 32), (32, 50), (50, 64), (67, 81), (85, 99)
LANES = [
    ("TLS", WIRE[0], WIRE[1]),
    ("저장 암호화", DISK[0], DISK[1]),
    ("백업 파일째", DUMP[0], DUMP[1]),
    ("컬럼 암호화", APP[1], DUMP[1]),
]


def draw(d):
    P, ax = d.P, d.ax
    y, h = 25.6, 5.2
    for (a, b), s, fill in ((APP, "앱 서버", "gray"), (DB, "DB 서버", "purple"),
                            (DISK, "디스크의\n파일", "blue"), (DUMP, "덤프 파일", "brown")):
        d.box(a, y, b - a, h, P[fill])
        d.text((a + b) / 2, y + h / 2, s, size=10.5)
    d.arrow(APP[1] + 0.4, y + h / 2, DB[0] - 0.4, y + h / 2, color=P["edge"])
    d.text((WIRE[0] + WIRE[1]) / 2, y + h / 2 + 1.7, "오가는 길", size=9.5, color=P["dim"])
    d.arrow(DB[1] + 0.2, y + h / 2, DISK[0] - 0.1, y + h / 2, color=P["edge"])
    top = y + h + 2.2                     # 덤프는 디스크가 아니라 DB 서버에 접속해서 뜬다
    d.path([(57, y + h + 0.3), (57, top), (92, top), (92, y + h + 0.4)], color=P["edge"])
    d.text(74.5, top + 1.3, "접속해서 읽어 간다", size=9, color=P["dim"])

    ly = 19.2
    for name, a, b in LANES:
        d.text(1, ly, name, size=10.5, ha="left")
        ax.plot([APP[0], DUMP[1]], [ly, ly], color=P["orange"], lw=1.6, ls=(0, (1.2, 2.2)), zorder=1)
        ax.add_patch(Rectangle((a, ly - 1.55), b - a, 3.1, facecolor=P["green"], edgecolor=P["accent"], lw=2.0, zorder=3))
        d.text((a + b) / 2, ly - 0.05, "잠김", size=9.5)
        ly -= 5.4


diagram("61-where-locked", draw, w=10, h=3.6, xmax=100, ymax=36)
