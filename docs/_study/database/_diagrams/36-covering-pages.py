"""36장 4절: 1번 회원의 주문 1,923건을 별표로 읽을 때와 인덱스만으로 읽을 때의 페이지 (light/dark PNG).

네모 하나가 페이지 하나다. 실측은 별표 1,436개(인덱스 6, 테이블 1,430), 필요한 컬럼만 고르면 6개.
칠한 자리는 실제 주문 번호로 셈했다: 큰 가게의 자료를 만드는 식을 그대로 풀어 1번 회원의 주문을 찾고, 한 페이지에 340행으로 나눴다.
"""
import zlib

from _common import diagram, plt

INDEX, TABLE = 1636, 2945            # idx_member_ordered와 orders의 페이지 수(리프와 그 위까지)
IC, TC = 30, 54                      # 한 줄에 놓는 페이지 수
SIZE = 0.74


def is_first(n):
    u = (zlib.crc32(f"member{n}".encode()) % 1000000) / 1000000
    return 1 + int(300000 * u * u) == 1


HOT = {(n - 1) // 340 for n in range(1, 1000001) if is_first(n)}


def grid(d, x0, top, cols, n, hot, big=False):
    P = d.P
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = x0 + c, top - r
        if i in hot and big:
            continue
        on = i in hot
        d.ax.add_patch(plt.Rectangle((x, y), SIZE, SIZE, facecolor=P["accent"] if on else P["edge"],
                                     alpha=1.0 if on else 0.34, edgecolor="none", zorder=2))
    if big:
        for i in hot:
            r, c = divmod(i, cols)
            d.ax.add_patch(plt.Rectangle((x0 + c - 0.4, top - r - 0.4), SIZE + 0.8, SIZE + 0.8, facecolor=P["accent"],
                                         edgecolor=P["bg"], lw=0.7, zorder=4))


def panel(d, x, title, table_hot):
    P = d.P
    d.text(x + (IC + 4 + TC) / 2, 65.0, title, size=12)
    d.text(x + IC / 2, 60.2, "인덱스", size=10.5, color=P["dim"])
    d.text(x + IC + 4 + TC / 2, 60.2, "주문 테이블", size=10.5, color=P["dim"])
    grid(d, x, 56.4, IC, INDEX, {0, 2, 4, 5, 6, 7}, big=True)
    grid(d, x + IC + 4, 56.4, TC, TABLE, table_hot)


def draw(d):
    panel(d, 0, "SELECT *: 1,436개를 읽었다", HOT)
    d.ax.plot([94, 94], [1, 67], color=d.P["edge"], lw=1.0, ls=(0, (4, 4)))
    panel(d, 100, "SELECT id, ordered_at: 6개를 읽었다", set())


diagram("36-covering-pages", draw, w=12, h=4.35, xmax=188, ymax=68.2)
