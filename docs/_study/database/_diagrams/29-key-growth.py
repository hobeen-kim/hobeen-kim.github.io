"""29장 2절: 부모의 키를 끝까지 물려받을 때와, 상담에서 번호를 새로 줄 때 기본 키에 드는 컬럼의 수 (light/dark PNG)."""
from importlib import import_module

from matplotlib.patches import Rectangle

from _common import diagram

erd = import_module("28-crows-foot")
HH, RH = 4.0, 3.3
X = [(1, 13), (24, 16), (50, 18), (79, 20)]
LANES = [
    ("끝까지 물려받기", 46.2, [
        ("member", ["id"], []),
        ("assignment", ["member_id", "crop_id"], ["staff_id"]),
        ("consult", ["member_id", "crop_id", "consult_no"], ["…"]),
        ("consult_photo", ["member_id", "crop_id", "consult_no", "photo_no"], ["photo_key"]),
    ], ("-", "-", "-")),
    ("상담에서 번호를 새로 주기", 20.2, [
        ("member", ["id"], []),
        ("assignment", ["member_id", "crop_id"], ["staff_id"]),
        ("consult", ["id"], ["member_id", "crop_id", "…"]),
        ("consult_photo", ["consult_id", "photo_no"], ["photo_key"]),
    ], ("-", (0, (5, 3)), "-")),
]


def draw(d):
    P, ax = d.P, d.ax
    for title, top, tables, styles in LANES:
        d.text(1, top + 2.6, title, size=11, ha="left")
        for (x, w), (name, keys, rest) in zip(X, tables):
            ax.add_patch(Rectangle((x, top - HH), w, HH, facecolor=P["gray"], edgecolor=P["edge"], lw=1.2, zorder=3))
            d.text(x + w / 2, top - HH / 2 - 0.1, name, size=10)
            y = top - HH
            for i, s in enumerate(keys + rest):
                y -= RH
                ax.add_patch(Rectangle((x, y), w, RH, facecolor=P["blue" if i < len(keys) else "bg"],
                                       edgecolor=P["edge"], lw=1.0, zorder=3))
                d.text(x + 1.2, y + RH / 2 - 0.1, s, size=9.5, ha="left", color=None if i < len(keys) else P["dim"])
            d.text(x + w / 2, y - 1.7, f"키 컬럼 {len(keys)}개", size=9.5, color=P["accent"])
        for i, ls in enumerate(styles):
            x1, x2 = X[i][0] + X[i][1], X[i + 1][0]
            erd.rel(d, [(x1, top - HH / 2), (x2, top - HH / 2)], "one", "zero_many", ls=ls)


diagram("29-key-growth", draw, w=10, h=5.03, xmax=100, ymax=50.3)
