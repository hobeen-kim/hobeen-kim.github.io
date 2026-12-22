"""새싹농장의 안쪽 망: 모두 통하던 모습과, 데이터베이스로 가는 길을 셋만 남긴 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    top, bot = 26.4, 3.0            # 윗줄 상자와 쿠버네티스 묶음의 아래 자리
    cw, ch, up, low = 10.0, 5.2, 10.8, 4.2   # 쿠버네티스 안 상자의 폭, 높이, 두 줄의 자리

    def nodes(ox):
        d.box(ox, top, 11.4, 7.0, P["gray"])
        d.text(ox + 5.7, top + 3.5, "소라의\n노트북", size=10.2)
        d.box(ox + 33.2, top, 12.8, 7.0, P["blue"])
        d.text(ox + 39.6, top + 3.5, "작업용 서버", size=10.2)
        d.box(ox, bot, 27.4, 17.0, P["bg"], ec=P["edge"], r=0.04)
        d.text(ox + 13.7, 18.2, "쿠버네티스", size=9.6, color=P["dim"])
        for x, y, name, color in ((1.2, up, "웹", "chip"), (1.2, low, "농사 비서", "chip"),
                                  (16.2, up, "API", "blue"), (16.2, low, "배치", "blue")):
            d.box(ox + x, y, cw, ch, P[color])
            d.text(ox + x + cw / 2, y + ch / 2, name, size=10.2)
        d.box(ox + 33.2, 6.0, 12.8, 8.4, P["green"])
        d.text(ox + 39.6, 10.2, "데이터베이스", size=10.2)

    # 왼쪽: 어디서든 어디로든 통한다
    ox = 1.0
    d.text(ox + 23, 37.6, "처음: 안에서는 모두 통한다", size=11.4, weight="bold")
    nodes(ox)
    d.arrow(ox + 12.0, 29.9, ox + 32.6, 29.9, color=P["orange"], lw=1.5)
    d.text(ox + 22.3, 31.6, "SSH", size=9.6, color=P["orange"])
    for x1, y1, x2, y2 in ((39.6, 25.8, 39.6, 15.0),      # 작업용 서버와 데이터베이스
                           (28.0, 10.2, 32.6, 10.2),      # 쿠버네티스와 데이터베이스
                           (32.8, 26.2, 20.4, 20.6)):     # 작업용 서버와 쿠버네티스
        d.arrow(ox + x1, y1, ox + x2, y2, color=P["orange"], style="<|-|>", lw=1.5)

    ax.plot([50, 50], [2.0, 39.0], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 오른쪽: 데이터베이스로 가는 길은 셋뿐이다
    ox = 53.0
    d.text(ox + 23, 37.6, "나중: 데이터베이스로 가는 길은 셋뿐이다", size=11.4, weight="bold")
    nodes(ox)
    d.box(ox + 15.4, top + 0.5, 12.0, 6.0, P["purple"])
    d.text(ox + 21.4, top + 3.5, "Session\nManager", size=9.4)
    d.arrow(ox + 12.0, 29.9, ox + 15.0, 29.9)
    d.arrow(ox + 28.0, 29.9, ox + 32.6, 29.9)
    d.arrow(ox + 39.6, 25.8, ox + 39.6, 15.0)             # 작업용 서버에서
    d.arrow(ox + 26.8, up + ch / 2, ox + 32.6, 11.8)      # API에서
    d.arrow(ox + 26.8, low + ch / 2, ox + 32.6, 8.6)      # 배치에서
    d.arrow(ox + 11.6, up + ch / 2, ox + 15.8, up + ch / 2, color=P["dim"], lw=1.4)
    d.arrow(ox + 11.6, low + ch - 1.6, ox + 15.8, up + 1.0, color=P["dim"], lw=1.4)


diagram("17-farm-paths", draw, w=11, h=4.1, ymax=41)
