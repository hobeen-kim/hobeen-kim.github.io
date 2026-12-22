"""새싹농장의 지도에 얹은 끊을 자리: 3절의 할 일 가운데 지도 위에 놓이는 것 (light/dark PNG).

번호는 32장 3절의 세 표와 같다. 4번(연락처)과 15번(연습)은 사람의 일이라 지도에 없다.
아래에 띠를 하나 늘려 운영 계정 밖의 두 계정을 그린다.
"""
from importlib import import_module

from matplotlib.patches import FancyBboxPatch, Rectangle

from _common import diagram

base = import_module("01-saessak-map")
FONT = base.FONT
LOW = -11.6                                     # 지도 아래로 늘린 만큼
SIZE = dict(w=12.4, h=7.0 * (56 - LOW) / 56, ymax=56)

TODAY, WEEK, MONTH = "today", "week", "month"


def draw(d):
    P, ax = d.P, d.ax
    ax.set_ylim(LOW, 56)
    base.draw(d)

    def cover(x, y, w, h):
        ax.add_patch(Rectangle((x, y), w, h, facecolor=P["bg"], edgecolor="none", zorder=5.5))

    def link(a, b):
        d.arrow(*a, *b, color=P["dim"], lw=1.6)

    def tag(x, y, w, s, when, h=3.3):
        fill = P["accent"] if when == TODAY else P["bg"]
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.9", facecolor=fill,
            edgecolor=P["accent"], linewidth=1.9 if when != MONTH else 1.5,
            linestyle="-" if when != MONTH else (0, (3.2, 2.0)), zorder=7))
        ax.text(x + w / 2, y + h / 2, s, fontsize=FONT - 2.0, ha="center", va="center", zorder=8,
                color=P["bg"] if when == TODAY else P["text"],
                fontweight="bold" if when == TODAY else "normal")

    # 바탕의 글자 둘과 짧은 화살표 하나를 바꿔 적는다
    cover(92.0, 41.7, 5.6, 1.9)
    ax.text(96.6, 42.6, "AWS 운영 계정", fontsize=FONT - 0.8, color=P["dim"], ha="right", va="center", zorder=6)
    cover(84.8, 44.95, 7.0, 3.3)
    ax.annotate("", xy=(85.5, 41.3), xytext=(85.5, 48.1), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.6, mutation_scale=14, shrinkA=0, shrinkB=0))

    # 지도에 없던 상자 넷
    d.box(78.5, 36.0, 14, 5.0, P["blue"])
    d.text(85.5, 38.5, "작업용 서버", size=FONT)
    link((85.5, 35.6), (85.5, 32.2))
    d.box(78, 4.6, 16, 7.0, P["purple"])
    d.text(86, 8.1, "Keycloak\n(로그인)", size=FONT)
    d.box(43, -9.8, 18, 6.0, P["chip"])
    d.text(52, -6.8, "로그 계정", size=FONT)
    link((52, 0.4), (52, -3.4))
    d.box(76, -9.8, 19, 6.0, P["green"])
    d.text(85.5, -6.8, "백업 계정", size=FONT)
    link((85.5, 0.4), (85.5, -3.4))

    # 오늘
    tag(16.8, 49.75, 11.2, "1 다중 인증", TODAY)
    tag(65.2, 49.75, 11.6, "1 다중 인증", TODAY)
    tag(86.4, 10.4, 11.2, "1 다중 인증", TODAY)
    tag(87.0, 45.0, 11.2, "2 안 쓰는 문", TODAY, h=3.0)
    tag(65.6, 40.6, 11.6, "3 공개 차단", TODAY)
    tag(37.6, -4.9, 11.6, "3 활동 기록", TODAY)
    # 이번 주
    tag(53.4, 45.0, 11.4, "5 놓인 열쇠", WEEK, h=3.0)
    tag(86.6, 33.6, 11.0, "5 놓인 열쇠", WEEK)
    tag(38.0, 45.0, 13.0, "6 키 없는 배포", WEEK, h=3.0)
    tag(28.8, 49.75, 11.4, "7 사흘 묵히기", WEEK)
    tag(87.4, -4.9, 10.8, "8 잠긴 사본", WEEK)
    tag(21.6, 37.2, 14.4, "9 열린 것의 목록", WEEK)
    # 이번 달
    tag(56.4, 21.2, 14.2, "10 남의 번호 시험", MONTH)
    tag(55.0, -4.9, 12.4, "11 울릴 알림", MONTH)
    tag(87.4, -11.2, 10.8, "12 되살리기", MONTH)
    tag(69.4, 32.5, 14.2, "13 DB로 가는 길", MONTH)
    tag(51.8, 12.2, 12.8, "14 비서의 도구", MONTH)

    # 테두리가 뜻하는 것
    for y, s, when in ((0.2, "오늘", TODAY), (-4.4, "이번 주", WEEK), (-9.0, "이번 달", MONTH)):
        tag(2.0, y, 9.0, s, when)


if __name__ == "__main__":
    diagram("32-cut-points", draw, **SIZE)
