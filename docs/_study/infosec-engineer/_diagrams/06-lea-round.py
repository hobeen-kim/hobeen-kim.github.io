"""CH6 3절 LEA 한 라운드: 32비트 넷을 XOR, 덧셈, 회전으로 섞는다 (light/dark PNG)."""
from _common import diagram, plt

W, YMAX = 12, 50
OLD, NEW = [21, 43, 65, 87], [32, 54, 76]            # 들어온 네 조각, 덧셈과 새 조각의 자리
TOP, X_Y, A_Y, R_Y, END = 45.5, 35.5, 26, 16.5, 5
TURN = ["왼쪽으로 9칸", "오른쪽으로 5칸", "오른쪽으로 3칸"]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, s, color, w=15, h=5.8, size=10.5):
        d.box(x - w / 2, y - h / 2, w, h, P[color])
        d.text(x, y, s, size=size)

    for i, x in enumerate(OLD):
        node(x, TOP, f"조각 {i + 1}  32비트", "green")
    for i, x in enumerate(NEW):
        for src, side in ((OLD[i] + 4, -1), (OLD[i + 1] - 4, 1)):
            d.path([(src, TOP - 3), (src, X_Y + 1.5)], color=P["edge"])
            d.xor(src, X_Y)
            d.path([(src, X_Y - 1.5), (src, A_Y), (x + side * 1.9, A_Y)], color=P["edge"])
        ax.add_patch(plt.Rectangle((x - 1.7, A_Y - 1.7), 3.4, 3.4, facecolor=P["purple"], edgecolor=P["accent"], lw=2.4, zorder=6))
        ax.plot([x - 0.9, x + 0.9], [A_Y, A_Y], color=P["text"], lw=1.8, zorder=7)
        ax.plot([x, x], [A_Y - 0.9, A_Y + 0.9], color=P["text"], lw=1.8, zorder=7)
        d.path([(x, A_Y - 1.8), (x, R_Y + 3)], color=P["edge"])
        node(x, R_Y, TURN[i], "purple")
        d.path([(x, R_Y - 3), (x, END + 3.1)], color=P["edge"])
        node(x, END, f"새 조각 {i + 1}", "blue")
    node(92, END, "새 조각 4\n(옛 조각 1 그대로)", "blue", size=9.5)
    for y, s in ((X_Y, "라운드 키 XOR"), (A_Y, "덧셈"), (R_Y, "회전")):
        d.text(1, y, s, size=10.5, color=P["dim"], ha="left")


diagram("06-lea-round", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
