"""CH20 1절 접근통제 행렬을 열로 자르면 ACL, 행으로 자르면 권한 목록 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

SIZE = 11
YMAX = 64
FILES = ["가격표", "수확 기록", "회원 명단"]
MATRIX = {
    "소라": ["읽기, 쓰기", "읽기", "읽기, 쓰기"],
    "준호": ["읽기", "읽기, 쓰기", ""],
    "민지": ["읽기", "", ""],
}
X0, HEAD_W, COL_W, ROW_H = 13.0, 14.0, 20.0, 6.0
TOP = 63.0
CARD_W, CARD_H, CARD_Y = 15.2, 18.6, 1.4


def draw(d):
    P, ax = d.P, d.ax

    def cell(x, y, w, h, s, color, dim=False, weight="normal"):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P["edge"], lw=1.2, zorder=2))
        d.text(x + w / 2, y + h / 2, s, size=SIZE, color=P["dim"] if dim else None, weight=weight)

    def outline(x, y, w, h, color):
        ax.add_patch(Rectangle((x, y), w, h, facecolor="none", edgecolor=P[color], lw=3.0, zorder=6))

    # 행렬
    for c, name in enumerate(FILES):
        cell(X0 + HEAD_W + c * COL_W, TOP - ROW_H, COL_W, ROW_H, name, "green", weight="bold")
    for r, (who, cells) in enumerate(MATRIX.items()):
        y = TOP - (r + 2) * ROW_H
        cell(X0, y, HEAD_W, ROW_H, who, "gray", weight="bold")
        for c, right in enumerate(cells):
            cell(X0 + HEAD_W + c * COL_W, y, COL_W, ROW_H, right or "-", "bg", dim=not right)
    bottom = TOP - 4 * ROW_H
    outline(X0 + HEAD_W, bottom, COL_W, 4 * ROW_H, "accent")                       # 가격표의 열
    outline(X0, TOP - 3 * ROW_H, HEAD_W + 3 * COL_W, ROW_H, "violet")              # 준호의 행

    # 자르는 화살표
    left_mid, right_edge = X0 + HEAD_W + COL_W / 2, X0 + HEAD_W + 3 * COL_W
    group_w = 3 * CARD_W + 2.0
    d.path([(left_mid, bottom - 0.3), (left_mid, 35.2), (1.0 + group_w / 2, 35.2), (1.0 + group_w / 2, 31.0)],
           color=P["accent"], lw=2.2)
    d.path([(right_edge + 0.3, TOP - 2.5 * ROW_H), (93, TOP - 2.5 * ROW_H), (93, 35.2),
            (51.4 + group_w / 2, 35.2), (51.4 + group_w / 2, 31.0)], color=P["violet"], lw=2.2)

    def group(x, title, where, color, cards, head, hot):
        d.text(x + group_w / 2, 28.4, title, size=SIZE + 1.5, color=P[color], weight="bold")
        d.text(x + group_w / 2, 24.4, where, size=SIZE - 0.5, color=P["dim"])
        for i, (name, lines) in enumerate(cards):
            cx = x + i * (CARD_W + 1.0)
            d.box(cx, CARD_Y, CARD_W, CARD_H, P["chip"], ec=P[color] if name == hot else None,
                  lw=3.0 if name == hot else 1.2)
            ax.add_patch(Rectangle((cx + 0.7, CARD_Y + CARD_H - 5.6), CARD_W - 1.4, 4.8, facecolor=P[head],
                                   edgecolor=P["edge"], lw=1.0, zorder=3))
            d.text(cx + CARD_W / 2, CARD_Y + CARD_H - 3.2, name, size=SIZE, weight="bold")
            for n, line in enumerate(lines):
                d.text(cx + CARD_W / 2, CARD_Y + CARD_H - 8.2 - n * 3.7, line, size=SIZE - 1.2)

    acl = [(name, [f"{who} {cells[c]}" for who, cells in MATRIX.items() if cells[c]])
           for c, name in enumerate(FILES)]
    caps = [(who, [f"{FILES[c]} {right}" for c, right in enumerate(cells) if right])
            for who, cells in MATRIX.items()]
    group(1.0, "열로 자르면 ACL", "파일마다 하나씩, 파일에 붙는다", "accent", acl, "green", "가격표")
    group(51.4, "행으로 자르면 권한 목록", "사람마다 하나씩, 사람이 지닌다", "violet", caps, "gray", "준호")


diagram("20-matrix-cut", draw, w=10.4, h=YMAX * 0.1, ymax=YMAX)
