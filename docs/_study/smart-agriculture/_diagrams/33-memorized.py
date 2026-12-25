"""33장 4절: 변수 열여섯으로 배운 모델이 외운 답과, 그 해를 빼고 배운 다음 맞힌 답.

실제 수확은 국가데이터처의 전국 10a당 쌀 생산량, 날씨는 NASA POWER의 다섯 곳 평균(5~9월 달마다의 햇빛, 기온, 비)과 연도.
"""
from _common import diagram

REAL = [466, 520, 534, 483, 496, 473, 508, 520, 542, 539, 527, 524, 513, 483, 530, 518, 523, 514, 522, 524]
SEEN = [473.3, 520.6, 536.3, 474.2, 493.2, 477.4, 511.0, 519.5, 543.5, 530.9, 526.7, 523.1, 509.8, 482.0, 530.0, 518.5, 519.9, 517.3, 523.8, 527.8]
NEW = [500.3, 541.4, 572.9, 459.6, 455.4, 496.8, 565.5, 518.5, 554.4, 503.2, 492.9, 518.3, 470.8, 473.3, 530.1, 529.6, 475.8, 530.6, 533.1, 538.7]
YEAR = list(range(2007, 2027))


def rmse(p):
    return (sum((a - b) ** 2 for a, b in zip(REAL, p)) / len(REAL)) ** 0.5


def draw(d):
    P = d.P
    ax = d.chart("", "10a에서 난 쌀(kg)", rect=(0.085, 0.10, 0.755, 0.86), xlim=(2006.4, 2026.6), ylim=(440, 582),
                 xticks=[2007, 2010, 2015, 2020, 2026], yticks=[440, 480, 520, 560], grid=True)
    ax.plot(YEAR, NEW, "-o", color=P["orange"], lw=1.8, ms=5.5, zorder=3)
    ax.plot(YEAR, SEEN, "-o", color=P["accent"], lw=2.2, ms=5, zorder=4)
    ax.plot(YEAR, REAL, "o", color=P["bg"], mec=P["text"], mew=1.8, ms=9, zorder=5)
    ax.text(2026.9, 548, "그 해를 빼고\n배운 모델의 답", color=P["orange"], fontsize=11.5, ha="left", va="center", linespacing=1.3, clip_on=False)
    ax.text(2026.9, 526, "그 해도 넣고\n배운 모델의 답", color=P["accent"], fontsize=11.5, ha="left", va="center", linespacing=1.3, clip_on=False)
    ax.plot([2027.2], [506], "o", color=P["bg"], mec=P["text"], mew=1.8, ms=9, clip_on=False)
    ax.text(2027.7, 506, "실제 수확", color=P["text"], fontsize=11.5, ha="left", va="center", clip_on=False)


if __name__ == "__main__":
    print(f"외운 답의 오차 {rmse(SEEN):.1f} kg, 처음 보는 해의 오차 {rmse(NEW):.1f} kg")
    diagram("33-memorized", draw, w=10.6, h=4.9)
