"""CH49 4절 스패닝 트리. 브리지 ID가 가장 작은 스위치가 루트가 되고 고리의 한 곳이 막힌다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def switch(x, y, name, prio, mac, root=False):
        d.box(x, y, 24, 9.6, P["bg"], ec=P["accent"] if root else None, lw=2.4 if root else 1.4)
        d.text(x + 12, y + 7.4, name, size=SIZE)
        d.text(x + 12, y + 4.6, f"우선순위 {prio}", size=SIZE - 1, color=P["accent"] if root else P["text"])
        d.text(x + 12, y + 2.0, mac, size=SIZE - 1, color=P["dim"])

    switch(38, 26, "SW1 (루트 브리지)", "24576", "0000.5e00.5331", True)
    switch(4, 3, "SW2", "32768", "0000.5e00.5302")
    switch(72, 3, "SW3", "32768", "0000.5e00.5303")
    # 쓰는 길
    d.ax.plot([22, 41], [13.0, 25.6], color=P["accent"], lw=2.6, zorder=2)
    d.ax.plot([78, 59], [13.0, 25.6], color=P["accent"], lw=2.6, zorder=2)
    # 막힌 길
    d.ax.plot([28.4, 71.6], [7.8, 7.8], color=P["dim"], lw=1.6, ls="--", zorder=1)
    d.text(66.6, 7.8, "x", size=SIZE + 6, color=P["orange"])
    d.text(50, 4.6, "SW3 쪽 포트를 막아 둔다", size=SIZE - 0.5)


diagram("49-stp", draw, w=9.4, h=3.6, ymax=37)
