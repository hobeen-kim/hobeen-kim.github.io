"""19장 5절: 영국의 밀밭 여섯 곳에서, 밭 전체의 양을 맞출 때와 자리마다 맞출 때 더 버는 돈.

Kindred 등 2016(AHDB 보고서 561)의 표 11과 표 12. 나라의 권장량으로 고르게 준 것과 견줬다. 권장량에서 놓친 이익에서
자리마다 맞춰야 얻는 이익을 빼면 밭 전체의 양을 맞춰 얻는 이익이다(그 뺄셈은 글쓴이가 했다).
"""
from _common import diagram

RB209 = [3.64, 116.22, 10.87, 4.90, 45.04, 100.02]          # 권장량으로 고르게 주어 놓친 이익 [파운드/ha]
SPOT = [3.51, 1.73, 6.39, 4.62, 10.71, 13.40]               # 평균을 맞춘 뒤에도 자리마다 달라서 놓친 이익
NAMES = ["밭 1(2010년)", "밭 2(2011년)", "밭 3(2011년)", "밭 4(2012년)", "밭 5(2012년)", "밭 6(2012년)"]


def draw(d):
    P = d.P
    ax = d.chart("1 ha에 더 버는 돈(파운드)", "", rect=(0.135, 0.145, 0.845, 0.835), xlim=(0, 128), ylim=(-0.7, 6.15),
                 xticks=[0, 20, 40, 60, 80, 100, 120], yticks=[])
    for i, (name, r, s) in enumerate(zip(NAMES, RB209, SPOT)):
        y, avg = 5 - i, r - s
        for v, dy, color in ((avg, 0.2, "orange"), (s, -0.2, "accent")):
            ax.barh(y + dy, v, height=0.36, color=P[color], zorder=3)
            ax.text(v + 1, y + dy, f"{v:.1f}", fontsize=11, color=P["text"], ha="left", va="center", zorder=4)
        ax.text(-1.2, y, name, fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False)
    ax.text(62, 3.02, "밭 전체의 양을 맞추면", fontsize=12.5, color=P["orange"], ha="left", va="center")
    ax.text(62, 2.52, "거기서 자리마다 완벽하게 맞추면", fontsize=12.5, color=P["accent"], ha="left", va="center")


if __name__ == "__main__":
    avg = [r - s for r, s in zip(RB209, SPOT)]
    print("평균: 전체 %.1f, 자리마다 %.1f파운드/ha" % (sum(avg) / 6, sum(SPOT) / 6))
    diagram("19-average-first", draw, w=10, h=4.8)
