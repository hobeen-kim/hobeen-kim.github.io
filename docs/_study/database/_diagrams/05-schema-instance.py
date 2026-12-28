"""5장 5절: 바람골농장이 가입하기 전날과 당일의 회원 테이블. 머리칸(스키마)은 같고 행(인스턴스)만 하나 늘었다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, diagram, table

HEAD = ("id", "name", "region", "email", "joined_on")
ROWS = [("1041", "언덕농원", "강원", "hill@…", "2025-11-03"),
        ("1042", "민지네 농장", "전북", "minji@…", "2026-01-15"),
        ("1043", "초록영농조합", "충남", "order@…", "2026-02-02"),
        ("1044", "햇살농협", "경남", "buy@…", "2026-02-20"),
        ("1045", "들꽃마을", "전북", "NULL", "2026-05-08"),
        ("1046", "바람골농장", "NULL", "wind@…", "2026-08-30")]
WIDTHS = (6.5, 12.5, 7.5, 8.5, 11.5)
W, TOP = sum(WIDTHS), 28.4


def draw(d):
    P = d.P
    for x, day, n in ((0.8, "2026-08-29", 5), (52.7, "2026-08-30", 6)):
        d.text(x, TOP + 1.7, day, size=10.5, ha="left")
        d.text(x + W, TOP + 1.7, "스키마", size=10.5, color=P["accent"], ha="right")
        d.text(x, TOP - ROW_H * (n + 1) - 2.0, f"인스턴스: {n}행", size=10.5, ha="left")
        marks = {(4, 3): "bg"}
        if n == 6:
            marks[5, 2] = "bg"
        ys = table(d, x, TOP, None, HEAD, ROWS[:n], WIDTHS, marks=marks)
        d.ax.add_patch(Rectangle((x, TOP - ROW_H), W, ROW_H, facecolor="none", edgecolor=P["accent"], lw=2.6, zorder=6))
        if n == 6:
            d.ax.add_patch(Rectangle((x, ys[5] - ROW_H / 2), W, ROW_H, facecolor="none", edgecolor=P["orange"],
                                     lw=2.6, zorder=6))


diagram("05-schema-instance", draw, w=10, h=3.2, xmax=100, ymax=32)
