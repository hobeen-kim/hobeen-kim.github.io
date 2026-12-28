"""33장 4절: 버퍼 풀의 줄. 새로 가져온 페이지는 뒤에서 8분의 3쯤에 들어가고, 1초 뒤에 또 쓰여야 맨 앞으로 간다."""
from _common import diagram, plt, badge

N, W, X0, Y = 16, 5.6, 7, 13.5


def draw(d):
    P = d.P
    mid = X0 + 10 * W
    end = X0 + N * W
    for i in range(N):
        d.ax.add_patch(plt.Rectangle((X0 + i * W + 0.35, Y), W - 0.7, 5.4, facecolor=P["blue"] if i < 10 else P["gray"],
                                     edgecolor=P["edge"], lw=1.0, zorder=3))
    d.ax.plot([mid, mid], [Y - 2.2, Y + 7.6], color=P["text"], lw=1.4, ls=(0, (4, 3)), zorder=4)
    d.text(X0 + 5 * W, Y - 2.6, "자주 쓰는 페이지 (8분의 5)", size=10.5)
    d.text(mid + 3 * W, Y - 2.6, "새로 온 페이지 (8분의 3)", size=10.5)
    d.text(X0 - 0.8, Y + 2.7, "앞", size=10.5, color=P["dim"], ha="right")

    d.arrow(mid + W / 2, Y + 14.5, mid + W / 2, Y + 5.9, lw=2.2)
    badge(d, mid + W / 2, Y + 15.6, 1)
    d.text(mid + W / 2 + 2.2, Y + 15.6, "디스크에서 가져온 페이지", size=10.5, ha="left")

    x2 = X0 + 15.5 * W
    d.path([(x2, Y - 0.5), (x2, Y - 7.6), (X0 + W / 2, Y - 7.6), (X0 + W / 2, Y - 0.5)], lw=1.8)
    badge(d, x2, Y - 7.6, 2)
    d.text(X0 + 6 * W, Y - 9.6, "1초가 지난 뒤에 또 쓰이면 맨 앞으로", size=10.5)

    d.arrow(end + 0.2, Y + 2.7, end + 6.4, Y + 2.7, color=P["dim"], lw=2.2)
    badge(d, end + 1.0, Y + 2.7, 3)
    d.text(end + 6.8, Y + 2.7, "내보낸다", size=10.5, ha="left")


diagram("33-lru", draw, w=11.2, h=3.2, xmax=112, ymax=32)
