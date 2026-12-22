"""CH14 3절 옛 키와 새 키를 겹쳐 두고 바꾸는 시간표 (light/dark PNG)."""
from _common import diagram

START, END = 21.0, 99.0
T = {1: 36.0, 2: 57.0, 3: 74.0, 4: 87.0}


def draw(d):
    P, ax = d.P, d.ax

    def bar(a, b, y, label, color, at=None):
        d.box(a, y, b - a, 4.2, P[color])
        d.text(at or (a + b) / 2, y + 2.1, label, size=10)

    # 할 일
    names = {1: "새 키를\n목록에 더한다", 2: "새 키로\n서명하기 시작한다", 3: "옛 토큰이\n모두 만료된다", 4: "옛 키를\n목록에서 뺀다"}
    for n, x in T.items():
        ax.plot([x, x], [8.0, 41.4], color=P["accent"], lw=1.1, ls=(0, (3, 3)), zorder=3)
        ax.text(x, 42.4, str(n), fontsize=9.5, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.28", fc=P["accent"], ec="none"))
        d.text(x, 46.4, names[n], size=9.8)

    # 목록에 있는 키
    d.text(19, 32.6, "공개 키 목록에\n있는 키", size=10.5, ha="right")
    bar(START, T[4], 33.2, "옛 키", "gray", at=46.5)
    bar(T[1], END, 27.8, "새 키", "purple", at=65.5)

    # 서명에 쓰는 키
    d.text(19, 22.4, "서명에 쓰는 키", size=10.5, ha="right")
    bar(START, T[2], 20.3, "옛 키", "gray", at=46.5)
    bar(T[2], END, 20.3, "새 키", "purple", at=65.5)

    # 옛 키로 서명한 토큰
    d.text(19, 14.9, "아직 살아 있는\n옛 토큰", size=10.5, ha="right")
    bar(START, T[3], 12.8, "옛 키로 서명한 토큰", "chip", at=46.5)

    # 기다리는 까닭
    for a, b, s in ((T[1], T[2], "앱이 목록을\n다시 읽을 시간"), (T[2], T[3], "토큰의 수명")):
        d.arrow(a + 0.4, 8.2, b - 0.4, 8.2, color=P["violet"], lw=1.5, style="<|-|>")
        d.text((a + b) / 2, 4.2 if "\n" in s else 5.4, s, size=9.8)


diagram("14-key-rotation", draw, w=10.5, h=5.2, ymax=49.5)
