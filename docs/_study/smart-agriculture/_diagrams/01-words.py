"""1장 3절: 네 낱말이 농사의 어디까지를 가리키나. 정밀농업은 주로 논밭에서 쓰는 말이라 온실 쪽을 점선으로 둔다."""
from _common import diagram, plt

COLS = [("논과 밭", "노지", 22, 49), ("온실과 축사", "시설", 49, 76), ("팔고 먹는 일", "유통과 소비", 76, 99)]
ROWS = [                                 # 이름, 묻는 것, 왼쪽 끝, 오른쪽 끝, 점선이 시작되는 자리, 색
    ("디지털농업", "데이터로 처음부터 끝까지 잇는다", 22, 99, None, "gray"),
    ("스마트농업", "농사에 정보통신기술 같은 첨단기술을 접목한다", 22, 76, None, "blue"),
    ("정밀농업", "때와 자리마다 다르게 한다", 22, 76, 49, "green"),
    ("스마트팜", "환경을 원격이나 자동으로 맞춘다", 49, 76, None, "brown"),
]


def draw(d):
    P, ax = d.P, d.ax
    for name, sub, x1, x2 in COLS:
        d.text((x1 + x2) / 2, 42.6, name, size=12.5, weight="bold")
        d.text((x1 + x2) / 2, 39.4, sub, size=10, color=P["dim"])
    for x in (49, 76):
        ax.plot([x, x], [1, 44], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    for i, (name, what, x1, x2, dash, color) in enumerate(ROWS):
        y = 31 - i * 9.2
        d.text(19.5, y, name, size=12.5, weight="bold", ha="right")
        solid = dash or x2
        ax.add_patch(plt.Rectangle((x1 + 0.8, y - 2.9), solid - x1 - (0.8 if dash else 1.6), 5.8, facecolor=P[color], edgecolor=P["edge"], lw=1.3, zorder=3))
        if dash:
            ax.add_patch(plt.Rectangle((dash, y - 2.9), x2 - dash - 0.8, 5.8, facecolor=P["bg"], edgecolor=P["edge"], lw=1.3, ls=(0, (4, 3)), zorder=2))
            d.text((dash + x2) / 2, y, "한 마리마다 다르게", size=10, color=P["dim"])
        d.text((x1 + solid) / 2, y, what, size=10.5)


diagram("01-words", draw, w=10.8, h=4.8, xmax=100, ymax=45)
