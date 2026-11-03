"""14장: MySQL EXPLAIN 결과 한 줄에서 먼저 볼 칸 네 곳 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

COLS = [
    ("id", "1", 3.6),
    ("select_type", "SIMPLE", 10.5),
    ("table", "orders", 7),
    ("type", "ALL", 6),
    ("possible_keys", "NULL", 12),
    ("key", "NULL", 6),
    ("key_len", "NULL", 7.5),
    ("ref", "NULL", 5.5),
    ("rows", "99783", 7),
    ("filtered", "10.00", 8),
    ("Extra", "Using where", 11.5),
]
# 강조할 칸: 칸 이름 -> 번호
MARK = {"type": 1, "key": 2, "rows": 3, "filtered": 3, "Extra": 4}
LABELS = {1: "어떻게 찾나", 2: "어떤 인덱스", 3: "몇 행, 몇 % 남나", 4: "추가 작업"}


def draw(d):
    P = d.P
    total = sum(w for _, _, w in COLS)
    scale = 97 / total
    x = 1.5
    head_y, row_y, h = 17, 11, 6
    centers = {}
    for name, val, w in COLS:
        w *= scale
        hot = name in MARK
        fc_head = P["blue"] if hot else P["gray"]
        fc_row = P["chip"]
        ec = P["accent"] if hot else None
        lw = 2.2 if hot else 1.0
        d.box(x, head_y, w - 0.4, h, fc_head, ec=ec, lw=lw, r=0.01)
        d.box(x, row_y, w - 0.4, h, fc_row, ec=ec, lw=lw, r=0.01)
        cx = x + (w - 0.4) / 2
        d.text(cx, head_y + h / 2, name, size=9.2, color=P["text"] if hot else P["dim"])
        d.text(cx, row_y + h / 2, val, size=9.2, color=P["text"] if hot else P["dim"])
        if hot:
            centers.setdefault(MARK[name], []).append(cx)
        x += w

    for num, xs in centers.items():
        cx = sum(xs) / len(xs)
        # 위: 번호 동그라미
        d.ax.add_patch(Circle((cx, 27), 1.9, facecolor=P["accent"], edgecolor="none", zorder=4))
        d.text(cx, 27, str(num), size=10, color=P["bg"], weight="bold")
        d.arrow(cx, 24.9, cx, 23.3, lw=1.4)
        # 아래: 짧은 라벨
        d.text(cx, 6.5, f"{num}. {LABELS[num]}", size=9.6, color=P["accent"])


diagram("14-explain-reading", draw, w=12, h=3.6, xmax=100, ymax=31)
