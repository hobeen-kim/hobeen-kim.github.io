"""3장 4절: 비가 그치고 이틀쯤 지난 흙의 틈. 좁은 틈에는 물이 남고 넓은 틈에는 공기가 든다.

알갱이를 원으로 흩어 놓고, 화소마다 가장 가까운 알갱이 둘까지의 거리를 더해 틈의 너비로 삼았다.
너비가 문턱보다 좁으면 물, 넓으면 공기로 칠한다. 크기의 비율은 실제와 다르다(어림 그림).
"""
import numpy as np
from matplotlib.colors import to_rgb

from _common import diagram, plt

N = 500                                      # 한 칸의 화소 수
NARROW = 0.030                               # 이보다 좁은 틈에 물이 남는다(칸의 너비를 1로)


def pack(radius, jitter, seed, keep=None, spread=0.2):
    """육각으로 늘어놓은 알갱이를 조금씩 흔든다. keep(x, y)가 참인 자리만 남긴다."""
    rng = np.random.default_rng(seed)
    step = radius * 2.06
    out = []
    for i, y in enumerate(np.arange(-step, 1 + step, step * 0.87)):
        for x in np.arange(-step, 1 + step, step) + (step / 2 if i % 2 else 0):
            px, py = x + rng.normal(0, jitter * radius), y + rng.normal(0, jitter * radius)
            if keep is None or keep(px, py):
                out.append((px, py, radius * (1 - spread * rng.random())))
    return np.array(out)


def paint(grains, P):
    """(N, N, 3) 그림. 알갱이는 green, 물은 accent를 옅게, 공기는 바탕색. 테두리는 굵은 알갱이에만 두른다."""
    gx, gy = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)
    near = np.full((2, N, N), 9.0)           # 가장 가까운 알갱이와 그다음 알갱이의 겉까지
    for x, y, r in grains:
        gap = np.hypot(gx - x, gy - y) - r
        first = gap < near[0]
        near[1] = np.where(first, near[0], np.minimum(near[1], gap))
        near[0] = np.where(first, gap, near[0])
    bg, grain, water, edge = (np.array(to_rgb(P[k])) for k in ("bg", "green", "accent", "edge"))
    img = np.tile(bg, (N, N, 1))
    wet = (near[0] > 0) & (near.sum(axis=0) < NARROW)
    img[wet] = water * 0.62 + bg * 0.38
    img[near[0] <= 0] = grain
    if grains[:, 2].max() > 0.05:
        img[np.abs(near[0]) < 0.0018] = edge
    return img


def crumbs():
    """작은 알갱이가 뭉친 부스러기 아홉 개."""
    centers = [(0.17, 0.16, .185), (0.55, 0.13, .17), (0.90, 0.20, .175), (0.30, 0.52, .185), (0.70, 0.50, .18),
               (0.02, 0.62, .13), (0.14, 0.88, .175), (0.52, 0.86, .165), (0.89, 0.83, .185), (1.02, 0.52, .10)]
    inside = lambda x, y: any(np.hypot(x - a, y - b) < r for a, b, r in centers)
    return pack(0.021, 0.18, 5, keep=inside)


def draw(d):
    P = d.P
    panels = (
        ("모래가 많은 흙", "물이 곧 빠지고 금세 마른다", pack(0.105, 0.10, 11, spread=0.16)),
        ("점토가 많은 흙", "물은 많은데 공기가 모자란다", pack(0.0165, 0.18, 4)),
        ("유기물이 엮은 흙", "물과 공기가 함께 있다", crumbs()),
    )
    for i, (name, what, grains) in enumerate(panels):
        ax = d.fig.add_axes([0.025 + i * 0.3275, 0.205, 0.295, 0.655])
        ax.imshow(paint(grains, P), origin="lower", extent=(0, 1, 0, 1), interpolation="antialiased", aspect="auto")
        ax.set_xticks([]), ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(P["edge"])
        cx = (0.025 + i * 0.3275 + 0.1475) * 100
        d.text(cx, 46.8, name, size=13, weight="bold")
        d.text(cx, 7.6, what, size=11.5)
    for x, key, label in ((30, "green", "흙 알갱이"), (47, "accent", "남은 물"), (62, "bg", "공기")):
        d.ax.add_patch(plt.Rectangle((x, 1.4), 2.2, 2.4, facecolor=P[key], edgecolor=P["edge"], lw=1.0, alpha=0.62 if key == "accent" else 1))
        d.text(x + 3.2, 2.6, label, size=10.5, color=P["dim"], ha="left")


diagram("03-soil-pores", draw, w=11, h=5.0)
