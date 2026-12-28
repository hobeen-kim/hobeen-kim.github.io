"""60장 1절: 이어 붙인 SQL 한 줄을 누가 적었는지와 데이터베이스가 무엇으로 읽었는지 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

HEAD, INPUT, TAIL = "WHERE o.id = 20418 AND m.email = '", "' OR '1'='1", "'"
LINE = HEAD + INPUT + TAIL
X0, CW = 14.5, 1.76          # 글자 한 칸의 폭
H = 3.6


def draw(d):
    P, ax = d.P, d.ax

    def band(y, start, n, fill, label=None, hot=False):
        x, w = X0 + start * CW, n * CW
        ax.add_patch(Rectangle((x, y), w, H, facecolor=P[fill], edgecolor=P["orange"] if hot else P["edge"],
                               lw=2.0 if hot else 1.0, zorder=3 if hot else 2))
        if label:
            d.text(x + w / 2, y + H + 1.5, label, size=9.5, color=P["orange"] if hot else P["dim"])

    def letters(y):
        for i, ch in enumerate(LINE):
            ax.text(X0 + (i + 0.5) * CW, y + H / 2 - 0.1, ch, fontsize=10.5, family="Menlo", color=P["text"],
                    ha="center", va="center", zorder=6)

    a, b = len(HEAD), len(INPUT)
    # 위: 누가 적었나
    d.text(1, 13.6, "적은 사람", size=10.5, ha="left")
    band(11.8, 0, a, "gray", "개발자의 코드")
    band(11.8, a, b, "chip", "손님이 적은 이메일", hot=True)
    band(11.8, a + b, len(TAIL), "gray")
    letters(11.8)
    # 아래: 데이터베이스가 읽은 것
    d.text(1, 4.0, "읽은 뜻", size=10.5, ha="left")
    value_end = a + 1                    # 빈 글자 ''까지
    band(2.2, 0, value_end, "purple", "조건: 번호가 20418이고 이메일이 빈 글자")
    band(2.2, value_end, len(LINE) - value_end, "purple", "조건 하나 더: 언제나 참", hot=True)
    letters(2.2)


diagram("60-two-readings", draw, w=10, h=1.95, xmax=100, ymax=19.5)
