"""17장 2절: 콤바인 한 대가 하루 8시간 동안 남기는 자료를 세 굵기로. 네모의 넓이가 양이다.

원본: 1초에 500마디 x 24바이트. 작업 기록: 1초에 한 줄 32바이트. 상태 요약: 1분에 한 번 300바이트(가정을 두고 셈한 값).
"""
from _common import diagram, plt

SECONDS = 8 * 3600
RAW, LOG, BRIEF = 500 * 24 * SECONDS, 32 * SECONDS, 300 * SECONDS / 60          # 바이트
W, H = 9.4, 4.5                                                                # 그림 크기 [인치]


def draw(d):
    P, ax = d.P, d.ax
    side = 38                                    # 원본 네모의 변. x축과 y축의 한 칸이 같은 길이다
    base = 6.5

    def square(x, amount, color):
        s = side * (amount / RAW) ** 0.5
        ax.add_patch(plt.Rectangle((x, base), s, s, facecolor=P[color], edgecolor="none", zorder=3))
        return s

    square(3, RAW, "accent")
    d.text(3 + side / 2, base + side / 2 + 2.2, "선에 오간 말 전부", size=13, color=P["bg"])
    d.text(3 + side / 2, base + side / 2 - 2.6, "346 MB", size=16, color=P["bg"], weight="bold")
    s = square(52, LOG, "orange")
    d.text(52 + s + 1.6, base + 6.2, "작업 기록", size=13, ha="left")
    d.text(52 + s + 1.6, base + 1.6, "0.92 MB", size=16, ha="left", weight="bold")
    s = square(80, BRIEF, "violet")
    d.text(80 + s + 1.6, base + 6.2, "상태 요약", size=13, ha="left")
    d.text(80 + s + 1.6, base + 1.6, "0.14 MB", size=16, ha="left", weight="bold")
    d.text(99, 2.4, "네모의 넓이가 양이다. 가정을 두고 셈한 값", size=10.5, color=P["dim"], ha="right")


if __name__ == "__main__":
    for name, v in (("원본", RAW), ("작업 기록", LOG), ("상태 요약", BRIEF)):
        print(f"{name} {v / 1e6:.3f} MB, {v * 8 / SECONDS:,.0f} bit/s, 원본의 {RAW / v:,.0f}분의 1")
    diagram("17-three-sizes", draw, w=W, h=H, ymax=100 * H / W)
