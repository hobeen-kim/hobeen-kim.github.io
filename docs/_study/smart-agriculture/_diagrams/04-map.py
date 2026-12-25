"""4장 1절: 민지네 농장의 한 해에 얹은 기술 지도. 숫자는 그 이야기를 맡은 장이다.

색은 1장의 세 걸음(재기 파랑, 정하기 보라, 움직이기 갈색), 굵은 테두리는 식탁에 펼친 팸플릿 여덟 장이다.
"""
import datetime as dt

from _common import diagram, plt

LEFT, RIGHT = 9.5, 99.2                      # 1월 1일과 12월 31일이 놓이는 자리
BH, STEP = 3.3, 4.05                         # 막대의 높이, 막대 줄 사이


def at(month, day):
    return LEFT + (RIGHT - LEFT) * (dt.date(2026, month, day) - dt.date(2026, 1, 1)).days / 364


# 곳, 기르는 것, 맨 윗줄의 높이, 줄마다의 막대(시작, 끝, 걸음, 이름, 장, 팸플릿인가)
BLOCKS = (
    ("논", "벼", 66.4, (
        (((1, 5), (2, 25), "blue", "흙 지도", "18", 0), ((3, 1), (6, 27), "blue", "내 위치", "13, 14", 0),
         ((8, 17), (9, 30), "purple", "수확 예측", "33", 0)),
        (((3, 1), (4, 26), "purple", "길 짜기", "28", 0), ((5, 1), (10, 6), "blue", "위성 사진", "10, 11", 1)),
        (((3, 1), (5, 28), "brown", "자동조향", "15", 1), ((6, 1), (9, 12), "brown", "논물 맞추기", "21", 0),
         ((9, 18), (10, 31), "blue", "수확량 지도", "18", 0)),
        (((4, 20), (7, 23), "brown", "양을 바꾸는 살포기", "19", 1), ((7, 27), (9, 12), "brown", "약 치는 드론", "35", 1)),
        (((3, 1), (10, 12), "brown", "자율주행 트랙터와 콤바인", "27, 29", 0),),
    )),
    ("밭", "콩", 44.2, (
        (((5, 20), (7, 4), "brown", "작업기 통신", "16", 0), ((7, 8), (9, 30), "blue", "흙에 묻는 센서", "5", 1)),
        (((5, 20), (7, 4), "brown", "자동조향", "15", 1), ((7, 8), (9, 30), "purple", "물의 셈", "20", 0)),
        (((7, 8), (9, 30), "brown", "물 주는 밸브", "21", 0),),
        (((6, 26), (8, 11), "brown", "풀 뽑는 로봇", "31", 0), ((8, 15), (9, 30), "purple", "병든 잎 찾기", "32", 0)),
    )),
    ("온실", "딸기", 26.0, (
        (((1, 1), (5, 31), "blue", "공기와 빛 센서", "6", 0), ((9, 5), (12, 31), "blue", "공기와 빛 센서", "6", 0)),
        (((1, 1), (5, 31), "brown", "온실 제어기", "22, 23", 1), ((9, 5), (12, 31), "brown", "온실 제어기", "22, 23", 1)),
        (((1, 1), (5, 31), "brown", "양액", "24", 0), ((9, 5), (12, 31), "brown", "양액", "24", 0)),
        (((1, 1), (5, 31), "brown", "딸기 따는 로봇", "31", 1), ((9, 5), (11, 21), "purple", "병든 잎 찾기", "32", 0),
         ((11, 25), (12, 31), "brown", "따는 로봇", "31", 1)),
    )),
)
ALWAYS = (("보내는 길", "7, 8", "blue", 0), ("값 거르기", "9", "blue", 0), ("기계의 기록", "17", "blue", 0),
          ("농장 장부", "34", "purple", 1), ("돈의 셈", "35, 37", "bg", 0), ("표준", "36", "bg", 0))
ELSEWHERE = (("식물공장", "25"), ("축사", "26"))


def draw(d):
    P, ax = d.P, d.ax

    def bar(x0, x1, y, color, name, chapter, flyer=0, ls="-"):
        ax.add_patch(plt.Rectangle((x0, y), x1 - x0, BH, facecolor=P[color], edgecolor=P["accent"] if flyer else P["edge"],
                                   lw=2.4 if flyer else 0.9, ls=ls, zorder=4 if flyer else 3))
        d.text((x0 + x1) / 2, y + BH / 2 - 0.1, f"{name} {chapter}", size=10)

    xa, xb = at(9, 5), at(10, 31)
    ax.add_patch(plt.Rectangle((xa, 12.8), xb - xa, 58.2, facecolor=P["gray"], edgecolor="none", zorder=0))
    for m in range(1, 13):
        x, nxt = at(m, 1), at(m + 1, 1) if m < 12 else RIGHT
        ax.plot([x, x], [12.8, 71.0], color=P["edge"], lw=0.6, alpha=0.4, zorder=1)
        busy = m in (9, 10)
        d.text((x + nxt) / 2, 73.1, f"{m}월", size=11, color=P["text"] if busy else P["dim"], weight="bold" if busy else "normal")

    for place, crop, top, lanes in BLOCKS:
        middle = top + BH / 2 - STEP * (len(lanes) - 1) / 2
        d.text(4.3, middle + 1.3, place, size=13, weight="bold")
        d.text(4.3, middle - 1.7, crop, size=10.5, color=P["dim"])
        for i, lane in enumerate(lanes):
            for a, b, color, name, chapter, flyer in lane:
                bar(at(*a), at(*b), top - i * STEP, color, name, chapter, flyer)

    d.text(4.3, 9.4, "한 해\n내내", size=10.5, color=P["dim"])
    d.text(4.3, 4.9, "민지네에\n없는 곳", size=10.5, color=P["dim"])
    width = (RIGHT - LEFT - 5 * 0.9) / 6
    for i, (name, chapter, color, flyer) in enumerate(ALWAYS):
        x = LEFT + i * (width + 0.9)
        bar(x, x + width, 7.8, color, name, chapter, flyer)
    for i, (name, chapter) in enumerate(ELSEWHERE):
        x = LEFT + i * (width + 0.9)
        bar(x, x + width, 3.3, "bg", name, chapter, ls=(0, (4, 3)))

    x = LEFT
    for color, label in (("blue", "재는 기술"), ("purple", "정하는 기술"), ("brown", "움직이는 기술")):
        ax.add_patch(plt.Rectangle((x, 0.35), 2.6, 1.7, facecolor=P[color], edgecolor=P["edge"], lw=0.9))
        d.text(x + 3.4, 1.15, label, size=10, color=P["dim"], ha="left")
        x += 14.5
    ax.add_patch(plt.Rectangle((x + 1.5, 0.35), 2.6, 1.7, facecolor="none", edgecolor=P["accent"], lw=2.4))
    d.text(x + 4.9, 1.15, "팸플릿 여덟 장", size=10, color=P["dim"], ha="left")


if __name__ == "__main__":
    diagram("04-map", draw, w=11, h=8.2, xmax=100, ymax=74.6)
