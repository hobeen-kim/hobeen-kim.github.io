"""3장 2절: 관계형이 아닌 네 가지가 데이터를 담는 모양. 세션, 상품 상세, 하우스 온도, 아는 농장을 저마다 맞는 모양에 담았다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram


def tile(d, x, y, w, h, s, fc, size=9.5, ha="center"):
    """모서리가 각진 칸 하나. (x, y)는 왼쪽 아래다."""
    d.ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=d.P["edge"], linewidth=1.0, zorder=2))
    d.text(x + (1.6 if ha == "left" else w / 2), y + h / 2 - 0.1, s, size=size, ha=ha)


def panel(d, x, y, title):
    d.box(x, y, 48, 27, d.P["chip"], lw=1.0)
    d.text(x + 2.4, y + 24, title, size=11.5, ha="left")


def key_value(d, x, y):
    P = d.P
    for i, (k, v) in enumerate([("session:8f2c", "1042"), ("session:41ab", "1044"), ("cart:1042", "토마토 모종 100판")]):
        yy = y + 16 - i * 6.6
        tile(d, x + 3, yy, 16, 4.4, k, P["gray"])
        d.arrow(x + 19.6, yy + 2.2, x + 25.4, yy + 2.2, lw=1.6)
        tile(d, x + 26, yy, 19, 4.4, v, P["blue"])


def document(d, x, y):
    P = d.P
    cards = ["name: 토마토 모종\nkind: 모종\nplanting: 5월 초\nspacing_cm: 45",
             "name: 모종삽\nkind: 도구\nmaterial: 스테인리스\nlength_cm: 32"]
    for i, s in enumerate(cards):
        d.box(x + 3 + i * 21.8, y + 3, 20.2, 17, P["blue"], lw=1.0)
        d.ax.text(x + 4.8 + i * 21.8, y + 11.4, s, fontsize=9.5, color=P["text"], ha="left", va="center",
                  linespacing=1.75, zorder=5)


def wide_column(d, x, y):
    P = d.P
    rows = [("3번 하우스\n12월 24일", ["09:00:00\n18.2", "09:00:01\n18.2", "09:00:02\n18.3", "…"]),
            ("4번 하우스\n12월 24일", ["09:00:00\n16.9", "09:00:01\n17.0", "…"])]
    for i, (key, cells) in enumerate(rows):
        yy, cx = y + 12.4 - i * 9.2, x + 3
        tile(d, cx, yy, 11, 6.8, key, P["gray"], size=9)
        cx += 11
        for s in cells:
            w = 4 if s == "…" else 8.9
            tile(d, cx, yy, w, 6.8, s, P["blue"], size=9)
            cx += w


def graph(d, x, y):
    P = d.P
    at = {"민지네 농장": (x + 8.4, y + 10.4), "초록영농조합": (x + 24.4, y + 15.6), "언덕농원": (x + 24.4, y + 5.2),
          "햇살농협": (x + 40.4, y + 15.6), "들꽃마을": (x + 40.4, y + 5.2)}
    for a, b, hot in [("민지네 농장", "초록영농조합", True), ("민지네 농장", "언덕농원", True),
                      ("초록영농조합", "햇살농협", True), ("언덕농원", "들꽃마을", True), ("초록영농조합", "언덕농원", False)]:
        (x1, y1), (x2, y2) = at[a], at[b]
        d.ax.plot([x1, x2], [y1, y2], color=P["accent"] if hot else P["edge"], lw=1.8 if hot else 1.2,
                  ls="-" if hot else (0, (4, 3)), zorder=1.5)
    for name, (cx, cy) in at.items():
        d.box(cx - 6.2, cy - 2.2, 12.4, 4.4, P["blue"], lw=1.0, r=0.1)
        d.ax.patches[-1].set_zorder(2)  # 선이 이름 위로 지나가지 않게 한다
        d.text(cx, cy - 0.1, name, size=9.5)
    d.text(x + 14.4, y + 15.4, "안다", size=9, color=P["dim"])
    d.text(x + 24.4, y + 20.2, "한 다리", size=9, color=P["dim"])
    d.text(x + 40.4, y + 20.2, "두 다리", size=9, color=P["dim"])


def draw(d):
    panel(d, 1, 30, "키-값")
    key_value(d, 1, 30)
    panel(d, 51, 30, "문서")
    document(d, 51, 30)
    panel(d, 1, 1, "넓은 컬럼")
    wide_column(d, 1, 1)
    panel(d, 51, 1, "그래프")
    graph(d, 51, 1)


diagram("03-four-shapes", draw, w=10, h=5.8, xmax=100, ymax=58)
