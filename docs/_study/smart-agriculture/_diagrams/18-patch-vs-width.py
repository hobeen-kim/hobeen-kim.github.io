"""18장 5절: 우리 논에서 비슷하게 이어지는 거리와, 기계나 위성이 한 번에 다루는 폭.

거리: 잎 색 6.5 m와 벼 수확 11.5 m는 정선옥 등 2008, 흙의 성질 20 m 넘게는 최민규 등 2006.
폭: 이앙기는 30 cm 간격 여덟 줄, 드론은 2026년 농약 등록기준의 시험 조건, 살포기는 영국 Auto-N(2016)의 24 m.
"""
from _common import diagram

PATCH = [("잎의 색", 6.5, "6.5 m"), ("벼의 수확", 11.5, "11.5 m"), ("흙의 성질", 20, "20 m 넘게")]
WIDTH = [("콤바인", 2, "2 m"), ("이앙기 여덟 줄", 2.4, "2.4 m"), ("농약 치는 드론", 4, "4 m"),
         ("위성의 한 점", 10, "10 m"), ("영국 밀밭의 살포기", 24, "24 m")]


def draw(d):
    P = d.P
    ax = d.chart("미터", "", rect=(0.215, 0.135, 0.765, 0.835), xlim=(0, 27.5), ylim=(-0.7, 9.6),
                 xticks=[0, 5, 10, 15, 20, 25], yticks=[])
    ax.axvspan(11.5, 20, color=P["accent"], alpha=0.12, zorder=0, lw=0)
    y = 8.0
    for title, color, rows in (("비슷하게 이어지는 거리", "accent", PATCH), ("한 번에 다루는 폭", "orange", WIDTH)):
        ax.text(0.15, y + 0.86, title, fontsize=11.5, color=P[color], ha="left", va="center")
        for name, v, label in rows:
            ax.barh(y, v, height=0.6, color=P[color], zorder=3)
            ax.text(-0.35, y, name, fontsize=11.5, color=P["text"], ha="right", va="center", clip_on=False)
            ax.text(v + 0.35, y, label, fontsize=11.5, color=P["text"], ha="left", va="center", zorder=4)
            y -= 1
        y -= 0.85


if __name__ == "__main__":
    diagram("18-patch-vs-width", draw, w=10, h=4.6)
