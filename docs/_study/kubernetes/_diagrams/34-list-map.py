"""34장 4절: 줄을 차례로 대어 보는 iptables와 표에서 바로 찾는 nftables (light/dark PNG)."""
from _common import diagram

ROWS = ["10.96.0.10:53", "10.96.31.123:80", "10.96.152.6:80", "10.96.116.227:80", "…"]


def draw(d):
    P = d.P
    d.text(25, 46.5, "iptables", size=11.5)
    d.text(76, 46.5, "nftables", size=11.5)
    d.ax.plot([51, 51], [3, 47], color=P["edge"], lw=0.9, ls=":")
    for x0, first in ((18, True), (70, False)):
        for i, row in enumerate(ROWS):
            y = 34 - i * 7.6
            hit = row.startswith("10.96.116")
            d.box(x0, y, 21, 6, P["green"] if hit else P["chip"], ec=P["accent"] if hit else None)
            d.text(x0 + 10.5, y + 3, row, size=9.8)
            if first and i <= 3:
                d.arrow(10.5, y + 3, 17.6, y + 3, ls="-" if hit else "--")
                if not hit:
                    d.text(41, y + 3, "아니다", size=9, color=P["dim"], ha="left")
        if first:
            d.text(41, 34 - 3 * 7.6 + 3, "맞다", size=9.5, ha="left")
            d.ax.plot([10.5, 10.5], [37, 14.2], color=P["accent"], lw=1.8, zorder=4)
            d.text(5.2, 38.2, "10.96.116.227:80\n으로 가는 연결", size=8.8, color=P["dim"], va="bottom", ha="left")
    d.arrow(58, 14.2, 69.6, 14.2)
    d.text(63.5, 18.5, "주소로\n바로 찾는다", size=9.2, color=P["dim"])
    d.text(92.5, 14.2, "맞다", size=9.5, ha="left")


diagram("34-list-map", draw, w=10, h=4.9, ymax=49)
