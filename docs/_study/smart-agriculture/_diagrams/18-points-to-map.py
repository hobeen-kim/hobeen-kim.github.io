"""18장 4절과 5절: 흙 시료 서른 점으로 그린 유기물 지도와, 그 지도를 세 구역으로 나눈 것(예시 자료).

언덕 밭 150 m x 100 m. 위(북쪽)가 높고 아래가 낮다. 아래가 기름지되 서쪽에서는 기름진 띠가 비탈을 더 올라온다고
지어냈다. 본문의 파이썬과 셈이 같다.
"""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, ListedColormap

from _common import diagram, plt

W, H = 150, 100


def truth(x, y):
    return 25 - 0.09 * y - 0.02 * x + 4 * np.exp(-((x - 35) ** 2 + (y - 45) ** 2) / 900)


def idw(x0, y0, x, y, z, p=2):
    d = np.hypot(x0[..., None] - x, y0[..., None] - y)
    w = 1 / np.maximum(d, 0.1) ** p
    return (w * z).sum(-1) / w.sum(-1)


def data():
    rng = np.random.default_rng(7)
    x, y = rng.uniform(5, W - 5, 30), rng.uniform(5, H - 5, 30)
    z = truth(x, y) + rng.normal(0, 0.8, 30)
    gx, gy = np.meshgrid(np.arange(2.5, W, 5), np.arange(2.5, H, 5))
    m = idw(gx, gy, x, y, z)
    return x, y, z, m, np.digitize(m, np.quantile(m, [1 / 3, 2 / 3]))


def draw(d):
    P = d.P
    x, y, z, m, zone = data()
    ramp = LinearSegmentedColormap.from_list("ramp", [(0, P["chip"]), (0.38, P["green"]), (1, P["accent"])])
    three = ListedColormap([ramp(0.06), ramp(0.42), ramp(0.92)])

    def axes(left, title):
        ax = d.fig.add_axes((left, 0.155, 0.415, 0.70))
        ax.set_facecolor(P["bg"])
        ax.set_xticks([0, 50, 100, 150])
        ax.set_yticks([0, 50, 100], ["0\n(낮은 쪽)", "50", "100\n(높은 쪽)"])
        ax.tick_params(colors=P["dim"], labelsize=10.5, length=3)
        for s in ax.spines.values():
            s.set_color(P["edge"])
        ax.set_xlabel("서쪽에서부터(m)", color=P["dim"], fontsize=11)
        ax.set_title(title, color=P["text"], fontsize=12.5, pad=9)
        return ax

    a = axes(0.072, "서른 점에서 그린 유기물 지도(g/kg)")
    a.imshow(m, origin="lower", extent=(0, W, 0, H), cmap=ramp, vmin=13.5, vmax=26, zorder=1)
    a.scatter(x, y, c=z, cmap=ramp, vmin=13.5, vmax=26, edgecolors=P["text"], s=52, linewidths=1.3, zorder=3)
    for i, dx, dy in ((int(z.argmin()), -3, -8.5), (int(z.argmax()), 10, 6)):
        a.text(x[i] + dx, y[i] + dy, f"{z[i]:.1f}", fontsize=11, color=P["text"], ha="center", va="center", zorder=4,
               bbox=dict(boxstyle="round,pad=0.15", fc=P["bg"], ec="none", alpha=0.75))

    b = axes(0.577, "세 구역으로 나누면")
    b.imshow(zone, origin="lower", extent=(0, W, 0, H), cmap=three, vmin=0, vmax=2, zorder=1)
    for cut in (100 / 3, 200 / 3):               # 비탈을 위, 가운데, 아래로 똑같이 나눈 선
        b.plot([0, W], [cut, cut], color=P["orange"], lw=1.8, ls=(0, (4, 3)), zorder=3)
    for cx, cy, name, ink in ((42, 17, "기름진 쪽", "bg"), (108, 25, "가운데", "text"), (105, 88, "메마른 쪽", "text")):
        b.text(cx, cy, name, fontsize=12, color=P[ink], ha="center", va="center", zorder=5)
    b.add_patch(plt.Rectangle((138, 8), 11.4, 9, facecolor="none", edgecolor=P["text"], lw=2, zorder=5))   # 떨어져 나온 섬
    b.text(143.6, 22, "섬", fontsize=12, color=P["text"], ha="center", va="center", zorder=5)
    d.text(98.5, 1.6, "예시 자료", size=10.5, color=P["dim"], ha="right")


if __name__ == "__main__":
    x, y, z, m, zone = data()
    print("시료 %.1f~%.1f, 구역마다" % (z.min(), z.max()), [round(float(m[zone == k].mean()), 1) for k in range(3)])
    diagram("18-points-to-map", draw, w=11, h=4.3)
