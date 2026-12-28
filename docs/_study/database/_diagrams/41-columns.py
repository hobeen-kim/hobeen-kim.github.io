"""41장 1절: EXPLAIN의 열두 칸을 네 물음으로 나눈 것. 청록 테두리가 먼저 볼 칸이다 (light/dark PNG)."""
from _common import _text_units, diagram

W_IN = 10
GROUPS = [
    ("무엇을 읽나", ["id", "select_type", "table", "partitions"]),
    ("어떻게 찾아가나", ["type", "possible_keys", "key", "key_len", "ref"]),
    ("얼마나 읽나", ["rows", "filtered"]),
    ("따로 하는 일이 있나", ["Extra"]),
]
FIRST = {"type", "key", "rows", "Extra"}


def draw(d):
    P = d.P
    y = 25.5
    for title, cols in GROUPS:
        d.text(22, y + 2.4, title, size=11, ha="right")
        x = 25
        for c in cols:
            w = _text_units(c, 10.5, W_IN) + 4.5
            hot = c in FIRST
            d.box(x, y, w, 4.8, P["blue" if hot else "chip"], ec=P["accent"] if hot else None, lw=2.6 if hot else 1.2)
            d.text(x + w / 2, y + 2.3, c, size=10.5)
            x += w + 1.8
        y -= 8


diagram("41-columns", draw, w=W_IN, h=3.2, xmax=100, ymax=32)
