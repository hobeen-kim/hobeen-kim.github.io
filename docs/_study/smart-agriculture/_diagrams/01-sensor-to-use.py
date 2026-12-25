"""1장 5절: 센서를 단 온실과 그 값을 쓰는 온실(2025년 스마트농업 실태조사, 시설원예 1,309곳).

보고서의 응답 수를 1,309로 나눴다. 온도 센서 1,115, 통합제어시스템 756, 수집 379, 분석 274, 활용 210곳.
"""
from _common import diagram

TOTAL = 1309
STEPS = [
    ("온실 안에 온도 센서를 달았다", 1115, "blue"),
    ("통합제어시스템을 달았다", 756, "blue"),
    ("자료를 모은다", 379, "purple"),
    ("모은 자료를 분석한다", 274, "purple"),
    ("분석한 것을 농사에 쓴다", 210, "green"),
]


def draw(d):
    P = d.P
    ax = d.chart("스마트농업을 들인 온실 농장 1,309곳 가운데(%)", "", rect=(0.29, 0.155, 0.66, 0.82),
                 xlim=(0, 100), ylim=(-0.6, 4.6), xticks=[0, 20, 40, 60, 80, 100], yticks=[])
    for i, (label, n, color) in enumerate(STEPS):
        y, share = 4 - i, n / TOTAL * 100
        ax.barh(y, share, height=0.6, color=P[color], edgecolor=P["edge"], lw=1.3, zorder=3)
        ax.text(share + 1.4, y, f"{share:.1f} %", color=P["text"], fontsize=12, va="center")
        ax.text(-1.8, y, label, color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)


diagram("01-sensor-to-use", draw, w=10.2, h=4.3)
