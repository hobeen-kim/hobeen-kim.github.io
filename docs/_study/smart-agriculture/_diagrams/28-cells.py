"""28장 4절: ㄱ자 밭을 한 방향으로 갈 때와 둘로 나눠 갈 때, 전봇대를 피해 네 칸으로 나눈 밭."""
import math

from matplotlib.patches import Circle, Polygon

from _common import diagram, plt

W = 2.4                                       # 작업 폭 [m]
K = 0.232                                     # 1 m가 차지하는 칸
Y0 = 1.7


def draw(d):
    P, ax = d.P, d.ax

    def outline(x0, pts):
        ax.add_patch(Polygon([(x0 + x * K, Y0 + y * K) for x, y in pts], closed=True, facecolor=P["green"], edgecolor=P["edge"], lw=1.5, zorder=1))

    def rows(x0, x, y, w, h, across):
        """across가 참이면 가로로, 거짓이면 세로로 줄을 긋는다. 줄 수를 돌려준다."""
        n = math.ceil((h if across else w) / W)
        for i in range(n):
            t = (i + 0.5) / n
            a, b = ((x + 1.5, y + t * h), (x + w - 1.5, y + t * h)) if across else ((x + t * w, y + 1.5), (x + t * w, y + h - 1.5))
            ax.plot([x0 + a[0] * K, x0 + b[0] * K], [Y0 + a[1] * K, Y0 + b[1] * K], color=P["accent"], lw=1.0, zorder=2)
        return n

    def cut(x0, a, b):
        ax.plot([x0 + a[0] * K, x0 + b[0] * K], [Y0 + a[1] * K, Y0 + b[1] * K], color=P["orange"], lw=2.6, zorder=4)

    def badge(x0, x, y, n):
        ax.text(x0 + x * K, Y0 + y * K, str(n), fontsize=12, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.3", fc=P["text"], ec="none"))

    giyeok = [(0, 80), (80, 80), (80, 0), (120, 0), (120, 120), (0, 120)]
    x0 = 1.5
    outline(x0, giyeok)
    n = rows(x0, 0, 80, 120, 40, True) + rows(x0, 80, 0, 40, 80, True)
    d.text(x0 + 60 * K, Y0 + 120 * K + 2.2, "한 방향으로만", size=12.5, weight="bold")
    d.text(x0 + 36 * K, Y0 + 22 * K, f"{n}줄\n75분", size=12)

    x0 = 33.5
    outline(x0, giyeok)
    n = rows(x0, 0, 80, 120, 40, True) + rows(x0, 80, 0, 40, 80, False)
    cut(x0, (80, 80), (120, 80))
    badge(x0, 60, 100, 1)
    badge(x0, 100, 40, 2)
    d.text(x0 + 60 * K, Y0 + 120 * K + 2.2, "둘로 나눠서", size=12.5, weight="bold")
    d.text(x0 + 36 * K, Y0 + 22 * K, f"{n}줄\n69분", size=12)

    x0, up = 64.5, 10                                            # 전봇대가 있는 직사각형 밭
    def y(v):
        return v + up
    lo, hi, left, right = 19 * W, 22 * W, 67.5, 72.5             # 비워 둘 자리
    outline(x0, [(0, y(0)), (150, y(0)), (150, y(100)), (0, y(100))])
    rows(x0, 0, y(0), 150, lo, True)
    rows(x0, right, y(lo), 150 - right, hi - lo, True)
    rows(x0, 0, y(lo), left, hi - lo, True)
    rows(x0, 0, y(hi), 150, 100 - hi, True)
    cut(x0, (0, y(lo)), (150, y(lo)))
    cut(x0, (0, y(hi)), (150, y(hi)))
    ax.add_patch(plt.Rectangle((x0 + left * K, Y0 + y(lo) * K), 5 * K, (hi - lo) * K, facecolor=P["bg"], edgecolor=P["orange"], lw=2.2, zorder=5))
    ax.add_patch(Circle((x0 + 70 * K, Y0 + y((lo + hi) / 2) * K), 0.42, facecolor=P["text"], edgecolor="none", zorder=7))
    badge(x0, 75, y(22), 1)
    badge(x0, 122, y((lo + hi) / 2), 2)
    badge(x0, 22, y((lo + hi) / 2), 3)
    badge(x0, 75, y(77), 4)
    d.text(x0 + 75 * K, Y0 + 120 * K + 2.2, "전봇대를 피해 네 칸으로", size=12.5, weight="bold")
    d.text(x0 + 97 * K, Y0 + y(-9) * K, "전봇대", size=10.5, ha="left")
    d.arrow(x0 + 95 * K, Y0 + y(-8) * K, x0 + 72.5 * K, Y0 + y(lo - 2) * K, color=P["text"], lw=1.2)


diagram("28-cells", draw, w=12, h=4.0, xmax=101, ymax=33.7)
