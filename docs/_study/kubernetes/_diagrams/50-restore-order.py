"""50장 3절: 되살리는 동안 부품마다 멈추고 다시 뜨는 차례와, 그동안 계속 답하는 앱 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("API 서버", 22, 70, "purple"),
    ("스케줄러,\n컨트롤러 매니저", 22, 81, "purple"),
    ("etcd", 22, 59, "brown"),
]
X0, X1 = 15, 98


def draw(d):
    P = d.P
    for i, (name, stop, start, color) in enumerate(ROWS):
        y = 25.5 - i * 7.6
        d.text(7, y + 2.7, name, size=10)
        d.box(X0, y, stop - X0, 5.4, P[color])
        d.box(start, y, X1 - start, 5.4, P[color])
        if name == "etcd":
            d.box(29, y, 23, 5.4, P["bg"], ec=P["accent"], lw=2.2)
            d.text(40.5, y + 2.7, "새 폴더에 되살리기", size=10)
            d.text((start + X1) / 2, y + 2.7, "새 폴더로 뜬다", size=10)
        else:
            d.text((stop + start) / 2, y + 2.7, "멈춤", size=10, color=P["dim"])
            d.text((start + X1) / 2, y + 2.7, "다시 뜬다", size=10)
    y = 2
    d.text(7, y + 2.7, "떠 있던 앱", size=10)
    d.box(X0, y, X1 - X0, 5.4, P["blue"])
    d.text((X0 + X1) / 2, y + 2.7, "계속 답한다", size=10)
    for x in (22, 59, 70, 81):
        d.ax.plot([x, x], [1, 33.6], color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=0.5)
    for n, x in ((1, 22), (2, 40.5), (3, 59), (4, 70), (5, 81)):
        d.ax.text(x, 35.4, str(n), fontsize=9, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                  bbox=dict(boxstyle="circle,pad=0.3", fc=P["accent"], ec="none"))


diagram("50-restore-order", draw, w=11, h=4.1, ymax=37.5)
