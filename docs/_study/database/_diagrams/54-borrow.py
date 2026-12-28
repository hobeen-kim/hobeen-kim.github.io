"""54장 2절: 연결 열 개짜리 풀. 한가할 때는 빌려 가고 돌려주며, 딸기 모종 앞에 줄이 선 아침에는 열 개가 모두 나가 목록까지 기다린다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

SLOT, GAP = 3.7, 0.5              # 풀의 칸 하나와 사이. 축 한 단위는 0.12인치다


def chip(d, x, y, w, s, fc, ec=None, size=9.5):
    P = d.P
    d.ax.add_patch(Rectangle((x, y), w, 3.0, facecolor=P[fc], edgecolor=P[ec] if ec else P["edge"], lw=2.0 if ec else 1.0, zorder=4))
    d.text(x + w / 2, y + 1.5, s, size=size)


def pool(d, x0, title, used):
    """앱 서버 상자 안에 연결 열 개를 놓는다. used는 {칸 번호: (글자, 색)}."""
    P = d.P
    w = 10 * SLOT + 9 * GAP + 3.0
    d.box(x0, 9.6, w, 9.4, P["bg"])
    d.text(x0 + w - 1.5, 17.3, title, size=10, color=P["dim"], ha="right")
    xs = []
    for i in range(10):
        x = x0 + 1.5 + i * (SLOT + GAP)
        s, fc = used.get(i, ("", "chip"))
        d.ax.add_patch(Rectangle((x, 11.2), SLOT, 4.2, facecolor=P[fc], edgecolor=P["edge"], lw=1.0, zorder=3))
        d.text(x + SLOT / 2, 13.3, s, size=9)
        d.ax.plot([x + SLOT / 2] * 2, [5.6, 11.2], color=P["accent"] if s else P["edge"], lw=1.6 if s else 1.0,
                  ls="-" if s else (0, (3, 3)), zorder=2)
        xs.append(x + SLOT / 2)
    d.box(x0, 1.4, w, 4.2, P["purple"])
    d.text(x0 + w / 2, 3.5, "데이터베이스", size=10.5)
    return xs


def draw(d):
    P = d.P
    a, b = 1.5, 54.0
    d.text(a, 32.0, "한가할 때", size=11.5, ha="left", weight="bold")
    d.text(b, 32.0, "딸기 모종 앞에 줄이 선 아침", size=11.5, ha="left", weight="bold")
    xs = pool(d, a, "앱의 풀: 연결 열 개", {1: ("목록", "gray"), 4: ("주문", "gray")})
    for x, name, label in ((xs[1], "목록", "빌린다"), (xs[4], "주문", "돌려준다")):
        chip(d, x - 3.0, 25.0, 6.0, name, "gray")
        if label == "빌린다":
            d.arrow(x, 15.8, x, 24.6)
        else:
            d.arrow(x, 24.6, x, 15.8, ls="--")
        d.text(x + 1.2, 21.6, label, size=9.5, color=P["dim"], ha="left")
    pool(d, b, "앱의 풀: 쉬는 연결이 없다", {i: ("딸기", "gray") for i in range(10)})
    for i in range(5):
        chip(d, b + i * 5.4, 25.4, 4.8, "딸기", "gray")
        chip(d, b + i * 5.4, 21.4, 4.8, "딸기", "gray")
    chip(d, b + 5 * 5.4 + 0.6, 23.4, 6.0, "목록", "gray", ec="orange", size=10)
    d.text(b + 5 * 5.4 + 8.0, 24.9, "연결부터\n기다린다", size=9.5, color=P["dim"], ha="left")


diagram("54-borrow", draw, w=12, h=4.0, xmax=100, ymax=33.5)
