"""CH30 5절 저절로 도는 자리가 언제, 누구의 권한으로 도는지 (light/dark PNG)."""
from _common import diagram

COLS = [
    (29, "윈도우가 켜질 때", "서비스", "SYSTEM이나\n서비스에 적은 계정"),
    (57, "사람이 로그인할 때", "Run, RunOnce\n시작 폴더", "로그인한 그 사람"),
    (85, "정한 때가 되면", "예약 작업", "작업에 적은 계정"),
]


def draw(d):
    P = d.P
    for y, s in ((31, "언제"), (18.5, "어느 자리에서"), (5.5, "누구의 권한으로")):
        d.text(7, y, s, size=11, color=P["dim"])
    for i, (x, when, place, who) in enumerate(COLS):
        d.box(x - 12, 27, 24, 8, P["gray"])
        d.text(x, 31, when, size=11.5)
        if i:
            d.arrow(COLS[i - 1][0] + 12.4, 31, x - 12.6, 31, color=P["dim"])
        d.arrow(x, 26.6, x, 23.8)
        d.box(x - 12, 14, 24, 9.2, P["blue"], ec=P["accent"], lw=2.4)
        d.text(x, 18.6, place, size=11.5)
        d.text(x, 5.5, who, size=11)


diagram("30-autorun", draw, w=10, h=3.8, ymax=37)
