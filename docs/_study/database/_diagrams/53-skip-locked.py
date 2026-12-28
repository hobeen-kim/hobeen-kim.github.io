"""53장 2절: 일꾼 셋이 같은 쿼리를 보내도 잠긴 행을 건너뛰어 저마다 다른 문자를 집는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, badge, diagram, table

JOBS = [("1", "20413", "ready"), ("2", "20414", "ready"), ("3", "20415", "ready"),
        ("4", "20416", "ready"), ("5", "20417", "ready"), ("6", "20418", "ready")]
WIDTHS = (6, 11, 10)
X = 36.5


def draw(d):
    P = d.P
    ys = table(d, X, 25.0, "sms_job", ("id", "order_id", "status"), JOBS, WIDTHS)
    w = sum(WIDTHS)
    for i, (name, side, by) in enumerate((("일꾼 A", "l", 19.8), ("일꾼 B", "r", 16.2), ("일꾼 C", "l", 7.6))):
        d.ax.add_patch(Rectangle((X, ys[i] - ROW_H / 2), w, ROW_H, facecolor="none", edgecolor=P["accent"], lw=2.4, zorder=6))
        bx = 4.0 if side == "l" else 80.0
        d.box(bx, by - 2.2, 16, 4.4, P["gray"])
        d.text(bx + 8, by, name, size=11)
        if side == "l":
            d.arrow(bx + 16.4, by, X - 0.3, ys[i])
            badge(d, bx + 16.4, by, i + 1)
        else:
            d.arrow(bx - 0.4, by, X + w + 0.3, ys[i])
            badge(d, bx - 0.4, by, i + 1)
    d.text(12.0, 23.6, "1번을 잠근다", size=9.5, color=P["dim"])
    d.text(88.0, 12.4, "잠긴 1번을 건너뛰고\n2번을 잠근다", size=9.5, color=P["dim"])
    d.text(12.0, 3.4, "1번과 2번을 건너뛰고\n3번을 잠근다", size=9.5, color=P["dim"])


diagram("53-skip-locked", draw, w=10, h=2.85, xmax=100, ymax=28.5)
