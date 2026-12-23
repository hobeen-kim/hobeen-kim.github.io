"""CH64 1절 NAC의 두 구성. 길 위에 서는 인라인과 길 옆에 서는 아웃오브밴드 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 42


def draw(d):
    P = d.P
    for x, name in ((1, "인라인: 길 위에 선다"), (51.5, "아웃오브밴드: 길 옆에 선다")):
        d.box(x, 1.2, 47.5, 39.4, P["chip"])
        d.text(x + 2, 37.8, name, size=SIZE + 0.5, color=P["dim"], ha="left")

    # 인라인
    d.box(3, 21, 9.5, 7.6, P["gray"])
    d.text(7.75, 24.8, "정상 PC", size=SIZE)
    d.box(3, 8, 9.5, 7.6, P["gray"])
    d.text(7.75, 11.8, "백신을\n끈 PC", size=SIZE)
    d.box(16.5, 6, 7.5, 24.6, P["blue"])
    d.text(20.25, 18.3, "스위치", size=SIZE)
    d.box(28, 6, 7.5, 24.6, P["bg"], ec=P["accent"], lw=2.4)
    d.text(31.75, 18.3, "NAC", size=SIZE)
    d.box(39.5, 19.8, 7.6, 10, P["green"])
    d.text(43.3, 24.8, "업무망", size=SIZE)
    for x1, x2 in ((12.7, 16.3), (24.2, 27.8), (35.7, 39.3)):
        d.arrow(x1, 24.8, x2, 24.8)
    for x1, x2 in ((12.7, 16.3), (24.2, 27.8)):
        d.arrow(x1, 11.8, x2, 11.8, color=P["orange"])
    d.text(41, 11.8, "여기서\n막힌다", size=SIZE, color=P["orange"])

    # 아웃오브밴드
    d.box(53.5, 21, 9.5, 7.6, P["gray"])
    d.text(58.25, 24.8, "정상 PC", size=SIZE)
    d.box(53.5, 8, 9.5, 7.6, P["gray"])
    d.text(58.25, 11.8, "백신을\n끈 PC", size=SIZE)
    d.box(68, 6, 7.5, 24.6, P["blue"])
    d.text(71.75, 18.3, "스위치", size=SIZE)
    d.box(84, 33.0, 13, 6.2, P["bg"], ec=P["accent"], lw=2.4)
    d.text(90.5, 36.1, "NAC", size=SIZE)
    d.path([(84, 34.6), (71.75, 34.6), (71.75, 30.9)], color=P["violet"], ls="--")
    d.text(79.8, 31.0, "이 포트는\n격리로", size=SIZE - 0.5)
    d.box(84, 20.8, 13, 8, P["green"])
    d.text(90.5, 24.8, "업무망", size=SIZE)
    d.box(84, 7.8, 13, 8, P["bg"], ec=P["accent"], lw=1.6)
    d.text(90.5, 11.8, "격리망", size=SIZE)
    d.arrow(63.2, 24.8, 67.8, 24.8)
    d.arrow(75.7, 24.8, 83.8, 24.8)
    d.arrow(63.2, 11.8, 67.8, 11.8, color=P["orange"])
    d.arrow(75.7, 11.8, 83.8, 11.8, color=P["orange"])


diagram("64-nac-placement", draw, w=11.4, h=YMAX * 0.108, ymax=YMAX)
