"""1장 6절: 수직 확장(서버 한 대를 키운다) vs 수평 확장(서버를 늘리고 데이터를 나눈다)."""
from _common import diagram


def draw(d):
    P = d.P
    for gx, gw, title in ((1, 43, "수직 확장 (스케일 업)"), (47, 52, "수평 확장 (스케일 아웃)")):
        d.box(gx, 1, gw, 38, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(gx + 2, 36, title, size=11, weight="bold", ha="left")

    # 수직 확장
    d.box(5, 10, 10, 10, P["blue"])
    d.text(10, 15, "서버", size=9.5)
    d.arrow(16, 15, 21.5, 15)
    d.box(22.5, 4, 18.5, 24, P["blue"], ec=P["accent"], lw=2.0)
    d.text(31.75, 16, "더 큰 서버\n\nCPU·메모리·\n디스크 증설", size=9.5)

    # 수평 확장
    d.box(60, 24.5, 26, 6.5, P["purple"], ec=P["violet"], lw=1.4)
    d.text(73, 27.75, "요청 분배 (라우터)", size=9.5)
    for i, x in enumerate((50, 66.5, 83)):
        d.box(x, 4, 13.5, 12.5, P["blue"])
        d.text(x + 6.75, 12.6, f"서버 {i + 1}", size=9.5, weight="bold")
        d.box(x + 1.2, 5.4, 11.1, 4.2, P["chip"], ec=P["orange"], lw=1.2)
        d.text(x + 6.75, 7.5, f"데이터 조각 {i + 1}", size=8.3)
        d.arrow(73, 24.5, x + 6.75, 16.6, lw=1.5)


diagram("01-scale-up-out", draw, w=12, h=4.8, xmax=100, ymax=40)
