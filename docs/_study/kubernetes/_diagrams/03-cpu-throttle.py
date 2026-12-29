"""3장 4절: --cpus 0.5면 0.1초 주기마다 0.05초만 돌고 멈춘다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    left, unit = 17, 19.4            # 0.1초가 19.4칸이다

    def at(sec):
        return left + sec * 10 * unit

    for i in range(5):
        x = at(i / 10)
        d.ax.plot([x, x], [5.2, 31.5], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
        d.text(x, 3, f"{i / 10:.1f}초" if i else "0초", size=9.5, color=P["dim"])

    d.text(15, 25.4, "한도 없음", size=10.5, ha="right")
    d.box(at(0) + 0.2, 22.4, unit * 2 - 0.4, 6, P["blue"])
    d.text(at(0.1), 25.4, "돈다 0.2초", size=10)

    d.text(15, 12, "--cpus 0.5", size=10.5, ha="right")
    for i in range(4):
        x = at(i / 10)
        d.box(x + 0.2, 9, unit / 2 - 0.4, 6, P["blue"])
        d.text(x + unit / 4, 12, "돈다\n0.05초", size=9)
        if i < 3:
            d.box(x + unit / 2 + 0.2, 9, unit / 2 - 0.4, 6, P["bg"], ec=P["orange"], lw=1.4)
            d.text(x + unit * 0.75, 12, "멈춤", size=9, color=P["orange"])

    d.arrow(at(0.2), 32.8, at(0.2), 29, color=P["accent"])
    d.text(at(0.2), 34.6, "0.2초에 끝", size=9.5, color=P["accent"])
    d.arrow(at(0.35), 19.4, at(0.35), 15.6, color=P["accent"])
    d.text(at(0.35), 21.2, "0.35초에 끝", size=9.5, color=P["accent"])


diagram("03-cpu-throttle", draw, w=11, h=4, ymax=36.4)
