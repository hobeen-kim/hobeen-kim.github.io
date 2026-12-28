"""34장 2절: 회원 한 명을 찾으려고 읽은 페이지. 네모 하나가 페이지 하나다(실측 1,544개와 6개)."""
from _common import diagram, plt

COLS = 46                      # 테이블 한 줄에 놓는 페이지 수
TABLE, INDEX = 1546, 765       # 회원 테이블과 이메일 인덱스의 페이지 수(리프와 그 위까지)
STEP, SIZE = 1.0, 0.74


def grid(d, x0, top, cols, n, color, hot=(), hot_color=None, alpha=1.0):
    """왼쪽 위에서부터 네모 n개를 채운다. hot에 든 번호는 크게 칠한다."""
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = x0 + c * STEP, top - r * STEP
        if i in hot:
            continue
        d.ax.add_patch(plt.Rectangle((x, y), SIZE, SIZE, facecolor=color, edgecolor="none", alpha=alpha, zorder=2))
    for i in hot:
        r, c = divmod(i, cols)
        x, y = x0 + c * STEP, top - r * STEP
        d.ax.add_patch(plt.Rectangle((x - 0.42, y - 0.42), SIZE + 0.84, SIZE + 0.84, facecolor=hot_color,
                                     edgecolor=d.P["bg"], lw=0.8, zorder=4))


def draw(d):
    P = d.P
    top = 35.5
    # 왼쪽: 인덱스가 없을 때. 테이블의 1,546개에서 길 안내용 두 개만 빼고 모두 읽었다
    d.text(23, 43.3, "인덱스가 없을 때: 1,544개를 읽었다", size=12.5)
    d.text(23, 38.8, "회원 테이블", size=10.5, color=P["dim"])
    grid(d, 0, top, COLS, 1544, P["accent"])

    d.ax.plot([51.5, 51.5], [0.5, 45], color=P["edge"], lw=1.0, ls=(0, (4, 4)))

    # 오른쪽: 인덱스가 있을 때. 인덱스에서 셋, 테이블에서 셋
    d.text(92.5, 43.3, "인덱스가 있을 때: 6개를 읽었다", size=12.5)
    d.text(68.5, 38.8, "이메일 인덱스", size=10.5, color=P["dim"])
    grid(d, 57, top, 23, INDEX, P["edge"], hot=(0, 2, 70), hot_color=P["accent"], alpha=0.45)
    d.text(108, 38.8, "회원 테이블", size=10.5, color=P["dim"])
    grid(d, 85, top, COLS, TABLE, P["edge"], hot=(0, 2, 67), hot_color=P["accent"], alpha=0.45)


diagram("34-pages-read", draw, w=12, h=4.2, xmax=131, ymax=45.8)
