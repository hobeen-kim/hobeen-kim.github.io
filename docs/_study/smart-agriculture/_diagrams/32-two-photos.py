"""32장 2절: 배운 사진과 다른 곳에서 모은 사진. 맞힌 비율은 Mohanty 외(2016)의 99.35 %와 31.40 %."""
import numpy as np
from matplotlib.patches import Ellipse, Polygon, Rectangle

from _common import diagram, plt

W, H = 11.0, 5.0
YMAX = H / W * 100                                  # 가로와 세로의 한 단위가 같은 길이가 되게 한다


def draw(d):
    P, ax = d.P, d.ax

    def leaf(cx, cy, length, width, angle, clip, fc="green", spots=(), z=4, shade=0.0):
        t = np.linspace(0, 1, 60)
        half = width / 2 * np.sin(np.pi * t) ** 0.7 * (1.18 - 0.45 * t)
        x = length * (t - 0.5)
        outline = np.r_[np.c_[x, half], np.c_[x[::-1], -half[::-1]]]
        a = np.radians(angle)
        rot = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])

        def put(p):
            return np.atleast_2d(p) @ rot + (cx, cy)

        if shade:
            s = Polygon(put(outline) + (shade, -shade), closed=True, facecolor=P["edge"], alpha=0.35, edgecolor="none", zorder=z - 0.1)
            ax.add_patch(s); s.set_clip_path(clip)
        items = [Polygon(put(outline), closed=True, facecolor=P[fc], edgecolor=P["edge"], lw=1.2, zorder=z)]
        for it in items:
            ax.add_patch(it); it.set_clip_path(clip)
        lines = [put([[-length / 2, 0], [length / 2 * 0.96, 0]])]
        for k in np.linspace(-0.3, 0.3, 5):
            for sgn in (1, -1):
                w = np.interp(k + 0.6, t, half)      # 잎맥의 끝이 잎 밖으로 나가지 않게 끝 자리의 폭을 쓴다
                lines.append(put([[k * length, 0], [(k + 0.1) * length, sgn * w * 0.82]]))
        for ln in lines:
            l, = ax.plot(ln[:, 0], ln[:, 1], color=P["edge"], lw=0.8, alpha=0.8, zorder=z + 0.1)
            l.set_clip_path(clip)
        for sx, sy, r in spots:
            c = put([[sx * length, sy * width]])[0]
            for rr, col, zz in ((r, "orange", 0.2), (r * 0.45, "bg", 0.3)):
                e = Ellipse(c, 2.0 * rr, 1.5 * rr, angle=angle, facecolor=P[col], edgecolor="none", zorder=z + zz)
                ax.add_patch(e); e.set_clip_path(clip)

    spots = [(-0.18, 0.12, 1.25), (0.02, -0.16, 1.45), (0.16, 0.13, 1.1), (-0.02, 0.24, 0.85), (0.28, -0.06, 0.8), (-0.28, -0.1, 0.8)]

    def frame(x0, fc):
        r = Rectangle((x0, 8.6), 43.0, 30.6, facecolor=P[fc], edgecolor=P["edge"], lw=1.4, zorder=1)
        ax.add_patch(r)
        return r

    # 왼쪽: 고른 바탕에 잎 하나
    r = frame(2.0, "gray")
    leaf(23.5, 23.9, 31, 14.5, 18, r, spots=spots, shade=0.7)

    # 오른쪽: 흙, 겹친 잎, 그늘
    r = frame(55.0, "brown")
    rng = np.random.default_rng(5)
    for _ in range(46):
        e = Ellipse((rng.uniform(55, 98), rng.uniform(8.6, 39.2)), rng.uniform(0.9, 2.6), rng.uniform(0.6, 1.6),
                    angle=rng.uniform(0, 180), facecolor=P["edge"], alpha=rng.uniform(0.15, 0.4), edgecolor="none", zorder=2)
        ax.add_patch(e); e.set_clip_path(r)
    for cx, cy, ln, wd, an, col, z in ((62, 33, 20, 8.5, -28, "green", 3.0), (91, 34.5, 21, 9, 38, "green", 3.2), (60, 14, 22, 9, 34, "green", 3.4),
                                       (93, 13.5, 22, 9, -34, "green", 3.6), (76, 37.5, 19, 7.5, 4, "green", 3.8), (77, 10.5, 20, 8, -6, "green", 4.0)):
        leaf(cx, cy, ln, wd, an, r, fc=col, z=z, shade=0.8)
    leaf(76.5, 24.0, 21, 9.8, 24, r, spots=[(a, b, c * 0.68) for a, b, c in spots], z=5, shade=0.8)
    leaf(86.5, 24.6, 19, 8.0, 74, r, z=6, shade=0.8)
    shadow = Polygon([(55, 30.5), (66, 39.2), (77, 39.2), (55, 21.5)], closed=True, facecolor=P["text"], alpha=0.16, edgecolor="none", zorder=7)
    ax.add_patch(shadow); shadow.set_clip_path(r)

    d.text(23.5, 42.3, "배운 사진과 같은 묶음", size=13, weight="bold")
    d.text(76.5, 42.3, "다른 곳에서 모은 사진", size=13, weight="bold")
    d.text(23.5, 4.4, "맞힌 비율 99.35 %", size=14)
    d.text(76.5, 4.4, "맞힌 비율 31.4 %", size=14)


diagram("32-two-photos", draw, w=W, h=H, xmax=100, ymax=YMAX)
