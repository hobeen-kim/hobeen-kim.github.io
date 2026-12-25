"""31장 3절: 딸기 60 kg을 따는 데 걸리는 시간. 한 알 25 g으로 쳤다.

사람: 가장 빠를 때 1.2초(Sorour 외 2025), 국내 수경 딸기 농가 평균은 10a에 3,844 kg을 271.8시간에(2025년 농산물소득자료집).
로봇: 온실은 HarvestFlex(2026)의 8.3초 89.0퍼센트와 32.6초 74.0퍼센트, 노지는 Tituaña 외(2024)의 7.5초 71.7퍼센트와
SHIVAA(2025)가 밭에서 한 시간에 딴 알을 세어 25 g씩으로 친 3.21 kg/h.
"""
from _common import diagram


def hours(sec, ok, berry=0.025, need=60):
    return need / (3600 / sec * ok * berry)


ROWS = [
    ("사람, 가장 빠를 때", hours(1.2, 1.0), "accent"),
    ("사람, 국내 농가(일의 빠르기)", 60 / (3844 / 271.8), "accent"),
    ("온실 로봇, 정해 준 순서대로", hours(8.3, 0.89), "orange"),
    ("노지 로봇, 미국", hours(7.5, 0.717), "orange"),
    ("노지 로봇, 독일(일의 빠르기)", 60 / 3.21, "orange"),
    ("온실 로봇, 시범을 보고 배움", hours(32.6, 0.74), "orange"),
]


def draw(d):
    P = d.P
    ax = d.chart("딸기 60 kg을 따는 데 걸리는 시간", "", rect=(0.285, 0.15, 0.68, 0.82), xlim=(0, 32), ylim=(5.6, -0.6),
                 xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[])
    for i, (name, h, color) in enumerate(ROWS):
        ax.barh(i, h, 0.58, color=P[color], zorder=3)
        ax.text(-0.5, i, name, color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)
        ax.text(h + 0.4, i, f"{h:.1f}시간", color=P["text"], fontsize=11.5, ha="left", va="center")


if __name__ == "__main__":
    for name, h, _ in ROWS:
        print(f"{name}: {h:.1f}시간")
    diagram("31-sixty-kilos", draw, w=10.6, h=4.4)
